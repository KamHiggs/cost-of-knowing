"""Frozen synthetic cases for the one-pass AND risk benchmark.

Python 3.9+, standard library only. This module does not import a solver or
inspect prior results. Running the file prints the cases as canonical JSON.
"""
from fractions import Fraction as F
from hashlib import sha256
import json

INTERVALS = (("0", "1/10"), ("0", "1/2"), ("1/8", "4/5"), ("0", "1"))
T = ("1/4", "1/2", "2/3", "3/4", "4/5", "9/10", "19/20")
C = ("1", "2", "4", "8", "16", "32", "64", "128")
R = ("5", "10", "20", "40", "80", "160")
P = ("1/4", "1/2", "3/4", "9/10", "19/20")
D = ("0", "1", "5", "20")
B = ("50", "100", "200", "400", "600", "800", "950")


def _pick(case_id, field, options):
    key = f"orbitless-v1|{case_id}|{field}".encode("ascii")
    index = int.from_bytes(sha256(key).digest(), "big") % len(options)
    return options[index]


def _broad():
    for n in range(1, 5):
        for h in (n - 1, n, n + 1):
            for interval, (lo, hi) in enumerate(INTERVALS, 1):
                for rep in range(1, 5):
                    key = f"b-{n}-{h}-{interval}-{rep}"
                    game = {
                        "t": [_pick(key, f"t{i}", T) for i in range(n)],
                        "c": [_pick(key, f"c{i}", C) for i in range(n)],
                        "R": _pick(key, "R", R),
                        "p": _pick(key, "p", P),
                        "d": _pick(key, "d", D),
                        "B": _pick(key, "B", B),
                        "H": "1000",
                        "h": h,
                    }
                    yield dict(id=key, family="broad", game=game, lo=lo, hi=hi)


def _stress_row(key, lo, hi, price):
    game = {
        "t": ["4/5", "4/5"],
        "c": [str(price), "70"],
        "R": "10",
        "p": "19/20",
        "d": "0",
        "B": "10000",
        "H": "12000",
        "h": 3,
    }
    return dict(id=key, family="stress", game=game, lo=str(lo), hi=str(hi))


def _f(e):
    return e * (1 - e)


def _stress():
    yield _stress_row("s-original", F(1, 4), F(3, 4), 16)
    for i, (lo, hi) in enumerate(((F(1, 4), F(2, 3)), (F(3, 8), F(7, 10))), 1):
        # These are analytic thresholds from the pre-existing two-plan
        # example. No plan search, filtering, or observed result is involved.
        m = min(_f(lo), _f(hi))
        thresholds = []
        for k in (2, 5, 17):
            peak = max(_f(lo + j * (hi - lo) / (k - 1)) for j in range(k))
            thresholds.append((m + peak) / 2)
        thresholds.append((m + F(1, 4)) / 2)
        levels = [thresholds[0] - F(1, 256)]
        for a, b in zip(thresholds, thresholds[1:]):
            levels.extend((a, (a + b) / 2))
        levels.extend((thresholds[-1], thresholds[-1] + F(1, 256)))
        for j, a in enumerate(levels, 1):
            yield _stress_row(f"s-{i}-{j}", lo, hi, (40 + 1280 * a) / 19)


def cases():
    """Return 192 broad rows followed by 19 analytically constructed rows."""
    return [*_broad(), *_stress()]


if __name__ == "__main__":
    print(json.dumps(cases(), sort_keys=True, separators=(",", ":")))
