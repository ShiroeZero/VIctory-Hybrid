# Seven-layer engine blueprint — owner direction, 2026-11-30

Authority: CONSOLE_FIRST_GUARDRAILS.md and FINAL_ENGINE_OBJECTIVE.md. The owner's supplied seven-layer diagram is transcribed below; layers are logical responsibilities, not instructions to create seven crates or replace the existing engine.

```mermaid
flowchart TD
 A["Xbox Guest Runtime"] --> B["Translation & Compatibility Layer"]
 B --> C["Unified Resource Manager"]
 C --> D["Intelligent Asset Streaming"]
 D --> E["GPU Execution Scheduler"]
 E --> F["Native Rendering Pipeline"]
 F --> G["Presentation Layer"]
```

## Architecture inventory and initial audit
Source checkpoint e0436533422c2471fbd697ccbad89ed076438809; GUI checkpoint 076274aa8fc785a6b7906c951f2a39dafdfdea87. This is a source mapping, not a complete call-graph review or proof of correctness.

| Layer (owner diagram) | Existing foundation to retain | Invariant / gap to audit | Evidence needed |
|---|---|---|---|
| 1 Xbox Guest Runtime | victory-loader, victory-pe, victory-hle, victory-game | Guest ABI, threads/TLS, import semantics, filesystem/input/audio isolation; distinguish active stubs from dormant code | synthetic loader fixtures, invoked import census, controller/save smoke |
| 2 Translation & Compatibility Layer | victory-gpu object/console/list/descriptor, victory-shader, victory-formats, victory-pipeline | native x86-64 where appropriate; D3D12.X semantics, RDNA wave/EXEC, BC layout and cache identity | differential translation, format parity, explicit hardware/WARP capabilities |
| 3 Unified Resource Manager | resource.rs, shadow.rs, watch.rs, inplace.rs, alias_rt.rs, residency.rs, pool.rs, descriptor.rs | one authoritative range/version, distinguish guest identity and physical allocation, protect busy descriptors and fence-held resources, bounded local/nonlocal and commit use | CPU/GPU overlap, generation, alias, eviction, readback, live budget and recovery |
| 4 Intelligent Asset Streaming | texture.rs, tiles.rs, upload.rs, fetchmem.rs, gpudetile.rs, victory-formats | initialized mip range, dirty coherence, generation-safe pending seeds, bounded staging and essential-work progress | mip holes, remap, decode/detile, retry and pressure/return-to-scene tests |
| 5 GPU Execution Scheduler | queue.rs, list.rs, host.rs, fence.rs, timeline.rs, host/card_steps.rs, compilemem.rs | distinguish recording/submission/completion, correct queue dependencies, no optimistic completion, priority and bounded waits | cross-queue fences, alias transitions, card_steps isolation and lifetime, stage timing |
| 6 Native Rendering Pipeline | draw.rs, root.rs, descriptor/host.rs, pipeline.rs, shader_cache.rs, victory-shader, ambient.rs, dxr.rs | valid draws, resource/PSO identity, shader and geometry correctness, no hidden quality downgrade | deterministic GPU readback, same-scene captures, shader census, material/lighting comparison |
| 7 Presentation Layer | dxgi.rs, frame.rs, compose.rs, streamline.rs, upscale_fallback.rs, host presenter | native cadence separate from actual display cadence; correct depth/MV/FG tags, resize/cut reset, latency | FG-off matched trials, measured FG cadence, latency, 120-min stability |

VIC-GUI spans all seven layers as the control plane: discover supported capabilities from actual engine source/config/CLI/F1; preserve requested/effective distinction, profile-only removal, controller/F2, update/rollback and diagnostics. Its current legacy-source CI is not a current engine contract test. No publication of final stable builds before both acceptance gates.

## Interface contracts for the three blue layers
- Resource Manager owns logical range identity, current version, CPU/GPU authority, physical allocation and retirement eligibility. Streamer requests residency; it does not invent authority. Scheduler reports recorded/submitted/completed separately.
- Streaming requests identify resource generation, subresource extent and required versus speculative work. Deduplication requires exact identity and version. Only publish initialized, correctly ordered contents. A required request cannot be silently dropped or indefinitely starved.
- Scheduler consumes validated dependencies, keeps physical resources alive until verified completion, and returns completion evidence. No fence bypass, global barrier removal or speculative alias reuse.
- These are design contracts; existing mechanisms must be audited before introducing shared abstractions. Avoid extra global locks, redundant copies or layer-wide rewrites. Benchmark changes.

## Confirmed cross-layer finding (first construction candidate)
Source: descriptor.rs:2043–2078 documents and returns (reset,busy); busy means a descriptor is being made and the host copy must remain. resource.rs:3671 receives busy but does not branch on it before testing idle/Arc strong count and potentially taking the host copy. This is a source-level contract discrepancy, not yet a reproduced runtime corruption. Trace every caller and partial reset recovery (texture_made/WAITING), lock ordering, host copy lifetime and concurrent remapping before changing it. Design a test distinguishing busy and idle, then a minimal repair with requeue/retirement proof. Do not simply silence the warning. Pending exact-head CI 46459462500 includes a card_steps test isolation change, not a proven runtime page-generation fix.

## Reference and construction gates
1. Establish documented console contract; compare demonstrated Xbox-title engines and lineage (VIctory-NVIDIA, Project-507; Xenia is Xbox 360). Do not confuse a boot with playability or two forks with independent evidence.
2. For each layer, record mature reference exact SHA, file/function, license, observed behavior, host/guest difference and invariant; adapt only the missing behavior. Subsystem sources in ENGINE_ARCHITECTURE.md are starting points, not completed reference audits.
3. Audit existing call sites, failure, concurrency and dependencies; preserve at least half of existing functional foundation, not arbitrary line count. Build one coherent package only when evidence supports it. Retain old paths and rollback; no broad rewrite without owner approval.
4. Targeted and full regression, exact source CI and real GPU validation; distinguish committed, CI verified and runtime verified. No cache/save/SDK changes, forced preload, security bypass or proprietary imports. Do not interrupt active CI simply to show progress.
5. Release acceptance per FINAL_ENGINE_OBJECTIVE.md; Series S correct visuals, native median >=30 FPS, p95 <=40ms/p99 <=50ms, measured display ~60 FG, matched trials and 120 minute traversal, memory recovery. Feasibility unproven. No percentages from number of files or commits.
