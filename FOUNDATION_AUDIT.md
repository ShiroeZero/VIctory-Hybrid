# Foundation audit — 2026-11-30
Baseline main 2a6d061bbf52d71cd9711b46a2bb6faffc1be09c; open candidate PR #14 cf68057395277a510b1b35245715c4278b121949. Inventory: 428 tracked blobs, nine core crates. This is an initial evidence-based gap audit, not a completed line-by-line review. FINAL_ENGINE_OBJECTIVE.md is the release goal.

## Verified initial findings
- docs/architecture.md and AGENTS.md describe native x86-64 execution with HLE, D3D12.X translation and GFX10 to DXIL, not conventional full CPU emulation. Audit exceptional instruction handling separately.
- docs/unified-memory-audit.md is a substantial historical upstream audit, explicitly not a title runtime test; its base and hardware differ. Revalidate each finding against current Hybrid before applying recommendations.
- .github/workflows/engine-ci.yml on main runs launcher syntax/controller policy, release check/build, 23 named GPU regression filters and one texture-format filter. It does not run the full workspace suite, workspace Clippy, or asset-policy command documented in AGENTS.md; nor does it prove GPU gameplay. Add these in an isolated validation workflow and triage failures before making mandatory; never weaken a test to get green.
- Import fallback may return zero for unimplemented calls per architecture docs; enumerate actual invoked stubs and classify correctness-critical calls. Do not infer a specific active stub failure without runtime evidence.
- Cargo.toml allows undocumented unsafe blocks; documented exceptions require inventory and review. Comments are not proof of ABI or memory safety.
- Numerous cached environment settings and global state per AGENTS.md create a configuration and lifecycle audit surface. Verify actual effective settings, not UI selections.

## Coverage ledger (all pending detailed current-source review)
| Area | Required evidence |
|---|---|
| core/config/logging | config precedence, data paths, error handling, no sensitive data leakage |
| PE/loader | bounds, ABI, TLS, threads, exception handling, safe import resolution, synthetic fixture tests |
| HLE | invoked API census, return semantics, file/save isolation, input/audio, synchronization |
| formats | checked arithmetic, texture layout/detile round trips, compression and audio fixtures |
| GPU resource ownership | overlapping ranges, dirty generations, descriptor identity, fence-safe retirement and GPU readback |
| GPU execution | queue dependencies, barriers, CPU/GPU timing, device failure handling, bounded waits |
| GPU memory | local/nonlocal budgets, staging, pool trimming, compile admission, fairness and eventual progress |
| shader | decode/IR/lowering semantics, differential tests, cache keys and transient failures |
| pipeline/game | content identity, atomic cache writes, title-specific assumptions, save compatibility |
| CLI/launcher/GUI | actual config handshake, integrity, rollback, controller, F2, no destructive operations |
| delivery | locked dependencies, asset policy, workspace tests, CI coverage, reproducible artifacts and licenses |
| runtime | matched native and FG runs, correctness captures, 120-minute traversal and memory recovery |

## Change control
Pause speculative performance changes pending audit of affected foundations. Existing candidate may finish CI, but do not treat CI as full audit or release acceptance. Do not declare a subsystem complete without source path, invariant, counterexample/test, result and unresolved risk. Record every reviewed commit and distinguish inspected, tested, and runtime verified. Preserve cache/save/SDK and known-good build; no forced preload or unsafe bypass. Do not commit game assets or proprietary code. Resume improvements based on verified failures, not assumptions or patch count.
