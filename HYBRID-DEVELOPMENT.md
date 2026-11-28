# Hybrid engine development

This repository is the engine, separate from VIC-GUI. The pinned NVIDIA source and history are imported by the bootstrap workflow, including upstream GPL licensing and attribution. Project-507 (507kaz, aaabb05) provides inspiration for the two earlier opt-in adaptations. The compact-upload experiment is motivated by the allocation investigation in [upstream issue #628](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/628); it is not a confirmed fix for all machines.

| Environment switch | Default | Experiment |
|---|---|---|
| VICTORY_HYBRID_SHARED_LOOKUPS | off | shared-lock fast path |
| VICTORY_HYBRID_BURY_ASIDE | off | deferred resource retirement; may raise memory residency |
| VICTORY_HYBRID_COMPACT_UPLOAD | off | large allocations above 64 MiB rounded to 32 MiB multiples, not powers of two |

For example, a 320 MiB new upload request rounds to 320 MiB instead of 512 MiB. Existing spare-buffer reuse is unchanged, so this only matters when a new allocation is made. No fence waits, resource lifetimes, game content or security mechanisms are bypassed. No FPS gain or universal crash fix is claimed.

Validation: cargo check and targeted unit test before import; gameplay A/B still needed on actual hardware, with identical graphics, cache state and location. Begin with baseline and compact alone, not all experiments simultaneously. Avoid automatic upstream merges until reviewed. Existing game saves, installed SDKs and caches must not be removed.
