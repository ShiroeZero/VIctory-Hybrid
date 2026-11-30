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

## Mandatory evolution policy (owner direction, 2026-11-30)
Do not restart from scratch. Preserve validated architecture, upstream history, interfaces and working behavior. Plan to retain at least half of existing functional foundations (by subsystem capability, not arbitrary line count); if evidence makes that unsafe or infeasible, document the exception and seek owner approval before broad replacement. No confidence percentages without evidence.
For each subsystem, in order: (1) study relevant mature reference architecture and record provenance/license; (2) audit current implementation and dependencies; (3) compare invariants, semantics and host/guest differences; (4) adapt only justified compatible changes; (5) run targeted and cross-system regression tests; (6) validate on target GPU with matched captures. Never skip a gate or imply unavailable tests passed. Continue independent audit and safe candidate work while hardware evidence is pending. Preserve known-good build, cache, saves, SDK, F2 and controller. Use isolated branches and PRs for code changes; no automatic main merge or release while required runtime gates remain unverified. Keep a durable audit ledger with exact commits, findings, evidence, remaining risks and next action. Avoid speculative patch churn and duplicate work.

## Automatic integration policy (owner direction)
This section supersedes the earlier prohibition on automatic main merges, but not final release acceptance. Main is an integration branch, not a certified stable release. Automatically merge trusted project-owned PRs after reviewing the exact head diff, confirming all applicable CI checks succeeded for that head, no conflicts, no unresolved critical findings or failing tests, and no destructive changes to saves/cache/security. Use expected head SHA and preserve history. If base code changed, require fresh compatible validation. Record merge SHA, known runtime gaps and rollback baseline. Never bypass branch protection. Runtime evidence remains mandatory for claiming performance, parity or stable release; if a change has a known critical runtime regression or requires a specific GPU correctness test before safe integration, hold it. Preserve known-good artifacts. Do not automatically publish a final stable release.

## Direct integration policy (owner direction, 2026-11-30)
This supersedes branch/PR requirements above. Commit reviewed coherent changes directly to main using an expected-head lease, never force-push or bypass protection. Inspect exact-head CI after each batch, prioritize real failures, and retain known-good artifacts. Main can temporarily fail the expanded audit; never label failures as passes or publish a stable release without GPU validation. Closed PR #15 remains archived at 14f673b. Its optimized workflow and duplicate-glyph fix are carried forward. CI 46439430535 passed release and named regressions but failed full foundation checks (BC7 oracle, shader cache, card-step state, hardware-dependent shader tests, asset policy, Clippy). This batch removes an unused shader import and expresses the existing fixed-point loop as an explicit conditional loop; test-only lane_regions re-export is scoped to tests. Remaining failures require investigation; no target GPU evidence or runtime parity claim.

## CI repair follow-up (2026-11-30)
Exact failing baseline b406684263edfdecbb3faf62aa57725dd94ba3ab, Actions run 46447439408: release build and named regressions pass; foundation fails. This follow-up addresses compiler-reported redundant references in compose/host, eager constant fallback in resource, and equivalent cache conditional. No test removed; validation of this new commit pending. Outstanding: BC7 oracle parity, shader switch census, asset provenance, remaining lint, intermittent card tracking, hardware Wave64, VIC-GUI compatibility. Do not treat this lint-only change as a runtime fix.

## BC7 reference reconciliation (2026-11-30)
Baseline 5cecaea8f42748fdbdc4c8edfd3550b0a1171115, CI 46449824220 failed. Source comparison and historical commit f9de61c52e59ca1ddc6b9b088c7648021b52b9a2 establish a dictionary layout change in the production parser that was not propagated to the test oracle after integration. The upstream commit reports external decoder verification; we did not independently execute that decoder. Reconcile only the oracle's input layout, preserve independent reconstruction and all existing parity assertions, add an explicit synthetic word-position regression. No production decoder, game data, cache, or SDK change. Exact-head CI pending; external reference_chunks and GPU runtime still unverified. VIC-GUI has no contract change from this test-only patch; last observed GUI CI 46284125856 passed for 076274aa8fc785a6b7906c951f2a39dafdfdea87. Remaining foundation failures and runtime acceptance stay open.

## Follow-up: feature gating and lint invariants (2026-11-30)
Run 46455383371, exact baseline 63eb7a1ac758f92a5f2f71c4d4a6024098219a7d: validate passed, foundation asset policy and both lint stages failed. Verified loader unwind_copy is called only from diagnostics-gated stacks.rs; align its cfg without removing implementation. Group synthetic metadata fixture's user/slot pair without changing bytes. Move reexport before test module; retain buffer-count assertion as a const assertion; preserve game_adapter failure propagation and shared-window switch lazy evaluation. No runtime correctness claim. Potential eviction busy handling and orphaned helpers require call-site and lifecycle audit; do not suppress warnings. BC7 parity, asset provenance, MSRV and GPU hardware gates remain open pending evidence. GUI baseline 076274aa8fc785a6b7906c951f2a39dafdfdea87 unchanged; no contract changes in this patch.
