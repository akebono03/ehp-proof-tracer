# Phase 179 R30 — Stable Family Equality Audit

Read-only audit of the actual source-screened public search for `(n,k)=(9,7)`, with `(8,7)` as a completed control. This package does not install an inference, a provider, a source or a renderer. It measures the missing equality route and separately replays existing rules using actual linked source leaves. A replay is not a completed public search result.

Run from the repository root at commit `04c6d3136ac5686e5c5af76a9826e14f56d09299` on `develop`, with `origin/develop` synchronized and no unrelated worktree changes.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r30_stable_family_equality_audit\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r30_stable_family_equality_audit\run.ps1
```

The audit checks HEAD, selected source files and focused tests. It writes measurement JSON and logs under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r30_stable_family_equality_audit/attempt_*`, outside the repository. A missing source or replay connection is reported as such; the audit PASS indicates a successful measurement and passing focused tests, not a successful proof of n=9. No full pytest run is performed. See `DESIGN_JA.md` and `CODE_FULL_JA.md`.
