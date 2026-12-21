"""Verify hidden-plan certificates for the frozen benchmark. Run python3 -BS check_mix.py."""
from fractions import Fraction as F
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re

from generate import cases
from reference import curves

if not __debug__:
    raise RuntimeError("Run with assertions enabled (no -O).")


def unique_object(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs), "duplicate JSON key"
    return obj


def rational(s):
    assert isinstance(s, str) and re.fullmatch(r"[0-9]+(?:/[0-9]+)?", s), s
    return F(s)


def distribution(obj, parse_key):
    assert isinstance(obj, dict) and obj
    weights = {parse_key(k): rational(v) for k, v in obj.items()}
    assert len(weights) == len(obj) and min(weights.values()) > 0
    assert sum(weights.values()) == 1
    return weights


def coefficients(a, b, n):
    """Row j maps s^k to [t^j](a+b*t)^k (1+t)^(n-k), divided by C(n,j)."""
    for j in range(n + 1):
        yield [sum(comb(k, i) * comb(n-k, j-i) * a**(k-i) * b**i
                   for i in range(max(0, j+k-n), min(k, j)+1)) / comb(n, j)
               for k in range(n + 1)]


def check(case, row):
    key = case["id"]
    assert set(row) == {"id", "mix", "stress", "cuts", "lower", "upper"}
    assert row["id"] == key
    lo, hi = 1 - F(case["hi"]), 1 - F(case["lo"])  # survival
    lower, upper = rational(row["lower"]), rational(row["upper"])
    assert 0 <= lower <= upper, key
    mix = distribution(row["mix"], str)
    stress = distribution(row["stress"], rational)
    assert lo <= min(stress) <= max(stress) <= hi, key
    assert isinstance(row["cuts"], list)
    cuts = list(map(rational, row["cuts"]))
    assert len(cuts) >= 2 and cuts == sorted(set(cuts)), key
    assert (cuts[0], cuts[-1]) == (lo, hi), key

    scale, groups = curves(case["game"])
    plans = {label: shape for shape, labels in groups.items() for label in labels}
    assert mix.keys() <= plans.keys(), key
    n = max(k for _, _, k in groups)

    def prices(powers):
        # powers[0] = 1 for both evaluation at a point and normalized coefficients.
        return {(a, b, k): (a + b * powers[k]) / scale for a, b, k in groups}

    def regret(s):
        values = prices([s**k for k in range(n + 1)])
        oracle = min(values.values())
        return {p: v - oracle for p, v in values.items()}

    # Identical curves have identical regrets. Any mixture inherits this bound.
    average = dict.fromkeys(groups, F(0))
    for s, w in stress.items():
        for p, v in regret(s).items():
            average[p] += w * v
    assert min(average.values()) >= lower, (key, "lower")

    # s=(a+b*t)/(1+t), t>=0. Check every coefficient of every rival's
    # cleared slack. The final coefficient covers the right endpoint.
    for a, b in zip(cuts, cuts[1:]):
        for j, powers in enumerate(coefficients(a, b, n)):
            values = prices(powers)
            expected = sum(w * values[plans[p]] for p, w in mix.items())
            assert upper - expected + min(values.values()) >= 0, (key, a, b, j)

    # At upper=0 every positively weighted plan has zero regret everywhere.
    if upper:
        remaining = set(groups)
        for s in cuts:
            remaining.difference_update(p for p, v in regret(s).items() if v > upper)
        assert not remaining, (key, "unresolved pure plan", groups[next(iter(remaining))])
    return upper - lower, bool(upper)


def main():
    suite = cases()
    canonical = json.dumps(suite, sort_keys=True, separators=(",", ":")) + "\n"
    assert sha256(canonical.encode("ascii")).hexdigest() == (
        "d5d9c16cf6b194fd4498fa4162b80beb0168dc9a0a22c0fa4cf3e205ff7e3fbf")
    path = Path(__file__).resolve().parents[1] / "data" / "mixes.json"
    rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    assert isinstance(rows, list) and all(isinstance(r, dict) for r in rows)
    by_id = {r["id"]: r for r in rows}
    assert len(suite) == len(rows) == len(by_id) == 211
    assert by_id.keys() == {c["id"] for c in suite}
    gaps, wins = {}, 0
    for case in suite:
        key = case["id"]
        gap, win = check(case, by_id[key])
        wins += win
        if gap:
            gaps[key] = str(gap)
    print(json.dumps(dict(cases=len(rows), strict_wins=wins, zero_ties=len(rows)-wins,
                          exact=len(rows)-len(gaps), positive_gaps=gaps), indent=2))


if __name__ == "__main__":
    main()
