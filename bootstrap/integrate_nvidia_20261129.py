"""Reviewed NVIDIA v2026.11.29.01 integration. Run only on the pinned source tree."""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
def replace(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise RuntimeError(f"Unexpected source in {path}: {old[:120]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8", newline="\n")

# The existing compact experiment has exact matching anchors in this release.
subprocess.run([sys.executable, str(root / "bootstrap/patch_memory.py"), str(root)], check=True)

# Preserve only the same read-lock hits as the upstream write-lock path.
# grow(), take_longer(), miss handling, note(), and all creation remain upstream.
replace("crates/victory-gpu/src/shadow.rs", '''    }
    let mut map = LOOSE.write().unwrap_or_else(|e| e.into_inner());
    let (start, len) = if unsized_ask && tails() {''', '''    } else if {
        // Adapted from Project-507 (507kaz, aaabb05); only for the two
        // existing special-window paths. Recheck misses under the write lock.
        static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
        *ON.get_or_init(|| std::env::var_os("VICTORY_HYBRID_SHARED_LOOKUPS").is_some_and(|v| v == "1"))
    } {
        let map = LOOSE.read().unwrap_or_else(|e| e.into_inner());
        let there = map.range((cell, 0)..=(address, u64::MAX)).map(|(key, _)| *key);
        let key = if unsized_ask && tails() {
            longest_tail(there, address, end, reach()).unwrap_or_else(|| tail_of(address, end, reach()))
        } else {
            holder(there, address, end).unwrap_or(named)
        };
        if let Some(shadow) = map.get(&key) {
            note(shadow);
            return Some(shadow.clone());
        }
    }
    let mut map = LOOSE.write().unwrap_or_else(|e| e.into_inner());
    let (start, len) = if unsized_ask && tails() {''')

# Unlike the old Hybrid worker, never defer the new upstream UAV drain,
# retirement shard processing or fence sampling. Only the already eligible
# drop batch can be released on a bounded, optional worker.
replace("crates/victory-gpu/src/host.rs", '''    let count = done.len();
    let drained = timing.map(|_| Instant::now());
    drop(done);
    if let (Some(start), Some(lock_time), Some(drained)) = (timing, lock_time, drained) {''', '''    let count = done.len();
    let drained = timing.map(|_| Instant::now());
    if timing.is_none() {
        hybrid_drop_retired(done);
    } else {
        drop(done);
    }
    if let (Some(start), Some(lock_time), Some(drained)) = (timing, lock_time, drained) {''')
replace("crates/victory-gpu/src/host.rs", '''/// Objects [`retire`] dropped at once (no submission was running) and
/// kept until a running submission finished, since the start.''', '''// Adapted from the earlier Hybrid cleanup experiment (Project-507,
// 507kaz, aaabb05). At most two queued batches; never delay the UAV drain,
// lag calculation, or extraction of already completed resources.
fn hybrid_drop_retired(done: Vec<(u64, Retired)>) {
    static ON: OnceLock<bool> = OnceLock::new();
    if done.is_empty()
        || !*ON.get_or_init(|| std::env::var_os("VICTORY_HYBRID_BURY_ASIDE").is_some_and(|v| v == "1"))
        || crate::residency::critical_commit()
    {
        drop(done);
        return;
    }
    type Batch = Vec<(u64, Retired)>;
    static WORKER: OnceLock<Option<std::sync::mpsc::SyncSender<Batch>>> = OnceLock::new();
    let worker = WORKER.get_or_init(|| {
        let (tx, rx) = std::sync::mpsc::sync_channel::<Batch>(2);
        std::thread::Builder::new()
            .name("victory-hybrid-retire".into())
            .spawn(move || while let Ok(batch) = rx.recv() { drop(batch); })
            .ok()
            .map(|_| tx)
    });
    if let Some(tx) = worker {
        if let Err(not_sent) = tx.try_send(done) {
            drop(not_sent);
        }
    } else {
        drop(done);
    }
}

/// Objects [`retire`] dropped at once (no submission was running) and
/// kept until a running submission finished, since the start.''')

# Controller-first for the user's Hybrid launcher, respecting explicit F1 or
# -More controls, MNK and prompt overrides. No change to official source repo.
replace("scripts/play-foxhound.ps1", '''# A held mouse that is not put back in the middle stops at the window's edge, and with it the turning.''', '''# Hybrid defaults to controller prompts; explicit F1/-More input choices win.
if (-not $menu.Contains('VICTORY_CONTROLS') -and -not $moreSettings.Contains('VICTORY_CONTROLS') -and $settings.VICTORY_MNK -ne '1') {
    $settings.VICTORY_CONTROLS = 'gamepad'
}
if (($settings.VICTORY_CONTROLS -in @('gamepad', 'dualsense')) -and $settings.VICTORY_MNK -ne '1' -and -not $menu.Contains('VICTORY_PROMPTS') -and -not $moreSettings.Contains('VICTORY_PROMPTS')) {
    $settings.VICTORY_PROMPTS = 'gamepad'
}
# A held mouse that is not put back in the middle stops at the window's edge, and with it the turning.''')

# The managed Hybrid GUI reads/writes the repository settings file. Preserve
# that existing contract even if a global VICTORY_HOME points elsewhere.
replace("scripts/play-foxhound.ps1",
        '$menuDir = if ($env:VICTORY_HOME) { $homeDir } else { $repo }',
        '$menuDir = $repo  # Managed Hybrid keeps its saved F1 settings per repository.')
