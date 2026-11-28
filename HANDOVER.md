# VIctory-Hybrid — handover (28 November 2026)

Companion: [VIC-GUI/HANDOVER.md](https://github.com/ShiroeZero/VIC-GUI/blob/main/HANDOVER.md). Inspect current HEAD/CI before using this dated snapshot.

## Purpose and status
Independent experimental Rust/D3D12 engine based on VIctory-NVIDIA, not a full merge of Project KAZ. Full source + upstream history imported into ShiroeZero/VIctory-Hybrid main; GPL license/attribution preserved. Do not distribute game files, private saves or proprietary SDK binaries. Keep renderer experiments opt-in and default-safe.
- Pinned NVIDIA base f4608f0c5d139e0da4f9a47ecfd4be833d264a39 (release v2026.11.28.03 at time of import).
- Project-507 / KAZ reference https://codeberg.org/507kaz/Project-507.git, aaabb05 per earlier user test. Source ZIP was previously supplied; retrieve/verify before claiming an exact donor port. Two adaptations are selective, not a verified full donor merge.
- Bootstrap commit 19f8009f5a790bafb82ad3016a22a3524c0edd1a, import merge 6b1614302b368b187c1c725fb188a7d299f9000d. Import CI passed cargo check + targeted upload test: https://github.com/ShiroeZero/VIctory-Hybrid/actions/runs/46159187483
- Latest functional commit at handover 4f658cb0732f01d38af687d56da14158e965494f: fullscreen default, F3 FPS toggle, F4 stats. CI https://github.com/ShiroeZero/VIctory-Hybrid/actions/runs/46160193397 in progress; runtime not tested.
- VIC-GUI v0.6.0 official release is published, CI passed. Install managed Hybrid once into D:\VIctory-Hybrid-engine, then use Update & Build or auto-update. Legacy D:\VIctory-Hybrid remains untouched.

## Engine files and modes
- crates/victory-gpu/src/shadow.rs / host code: previous shared lookup + deferred retirement adaptations. VICTORY_HYBRID_SHARED_LOOKUPS and VICTORY_HYBRID_BURY_ASIDE default OFF.
- crates/victory-gpu/src/host/send.rs: VICTORY_HYBRID_COMPACT_UPLOAD=1 rounds new allocations above 64 MiB to 32 MiB increments rather than next power of two; checked overflow, existing spare-buffer reuse and fence/lifetime policy unchanged. 320 MiB request → 320 vs 512 MiB example, not measured RAM/FPS gain. Unit test hybrid_upload_bucket_rounding.
- baseline = all off; lookup = shared only; cleanup = retirement only; both = those two; compact = compact only. Avoid combining experiments before isolation. Cleanup can increase memory residency and may worsen performance.
- crates/victory-gpu/src/host.rs: presenter, selected HWND, new hybrid_borderless() before swap chain; nearest monitor bounds, no change to internal render resolution or DXGI exclusive mode, fallback on failure. VICTORY_FULLSCREEN=0 overrides.
- crates/victory-gpu/src/host/menu.rs: existing F1 settings/key polling thread (10 ms, foreground only). F3 hides FPS/stats if visible, otherwise shows small FPS line; F4 toggles detailed stats. Hotkeys current run only, while F1 closed; F1 save persists. panel.rs no longer polls F3 separately.
- scripts/play-foxhound.ps1: defaults fullscreen=1, FPS line=1, panel=0; saved menu overrides; play-nvidia.ps1 wrapper. victory-settings.txt controls modes. Launcher clears inherited VICTORY_* except allowed path switches.
- bootstrap/InstallHybrid.ps1 + patch_memory.py are import provenance; do not reimport/reset engine main. .github/workflows/engine-ci.yml: Windows cargo check --release --locked -p victory + cargo test --locked -p victory-gpu --lib hybrid_upload_bucket_rounding. Import workflow is one-time guarded by Cargo.toml.

## Hardware / investigation
User reports Windows RTX 4060 Laptop 8 GB, 32 GB RAM, previously i7-14650HX. Previous NVIDIA ~15 base FPS; KAZ ~6–14 FPS with heavy stutters/black objects (oldlight helped appearance in a test). Hybrid both felt worse before cache warmed. Do not treat these as controlled benchmarks.
- User had pre-rendered 83,584 known pipelines on KAZ in ~23m19s; not transferable proof of cache warmth for new Hybrid. User was running preload on earlier installation; actual completion unknown. Preserve existing shader caches and saves.
- User log from 28 Nov 22:12 WIB: engine estimated GPU busy 14%, idle 244.6 ms/frame, submit prep 58.3 ms/frame, title wait at present 257 ms/frame, DLSS active. List translation 712.9 ms aggregate across threads (not elapsed frame time). New shader/pipeline activity and texture room warning visible. Not a definitive diagnosis; run controlled warmed A/B before optimizing.
- Upstream issue #628 https://github.com/trustno1-coder/VIctory-NVIDIA/issues/628: watchdog fatal GPU Loc Sig implicated in prior null-write crash, not ordinary null dereference; host upload allocation pressure a hypothesis from Linux contributor, not proven on this Windows machine. 720p output experiment failed shipping upscaler max resolution constraint; keep output settings stable. Do not bypass watchdog, fences or synchronization to chase FPS.

## Next development priorities
1. Confirm Windows CI for fullscreen/F3 commit; inspect exact failing step if red. Runtime verify borderless fills monitor, Alt+Tab works, FPS line toggles twice on F3, F4 panel and F1 unchanged. If fails, keep windowed fallback.
2. Use identical scene/Series S/DLSS Balanced/FG OFF, warmed cache, compare baseline vs compact first. Record base FPS, frametime percentiles, submit/present waits, GPU busy, memory budget and actual allocation logs. Compare lookup separately; defer cleanup if worse.
3. Prioritize CPU submission/translation and resource pressure based on measured logs, not random settings. Compact upload currently reduces rounding only; no adaptive engine yet. Add diagnostics first and validate correctness before changing resource lifetimes.
4. Keep upstream updates reviewed, not blind merge. User has hourly NVIDIA update monitoring in ChatGPT; do not duplicate. No new game content in GitHub.
5. User wants assistant to edit repo directly and use CI; only ask user to perform real hardware tests. Report commit, CI status, runtime unknowns. Update this handover after meaningful changes.

## Post-migration runtime regression
VIC-GUI 0.6.2 in-place migration succeeded in 28.05s, original executable location/cache preserved, 88,576 known pipelines / 19,102 shaders and 79,073,630-byte host pipeline library loaded. Two startup crashes at same title offset before first present, ~30 seconds after last activity. The synchronous presenter-thread fullscreen addition was removed and default returned to windowed mode for isolation; existing owner-thread fullscreen remains available via F1. F3/F4 retained. Test baseline windowed first, then enable fullscreen separately. If still failing compare backed-up legacy EXE at the same path and settings, without deleting cache. Do not bypass watchdog.
