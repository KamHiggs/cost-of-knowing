# What two endpoint checks can miss

Technical note · Higgs AI. The bounds below concern deterministic decisions in a specified stochastic model. They make no claim of empirical prevalence or literature priority.

## Game and quantity

There are $n$ independent facts with true probabilities $0<t_i<1$. A test costs $c_i\ge0$ and one tick. An instantaneous primary booking costs $R$, succeeds independently with probability $p$, and fails with probability $q=1-p$. Probing the outcome costs $d\ge0$ and one tick. After confirmed failure, hidden rescue availability survives each subsequent test independently with probability $s$ fixed throughout the job. Its value is unknown in $[a,b]\subseteq[0,1]$. Rescue starts available and has no other source of expiry. Its attempt is instantaneous, terminal and charged $B$ only if available. An uncovered all-true outcome costs $H$, with $0<R<B<H$.

Allow stop, a sequence of distinct tests ending in unverified booking, or a sequence of distinct tests with adjacent booking and probe inserted and a final rescue attempt. There are at most $h$ ticks. Stop at the first false answer or verified success. There is no other continuing branch, waiting, repeating or randomization.

Write $T_S=\prod_{i\in S}t_i$, $L=T_{[n]}H$, $W_*=qT_{[n]}(H-B)$ and $m=\min(n,\max(0,h-1))$. A plan testing $S$ with $k$ tests after verification has cost

$$
C(s)=A-Ws^k,\qquad W=q(L-BT_S)\le W_* .
$$

Here $A$ includes expected test, booking and probe charges plus $qL$. The term $qL$ covers a miss under primary failure if rescue vanishes. Unverified booking also adds $qL$, independent of which tests precede it, since an all-true job always reaches booking. Stop costs $L$. Fold $k=0$ into the constants, using $s^0=1$ even at zero.

Let $C_*(s)$ be the pointwise least expected cost. For a plan $\pi$, write $R_\pi=\max_{[a,b]}(C_\pi-C_*)$ and $E_\pi$ for the same maximum at the two endpoints. When $\widehat\pi$ minimizes $E_\pi$, the price of that decision satisfies

$$
0\le R_{\widehat\pi}-\min_\pi R_\pi\le R_{\widehat\pi}-E_{\widehat\pi}.
$$

See also the [complete classification](CLASSIFICATION.md) for fixed inputs and [the algorithm](METHOD.md).

## A sharp bound over all intervals

For $m\le1$ both gaps vanish. For $m\ge2$ every plan satisfies

$$
0\le R_\pi-E_\pi\le W_*\Gamma_m,\qquad
\Gamma_m=(1-1/m)m^{-1/(m-1)} .
$$

Both upper bounds are least possible uniform constants after division by $W_*>0$ for each $m$. The assertion is a supremum over games and intervals.

**Proof.** A rescue plan with $W\le0$ is weakly dominated by booking unverified at its pre-probe prefix. It can be dropped from the oracle. If evaluated as a candidate its cost is nondecreasing, whereas $C_*$ is nonincreasing, so its regret peaks at $b$. All remaining costs are concave, and hence so is their pointwise minimum. A constant candidate incurs maximum regret at $b$. For a decreasing candidate of degree $k$, subtract the chord lower bound on $C_*$ from its own cost. Writing $\ell$ for linear interpolation from $a,b$, the excess over endpoint regret at $s$ is at most

$$
W\{\ell(s^k)-s^k\}\le W_*(s-s^m).
$$

Indeed $x^k\le x$ at both ends and $s^k\ge s^m$. The expression vanishes for affine candidates before the second inequality. If $a=b$ there is nothing to prove. Maximizing $s-s^m$ gives $s_m=m^{-1/(m-1)}$ and the stated constant. The first inequality also gives an interval-specific bound by retaining the actual chord. Its maximum for $k>1$ occurs at $[(b^k-a^k)/(k(b-a))]^{1/(k-1)}$.

