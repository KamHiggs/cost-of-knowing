"""Private draws on the fixed suite. All costs, bounds and weights are rational.

Recompute with python3 -BS private_mix.py. See docs/MIXES.md.
The separate audit/check_mix.py does not need the search algorithm.
"""
from fractions import Fraction as F
from math import comb
import json

from generate import cases
from plans import Game, subset_plans, ONE, ZERO


def name(row):
    codes = {"book": "U", "stop": "S", "?": "Q"}
    return ",".join(codes.get(x, str(x)) for x in row.plan if x != "rescue")


def matrix_game(rows, points):
    """Solve the finite game via a packing LP, returning primal and dual witnesses.

    Maximize sum(x) with x >= 0 and (1 + regret)^T x <= 1.
    Start at the slack basis, using Bland's pivot rule. Normalize both
    solutions by the common objective. The finite value is 1/sum(x) - 1.
    """
    n, m = len(rows), len(points)
    tabs = []
    for i, s in enumerate(points):
        costs = [row.at(s) for row in rows]
        base = min(costs)
        tabs.append([ONE+c-base for c in costs] +
                    [F(i == j) for j in range(m)] + [ONE])
    basis = list(range(n, n+m))
    obj = [-ONE]*n + [ZERO]*(m+1)
    for _ in range(2000):
        j = next((j for j, cost in enumerate(obj[:-1]) if cost < 0), None)
        if j is None:
            value = obj[-1]
            mix = {rows[k]: row[-1]/value for k, row in zip(basis, tabs)
                   if k < n and row[-1]}
            stress = {s: w/value for s, w in zip(points, obj[n:-1]) if w}
            return mix, stress, ONE/value - ONE
        _, _, leave = min((r[-1]/r[j], basis[i], i)
                          for i, r in enumerate(tabs) if r[j] > 0)
        r = tabs[leave]
        pivot = [x/r[j] for x in r]
        for t in tabs + [obj]:
            if t[j]:
                t[:] = [x-t[j]*z for x, z in zip(t, pivot)]
        tabs[leave] = pivot
        basis[leave] = j
    raise ArithmeticError("Matrix pivot budget exhausted")


def costs(mix, degree):
    poly = [ZERO]*(degree+1)
    for row, weight in mix.items():
        poly[0] += weight*row.a
        poly[row.j] -= weight*row.w
    return poly


def bernstein(poly, a, b):
    """From ordinary powers in s to Bernstein coefficients on [a,b]."""
    d = len(poly)-1
    # First substitute s = a + (b-a)*t.
    power = [sum(poly[i]*comb(i, j)*a**(i-j) for i in range(j, d+1))*(b-a)**j
             for j in range(d+1)]
    return [sum(power[j]*F(comb(k, j), comb(d, j)) for j in range(k+1))
            for k in range(d+1)]


def worst_interval(rows, mix, cuts):
    d = max(r.j for r in rows)
    cost = costs(mix, d)
    differences = [[x-y for x, y in zip(cost, costs({r: ONE}, d))]
                   for r in rows]
    return max((max(bernstein(poly, a, b)), a, b)
               for a, b in zip(cuts, cuts[1:]) for poly in differences)


def certify(rows, lo, hi, tolerance=F(1, 10**6)):
    if lo >= hi:
        raise ValueError("The benchmark uses nonempty intervals of positive length")
    points = sorted({lo, hi, (hi+lo)/2, min(hi, max(lo, F(1, 2)))})
    best = None
    for _ in range(32):
        mix, stress, lower = matrix_game(rows, points)
        upper, a, b = worst_interval(rows, mix, points)
        if not ZERO <= lower <= upper:
            raise ArithmeticError("Inconsistent bounds")
        if best is None or upper-lower < best[-1]-best[-2]:
            best = mix, stress, points[:], lower, upper
        if lower == upper:
            break
        points = sorted(points + [(a+b)/2])
    if best[-1]-best[-2] > tolerance:
        raise ArithmeticError("Unresolved mix. Inspect remaining gap.")
    return best


def record(case):
    rows = subset_plans(Game.parse(case["game"]))
    result = certify(rows, ONE-F(case["hi"]), ONE-F(case["lo"]))
    mix, stress, points, lower, upper = result
    return dict(id=case["id"], mix={name(k): str(v) for k, v in mix.items()},
                stress={str(k): str(v) for k, v in stress.items()},
                cuts=list(map(str, points)), lower=str(lower), upper=str(upper))


if __name__ == "__main__":
    print(json.dumps([record(c) for c in cases()], sort_keys=True, indent=2))
