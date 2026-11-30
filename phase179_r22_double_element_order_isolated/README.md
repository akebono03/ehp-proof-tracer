# Phase 179 R22 — Double Element Order Isolated

This isolated package adds one source-bound inference for a finite Toda group: if $|G|=2m$ and $\operatorname{ord}(2x)=m$ for a positive even integer $m$, then $\operatorname{ord}(x)=2m$. Indeed, for $d=\operatorname{ord}(x)$, the equality $m=d/\gcd(d,2)$ forces $d$ to be even and hence $d=2m$.

The conditional constructor checks exact integer values, the coefficient two, the group and element endpoints. The proof adapter independently rechecks the R14/R15 cardinality proof, including the uniquely linked sequence and the admitted endpoint group leaves, and the R21 order-transfer proof (which reuses R20 and R16). No group presentation, new source assertion, public provider connection or renderer change is introduced. The adapter intentionally uses the existing source-bound route, rather than admitting arbitrary inferred endpoint group statements.

The audit is pinned to develop HEAD `11ac102290576488ffbb631c188b031cfcbdfd3c`. From the repository root, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r22_double_element_order_isolated\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r22_double_element_order_isolated\run.ps1
```

The full audit replays real proof steps for n=6 and n=7, checks public search regression, runs focused pytest only, and writes a JSON report and proof trees outside the repository. Success requires `PASS_PHASE179_R22_DOUBLE_ELEMENT_ORDER_ISOLATED`. Full pytest is reserved for Phase closeout. R23 will address cyclic structure expansion; R24 will address public connection.
