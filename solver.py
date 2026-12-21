"""Continuous maximum regret for one unknown, fixed expiry probability.

Run 'python3 solver.py data/example.json'. Standard library only.
"""
import json
from fractions import Fraction as F
from pathlib import Path
import sys
from typing import NamedTuple

from algebra import Value, radical
from plans import Game, ZERO, ONE, number, subset_plans


class Peak(NamedTuple):
    gap: Value
    survival: Value
    rival: tuple


def pair(row, rival, lo, hi):
    """Maximize row - rival over survival, not expiry."""
    s = max((lo, hi), key=lambda u: row.at(u) - rival.at(u))
    edge = Peak(Value(row.at(s)-rival.at(s)), Value(s), rival.plan)
    # Write the variable part as v*s**k - w*s**j with j >= k.
    # A pair of discarded rescue plans can have negative exposures.
    j, k, w, v = row.j, rival.j, row.w, rival.w
    if k > j:
        j, k, w, v = k, j, -v, -w
    if not (j > k > 0 and w > 0 and v > 0):
        return edge
    d = j - k
    ratio = F(k * v, j * w)
    if not lo**d < ratio < hi**d:
        return edge
    # s^d = ratio. At the peak, w*s^j = (k/j)*v*s^k.
    gain = F(v * d, j)
    return Peak(radical(row.a-rival.a, gain**d * ratio**k, d),
                radical(ZERO, ratio, d), rival.plan)


def exhaustive(rows, lo, hi):
    """Every canonical candidate versus all useful rivals, including constants."""
    rivals = [r for r in rows if r.w >= 0]
    return {r.plan: max((pair(r, v, lo, hi) for v in rivals),
                        key=lambda p: p.gap) for r in rows}


def _row_maxima(rows, cols, evaluate, accept):
    """SMAWK search for leftmost maxima. Indices distinguish equal columns."""
    def maxima(rr, cc):
        if not rr:
            return {}
        keep = []
        for c in cc:
            while keep:
                r = rows[rr[len(keep)-1]]
                if evaluate(r, cols[c]).gap <= evaluate(r, cols[keep[-1]]).gap:
                    break
                keep.pop()
            if len(keep) < len(rr):
                keep.append(c)
        answer = maxima(rr[1::2], keep)
        pos = {c: i for i, c in enumerate(keep)}
        left = 0
        for i in range(0, len(rr), 2):
            right = pos[answer[rr[i+1]]] if i+1 < len(rr) else len(keep)-1
            r = rows[rr[i]]
            answer[rr[i]] = max(keep[left:right+1], key=lambda j: evaluate(r, cols[j]).gap)
            left = right
        return answer

    for i, j in maxima(range(len(rows)), range(len(cols))).items():
        accept(rows[i], evaluate(rows[i], cols[j]))


def certified_choice(rows, lo, hi):
    """Get an exact recommendation cheaply when an affine endpoint winner exists."""
    lower = grid(rows, (lo, hi))
    floor = min(lower.values())
    for row in rows:
        if lower[row.plan] == floor and (row.j <= 1 or row.w == 0):
            s = max((lo, hi), key=lambda x: row.at(x) - min(r.at(x) for r in rows))
            rival = min(rows, key=lambda r: r.at(s))
            return row.plan, Peak(Value(floor), Value(s), rival.plan), 0, "affine"
    scores, calls = score(rows, lo, hi)
    winner = min(scores, key=lambda t: scores[t].gap)
    return winner, scores[winner], calls, "continuous"


def score(rows, lo, hi):
    """All regrets via two endpoint oracles and ordered interior checks.

    Rows must include the cheapest constant and all nondominated curves.
    Returns one maximizing witness per input plan and the number of calls
    to pair() after the endpoint pass.
    """
    result = {}
    probes = 0

    def accept(row, peak):
        if row.plan not in result or peak.gap > result[row.plan].gap:
            result[row.plan] = peak

    def evaluate(row, rival):
        nonlocal probes
        probes += 1
        return pair(row, rival, lo, hi)

    for s in (lo, hi):
        best = min(rows, key=lambda r: r.at(s))
        value = best.at(s)
        for r in rows:
            accept(r, Peak(Value(r.at(s)-value), Value(s), best.plan))

    groups = {}
    for r in rows:
        if r.w > 0 and r.j > 0:
            groups.setdefault(r.j, []).append(r)
    for group in groups.values():
        group.sort(key=lambda r: r.w)
    if lo < hi:
        for j, run in groups.items():
            for k, others in groups.items():
                if j > k:
                    _row_maxima(run, others[::-1], evaluate, accept)
    return result, probes


def grid(rows, survival):
    """Worst regret on a finite grid. Keep ties."""
    rows, survival = list(rows), list(survival)
    if not rows or not survival:
        raise ValueError("A grid requires plans and at least one survival value")
    out = dict.fromkeys((r.plan for r in rows), ZERO)
    for s in survival:
        costs = [r.at(s) for r in rows]
        best = min(costs)
        for row, c in zip(rows, costs):
            out[row.plan] = max(out[row.plan], c - best)
    return out


def solve(item):
    if type(item) is not dict or set(item) != {"game", "lo", "hi"}:
        raise ValueError("Expected game, lo and hi")
    game = Game.parse(item["game"])
    lo, hi = ONE - number(item["hi"]), ONE - number(item["lo"])
    if not ZERO <= lo <= hi <= ONE:
        raise ValueError("Expected 0 <= lo <= hi <= 1 for expiry")
    rows = subset_plans(game)
    winner, peak, calls, method = certified_choice(rows, lo, hi)
    return {
        "method": method,
        "plan": winner,
        "worst_regret": str(peak.gap),
        "worst_survival": str(peak.survival),
        "rival_at_witness": peak.rival,
        "retained_curves": len(rows),
        "pair_calls_after_endpoints": calls,
    }


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("Duplicate key")
    return obj


def read(path):
    with Path(path).open("rb") as f:
        data = f.read(16385)
    if len(data) > 16384:
        raise ValueError("Job too large")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 solver.py data/example.json")
    try:
        print(json.dumps(solve(read(sys.argv[1])), indent=2))
    except (ArithmeticError, OSError, RecursionError, ValueError) as exc:
        sys.exit(f"No decision. {exc}")
