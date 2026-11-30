# Console-first engineering guardrails — 30 November 2026

This is the controlling engineering policy for VIctory-Hybrid and VIC-GUI, superseding conflicting procedural wording in historical handovers. FINAL_ENGINE_OBJECTIVE.md remains the mandatory acceptance specification.

## Product objective and architecture

Preserve the existing native x86-64 loader, HLE, D3D12.X translation, shader and format foundations. Plan to retain at least half of existing functional capabilities; this is a design constraint, not a completion metric. Do not build a console from scratch or equate native execution with full hardware emulation. Reproduce documented guest-observable Xbox Series semantics through an efficient host implementation for discrete GPU/CPU memory. Do not pretend access to confidential Xbox implementation details or guarantee parity before measurement.

## Reference-driven engineering order

1. Establish public machine contracts: CPU/ABI, guest address space, physical/logical memory distinctions, ownership, ordering and fences, descriptors, texture format, shader wave/EXEC, I/O and presentation. Record what is known and unknown.
2. Study engines with demonstrated Xbox-title compatibility, starting with the existing VIctory lineage, NVIDIA fork and Project-507. Verify exact source, actual title/platform support, provenance and license. Xenia is Xbox 360, not an Xbox Series implementation. Forks sharing ancestry are not independent evidence. Distinguish boot, gameplay, correctness and stability.
3. Study subsystem references as needed: Xenia/shadPS4 for coherence, DXVK/D3D12MA for allocation, vkd3d-proton for descriptors/order, Mesa for shader semantics, DirectXTex for public BC formats, Streamline for reconstruction/FG. Record exact commit/file/license, independent design versus permitted import, invariant, host/guest differences, and test. Do not transplant backend calls blindly.
4. Map current source and call sites to each invariant, reproduce failure, preserve known-good behavior, and adapt coherent changes. Correctness precedes optimization. Review diff and rollback; no speculative rewrites or changes to warning names to conceal lifecycle defects.
5. Validate targeted and cross-system regression, exact-head CI and actual target GPU. Do not claim runtime from compiler success. Distinguish failing tests, unavailable hardware, and unverified hypotheses.

## Machine invariants

- Guest address and alias identity are distinct from physical host allocation. Track range versions, CPU/GPU authority, dirty state and initialized mips. No stale reads, unsafe eviction or invented data.
- Recorded, submitted and completed work are separate. Reclaim only with verified ownership and fence completion. Essential uploads must eventually progress; bound speculative work, resource growth and compile admission against live DXGI budget and actual commit headroom.
- Correct shader/PSO identity, wave semantics, valid draws and ordering; no blanket barrier removal or hidden quality reduction. Differential and synthetic readback first, matched real captures next.
- Measure CPU preparation, GPU work, submission and waits independently. FG is downstream of correct native rendering; distinguish native frame cadence from displayed cadence and latency.
- Engine and launcher are one product. Exact engine CLI/env/F1 capability and effective settings drive UI, profile and update/rollback; unknown values stay unknown, preserve controller/F2 and user data. No forced preload or deleting cache/save/SDK. No proprietary code/assets, unsafe security bypass, license-blind import or release without evidence.

## Single queue and integration

Read both main SHAs, exact-head Actions, this document and ledger each run. Repair confirmed integration failures in coherent packages; continue independent audit while CI is running, avoid cancelling active validation. A green narrow build does not certify gameplay. Use reviewed atomic direct commits with expected head, no force push or new PR, respect branch protection. No final stable release until both repos meet all acceptance. Record exact SHA pair, source reference, test, status, remaining risks and next action. Progress by acceptance gates, not patch count. Continue on tool errors by correcting inputs/retrying when safe; no fabricated evidence.

Priority: asset provenance, actual lint/lifecycle issues, card tracking, complete shader switch census, Wave64 capability gates; then ownership/aliasing/residency, rendering, execution, FG, GUI contract and runtime acceptance. Use measured cache/job duration before CI optimization. Target RTX 4060 Laptop 8 GB / 32 GB RAM, Series S, correct rendering, native median >=30 FPS (FG off), p95 <=40 ms and p99 <=50 ms, measured display cadence near 60 FPS with FG, three matched trials and a 120-minute traversal with memory recovery. No acceptance percentages without evidence.

## Mandatory seven-layer blueprint
[CONSOLE_ENGINE_BLUEPRINT.md](CONSOLE_ENGINE_BLUEPRINT.md) transcribes the owner's diagram and is the controlling architecture map. Audit and construct according to its seven logical layers, concentrating on the three connected middle layers. Do not invent new modules where existing responsibilities already exist. The prior procedural and acceptance safeguards remain mandatory. Source-mapping precedes building; full source and reference audits are not implied by inventory.
