# Phase 179 R11R1R3 — Canonical Module Import Correction

R11R1R2 passed 50 focused tests but stopped during collection of the legacy semantic test suite because pytest importlib mode loaded a same-named test directory as the production module. This overlay adds a dedicated runner for that one suite, verifies the exact reviewed production source and unchanged test blob, preloads the canonical production module and canonical Hopf modules, and uses pytest prepend mode in that isolated process. Preloading alone did not prevent the collision in the local synthetic reproduction. The runner checks module identity again after pytest. All other suites and replay evidence requirements remain unchanged. Two new regression tests cover the isolated collection and rejection of an already loaded wrong namespace. The actual legacy tests are still run unchanged.

Retained R11R1R2 replay design: The observed current run passed 48 tests and failed two historical tests. This package adds no further production renderer, proof, source, or old installer changes. It keeps the original historical test file unchanged and does not skip, xfail, or weaken any of its assertions.

## Three independent contexts

- Current R11R1R1 working tree: rerun the unchanged R58R1 connection suite and record its actual three outcomes.
- Clean R11 commit `bb216636fd777c69d1fd1be4a8b79564ee8f09d1`: replay the same three tests in a temporary detached Git worktree.
- Phase 176 R60R2 commit `471d79109d3054b088c7f910372b5f4f6cd5efa1`: replay the same tests in another temporary detached Git worktree, requiring all three to pass.

The gate requires current and R11 to have exactly one passing case and the same two failing cases with the reviewed exception messages. The historical snapshot must pass all three cases. Any different outcome stops the gate. The present-day historical failures remain recorded as failures, not pytest passes. The baseline-equivalence gate establishes whether the current change introduced these failures; it does not make the current historical suite green. Each execution has separate stdout, stderr, JUnit XML and audit artifacts. No old test code is overwritten. Temporary worktrees are cleaned up after execution, without resetting the main checkout. The initial R11 pre-change `before.json` is preserved and checked by SHA-256. The actual R11 proof before/after audit runs before the historical replay so that its result remains available if replay fails.

## Running

Extract over `phase179_r11r1_generator_notation/`. Run `run.ps1 -DryRun`, then `run.ps1`. The existing recovery preflight and current focused tests remain. The new replay preflight verifies exact committed HEAD, ancestry, both snapshots' Git blob IDs, and current unchanged historical inputs. It requires the original baseline evidence and local Git history. Sufficient temporary disk space for one additional full checkout is required. No network fetch is performed by the Python replay script. No full pytest, commit, push, or reset is performed.

The Python evidence-validation and module-identity regression unit tests (4 tests total) and syntax checks were run locally in the packaging environment. The actual historical repository replay and final R11 audit require the user's checkout; their outcomes are not presumed. If either R11 control or R60R2 replay differs from the expected signatures, the gate stops and preserves its logs.
