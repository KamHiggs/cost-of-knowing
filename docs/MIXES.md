# When a private draw helps, and when it cannot

We found a striking example after scoring the fixed plans. A fair draw beat the best fixed plan at every risk. That led to a second question. How many other jobs benefit when a planner can choose a distribution?

The [follow-up protocol](MIX_PROTOCOL.md) reused the same games. The benchmark costs, deterministic decisions and model pilot are unchanged. The planner declares a distribution. The expiry rate is fixed without observing which plan will be drawn. Regret is calculated **after averaging over the draw**. A single outcome can be worse. If the risk setter sees the selected plan first, each plan can face its own worst case and mixing cannot help.

| Family | Private draw strictly better | Tied at zero | Unresolved |
|---|---:|---:|---:|
| 192 broad synthetic jobs | 26 | 166 | 0 |
| 19 deliberately designed stress cases | 19 | 0 | 0 |

The upper and lower bounds matched exactly on every row. In each of the 45 strict improvements we found a mix of two plans. The other 166 already had a fixed plan with zero regret. These are reused inputs. The stress cases share a construction. There is no general two-plan theorem here.

## A tempting conjecture fails

Does mixing always help if the best single plan has positive worst regret? It did in all 45 eligible examples. **No.** After that comparison we built [an extra job](../data/positive-tie.json) to break the pattern. It stays outside the counts.

Use two ticks, facts with probabilities 3/4 and 1/2, prices 3 and 10, booking 1 with success 4/5, free probe, backup 40 and loss 320/3. Survival s spans zero to one. At most one test fits after a probe, so all eleven costs are affine. Three possibilities suffice.

| Plan | Expected cost | Regret at s=0 | Regret at s=1 |
|---|---|---:|---:|
| Book without checking | 9 | 0 | 2 |
| Check, test 0, try backup | 48/5 − 2s | 3/5 | 3/5 |
| Check, test 1, try backup | 11 − 4s | 2 | 0 |

The other eight have constant cost at least 9. The middle plan's worst regret is exactly 3/5 because its regret is the maximum of affine differences and peaks at an endpoint. Average the two endpoint regrets with equal weight. Every other plan pays at least 1 on average, so any positive weight on any of them strictly increases that average above 3/5. The fixed choice is uniquely optimal even when distributions are allowed. [Check the eleven rows](../tests/test_mix.py).

## How a finite file proves a continuous bound

For each case [mixes.json](../data/mixes.json) contains two distributions, a list of interval cuts and the certified bounds. Numbers are rational strings. All risk coordinates in this file use **survival** s = 1 − expiry. U is the terminal unverified booking, S is stop, Q means book and probe, and test indices start at zero. A path with Q tries the backup if it reaches the end.

1. **Lower bound.** The field `stress` assigns weights to particular values of s. For every plan, subtract the cheapest cost at each listed s and take its weighted average. The smallest such average lower-bounds every mixture's maximum regret. Averaging the plans cannot decrease the result below that minimum.
2. **Upper bound.** For each rival check the polynomial *upper − expected cost of mix + cost of rival*. It must be nonnegative everywhere. For each adjacent pair of cuts a, b, substitute s = (a + bt)/(1 + t), clear the positive denominator by multiplying by (1 + t) raised to the maximum degree, and check all coefficients are nonnegative. This proves the inequality for t ≥ 0. The leading coefficient at that degree covers the endpoint b. Nonnegative coefficients are sufficient. Other polynomials may require more cuts or another proof.
3. **Strict gain.** For every fixed plan, the checker finds at least one cut at which its regret exceeds the mixture upper bound. Different plans can fail at different cuts. A certified zero upper bound implies each plan receiving positive weight already achieves zero regret everywhere.

The [checker](../audit/check_mix.py) reconstructs all plan prices by summing hidden worlds. It checks identical curves together, keeps the labels and ignores the solver's search path. All inequalities use fractions. No fine grid is being used as a substitute for the upper bound.

## How we found the witnesses

[The search program](../private_mix.py) uses one cheapest representative per equivalent set of histories as in the [method](METHOD.md). For a short list of survival values, form the nonnegative regret matrix G with plans as rows. Solve the packing problem of maximizing the sum of nonnegative row weights x subject to every component of (1 + G) transposed times x being at most one. Here 1 is added to every entry. The all-slack basis is feasible. A rational simplex procedure with smallest-index pivot rules returns row weights and dual column weights. Normalize each by the common objective z. The private mixture has regret at most 1/z − 1 at those points, and the stress distribution guarantees at least that value. The separate checker only needs the two distributions.

We begin with both endpoints, the midpoint and 1/2 clamped to the interval. We bound polynomial differences with Bernstein coefficients. If the upper bound is loose the program can bisect an interval with the largest bound, then solve again. All stored cases closed on the initial partition. This particular family is easy for the chosen search, which already knew the two examples. There is a pivot limit and a refinement limit. The program can fail to close an arbitrary case. No general finite convergence claim follows.

## Replay from the repository root

```sh
python3 -BS private_mix.py
python3 -BS audit/check_mix.py
python3 -BS -m unittest tests.test_mix
```

The first command prints new certificates. The second checks the saved ones without reading the search implementation. The third checks the extra example and the reported split by family. Use `python3 -BS verify.py` to compare the regenerated file with the saved bytes and run all three checks. The [negative controls](../audit/reject_changes.py) also require the checker to reject 12 altered or insufficient certificates.

Private randomization under regret has a substantial literature. See [prior work and scope](RESEARCH.md). The contribution to examine here is how the specified backup mechanism changes decisions and how to verify the result.
