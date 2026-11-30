# Phase 179 R12 — Lemma 5.14 Isolated Source Registration

Reviewed develop commit: `c41fdb1c5352e16afe95d72f43039bf31a797234`.

Register six literal typed equality leaves from the adopted Japanese TeX transcription of Toda Lemma 5.14, at publication position 10400. The original printed edition has not been independently verified. The entire source blob, complete lemma block, and existing manifest row are checked before registration. The six equalities are not group presentations or new inference rules. The shared default bridge remains unchanged; the isolated source can be merged explicitly for tests only.

## Scope

- Three Hopf images and three multiplication/suspension equalities, using the original orientations and typed generator conventions.
- One literature reference and six fixed statements with linked GIVEN proof steps.
- No target group GIVEN, new order statement, map property, exact sequence, proof rule, renderer change, provider change, or database modification.
- `E^2` is represented by `IteratedSuspension` and `E` by `Suspension`. No equivalence between representations is asserted here.

## Run

Extract the archive into the repository root and run `run.ps1 -DryRun` followed by `run.ps1`. A clean tracked develop checkout matching the reviewed commit and remote is required. The runner executes three focused test files in separate processes, including the existing R11 public proof tests. Reports are written outside the repository under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r12_lemma514_source_isolated/` (or the temporary directory when LOCALAPPDATA is unset). Full pytest is not run. No tracked files are edited by the runner.

Expected gate: `PASS_PHASE179_R12_LEMMA514_SOURCE_ISOLATED`. Public bridge wiring and proof construction are deferred to the next step. Local source-contract tests were executed outside the repository; repository-integrated tests require the user's actual checkout.
