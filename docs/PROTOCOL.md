# Before scoring

Research question. How often does minimizing regret on a grid select an inferior deterministic plan when we price it over the entire interval? Retain all rows and all nulls. Do not use frequencies in this constructed suite to infer field prevalence.

* Fixed by generate.py before primary scoring. SHA-256 of data/cases.json (compact UTF-8 JSON, sorted keys, final LF) is `d5d9c16cf6b194fd4498fa4162b80beb0168dc9a0a22c0fa4cf3e205ff7e3fbf`. This is a local design record and has no external timestamp.
* 192 synthetic cases, 1 through 4 facts, h equal to n-1, n or n+1. Four intervals and four replicates per cell. The generator maps each field deterministically to its specified finite menu. Half permit at most one post-failure question and serve as structural controls. The others allow curvature. Report separately.
* 19 stress cases. One historical witness, plus nine price levels at each of two asymmetric intervals. We chose the prices analytically to test the transition between two plans. The stress suite is intentionally favorable to finding errors.
* Use all canonical plans. One unknown fixed expiry rate applies independently to each post-failure test. No waiting, repeats, deliberate randomization or observing the rate. At each rate the benchmark is the cheapest plan knowing only that rate in addition to the public inputs. Costs are expectations.
* Compare the minimax solution over the entire interval with choosing the best plan at the midpoint, and minimizing maximum regret over 2, 5 or 17 equally spaced points including the endpoints. For each method report cases where **every** tied choice is worse, cases where **some** choice is worse, and excess worst regret for best and worst tie handling. Report underestimation separately, including when the choice is still correct.
* Cross-check small games by explicit worlds. Require primary results to agree with reference calculations to 1e-20 cost units or investigate before releasing. Compare the optimized solver against enumeration. A single unexplained discrepancy blocks the affected claim. No speed, AI uplift or novelty claim follows from these cases.

The original two-test example predates this protocol. Any subsequent construction or agent pilot is separate.
