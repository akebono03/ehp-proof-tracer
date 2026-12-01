# Phase 179 R26 — n=8 Source-first Audit

Reviewed develop HEAD: `1612d09cd94c9a5fc580b8364f144f923de51f0d`.

Read-only measurements of (n,k)=(4,3), (7,7), (8,7), and (9,7). The former two are completed controls; the latter two are the pending nonstable target and stable-boundary comparison. No production code, source text, existing test, mathematical rule, GIVEN, public provider or renderer is changed. No full pytest run.

The R1 observation helper's audit-only whitelist is temporarily expanded so that its existing actual public route and trust measurement can be reused. Direct provider probes are separate from the observed DFS. Earlier DB admission is measured, not silently turned into an accepted public step. The cited E-injectivity replay is kept outside the public result. The runner refuses unexpected baseline changes rather than claiming a new completion.

Run `run.ps1 -DryRun` and then `run.ps1` from a clean reviewed develop checkout. Each case and focused test file is run in a separate Python process. Reports are stored outside the repository in `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r26_n8_source_first_audit/attempt_*` (temporary directory fallback).

Expected gates: `PASS_PHASE179_R26_DRYRUN`, `PASS_PHASE179_R26_N8_SOURCE_FIRST_AUDIT`. These are audit gates only. An audit PASS is not a new mathematical proof.

The package was syntax-checked and its audit-only unit tests were run in isolation. The real repository-integrated measurements and focused regression tests must be executed in the reviewed local checkout.
