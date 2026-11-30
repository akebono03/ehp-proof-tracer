# Phase 179 R18R1 — Common finite-order renderer

Display-only revision following the verified R17 proof. It adds typed rendering
for `EHPShortExactSequence`, `FiniteGroupCardinality`, `NonZeroGroupElement`, and
`FiniteElementOrder`. It does not add a proof step, source, or search rule.

Run `run.ps1 -DryRun`, then `run.ps1` at the reviewed R17 HEAD. The audit creates
full replacement files and function listings outside the repository, runs
focused tests, and compares actual public search and citation identity snapshots
before and after. A failed gate restores only this revision's own outputs.
No full pytest, commit, or push is performed.

The historical Phase 171 summary keeps its existing verified narrative. Only
those precise nodes already covered by the summary are omitted from individual
prose. Open goals are still pending, even when they can now be rendered as math.

R18R1 corrects the partial Narrative precedence: accepted finite-order steps
use their checked reason before the plain body-line fallback. Other statement
types retain the previous precedence. The original failing integration assertion
is retained and strengthened. Extract over the uncommitted R18 directory and
run the unchanged R18 audit from the reviewed R17 HEAD.
