# Exact deterministic optimization under a single unknown survival parameter

This is a companion to [the sharp bounds](NOTE.md). It assumes fixed prices, success probability and test probabilities. The reduction below generally fails if the primary success probability is also uncertain because intercept minimizers may depend on it.

## Compress the path set

For tested set $S$ with $|S|\le h$, let $F(S)$ be the smallest expected cost of testing $S$ with no probe. Let $G(S,j)$ be the smallest expected charge of testing $S$ and booking and probing once, with exactly $j$ post-probe tests, excluding rescue and miss costs. This requires $|S|<h$. With $T_S=\prod_{i\in S}t_i$,

$$
F(\varnothing)=0,\quad F(S)=\min_{i\in S}\{F(S\setminus i)+T_{S\setminus i}c_i\},
$$

$$
G(S,0)=F(S)+T_S(R+d),\qquad G(S,j)=\min_{i\in S}\{G(S\setminus i,j-1)+qT_{S\setminus i}c_i\} \text{ for } j\ge1.
$$

Removing the final operation proves each recurrence. Its reach probability depends only on the preceding set and whether the probe occurred. A minimizing prefix can therefore replace any other with the same state. Keep a predecessor to recover the path. Include unverified costs $F(S)+T_S R+qL$, stop $L$ and the verified curves $G(S,j)+qL-q(L-BT_S)s^j$. Merge constants at their minimum and discard nonbeneficial rescue curves. Keep all necessary intermediate DP states even if a terminal curve would be discarded. There are at most

$$
M \le 1+\sum_{k=1}^m k\binom{n}{k}
$$

surviving curves, counting the constant once. Worst case DP work is $O(n^2 2^n)$ arithmetic operations and space is $O(n2^n)$ entries using predecessor pointers. The Python implementation retains whole paths, adding a further factor of up to n for tuple copies and storage. Equal-probability classes can use counts in place of subsets and increasing price within each class. For fixed occurrences of a class, the assignment weights on prices are nonincreasing. Thus the cheapest members in that order suffice for every exposure.

## Peak calculation

For a row and rival, subtract their two cost functions and reorder the powers to get $a+b s^i+c s^j$ with $0\le i\le j$. Endpoints suffice unless $0<i<j$, $b>0$, $c<0$ and the root $s^{j-i}=-ib/(jc)$ falls strictly inside the interval. This follows by factoring the derivative. At that root, writing $d=j-i$, the peak is

$$
a+\sqrt[d]{(bd/j)^d[-ib/(jc)]^i}.
$$

All inputs may be rational. To compare two such numbers with the same offsets, raise both nonnegative radicals to a common power. For unequal offsets, a tie requires two rational radicals. Indeed if $\alpha-\beta=r>0$ is rational and positive powers of $\alpha,\beta\ge0$ are rational, then for every complex embedding their images have the same respective moduli. Equality in $|\sigma(\beta)+r|\le|\sigma(\beta)|+r=\alpha$ forces $\sigma(\beta)=\beta$, hence $\beta$ and $\alpha$ are rational. This uses separability over the rationals. Test rationality by perfect-power checks on numerator and denominator. If no tie is possible, successively tighter dyadic root enclosures eventually separate. This is an exact comparison procedure. No constant bound on integer precision or wall time is asserted.

## Avoid the square matrix

Regret equals the largest pairwise peak because a maximum over uncertainty and a maximum over rivals commute. For fixed row power $k$ and rival power $j$ sort row exposures $W$ increasing and column exposures $V$ decreasing. Each matrix entry is the row intercept less the column intercept plus

$$
F(W,V)=\max_{s\in[a,b]}\{V s^j-Ws^k\}.
$$

For $W_1\le W_2$ and $V_1\ge V_2$, the sum on the main diagonal is at least the sum on the other diagonal. Take maximizers $u,v$ at $(1,2),(2,1)$. If $u\ge v$, assign them in that order to $(1,1),(2,2)$, increasing the sum by $(V_1-V_2)(u^j-v^j)\ge0$. If $v>u$, assign them in reverse, increasing the sum by $(W_2-W_1)(v^k-u^k)\ge0$. Maximizing on the main diagonal can only help. Row and column offsets cancel. This proves the anti-Monge inequality on every submatrix.

Leftmost row maxima therefore move weakly to the right in every submatrix. For example, if the first row prefers a later column strictly to an earlier one, the next row must preserve that strict preference. Applying the [standard SMAWK matrix search](https://research.ibm.com/publications/geometric-applications-of-a-matrix-searching-algorithm) for totally monotone maxima takes linear peak queries in the two group sizes. Summing over ordered exponent pairs gives $O((m+1)M)$ peak queries after sorting. No lower-envelope intersection calculation is needed. This is an arithmetic and comparison count, with exponential worst-case growth in $n$ through $M$ and the DP. It gives no complexity claim for continuous mixtures of decisions.

## Early certificate and implementation

For any interval, endpoint regret is a lower bound for each plan. The pointwise cheapest cost is concave after excluding nonbeneficial rescue curves. Subtracting this from an affine cost gives a convex function, whose maximum occurs at an endpoint. If any minimizing endpoint plan is affine, its continuous regret therefore attains the lower bound on the optimum. The solver can return that plan immediately. This argument also covers point intervals.

Otherwise the program computes endpoint rivals once, then runs the ordered search only for positive exposures with higher candidate degree than rival degree. A nonbeneficial candidate has nondecreasing cost and reaches worst regret at the high end of survival. The implementation normalizes perfect powers and compares rational enclosures. If a comparison remains unresolved after 6,144 fractional bits, it refuses a decision. This is a finite guard on the implementation. The single-job API returns a deterministic choice. The separate [follow-up](MIXES.md) bounds mixtures for the benchmark cases.

Run `python3 -BS verify.py --full` from the repository root. [The extra tests](../tests/redteam.py) compare direct prices, tied matrices, malformed inputs and a ten-fact case. [The numerical audit](../audit/reference.py) uses a different price calculation and derivative search. [Replay details](REPLAY.md).
