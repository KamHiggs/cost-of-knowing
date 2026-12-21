# Independent reference results

## Broad cases

For all **192** fixed broad games the endpoint, five-point and seventeen-point methods selected the same sets of minimizing plans as the continuous reference and reported the same maximum regret to the audit tolerance. That includes all nine games with multiple continuous winners. A single midpoint forecast selected a worse plan once. The generator and [protocol](PROTOCOL.md) were fixed before scoring. This is a synthetic check of a specified model.

| Broad stratum | Cases | Positive continuous minimax regret | Forced midpoint miss |
|---|---:|---:|---:|
| All plan prices affine | 96 | 5 | 0 |
| Curvature possible | 96 | 21 | 1 |
| Total | 192 | 26 | 1 |

In 166 cases at least one plan was optimal throughout the risk interval to the audit tolerance. The remaining 26 required a compromise even though the endpoint rule found it every time. The midpoint rule, evaluated only at its own forecast, reported zero regret by construction. It understated the true maximum on 26 rows, by up to 11.2 price units. The single selection miss cost 71/320 in excess worst regret.

Each entry below counts cases with positive continuous minimax regret among the 16 broad cases for its n and h.

| Facts n | h=n−1 | h=n | h=n+1 |
|---:|---:|---:|---:|
| 1 | 0 | 0 | 1 |
| 2 | 0 | 3 | 3 |
| 3 | 1 | 7 | 6 |
| 4 | 1 | 1 | 3 |

## Stress cases

These **19** rows concentrate deliberately on analytic thresholds from one known pair of plans. Each has positive minimax regret. A forced miss means every surrogate minimizer performs worse on the full interval. A tie-dependent miss allows a correct choice among the surrogate minimizers. The largest forced excess uses the best tied choice. The last two columns ask whether the selected plan's maximum regret exceeded its own reported figure.

| Rule | Forced misses | Additional tie-dependent misses | Largest forced excess | Forced understatements | Additional tie-dependent understatements |
|---|---:|---:|---:|---:|---:|
| Endpoints | 11 | 2 | 1.6 | 15 | 2 |
| Five points | 6 | 2 | 0.059028 | 10 | 2 |
| Seventeen points | 2 | 2 | 0.003472 | 6 | 2 |
| Midpoint alone | 2 | 0 | 0.5 | 19 | 0 |

All forced misses here had a unique surrogate winner. The seventeen-point grid's strict misses were `s-1-7` and `s-2-7`, with excesses 1/288 and 1/3200. These were deliberately placed between the grid and continuous decision thresholds. The smaller errors and their frequency here cannot be generalized to unknown inputs.

## A robust plan that loses at every point

This observation followed scoring. It is a diagnostic of the single broad midpoint miss. In `b-4-4-1-1`, fact probabilities are (1/4, 1/4, 9/10, 9/10), test prices are (128, 1, 8, 128), h=4, R=20, p=3/4, d=5, B=200, H=1000 and e lies in [0,1/10].

Write s=1−e. A number is a zero-based test index, Q is booking with a probe and U is an unverified booking. A Q plan attempts rescue if still continuing at its end.

| Symbol | Plan | Expected price |
|---|---|---:|
| W | 1,Q,0 | (893−305s)/32 |
| U | 1,U | 597/32 |
| A | 1,Q,2,0 | 4417/160−315s²/32 |

For s below 296/305, W costs more than U. At and above that threshold W costs more than A since W−A = 3/10 + s(315s−305)/32 is positive. **W is never optimal at any single risk.**

Still, W uniquely minimizes maximum regret. Exact enumeration of all 207 plans at the two endpoints gives W a worst regret of 43/64, strictly below every other plan's endpoint maximum. For any competitor with price a+b s^k, W minus that price is convex if b≤0 and nonincreasing if b≥0. Either way its maximum occurs at an endpoint. This extends W's endpoint bound to the full interval. The same argument applies to the constant U, the unique midpoint winner, whose maximum regret is 143/160. Eliminating plans that never win at an individual risk would remove W.

## Verification

Run these commands from this directory with Python 3.9 or later. Keep assertions enabled.

```sh
python3 -BS reference.py | cmp - reference.json
python3 -BS witness.py
```

[reference.py](reference.py) imports only the case generator and the standard library. It sums over all hidden truth assignments and primary outcomes, accounting analytically for rescue survival at the attempt. It enumerates 12,672 broad plans and 323 stress plans. Identical cost curves within a game share arithmetic while retaining every plan label. The finite grids use a common integer scale for costs and probabilities, so their minimizing sets include exact ties. The output stores finite values as rational strings. Each winning plan also has its estimated continuous maximum and one maximizing risk.

For the continuous reference each pairwise price difference is a constant plus at most two powers of s. With distinct positive powers only the lower power positive and the higher power negative can create a strict interior maximum. The evaluator brackets the stationary point with 300 binary subdivisions using exact integer sign tests and evaluates the difference at the bracket midpoint using 100-digit decimals. It treats distances below 10⁻⁶⁰ in price units as ties and displays up to 70 significant digits. For every candidate, the estimated maximum was at least its seventeen-point maximum to this tolerance. Rerunning with 450 subdivisions, 150 digits and a 10⁻⁹⁰ tolerance reproduced all stored rows and summaries. The continuous calculation remains a numerical audit.

The stress comparisons additionally match the analytic two-plan formulas in the protocol. [witness.py](witness.py) reuses hidden-world plan prices and checks the broad diagnostic's endpoint and midpoint claims using only rational arithmetic.
