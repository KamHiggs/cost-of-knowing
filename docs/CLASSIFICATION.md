# Complete fixed-probability classification on the full interval

Companion to [the main proof](NOTE.md). The game, notation and uncertainty set are the same.

If at most one post-probe test fits, every regret maximum is attained at an endpoint. Otherwise let $m\ge2$, $0<p<1$, and $\Phi_k(p)=\max_{0\le s\le1}(s-q-p s^k)_+$ for $k\ge1$. Thus $\Phi_1=0$. For $k\ge2$, $\Phi_k=0$ if $pk\le1$, and otherwise $\Phi_k=\Gamma_k p^{-1/(k-1)}-q$. For fixed $n,h,p$ the least upper bounds on both $(R_\pi-E_\pi)/W_*$ and $(R_{\widehat\pi}-\min_\pi R_\pi)/W_*$ over games on $[0,1]$ are identical.

| Horizon | Sharp normalized bound |
|---|---|
| $n>m$, so at least one fact must be omitted when probing | $\Phi_m(p)$ |
| $n=m$, so every fact can be tested along with the probe | $\max\{\Gamma_m-q,\Phi_{m-1}(p)\}$ |

**Proof.** The screen construction in the main proof covers $n=m+1$. For more facts, append tests with probabilities tending to one and raise $H$ to keep $L$ fixed. All curves omitting those tests are unchanged and $W_*$ tends to its original value. Make each added price large enough that taking even the first such test costs more in expectation than any original policy at any $s$. This is possible since reaching that first added test has probability at least $qT_{[n_{\rm original}]} > 0$. The additional tests then affect neither oracle nor optimizer.

If $n=m$, a candidate of degree $m$ necessarily tests every fact and has $W=W_*$. Keeping this value in the full-interval proof gives

$$
R_\pi-E_\pi\le W_*\max_s[(s-q)_+-s^m]= W_*(\Gamma_m-q)_+.
$$

Every lower-degree candidate has gap at most $W_*\Phi_{m-1}(p)$. The latter bound is sharp as a supremum whenever it controls the maximum. For $m>2$, use the screen construction with degree $m-1$ and $m$ facts. The extra available tick now permits all facts to be tested with a probe. Any further ticks are immaterial in the one-pass game. That subset contains $X$, so the same intercept and constant-cost lower bounds still hold, and its new curves do not alter the sharpness argument. For $m=2$ the lower-degree term is zero.

It remains to realize the other branch when $\Gamma_m-q>\Phi_{m-1}(p)$. Necessarily $p>s_m\ge1/2$. Indeed at $s=s_m$ the quantity $s-q-p s^{m-1}$ is at least $\Gamma_m-q$ when $p\le s_m$. The inequality $s_m\ge1/2$ follows from $2^{m-1}\ge m$.

Take the full-set construction with $n=m$, $t_i=1/2$, $d=0$, $B=2^m/q$, $H=2B$, and now choose

$$
R=\varepsilon,\qquad c_i=\varepsilon(1+i)/(2p)\quad (i<m),\qquad c_m=2^{m-1}(1+\varepsilon).
$$

For every sufficiently small positive $\varepsilon$ these prices increase strictly. Again $qL=2$, $W_*=1$, all proper subsets have $W\le0$, and immediate unverified booking costs $K=2+\varepsilon$. This beats stop for small $\varepsilon$, and every test costs more than $R/2$, so unverified tests only increase the price. With $T=\sum_i 2^{1-i}c_i$ and $D_r=\sum_{i=1}^r i2^{-i}$, the sorted curves for $r<m$ tests before probing are

$$
C_r=K+qT+\varepsilon D_r-s^{m-r}.
$$

The all-before constant costs $K+T-1-\varepsilon(1-2^{-m})>K$ because $T\ge1+\varepsilon$. As $T\to1$ and $q<p$, one has $qT<1/2$ for sufficiently small $\varepsilon$. Hence $C_0$ uniquely wins the endpoints with regret $qT$, every $C_r$ with $0<r<m$ loses strictly more at zero, and all constants lose at least $1-qT$ at one. The affine $C_{m-1}$ has regret $qT+\varepsilon D_{m-1}$, forcing minimax regret to tend to $q$. At $s_m$, $C_0-C_{m-1}=\Gamma_m-\varepsilon D_{m-1}$. The excess tends to the required $\Gamma_m-q$.

## Thresholds and checks

For $n>m$ the bound vanishes exactly when $p\le1/m$. For $n=m=2$ it vanishes exactly when $p\le3/4$. For $n=m\ge3$ it vanishes exactly when $p\le1/(m-1)$. In that last regime $p\le1/2\le s_m$, so $\Gamma_m-q\le\Phi_{m-1}(p)=0$. A positive bound means that failures of endpoint selection exist. It is not a claim that all instances fail.

Run `python3 -BS -m unittest tests.test_bounds` from the repository root for [finite witnesses](../tests/test_bounds.py). These checks use the same primary solver, with raw endpoint enumeration for small inputs. The proof supplies the limiting statements. For a quick calculation run `python3 -BS bounds.py 3 3 3/5`.
