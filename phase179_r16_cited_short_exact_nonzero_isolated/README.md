# Phase 179 R16 — Cited Short Exact Nonzero Element Isolated

This read-only package adds isolated, dimension-generic backward proposals for suspension injectivity from a verified cited short exact sequence, nonzero images of finite cyclic generators, and transfer of nonzeroness across a verified cited double equality. It reuses the mathematical constructors and injected-generator rule from Phase 171. The cited `Suspension` term is read as the existing `MapApplication(E, y)` expression for those constructors; the original source equality remains a proof premise. No new GIVEN, target-group assertion, element-order rule, shared provider wiring, or renderer change is made.

The focused tests use the two already registered sequences in Toda (5.14) and two double equalities in Lemma 5.14. They check the actual ordered DB leaves, exact source links, inference ancestry, negative cases and the unchanged public search. The isolated test for n=7 checks only the nonzero double, not the order-eight or group-structure proof.

Run `run.ps1 -DryRun` followed by `run.ps1` from a clean `develop` checkout at the reviewed R15 commit. The script refuses changed HEADs or source blobs and runs focused tests only. Reports are stored under `%LOCALAPPDATA%/EHPProofTracerAudit/` (or the system temporary directory). No automatic commit or push is performed.

R17 is responsible for shared connection and actual root proof search. Existing public injectivity candidates must be audited before wiring; the R16 isolated route explicitly checks the cited short exact ancestor.
