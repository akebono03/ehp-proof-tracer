# Phase 179 R20 — Finite Cyclic Generator Image Order Isolated

This package adds one isolated typed inference: an injective suspension preserves the exact order of a finite cyclic generator. It reuses the existing R16 source authentication and the existing `FiniteElementOrder` type. It does not add a GIVEN, change an existing file, or connect a new public provider.

The supported inputs are concrete positive-stem Toda groups, an exact finite cyclic generator of integer order at least two, and a suspension whose injectivity is proved by an authenticated cited short exact sequence. The mathematical constructor is conditional, not a ProofStep. The actual rule requires an admissible earlier database or uniquely linked cited source presentation and the R16 verified injection ancestry. No target group can be used as its own prior.

The audit compares the existing n=6 completion and n=7 R19 frontier with isolated replay results. The isolated results are not part of the accepted public proof. The new tests use both actual (5.14) sequences, wrong orders, generators, maps and endpoints, forged or missing premises, absent or duplicate citations, and a target self-citation. Existing focused tests are executed in fresh canonical-module processes; the full test suite is not run.

Run from the repository root on reviewed develop HEAD `31e1c5b7db81f1ff0e8d34beb9217988bae34ade`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r20_finite_cyclic_image_order_isolated\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r20_finite_cyclic_image_order_isolated\run.ps1
```

Expected final gate: `PASS_PHASE179_R20_FINITE_CYCLIC_IMAGE_ORDER_ISOLATED`.

Order transfer through the cited equality, the inference from the order of a double to the order of its original element, and public full-order cyclic expansion remain outside R20.