**Sharpness with unique choices.** Take $n=m$, $h=m+1$, $[a,b]=[0,1]$, $t_i=1/2$, $R=1$, $d=0$, and rational $0<\delta\le1/(100m)$. Set

$$
q=\delta,\quad p=1-\delta,\quad B=2^m/\delta,\quad H=2B,\quad
c_i=(1+i\delta)/(2p)\ (1\le i<m),\qquad c_m=2^m .
$$

Then $W_*=1$, $qL=2$, and the cheapest unverified plan books immediately at cost $U=3$. Every test has price greater than $1/2$, so buying any sequence before an unverified booking strictly increases its price by summing the positive increments $2^{1-i}(c_{\sigma(i)}-1/2)$. Stop costs $2/\delta$. Proper subsets have $W\le0$. For a fixed split on the full set, the assignment weights on test prices strictly decrease from left to right, including across the probe. The probe charge and terminal cost are unchanged by permutations. Thus strictly increasing prices give a unique cheapest order at each split.

Let $T=\sum_{i=1}^m 2^{1-i}c_i<4$ and $D_r=\sum_{i=1}^r i\,2^{-i}<2$. Moving the probe across test $i<m$ increases the intercept by $i\delta\,2^{-i}$. With $r$ tests before the probe, the sorted costs are

$$
C_r=3+\delta T+\delta D_r-s^{m-r}\quad (0\le r<m),
$$

$$
C_m=3+\delta T+\delta D_{m-1}+2p-2^{-m}-1>3 .
$$

The last strict inequality already holds for $m=2$, since $2p-1/4-1\ge0.74$. The last shift adds $2p-2^{-m}$ to the intercept, and immediate rescue subtracts one.

At zero the oracle is $U$. At one it is $C_0$. Thus the endpoint regrets for $r<m$ are $\delta(T+D_r)$, and every constant or nonbeneficial rescue has regret at least $1-\delta T$ at one. The endpoint optimizer is uniquely $r=0$.

The plan $J=C_{m-1}$ incurs worst regret exactly $\delta(T+D_{m-1})<6\delta$. Its gap to $U$ is at most this amount, with equality at zero. Against any other $C_r$ with $r<m$ it loses at most $\delta D_{m-1}$ since $s^{m-r}\le s$. At $s=1/2$ every $r<m-1$ loses at least $1/4-2\delta$ to $J$, which exceeds $6\delta$. This makes $J$ the unique minimax decision. Permuting into a strictly costlier order increases every regret by that same positive constant for a fixed split.

At $s_m$ the endpoint optimizer loses $\Gamma_m-\delta D_{m-1}$ to $J$. Its excess minimax regret is therefore at least $\Gamma_m-\delta(T+2D_{m-1})>\Gamma_m-8\delta$. Let $\delta$ tend to zero. All costs are finite in each instance. The construction takes $p$ toward one and lets the large prices grow. It establishes no sharpness at arbitrary fixed $p$.

## A stronger bound for the full uncertainty interval

Denote the cheapest constant cost by $K$. A decreasing plan with $k>0$ satisfies $A-K\ge qW$. To see this, let $u$ be the probability of reaching its probe before observing success or failure, $v=T_S$, and $Z$ the unconditional expected price of its post-probe tests if primary failure were certain. Let $U$ be unverified booking at the same pre-probe prefix and $V$ the constant plan moving all post-probe tests ahead of verification in the same order. Then

$$
A-U=ud+qZ,\qquad A-V=W+(u-v)(R+d)-pZ .
$$

Since $K\le U,V$, weighting these differences by $p,q$ gives $A-K\ge qW+pud+q(u-v)(R+d)\ge qW$. Thus a plan can improve on $K$ only if $s^k>q$. In particular $C_*(s)=K$ on $[0,q]$.

