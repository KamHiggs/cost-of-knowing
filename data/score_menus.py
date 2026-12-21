"""Independent rational certificates and a human-readable key for menus.json.

From this folder run python3 -B score_menus.py > menu_key.json. Only the
Python standard library is used. All winner comparisons use rational bounds.
Printed regret and witness values are rounded to 15 decimal places.
"""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt
from pathlib import Path
import json


def check_and_read():
    data = Path("menus.json").read_bytes()
    if sha256(data).hexdigest() != Path("menus.sha256").read_text().split()[0]:
        raise ValueError("frozen menu digest mismatch")
    rows = json.loads(data)
    assert len(rows) == 12 and len({row["id"] for row in rows}) == len(rows)
    for row in rows:
        assert set(row) == {"id", "lo", "hi", "plans"}
        assert all(type(row[k]) is str for k in ("id", "lo", "hi"))
        assert 0 <= F(row["lo"]) < F(row["hi"]) <= 1
        assert list(row["plans"]) in (list("AB"), list("ABC"))
        for a, w, j in row["plans"].values():
            assert type(a) is type(w) is str and type(j) is int
            assert F(a) >= F(w) >= 0
            assert (j == 0 and not F(w)) or (j in (1, 2, 3) and F(w) > 0)
    return rows


def cost(curve, x):
    a, w, j = curve
    return a - w * x**j


def candidates(p, q, lo, hi):
    """Yield intervals enclosing endpoints and all interior stationary points."""
    yield lo, lo
    yield hi, hi
    (_, u, i), (_, v, j) = sorted((p, q), key=lambda c: c[2])
    if not i or i == j:
        return
    # At a positive stationary point s^(j-i) = i*u / (j*v).
    ratio = (i*u) / (j*v)
    if lo**(j-i) < ratio < hi**(j-i):
        if j-i == 1:
            yield ratio, ratio
        else:
            scale = 10**40
            floor = F(isqrt(ratio.numerator * scale**2 // ratio.denominator), scale)
            yield max(lo, floor), min(hi, floor + F(1, scale))


def upper_and_lower(curves, label, lo, hi):
    """Bound maximum regret by evaluating every pair at every candidate."""
    p = curves[label]
    entries = []
    for other, q in curves.items():
        # This bounds the slope magnitude of the cost difference on [0, 1].
        slope_bound = p[1]*p[2] + q[1]*q[2]
        for x, y in candidates(p, q, lo, hi):
            value = cost(p, x) - cost(q, x)
            entries.append((value, value + slope_bound*(y-x), x, other))
    lower, _, witness, rival = max(entries, key=lambda z: z[0])
    upper = max(entry[1] for entry in entries)
    assert upper - lower < F(1, 10**35)
    return lower, upper, witness, rival


def point_regrets(curves, s):
    costs = {label: cost(curve, s) for label, curve in curves.items()}
    best = min(costs.values())
    return {label: value - best for label, value in costs.items()}


def minimizers(values):
    return [label for label, value in values.items() if value == min(values.values())]


def printed(value):
    with localcontext() as ctx:
        ctx.prec = 60
        s = format(Decimal(value.numerator) / Decimal(value.denominator), ".15f")
    return s.rstrip("0").rstrip(".")


def answer(row):
    curves = {k: (F(a), F(w), j) for k, (a, w, j) in row["plans"].items()}
    lo, hi = F(row["lo"]), F(row["hi"])
    bounds = {k: upper_and_lower(curves, k, lo, hi) for k in curves}
    winner = min(curves, key=lambda k: bounds[k][1])
    gap = min(bounds[k][0] for k in curves if k != winner) - bounds[winner][1]
    assert gap > 0, f"uncertified winner in {row['id']}"

    # A strict pointwise win is a simple certificate of viability. This
    # grid finds examples only and plays no role in minimax scoring.
    examples = {}
    for i in range(257):
        x = lo + (hi - lo)*i/256
        labels = minimizers(point_regrets(curves, x))
        if len(labels) == 1:
            examples.setdefault(labels[0], str(x))
    assert set(examples) == set(curves), f"check viability in {row['id']}"
    left, right = point_regrets(curves, lo), point_regrets(curves, hi)
    endpoints = {k: max(left[k], right[k]) for k in curves}
    return dict(id=row["id"], winner=winner, worst_regret=printed(bounds[winner][0]),
                margin=printed(gap),
                plans={k: dict(regret=printed(a), witness_s=printed(x), against=r,
                               strictly_cheapest_at=examples[k])
                       for k, (a, b, x, r) in bounds.items()},
                endpoint_only=minimizers(endpoints),
                midpoint_only=minimizers(point_regrets(curves, (lo + hi) / 2)))


if __name__ == "__main__":
    print(json.dumps([answer(row) for row in check_and_read()], indent=2))
