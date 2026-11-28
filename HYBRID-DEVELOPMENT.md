# Hybrid engine development

This repository is the engine, separate from VIC-GUI. The pinned NVIDIA source and history are imported by the bootstrap workflow, including upstream GPL licensing and attribution. Project-507 (507kaz, aaabb05) provides inspiration for the two earlier opt-in adaptations. The compact-upload experiment is motivated by the allocation investigation in [upstream issue #628](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/628); it is not a confirmed fix for all machines.

| Environment switch | Default | Experiment |
|---|---|---|
| VICTORY_HYBRID_SHARED_LOOKUPS | off | shared-lock fast path |
| VICTORY_HYBRID_BURY_ASIDE | off | deferred resource retirement; may raise memory residency |
| VICTORY_HYBRID_COMPACT_UPLOAD | off | large allocations above 64 MiB rounded to 32 MiB multiples, not powers of two |

For example, a 320 MiB new upload request rounds to 320 MiB instead of 512 MiB. Existing spare-buffer reuse is unchanged, so this only matters when a new allocation is made. No fence waits, resource lifetimes, game content or security mechanisms are bypassed. No FPS gain or universal crash fix is claimed.

Validation: cargo check and targeted unit test before import; gameplay A/B still needed on actual hardware, with identical graphics, cache state and location. Begin with baseline and compact alone, not all experiments simultaneously. Avoid automatic upstream merges until reviewed. Existing game saves, installed SDKs and caches must not be removed.

## Presentation controls
Hybrid starts in borderless fullscreen on the presenting window's monitor by default. Render resolution is unchanged. F1 → FULLSCREEN (NO BORDER) = OFF plus restart restores windowed mode. F3 toggles the small FPS overlay (hides the detailed panel too); F4 toggles detailed stats. Hotkeys work while the game has focus and F1 is closed. F1 saves preferences; hotkeys alone apply to the current run. Runtime Windows/GPU testing is still required.

## Startup regression triage
After successful in-place migration, two launches on RTX 4060 Laptop stopped before a first present and faulted at the same title offset after ~30 seconds. Cache library loaded successfully. Remove the added synchronous presenter-thread window resize; restore the previously working host.rs exactly. Default fullscreen temporarily OFF; use existing lifecycle owner-thread fullscreen via F1 only after a successful windowed launch. Keep F3/F4 and compact experiment unchanged. No cache deletion or watchdog bypass. Actual cause and runtime fix remain unconfirmed.

## Baseline restoration / stutter investigation (2026-11-28)
User tested the exact pre-migration EXE temporarily at its original path using current launch script and existing cache, in PowerShell rather than GUI. Reported better FPS, still substantial stutter. No controlled numeric A/B yet; launcher logging overhead, settings, scene and runtime variability are confounders. Restore menu.rs, panel.rs, lifecycle.rs and play-foxhound.ps1 byte-for-byte to imported baseline; host.rs already restored exactly. Baseline allocation expression matches upstream when Compact is OFF. Retain opt-in Lookup/Cleanup/Compact, keep managed origin/main and cache paths. Original F1 controls restored, F3 temporarily returns to stats panel; FPS line is adjustable in F1. Fullscreen remains opt-in via original F1 setting (ensure saved setting off for comparison). Reintroduce presentation changes individually only after performance confirmation. Existing frame_times telemetry already logs median/p95/p99/max, counts over 50/100ms; use it instead of another hot-path profiler. Compare same scene and settings, baseline first, FG off, no forced preload, then separate experiments. No claim of fixed FPS until tested.