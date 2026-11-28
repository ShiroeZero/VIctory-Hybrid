"""Apply a reviewed opt-in upload-bucket experiment to the pinned source."""
from pathlib import Path
import sys

p = Path(sys.argv[1]) / "crates/victory-gpu/src/host/send.rs"
s = p.read_text(encoding="utf-8")
anchor = "fn memory(host: &Host, size: u64) -> Option<Memory> {"
helper = """// Hybrid experiment: reduce rounding waste for large new upload buffers.
// Keep the upstream reuse policy, minimum bucket, and all fence semantics.
fn hybrid_upload_bucket(size: u64, compact: bool) -> Option<u64> {
    const MIB: u64 = 1 << 20;
    if compact && size > 64 * MIB {
        let step = 32 * MIB;
        size.checked_add(step - 1).map(|n| n / step * step)
    } else {
        size.max(8 * MIB).checked_next_power_of_two()
    }
}

fn hybrid_compact_upload() -> bool {
    static ON: OnceLock<bool> = OnceLock::new();
    *ON.get_or_init(|| std::env::var_os("VICTORY_HYBRID_COMPACT_UPLOAD").is_some_and(|v| v == "1"))
}

#[cfg(test)]
mod hybrid_upload_tests {
    use super::hybrid_upload_bucket;
    const MIB: u64 = 1 << 20;

    #[test]
    fn hybrid_upload_bucket_rounding() {
        assert_eq!(hybrid_upload_bucket(0, false), Some(8 * MIB));
        assert_eq!(hybrid_upload_bucket(64 * MIB, true), Some(64 * MIB));
        assert_eq!(hybrid_upload_bucket(65 * MIB, true), Some(96 * MIB));
        assert_eq!(hybrid_upload_bucket(320 * MIB, false), Some(512 * MIB));
        assert_eq!(hybrid_upload_bucket(320 * MIB, true), Some(320 * MIB));
        assert_eq!(hybrid_upload_bucket(320 * MIB + 1, true), Some(352 * MIB));
        assert_eq!(hybrid_upload_bucket(u64::MAX, true), None);
        assert_eq!(hybrid_upload_bucket(u64::MAX, false), None);
    }
}

"""
old = "    let size = size.max(8 << 20).next_power_of_two();"
new = """    let requested = size;
    let compact = hybrid_compact_upload();
    let size = hybrid_upload_bucket(requested, compact)?;
    if compact && requested > 64 << 20 {
        tracing::info!(requested, size, "hybrid compact upload allocation");
    }"""
assert s.count(anchor) == 1 and s.count(old) == 1, "Unexpected upstream source"
s = s.replace(anchor, helper + anchor, 1).replace(old, new, 1)
p.write_text(s, encoding="utf-8", newline="\n")
