"""Independent offline audit of generate.cases(), Python 3.9 stdlib.

Enumerate plans and simulate hidden worlds. Use scaled integers for all finite
risk grids and high-precision decimals at stationary points for the continuum.
Print JSON to stdout. No application, solver or generated package is imported.
"""
from collections import defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
import json
from math import lcm, prod

from generate import cases

INPUT_DIGEST = "d5d9c16cf6b194fd4498fa4162b80beb0168dc9a0a22c0fa4cf3e205ff7e3fbf"
PRECISION = 100
ROOT_BITS = 300
TOL = D("1e-60")
GRIDS = {"endpoints": (0, 16), "grid5": tuple(range(0, 17, 4)),
         "grid17": tuple(range(17)), "midpoint": (8,)}
S, Q, U = "S", "Q", "U"


def enumerate_plans(n, h):
    yield (S,)
    for k in range(min(n, h) + 1):
        for order in permutations(range(n), k):
            yield order + (U,)
            if k < h:
                for i in range(k + 1):
                    yield order[:i] + (Q,) + order[i:]


def curves(game):
    """Return integer price scale and all labels grouped by price function.

    Each tuple (a,b,k) means (a+b*s**k)/scale, with survival s=1-e.
    On a world reaching terminal rescue the cost is harm if expired,
    and B if still live. The conditional correction is (B-harm)*s**k.
    """
    probabilities = list(map(F, game["t"] + [game["p"]]))
    costs = list(map(F, game["c"] + [game[f] for f in ("R", "d", "B", "H")]))
    n = len(game["t"])
    probability_scale = prod(x.denominator for x in probabilities)
    money_scale = lcm(*(x.denominator for x in costs))
    *prices, booking, probe, rescue, harm = [int(x * money_scale) for x in costs]
    worlds = []
    for flags in product((False, True), repeat=n + 1):
        weight = prod(x.numerator if flag else x.denominator - x.numerator
                      for x, flag in zip(probabilities, flags))
        bits = flags[:-1]
        worlds.append((bits, flags[-1], harm if all(bits) else 0, weight))
    assert sum(w[-1] for w in worlds) == probability_scale
    result = defaultdict(list)
    for plan in enumerate_plans(n, game["h"]):
        power = len(plan) - plan.index(Q) - 1 if Q in plan else 0
        a = b = 0
        for bits, primary, loss, weight in worlds:
            paid = 0
            for act in plan:
                if act == S:
                    paid += loss
                    break
                if act == U:
                    paid += booking + (0 if primary else loss)
                    break
                if act == Q:
                    paid += booking + probe
                    if primary:
                        break
                else:
                    paid += prices[act]
                    if not bits[act]:
                        break
            else:
                # All requested tests were positive and primary failed.
                paid += loss
                b += weight * (rescue - loss)
            a += weight * paid
        if not power or not b:
            a, b, power = a + b, 0, 0
        result[(a, b, power)].append(",".join(map(str, plan)))
    return probability_scale * money_scale, result


def decimal_ratio(x):
    return D(x.numerator) / x.denominator


def fmt(value):
    if abs(value) < TOL:
        return "0"
    return format(D(format(value, ".70g")).normalize(), "f")


def finite(scale, shapes, lo, hi):
    """A common denominator makes finite costs and all grid ties exact."""
    den = lcm(lo.denominator, hi.denominator) * 16
    start, step = int(lo * den), int((hi - lo) * den / 16)
    assert start + 16 * step == hi * den
    degree = max(t[2] for t in shapes)
    unit = den ** degree
    powers = [[(den - start - j * step) ** k * den ** (degree - k)
               for j in range(17)] for k in range(degree + 1)]
    prices = [[a * unit + b * v for v in powers[k]] for a, b, k in shapes]
    oracle = list(map(min, zip(*prices)))
    regrets = [[v - best for v, best in zip(row, oracle)] for row in prices]
    worst = {name: [max(row[j] for j in indices) for row in regrets]
             for name, indices in GRIDS.items()}
    return scale * unit, regrets, worst


def continuous(scale, shapes, lo, hi, grid_den, regrets):
    """Check every ordered pair, starting with endpoint maxima.

    A stationary root for distinct positive powers is bracketed by bisection
    of the derivative sign in exact integers. Endpoint and equal-power ties
    need no root. Evaluate the polynomial directly at the approximate root.
    """
    left, right = 1 - hi, 1 - lo
    bound = 1 << ROOT_BITS
    width = max(k for _, _, k in shapes)
    ends = [(left ** power, right ** power) for power in range(width + 1)]

    @lru_cache(maxsize=None)
    def root_peak(b, k, c, j):
        # b*s**k - c*s**j has an interior maximum only when the
        # lower-power coefficient is positive and the higher one negative.
        if k == 0 or j == 0 or k == j:
            return None
        if k < j:
            if min(b, c) <= 0:
                return None
            num, den, d = b * k, c * j, j - k
        else:
            if max(b, c) >= 0:
                return None
            num, den, d = -c * j, -b * k, k - j
        low, high = ends[d]
        if num * low.denominator <= low.numerator * den:
            return None
        if num * high.denominator >= high.numerator * den:
            return None
        # Every derivative sign test is exact on a common dyadic grid.
        target = num * bound ** d
        a, z = 0, bound
        while z - a > 1:
            middle = (a + z) // 2
            if den * middle ** d <= target:
                a = middle
            else:
                z = middle
        assert den * a ** d <= target < den * z ** d
        s = D(a + z) / (2 * bound)
        return b * s ** k - c * s ** j, 1 - s

    values, witnesses = [], []
    points = (decimal_ratio(lo), decimal_ratio(hi))
    for (a, b, k), samples in zip(shapes, regrets):
        endpoint = int(samples[-1] > samples[0])
        highest = D(samples[16 * endpoint]) * scale / grid_den
        witness = points[endpoint]
        for amp, c, j in shapes:
            stat = root_peak(b, k, c, j)
            if stat is not None:
                val = (a - amp) + stat[0]
                if val > highest:
                    highest, witness = val, stat[1]
        value = highest / scale
        assert value + TOL >= D(max(samples)) / grid_den
        values.append(value)
        witnesses.append(witness)
    return values, witnesses