On $[0,1]$ define $D=K-C_*(1)$. Then $0\le D\le pW_*$. For $p>0$, concavity on $[q,1]$ gives $C_*(s)\ge K-D(s-q)_+/p$, where $x_+=\max(x,0)$. For an eligible decreasing plan $E_\pi=A-K+(D-W)_+$. Thus

$$
C_\pi(s)-C_*(s)-E_\pi\le D(s-q)_+/p-Ws^k-(D-W)_+
\le D[(s-q)_+/p-s^k].
$$

The last inequality uses $Ws^k+(D-W)_+\ge Ds^k$. Maximizing gives

$$
R_\pi-E_\pi\le W_*\max_{0\le s\le1}(s-q-p s^m)_+.
$$

For $m\ge2$ this is zero whenever $p\le1/m$, and otherwise the maximizer is $(pm)^{-1/(m-1)}$. For $p=0$, the constant $K$ is optimal everywhere. This refinement uses both endpoints zero and one. Its sharpness depends on how many facts are available.

## Sharpness at a fixed success probability with one more fact

Fix $m\ge2$ and $0<p<1$. Allow $n=m+1$ facts but only $h=m+1$ ticks. Then the preceding upper bound $\max_s(s-q-p s^m)_+$ is the exact supremum of both normalized gaps on $[0,1]$. This includes the zero regime $pm\le1$.

**Construction.** Set $0<\lambda\le(pq)^2/(100m^2)$ and $z=(1-\lambda)^{m-1}$. Use $R=\lambda^2$, $d=0$, and the following facts.

| Fact | True probability | Price |
|---|---|---|
| $X$ | $\lambda^2$ | $(1+5\lambda^2)/z$ |
| $Y$ | $q/(1+\lambda^2)$ | $(p+5\lambda^2)/z$ |
| $Z_i$ for $1\le i<m$ | $1-\lambda$ | $(1+i/m)\lambda^2$ |

Choose $qB=(1+\lambda^2)/z$ and $qL=1+q\lambda^2$, which fixes $H=L/T_{[n]}$. Thus $qBT_{[n]}=q\lambda^2$, $W_*=1$ and $0<R<B<H$. All prices are finite in each game. As $\lambda$ tends to zero the miss cost diverges and some probabilities approach zero or one.

**Constant competitors.** Let $K_0=R+qL$. Immediate unverified booking is strictly cheaper than stop, since $L-K_0=p/q-q\lambda^2>0$. Inserting tests before unverified booking increases cost because $c_i>R(1-t_i)$. Subsets containing neither $X$ nor $Y$ have $W\le -p\lambda^2$. A subset containing $Y$ but omitting $X$ has $W\le p+q\lambda^2$. Its expected test price with no probe is at least $zc_Y=p+5\lambda^2$. A subset containing $X$ has expected test price at least $1+5\lambda^2$. If $Y$ comes before $X$, this follows from $z(c_Y+t_Y c_X)\ge1+5\lambda^2$. Otherwise it follows from $zc_X$. A constant verified plan saves at most $R$ on booking and at most $W$ on rescue. These bounds show that $K=K_0$.

**Endpoint decision.** Write $P$ for probing first, then testing $Z_1,\ldots,Z_{m-1},Y$. Its exposure is $p+q\lambda^2$. Its intercept above $K$ is

$$
E=q\left[p+5\lambda^2+\sum_{i=1}^{m-1}(1-\lambda)^{i-1}c_{Z_i}\right]
\le qp+4qm\lambda^2.
$$

Since $D=K-C_*(1)\le p$, the endpoint regret of $P$ is exactly $E$. The probe followed only by $X$ gives

$$
D\ge 1+q\lambda^2-(1+\lambda^2)\lambda^2/z-q(1+5\lambda^2)/z\ge p-3m\lambda>E.
$$

The penultimate inequality uses $z\ge1-(m-1)\lambda\ge1/2$, $1/z-1\le 2(m-1)\lambda$ and $14\lambda^2\le m\lambda$. Thus constant and nonbeneficial competitors lose strictly at one.

