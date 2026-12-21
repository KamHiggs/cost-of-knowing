"""Write the frozen synthetic menu set once. No scoring in this script."""

import hashlib
import json
from pathlib import Path
from random import Random

SEED = 20261220
RAW = [
    ("1/5", "4/5", [(42, 0, 0), (60, 30, 1)]),
    ("1/10", "9/10", [(46, 0, 0), (62, 50, 2)]),
    ("0", "1", [(36, 0, 0), (43, 18, 1), (68, 60, 3)]),
    ("1/4", "3/4", [(40, 0, 0), (48, 30, 3)]),
    ("1/10", "9/10", [(120, 80, 1), (118, 100, 2)]),
    ("1/5", "4/5", [(145, 120, 1), (115, 100, 2)]),
    ("0", "3/4", [(130, 60, 1), (123, 100, 3)]),
    ("1/8", "7/8", [(84, 54, 2), (80, 60, 3)]),
    ("1/10", "33/40", [(110, 20, 1), (113, 60, 2), (118, 100, 3)]),
    ("1/4", "19/20", [(70, 0, 0), (90, 60, 1), (84, 80, 3)]),
    ("1/5", "1", [(54, 0, 0), (110, 90, 2), (112, 96, 3)]),
    ("0", "4/5", [(118, 44, 1), (126, 80, 2), (115, 70, 3)]),
]


def frozen_bytes():
    rng = Random(SEED)
    rows = list(RAW)
    rng.shuffle(rows)
    result = []
    for i, (lo, hi, curves) in enumerate(rows, 1):
        curves = list(curves)
        rng.shuffle(curves)
        plans = {label: [str(offset), str(weight), exponent]
                 for label, (offset, weight, exponent) in zip("ABC", curves)}
        result.append(dict(id=f"M{i:02d}", lo=lo, hi=hi, plans=plans))
    return (json.dumps(result, indent=2) + "\n").encode("utf-8")


if __name__ == "__main__":
    payload = frozen_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    with Path("menus.json").open("xb") as f:
        f.write(payload)
    with Path("menus.sha256").open("x", encoding="ascii") as f:
        f.write(f"{digest}  menus.json\n")
    print(digest)