def compare(case):
    g = case["game"]
    lo, hi = F(case["lo"]), F(case["hi"])
    scale, grouped = curves(g)
    shapes = list(grouped)
    labels = list(grouped.values())
    den, regrets, worst = finite(scale, shapes, lo, hi)
    values, risk = continuous(scale, shapes, lo, hi, den, regrets)
    optimum = min(values)
    selected = [i for i, x in enumerate(values) if abs(x - optimum) < TOL]

    def details(indices):
        return [{"plan": label, "true_max": fmt(values[i]), "peak_e": fmt(risk[i])}
                for i in indices for label in labels[i]]

    n = len(g["t"])
    row = dict(id=case["id"], family=case["family"], n=n, h=g["h"],
               plans=sum(map(len, labels)), curves=len(shapes),
               continuous={"value": fmt(optimum), "winners": details(selected)})
    for name, costs in worst.items():
        net = min(costs)
        winners = [i for i, x in enumerate(costs) if x == net]
        low = min(values[i] for i in winners)
        high = max(values[i] for i in winners)
        report = F(net, den)
        assert decimal_ratio(report) <= optimum + TOL
        row[name] = {
            "value": str(report), "winners": details(winners),
            "excess_min": fmt(low - optimum), "excess_max": fmt(high - optimum),
            "understatement_min": fmt(low - decimal_ratio(report)),
            "understatement_max": fmt(high - decimal_ratio(report)),
        }
    assert min(worst["endpoints"]) <= min(worst["grid5"]) <= min(worst["grid17"])
    if min(n, g["h"] - 1) <= 1:
        for name in ("endpoints", "grid5", "grid17"):
            assert row[name]["understatement_max"] == "0"
    if case["family"] == "stress":
        check_stress(case, row, optimum)
    return row


def check_stress(case, row, optimum):
    """Full enumeration must reproduce the analytic P/J threshold test."""
    g = case["game"]
    x = F(g["c"][0])
    a = (19 * x - 40) / 1280
    lo, hi = F(case["lo"]), F(case["hi"])

    def f(e):
        return e * (1 - e)

    assert 14 <= x <= 18 and row["plans"] == 17
    for name in ["continuous", *GRIDS]:
        if name == "continuous":
            m, peak = min(f(lo), f(hi)), F(1, 4)
        else:
            fs = [f(lo + (hi - lo) * i / 16) for i in GRIDS[name]]
            m, peak = min(fs), max(fs)
        theoretical = {"Q,0,1": 64 * max(0, peak - a), "0,Q,1": 64 * max(0, a - m)}
        best = min(theoretical.values())
        expected = {k for k, v in theoretical.items() if v == best}
        assert expected == {w["plan"] for w in row[name]["winners"]}
        actual = F(row[name]["value"])
        if name == "continuous":
            assert abs(optimum - decimal_ratio(best)) < TOL
        else:
            assert best == actual


def summarize(rows):
    summary = {
        "rows": len(rows),
        "plans": sum(x["plans"] for x in rows),
        "distinct_curves_within_rows": sum(x["curves"] for x in rows),
        "positive_continuous_value": sum(x["continuous"]["value"] != "0" for x in rows),
        "multiple_continuous_winners": sum(len(x["continuous"]["winners"]) > 1 for x in rows),
    }
    for method in GRIDS:
        results = [row[method] for row in rows]
        counts = {"multiple_grid_winners": sum(len(x["winners"]) > 1 for x in results)}
        for kind in ("excess", "understatement"):
            lower, upper = kind + "_min", kind + "_max"
            counts[kind] = dict(
                forced=sum(x[lower] != "0" for x in results),
                unique_winner_forced=sum(x[lower] != "0" and len(x["winners"]) == 1
                                         for x in results),
                tie_dependent=sum(x[lower] == "0" and x[upper] != "0" for x in results),
                zero_for_all=sum(x[upper] == "0" for x in results),
                largest_min=max((x[lower] for x in results), key=D),
                largest_max=max((x[upper] for x in results), key=D),
            )
        summary[method] = counts
    return summary


def evaluate():
    data = cases()
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"
    assert sha256(canonical.encode("ascii")).hexdigest() == INPUT_DIGEST
    assert len(data) == len({row["id"] for row in data}) == 211
    with localcontext() as ctx:
        ctx.prec = PRECISION
        rows = [compare(x) for x in data]
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"]].append(row)
        if row["family"] == "broad":
            n, h = row["n"], row["h"]
            groups["affine" if min(n, h - 1) <= 1 else "curvature_possible"].append(row)
            groups[f"n{n}-h{h}"].append(row)
    assert [len(groups[s]) for s in ("broad", "stress", "affine", "curvature_possible")] == [192, 19, 96, 96]
    return {
        "input_sha256": INPUT_DIGEST,
        "decimal_precision": PRECISION,
        "dyadic_root_bits": ROOT_BITS,
        "continuous_tie_tolerance": str(TOL),
        "summary": {k: summarize(v) for k, v in groups.items()},
        "rows": rows,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
