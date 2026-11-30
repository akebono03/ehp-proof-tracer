# Phase 179 R25R1 — Common Equality Formatter Correction

This package adds a common narrative-only projection for the verified R20–R22 exact-order chain. It consumes the actual root ancestors, replays existing inference rules, preserves citation ownership, and only rewrites a uniquely matched adjacent five-sentence block. It merges the injection and image-order statements, moves the literal cited equality immediately before the transferred order, and makes the full-order conclusion explicit. It does not modify mathematical rules, registry, search, proof steps, or citation numbering.

The historical R18 partial-display test disables both R16 and the subsequently introduced R24 connection to recreate its original proof frontier. No mathematical assertion is removed.

Run `run.ps1 -DryRun` to verify the pinned Git state and export complete replacement files, then `run.ps1` to apply and audit. The audit compares fresh public search, proof tree, citation metadata, display math multiset and narrative before and after; it checks n=7, n=6, n=5 and both historical incomplete cases. Only the eight focused pytest groups are run. On failure the two reviewed tracked files are restored if their bytes still match the applied changes. Logs and full replacements are written outside the repository under `LOCALAPPDATA/EHPProofTracerAudit`.

No n=8 proof work or full pytest is included.

R25R1 corrects the old equality anchor by using the existing common typed Relation formatter, preserving its spaces around `=`. The pre-apply audit checks the exact original body block and emits observed body lines on mismatch. The original package directory and success gates are retained so the failed, uncommitted R25 package can be overwritten directly.
