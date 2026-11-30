# Phase 179 R14 — Cited Short Exact Cardinality (Isolated)

Baseline: `develop` at `8beada5fcdf4336a9a5745e0bedd261743a6afb5` (179-13).

## Scope

Authenticate the two printed short exact sequences in the project's adopted Japanese TeX of Toda (5.14) against the pinned TeX and existing manifest (position 10300). The original printed edition has not been independently checked. Register two isolated `EHPShortExactSequence` GIVENs, not either middle-group presentation or cardinality.

Reuse the existing Phase 171 `cardinality_from_short_exact` calculation and add an isolated, provenance-checked admission route for a uniquely linked cited short exact sequence. The old INFERENCE-only rule stays unchanged. Finite cyclic end-group candidates are discovered through the established source-first / ordered DB helper; the matcher must verify their actual proof steps. No saved proof is imported. The two real repository-backed matcher tests use the earlier DB results to establish cardinalities 4 and 8 respectively, without claiming completion of the middle-group presentations. No provider or renderer is connected in this phase.

## Run

Extract into the repository root. Run `run.ps1 -DryRun`, then `run.ps1`. A dirty tracked worktree, unexpected untracked file, stale HEAD or source drift fails closed. Reports are stored under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r14_cited_short_exact_cardinality_isolated/`.

Focused suites: 17 source-contract cases, 11 repository-backed source/rule cases, 3 R13 public source cases, and 3 R11 completed-proof cases (34 expected). The public n=6, k=7 frontier is separately measured and must remain unchanged. The entire pytest suite is not run. The 17 pure source-contract tests were executed in the packaging environment; all other tests and the real Web observation require the repository environment and are not claimed as passed there yet.

## Boundary

Only this package is added. The existing source registry, public expansion provider, renderer, databases and earlier tests are unchanged. The next phase may connect the two source leaves and the general cited-cardinality admission route to the shared registry/provider, then measure the actual search. Element order and final cyclic structure are separate obligations; no proof of them is introduced here.
