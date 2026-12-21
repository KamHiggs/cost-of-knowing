# Fixed benchmark for unknown expiry

Version 1 · Synthetic, offline · One-pass AND

The design was frozen before scoring these cases. The earlier two-test counterexample was known at design time. The broad generator never queries a solver. The stress family deliberately sets prices from an analytic comparison of two plans. Keep the two families separate. None of the counts estimates a field frequency.

## Decision and comparators

Every fact must be true for an unmet need to incur H. Facts are independent with probabilities t. Testing fact i costs c_i and a tick. A single instantaneous primary booking costs R and succeeds independently with probability p. Probing that booking costs d and one tick. Only observed failure permits a rescue attempt. Each test after failure independently removes rescue with fixed unknown probability e, conditional on survival. The attempt costs B only if still available, and a live rescue meets the need. Rescue availability is hidden until the attempt. The test horizon including the probe is h.

Choose one deterministic plan before e is known. The shared action set consists of immediate stop, an ordered subset ending in an unverified booking, or an ordered subset with a booking and probe inserted at a feasible position and a terminal rescue attempt. Stop on the first no or observed success. No repeat, waiting, randomization or additional observations are allowed. Test outcomes have no reuse value. Lower expected cost is better.

For plan i at risk e, regret is its expected cost minus the best expected cost over the same action set given e. The oracle knows e but cannot see realized outcomes. Compute the maximum regret of each plan separately over each risk set, then minimize that maximum. Compare the following risk sets.

- The full closed interval is the reference.
- The two endpoints, five equally spaced points and seventeen equally spaced points are three separate approximations. All include the endpoints.
- The singleton at the interval midpoint implements the expected-cost optimum at one forecast. Its surrogate regret is always zero.

Keep **every** surrogate minimizer. For each, compare its true maximum regret to the reference optimum (selection excess) and to the maximum it reported on its own risk set (understatement). Report the smallest and largest of each across the tied plans. A forced miss means even the smallest excess is positive. A tie-dependent miss means zero smallest and positive largest excess. The same distinction applies to understatement. A unique surrogate winner is a separate flag. An approximation may pick a correct plan and still understate its risk. Keep zero cases and distinguish the existence of a common pointwise winner from whether the approximation selects one. Report absolute costs in the supplied units. Avoid ratios to zero and avoid averaging across different price scales.

## Broad family

Use all 192 rows. Cross n from 1 through 4 with h in (n−1, n, n+1), the four intervals below and four replicates. The inputs are redrawn per row. Identical n and replicate numbers at different intervals do not identify paired games.

| Index | Closed interval |
|---|---|
| 1 | [0, 1/10] |
| 2 | [0, 1/2] |
| 3 | [1/8, 4/5] |
| 4 | [0, 1] |

| Field | Ordered support |
|---|---|
| t per fact | 1/4, 1/2, 2/3, 3/4, 4/5, 9/10, 19/20 |
| c per fact | 1, 2, 4, 8, 16, 32, 64, 128 |
| R | 5, 10, 20, 40, 80, 160 |
| p | 1/4, 1/2, 3/4, 9/10, 19/20 |
| d | 0, 1, 5, 20 |
| B | 50, 100, 200, 400, 600, 800, 950 |
| H | 1000 |

The ID is `b-{n}-{h}-{interval}-{rep}`, with one-based interval and replicate. For fields `t0`, `c0`, `t1`, `c1`, …, `R`, `p`, `d`, `B`, interpret the SHA-256 digest of the ASCII string `orbitless-v1|{id}|{field}` as one unsigned big-endian integer. Reduce modulo support length to obtain the zero-based index. The arbitrary seed string is fixed. There is no rejection, resampling, parameter search or claim of population sampling.

Stratify by n and h. In 96 rows at most one test can follow a failed probe. Every cost is affine in e there, so pairwise differences attain maxima at endpoints. These rows serve as structural controls. The other 96 permit at least two such tests. Even then an actual change of optimal plan requires a cost crossing or tie. A strictly positive reference value means no plan stays optimal throughout the interval. A strict interior maximum of a pairwise difference also requires two distinct positive powers of survival with opposite signs and a stationary point inside the interval. Curvature alone need not cause a missed decision.

## Analytic stress family

Retain one unchanged prior example `s-original`. Both facts have probability 4/5. Test prices are (16,70), h=3, R=10, p=19/20, d=0, B=10000, H=12000 and the interval is [1/4,3/4]. In the other 18 rows only the first test price x and interval change.

Let s=1−e and f(e)=e(1−e). Write P for probe first then tests 0 and 1, and J for test 0 then probe then test 1. Both attempt rescue if reached. Their expected costs are

    P = 1984/5 + x/20 − 64s²
    J = 1974/5 + x − 64s
    P − J = 2 − 19x/20 + 64f(e) = 64(f(e) − a)
    x = (40 + 1280a)/19.

For each of [1/4,2/3] and [3/8,7/10], let m be the smaller endpoint value of f. For k=2,5,17 let M_k be the largest value of f on the respective inclusive grid. The continuous maximum M_* is 1/4. Put T_k=(m+M_k)/2, including T_*. Over a set with extreme values m and M, the two-plan worst regrets are 64 max(0,M−a) for P and 64 max(0,a−m) for J. They tie at T=(m+M)/2. The grids are nested and these two asymmetric intervals miss the peak at 1/2 by different amounts. The midpoint-only comparator is independent of these thresholds.

In increasing order, use T_2−1/256, T_2, the midpoint of T_2 and T_5, T_5, the midpoint of T_5 and T_17, T_17, the midpoint of T_17 and T_*, T_*, and T_*+1/256. IDs are `s-{interval}-{level}`, indexed from one. These are boundary, tie and flank checks derived from the older example. They are neither independent discoveries nor estimates of typical grid failures.

For every price here 14 ≤ x ≤ 18 and 1/4 ≤ e ≤ 3/4. Only P and J need compete for minimax regret, though the audit enumerates all 17 plans. To see why, P costs at most 393.7. Immediate stop costs 7680. The cheapest unverified booking costs 394 because the expected harm on primary failure is 384, and asking either first costs more than booking. For a verified plan testing at most one fact, expected rescue price conditional on its continuing history exceeds conditional expected harm if the rescue is available. Dropping that rescue and any unneeded tests or probe leaves an unverified alternative no more expensive. Among verified plans testing both facts, probe last in the cheaper order costs x+382.4. The reverse order is worse because tests have equal truth probabilities. With a probe first, reversing the tests raises cost by (70−x)/100. With the probe between them, reversing raises J's cost by 24(70−x)/25 and yields cost at least 462−64(3/4). All these alternatives exceed P pointwise.

## Reproduction and reference arithmetic

Run `python3 -BS generate.py` for compact sorted-key JSON with one final LF. The SHA-256 of that byte stream is `d5d9c16cf6b194fd4498fa4162b80beb0168dc9a0a22c0fa4cf3e205ff7e3fbf`. The generator uses only the Python 3.9 standard library. The digest checks consistency with this version. It supplies no independently trusted date.

The independent reference enumerates ordered plans and hidden worlds of facts and primary outcome. It compares finite risks using exact rational arithmetic, with no tolerance for grid ties. It approximates continuous maxima by checking pairwise differences at both endpoints and interior derivative roots with high-precision arithmetic. Continuous ties are numerical. This audit is a reproducibility check, not an exact proof of every continuous ranking.
