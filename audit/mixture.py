"""Exact hidden-mixture certificate for b-4-4-1-1. Python 3.9+.

This extension was derived after the frozen deterministic benchmark.
Compute price curves by recursively following the continuing branch.
Cross-check them against the separate reference hidden-world enumeration.
"""
from fractions import Fraction as F
from math import prod

from generate import cases
from reference import curves

CASE = "b-4-4-1-1"
U, A, W, X, Y = "1,U", "1,Q,2,0", "1,Q,0", "1,Q,0,2", "1,2,Q,0"
LEFT, RIGHT = F(9, 10), F(1)  # s = 1-e, in increasing survival order


def canonical(a, b=0, power=0):
    if not power or not b:
        return a + b, 0, 0
    return a, b, power


def branch_prices(g):
    """Generate plans recursively with (constant, coefficient, power) prices."""
    t, c = list(map(F, g["t"])), list(map(F, g["c"]))
    R, p, d, B, H = (F(g[k]) for k in ("R", "p", "d", "B", "H"))
    q = 1 - p
    L = H * prod(t)
    result = {"S": canonical(L)}

    def visit(path, remaining, slots, paid, reach, age):
        # Expected harm on a primary failure without successful rescue is qL.
        # Every all-true outcome reaches the terminal action on that branch.
        if age is None:
            label = ",".join(path + ["U"])
            curve = canonical(paid + reach * R + q * L)
        else:
            label = ",".join(path)
            curve = canonical(paid + q * L, reach * B - q * L, age)
        assert label not in result
        result[label] = curve
        if not slots:
            return
        if age is None:
            visit(path + ["Q"], remaining, slots - 1,
                  paid + reach * (R + d), reach * q, 0)
        for i in sorted(remaining):
            visit(path + [str(i)], remaining - {i}, slots - 1,
                  paid + reach * c[i], reach * t[i], None if age is None else age + 1)

    visit([], set(range(len(t))), g["h"], F(0), F(1), None)
    return result


def check():
    row = next(x for x in cases() if x["id"] == CASE)
    assert row["lo"] == "0" and row["hi"] == "1/10"
    prices = branch_prices(row["game"])
    scale, grouped = curves(row["game"])
    world_prices = {name: (F(a, scale), F(b, scale), k)
                    for (a, b, k), names in grouped.items() for name in names}
    assert len(prices) == 207 and prices == world_prices
    assert prices[U] == canonical(F(597, 32))
    assert prices[A] == canonical(F(4417, 160), -F(315, 32), 2)
    assert prices[W] == canonical(F(893, 32), -F(305, 32), 1)

    def cost(label, s):
        a, b, k = prices[label]
        return a + b * s ** k

    # All pure prices a+b*s**k are monotone on this nonnegative interval.
    margin = {z: min(cost(z, s) - cost(U, s) for s in (LEFT, RIGHT)) for z in prices}
    assert {z for z in prices if margin[z] <= 0} == {U, A, W, X, Y}
    assert min(gap for gap in margin.values() if gap > 0) == F(11, 32)

    # X exceeds A by a constant. Y exceeds W by a positive affine price.
    assert prices[X] == (prices[A][0] + F(17, 40), *prices[A][1:])
    assert prices[Y] == (prices[W][0] + F(92, 160), prices[W][1] - F(50, 160), 1)
    assert min(cost(Y, s) - cost(W, s) for s in (LEFT, RIGHT)) == F(21, 80)

    # W - (U + A)/2 = lead*(s-center)**2 + floor.
    lead = -prices[A][1] / 2
    center = -prices[W][1] / (2 * lead)
    floor = prices[W][0] - (prices[U][0] + prices[A][0]) / 2 - lead * center ** 2
    assert (lead, center, floor) == (F(315, 64), F(61, 63), F(3239, 20160))
    assert LEFT < center < RIGHT and lead > 0 and floor > 0
    # The oracle therefore equals min(U,A) everywhere. The gap U-A increases
    # in s. The two regrets for any U/A mixture peak at opposite endpoints.
    alpha = cost(U, RIGHT) - cost(A, RIGHT)
    beta = cost(A, LEFT) - cost(U, LEFT)
    assert (alpha, beta) == (F(143, 160), F(125, 128))
    assert prices[A][1] < 0 and prices[A][2] == 2

    def upper(p):
        return max(p * alpha, (1 - p) * beta)

    p = beta / (alpha + beta)
    value = upper(p)
    assert upper(F(1, 2)) == F(125, 256)
    assert p == F(625, 1197) and value == p * alpha == (1 - p) * beta == F(17875, 38304)

    # Put probability p on e=0 and 1-p on e=1/10. Every pure plan and
    # hence every hidden mixture has at least value as its average regret.
    dual = {}
    for z in prices:
        r0 = cost(z, RIGHT) - cost(A, RIGHT)
        r1 = cost(z, LEFT) - cost(U, LEFT)
        dual[z] = p * r0 + (1 - p) * r1
    assert min(dual.values()) == value
    assert {z for z in dual if dual[z] == value} == {U, A}
    gap, closest = min((dual[z] - value, z) for z in prices if z not in (U, A))
    assert (gap, closest) == (F(6673, 38304), W)

    # An observer of the realized plan can choose a different e per plan.
    # For W the endpoint maximum is exact by convexity or monotonicity.
    ends = {z: max(cost(z, RIGHT) - cost(A, RIGHT), cost(z, LEFT) - cost(U, LEFT))
            for z in prices}
    assert ends[W] == F(43, 64) < min(ends[z] for z in prices if z != W)
    print(f"{CASE} | {len(prices)} distinct plans | both price calculations agree")
    print(f"Fair coin: worst regret {upper(F(1, 2))}, minimum advantage over W {floor}")
    print(f"Hidden optimum: U with {p}, A with {1-p}, worst regret {value}")
    print(f"Dual: e=0 with {p}, e=1/10 with {1-p}, minimum {min(dual.values())}")
    print(f"Only U and A attain the dual bound. Next gap {gap} at W.")
    print(f"Deterministic or observed plan: minimum {ends[W]} at W")


if __name__ == "__main__":
    check()
