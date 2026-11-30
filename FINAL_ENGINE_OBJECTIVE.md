# Final engineering objective — Series S experience parity

Adopted 2026-11-30. Target hardware: Legion 5i i7-14650HX (reported configuration), RTX 4060 Laptop 8 GB, 32 GB RAM. This is a goal, not a demonstrated feasibility or completion claim. ENGINE_ARCHITECTURE.md governs technical invariants; HANDOVER.md records implementation evidence.

## Release acceptance (all mandatory)
- Series S profile, comparable visual output, 900–1080p adaptive internal resolution where supported; no missing valid draws, white/black/rainbow material defects or hidden quality reductions.
- FG off: native median >=30 FPS, p95 frame interval <=40 ms, p99 <=50 ms during matched exploration; report >50/100ms events and separate startup/loads. FG on: target measured display cadence 60 FPS, separately report native cadence and latency; never multiply native FPS to claim measured output.
- Three matched runs per candidate, identical route/settings/driver/power/build and labelled cache state. At least one 120-minute traversal and return to original scene with no crash, device removal, OOM or sustained stalls. Compare against upstream-only and previous known-good Hybrid.
- Track DXGI local budget/usage, nonlocal memory, working set, private commit, actual commit headroom and paging separately. No sustained budget overshoot, unbounded resource growth or failure to recover after scene return. Record peaks and duration.
- Preserve saves, caches, SDKs, controller and F2. No forced preload, unsafe synchronization bypass, fake FPS, or blanket quality degradation. Validate effective settings.

## Causal engineering work
1. Establish reproducible baseline and identify CPU/GPU critical path using per-stage timing, queue wait, allocation failures, tile backlog and GPU timing. Historical 65.5ms submit, 6371/7609 no-copy refreshes, 2064 held uploads with zero retries, 8636/7188 MiB local and 63 mesh OOM failures are leads, not a current causal proof.
2. Correct resource ownership and alias generations across shadow, texture, descriptor and GPU writes; verify initialized contiguous mips, guest/host dirty coherence and actual GPU readback before exposing descriptors.
3. Coordinate local residency, staging, upload, pool reclamation and compiler admission using measured budget, bounded queues and fence-safe retirement. Distinguish policy deferral from real OOM; guarantee eventual progress for essential assets without unsafe eviction.
4. Eliminate redundant preparation and copies only with validated version/ownership identity; measure descriptor refresh, submission, waits, barriers, worker contention and GPU execution separately. Preserve correct queue ordering.
5. Validate shader/PSO identity, transient retry and bounded compilation; use deterministic captures and synthetic tests for material/geometry correctness. Never hide translation failures.
6. Only after correctness and stable native pacing, optimize rendering cost and validate DLSS/FG input/output, frame tokens, reset, latency and measured presentation.
7. Integrate release evidence with exact artifact hash and GUI effective configuration. CI is necessary but not sufficient.

Every change must state causal hypothesis, evidence, invariant, test, measured result and rollback. No percentage of completion based on patches or CI alone. Missing runtime evidence means NOT VERIFIED. If the target proves infeasible, report measured limiting subsystem and remaining gap rather than quietly lowering the standard.
