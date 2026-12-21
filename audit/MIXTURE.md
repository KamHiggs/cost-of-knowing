# A plan can lose to a fair coin and still be the best deterministic choice

This is a post-score extension of the single synthetic game `b-4-4-1-1` from the [fixed benchmark](PROTOCOL.md). The deterministic evaluation remains unchanged. Here a planner can privately draw a plan from a distribution. The risk setter knows the distribution and chooses a fixed expiry rate e without seeing the draw. Regret compares expected cost, averaged over the draw and game outcomes, with the cheapest plan given e. A realized cost can be higher.

| Rule | Maximum expected regret |
|---|---:|
| Best deterministic plan W | 43/64 ≈ 0.671875 |
| Fair coin between U and A | 125/256 ≈ 0.488281 |
| Hidden draw with 625/1197 on U and 572/1197 on A | 17875/38304 ≈ 0.466661 |

## The candidates

Four independent facts have truth probabilities (1/4, 1/4, 9/10, 9/10) and test prices (128, 1, 8, 128). The horizon is four ticks. Booking costs 20 and succeeds with probability 3/4. A probe costs 5, rescue costs 200 when available and unmet harm costs 1000. The unknown rate e lies in [0,1/10]. Put s=1−e. Numbers below are zero-based test indices. Q books and probes, with rescue attempted if still continuing after the last test. U at the end of a path is an unverified booking.

| Label | Path | Expected cost |
|---|---|---:|
| U | 1,U | 597/32 |
| A | 1,Q,2,0 | 4417/160 − 315s²/32 |
| W | 1,Q,0 | (893 − 305s)/32 |
| X | 1,Q,0,2 | A + 17/40 |
| Y | 1,2,Q,0 | W + (92 − 50s)/160 |

Every pure plan has cost a+b s^k for a nonnegative integer k, so it is monotone on this interval. Exact endpoint evaluation shows that each of the 202 unlisted plans exceeds the constant U by at least 11/32 throughout. X exceeds A and Y exceeds W. Completing the square gives

    W − (U+A)/2 = (315/64)(s−61/63)² + 3239/20160.

Thus the fair coin costs strictly less than W at every risk, with exact minimum advantage 3239/20160. The pointwise oracle is min(U,A). W still uniquely minimizes deterministic worst regret, as proved in the [deterministic check](RESULTS.md).

## Matching bounds over all 207 plans

At e=0, U costs α=143/160 more than A. At e=1/10, A costs β=125/128 more than U. As e increases, A increases and U stays constant. For a hidden draw putting probability p on U and the rest on A, the largest regret is exactly

    max(pα, (1−p)β).

The first term is attained at zero expiry and the second at the other endpoint. Equalizing the terms gives p=β/(α+β)=625/1197 and the upper bound V=17875/38304.

For the lower bound, average every candidate's regret at e=0 with weight 625/1197 and at e=1/10 with weight 572/1197. U and A each give V. The other 205 are strictly above V by the comparisons above. Exact enumeration finds the closest outsider W at V+6673/38304. Any distribution over plans inherits at least V on average, so its maximum is at least V. Equality requires support only on U and A and the equalizing weights. The hidden optimum is unique over the 207 canonical plans.

If the risk setter sees the drawn plan before choosing e, each plan can be charged its own worst regret. Averaging those maxima cannot improve on the best deterministic choice. That game has value 43/64.

## What this says about eliminating plans

A pure plan strictly beaten by a fixed mixture at every risk cannot minimize average cost under **any** prior over risks. Integrating the strict inequality forces at least one constituent to have lower average cost. This justifies discarding that plan when private mixing is available. In the deterministic game, keeping only plans optimal for some single risk or even some prior discards W, the unique minimax winner.

Run `python3 -BS mixture.py` with assertions enabled. The [checker](mixture.py) computes prices recursively on continuing paths and checks all 207 against the separate hidden-world enumeration. It verifies the comparisons, polynomial identity, endpoint payoffs and lower bound with exact fractions. This extension gives one existence result under the stated information structure. It supplies no frequency estimate or recommendation to randomize operational decisions.
