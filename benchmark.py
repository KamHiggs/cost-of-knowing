"""Replay all fixed games and compare two independently written programs."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

from plans import Game, ONE, all_plans, subset_plans
from solver import Value, grid, score, certified_choice
from generate import cases

ROOT = Path(__file__).resolve().parent
TOL = F(1, 10**20)


def label(plan):
    codes = {"book": "U", "stop": "S", "?": "Q"}
    return ",".join(codes.get(t, str(t)) for t in plan if t != "rescue")


def check_number(value, text):
    lo, hi = value.interval(120)
    target = F(text)
    assert max(abs(lo-target), abs(hi-target)) < TOL


def check_case(case, audit):
    assert case["id"] == audit["id"]
    game = Game.parse(case["game"])
    a, b = ONE-F(case["hi"]), ONE-F(case["lo"])
    full = list(all_plans(game))
    assert len(full) == audit["plans"]
    exact, _ = score(full, a, b)
    optimum = min(p.gap for p in exact.values())
    choices = {label(t) for t, p in exact.items() if p.gap == optimum}
    check_number(optimum, audit["continuous"]["value"])
    assert choices == {u["plan"] for u in audit["continuous"]["winners"]}
    compact = subset_plans(game)
    smaller, _ = score(compact, a, b)
    assert min(u.gap for u in smaller.values()) == optimum
    assert all(p.gap == exact[t].gap for t, p in smaller.items())

    winner, peak, _, _ = certified_choice(compact, a, b)
    assert peak.gap == optimum and label(winner) in choices
    summary = Counter(positive=int(optimum > Value(F(0))), plans=len(full),
                      cases=1, multiple=int(len(choices) > 1))
    for name, size in [("midpoint", 1), ("endpoints", 2), ("grid5", 5), ("grid17", 17)]:
        points = [(a+b)/2] if size == 1 else [a+(b-a)*j/(size-1) for j in range(size)]
        approx = grid(full, points)
        value = min(approx.values())
        winners = [t for t in approx if approx[t] == value]
        ref = audit[name]
        assert value == F(ref["value"])
        assert {label(t) for t in winners} == {u["plan"] for u in ref["winners"]}
        gaps = [exact[t].gap for t in winners]
        best, worst = min(gaps), max(gaps)
        assert Value(value) <= optimum <= best
        summary[name+"_forced"] = int(best > optimum)
        summary[name+"_possible"] = int(worst > optimum)
        summary[name+"_under_all"] = int(best > Value(value))
        summary[name+"_under_any"] = int(worst > Value(value))
        for t in winners:
            peer = next(u for u in ref["winners"] if u["plan"] == label(t))
            check_number(exact[t].gap, peer["true_max"])
        if size == 2:
            # A cheap sufficient certificate. Lower bound from both endpoints,
            # matching upper bound from an affine candidate and concave oracle.
            linear = any(r.j <= 1 and r.plan in winners for r in full)
            if linear:
                assert optimum == Value(value)
            summary["affine_certificate"] = int(linear)
    return summary


def run():
    if not __debug__:
        raise RuntimeError("Use normal Python with checks enabled")
    suite = cases()
    assert len(suite) == 211
    assert json.loads((ROOT / "data/cases.json").read_bytes()) == suite
    reference = json.loads((ROOT / "audit/reference.json").read_bytes())
    assert len(suite) == len(reference["rows"])
    counts = {k: Counter() for k in ("broad", "stress", "affine", "curvature_possible")}
    for row, ref in zip(suite, reference["rows"]):
        metrics = check_case(row, ref)
        counts[row["family"]].update(metrics)
        if row["family"] == "broad":
            counts["affine" if ref["h"] <= 2 or ref["n"] == 1
                   else "curvature_possible"].update(metrics)
    return counts


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