In every probed sequence the expected charge for tests is at least $q$ times the charge for those tests without a probe. Booking savings relative to $K$ are at most $\lambda^2$. Consequently any decreasing plan containing $X$ loses at least $q-\lambda^2>E$ at zero. A decreasing plan using $Y$, omitting $X$ and missing even one $Z_i$ loses at least $q(p+5\lambda^2)/(1-\lambda)-\lambda^2>E$ there. These strict inequalities follow from $q^2>(1+4qm)\lambda^2$ and $qp>(1+4qm)\lambda$.

For the remaining subset, compare nonconstant candidates at zero. Only the intercept matters there, even when moving the probe changes the exponent. Treat the probe as a test of cost $R$ and continuation probability $q$. Interchanging adjacent operations shows that ascending cost divided by stopping probability minimizes the intercept. Here $R/p<(1+i/m)\lambda<c_Y/(1-t_Y)$ for each $Z_i$, with the middle ratios strictly increasing. Thus $P$ is the unique endpoint optimizer.

**Full decision loss.** Probing and testing only $Y$ has affine cost. Its intercept above $K$ tends to $qp$, and its exposure tends to $p$. Its worst regret equals its endpoint regret, tending to $qp$ since $D\to p$. Since $E\to qp$ is a lower bound on minimax regret, the latter tends to $qp$ as well. Probing and testing only $X$ has intercept above $K$ tending to $q$ and exposure tending to one. Against that competitor $P$ loses an amount tending to $qp+s-q-p s^m$ at each fixed $s$. Choosing a maximizer of $s-q-p s^m$ gives the desired lower bound on the excess minimax regret. The matching upper bound was proved above.

The number of available facts matters. $P$ uses its full allowance on the $m-1$ screening tests and $Y$. An affine competitor can test $X$ directly. With only two facts and $m=2$, a quadratic plan cannot omit any fact.

## Exact fixed-probability threshold for two facts

Suppose $n=2$, $h\ge3$, and survival ranges over $[0,1]$. For fixed $0<p<1$ the sharp normalized bound on both gaps is

$$
(1/4-q)_+ .
$$

Only the degree-two candidate can have hidden regret. It tests the full set and hence $W=W_*$. The full-interval inequality before replacing $W$ by $D$ gives $R_\pi-E_\pi\le W_* \max_s[(s-q)_+-s^2]_+= W_*(1/4-q)_+$. Thus if $p\le3/4$ every candidate's endpoint calculation is exact on the full interval.

For $q<1/4$, set $t_1=t_2=1/2$, $d=0$, $B=4/q$, $H=8/q$, $R=\varepsilon$, $c_1=\varepsilon/p$, $c_2=2(1+\varepsilon)$, where $0<\varepsilon\le(1/4-q)/4$. Then $W_*=1$, $qL=2$ and $K=2+\varepsilon$. Write $T=1+\varepsilon+\varepsilon/p$. Proper subsets have $W\le0$, unverified tests increase cost, stop costs $2/q$, and the cheapest all-before plan costs $K+\varepsilon/p+\varepsilon/4>K$. As above, order is strict. The remaining curves are

$$
P=K+qT-s^2,\qquad J=K+qT+\varepsilon/2-s.
$$

The inequality $qT+\varepsilon<1/4$ follows from the specified range. The endpoint optimizer is uniquely $P$ with regret $qT$ at zero and zero at one. The full regrets are $1/4-\varepsilon/2$ for $P$ and $qT+\varepsilon/2$ for $J$. Every constant or nonbeneficial rescue loses at least $1-qT$ at one. Hence $J$ uniquely minimizes full regret. The decision loss $1/4-qT-\varepsilon$ tends to $1/4-q$. The result concerns full uncertainty. It does not assert the same threshold for subintervals, more facts or uncertainty in other inputs.
