# Phase 179 R15 — Cited Short Exact Cardinality Public Connection

This package appends the two source-verified Toda (5.14) short exact sequences to the default shared bridge and connects the unchanged R14 cardinality expansion to the existing shared provider. Existing candidate order is preserved. No cardinality or target group is registered as a GIVEN, and no new mathematical rule is introduced.

Reviewed R14 baseline: `0ecdb5ed847c850df4edec3fddf0209bdd55d57c`. The corresponding merge commit is accepted only if all reviewed blob pins and local/remote HEAD checks match.

Run from the repository root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r15_cited_short_exact_cardinality_public\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r15_cited_short_exact_cardinality_public\run.ps1
```

DryRun checks the exact Git baseline, source pins, and syntax, and writes complete replacement files and full function/import bodies to the external audit folder printed as `PHASE179_R15_FULL_CODE`. It does not edit tracked files. The normal run applies the two replacements, runs the focused suites in fresh processes, verifies the actual cardinality proof ancestry, checks the R11 proof and renderer, and reports the remaining open goals. No full pytest run or Git commit/push is performed. If validation fails, exact outputs written by this package are restored; concurrent edits are not overwritten.

Only the two tracked files named in `apply.py` are changed. R14's historical boundary is replayed in its original test; the current public boundary is covered separately. The historical R14 audit itself remains pinned to its original baseline and is not rerun. Element-order rules and renderer changes are deferred.
