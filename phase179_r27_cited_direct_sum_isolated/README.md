# Phase 179 R27R1 — Cited direct sum (isolated)

This package adds a conditional direct-sum inference for the positive Hopf identity case of Toda Proposition 4.4. It requires a screened proposition, two strictly earlier exact database presentations, and a verified Hopf identity. No new source leaf or public provider is installed. The existing Lemma 5.4 extraction is reused for the historical control; the already registered Lemma 5.14 equality supplies the second case. The rule is intentionally restricted to one free and one finite cyclic summand, in that order, with a literal single suspension of the finite generator.

Run `run.ps1 -DryRun`, then `run.ps1` on the reviewed develop commit. The focused tests independently replay the rule in the captured public contexts for (4,3) and (8,7). They do not make the latter public proof complete. Full pytest is deferred to phase closeout. The integration tests must be executed in the repository; this distribution has only been syntax-checked outside it.

R27R1 corrects only the public-baseline fixture: the unconnected (8,7) case may be `partial` or `search_failed`, consistently with R26. Both require the incomplete Web key, no verified completion, and no conclusion. The inference, negative tests, and execution gate remain unchanged.
