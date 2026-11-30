# Phase 179 R19 — n=7 Source-first Audit

Read-only audit of the actual public proof search for `(n, k) = (7, 7)` at reviewed commit `07303c8d48ac4d7b0d341ab20ccb2cc1a57646ef`.

The audit records the original search frontier before separately probing the shared provider in its screened source context. It checks existing cited short-exact cardinality and nonzero rules with authenticated earlier DB premises and exact cited leaves. Separate replay results are not inserted into the public proof tree. It checks the general cyclic-group constructor only conditionally; it creates no order-eight premise or completed proof. The historical order-four proposers must not be applicable to order eight.

Run `run.ps1 -DryRun`, then `run.ps1` from PowerShell. Reports are written outside the repository under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r19_n7_source_first_audit/attempt_*`. A passing audit confirms measurement and regression checks, not completion of the n=7 proof. No production file, source registry, renderer, or search policy is changed. Five focused existing test files are run; the full suite is not run.
