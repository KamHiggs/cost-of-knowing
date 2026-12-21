"""Deliberately change a valid receipt in memory. No files are modified."""
import json
from pathlib import Path
from copy import deepcopy
from check_mix import check, unique_object
from generate import cases


def reject(case, valid, **changes):
    altered = deepcopy(valid)
    altered.update(changes)
    try:
        check(case, altered)
    except AssertionError:
        return
    raise AssertionError(f"Undetected change: {changes}")


def main():
    path = Path(__file__).resolve().parents[1] / "data/mixes.json"
    data = json.loads(path.read_bytes(), object_pairs_hook=unique_object)
    job = next(c for c in cases() if c["id"] == "s-original")
    valid = next(r for r in data if r["id"] == job["id"])
    assert check(job, valid) == (0, True)
    reject(job, valid, mix={"Q,0,1": "1"})
    reject(job, valid, mix={"0,Q,1": "3/5", "Q,0,1": "2/5"})
    reject(job, valid, mix={"unknown": "1"})
    reject(job, valid, mix={"0,Q,1": "7/10", "Q,0,1": "2/10"})
    reject(job, valid, stress={"1/2": "1"})
    reject(job, valid, stress={"1/2": "1/2", "2/4": "1/2"})
    reject(job, valid, stress={"0": "1"})
    reject(job, valid, cuts=["1/4", "1/2"])
    reject(job, valid, cuts=["1/4", "1/2", "1/2", "3/4"])
    reject(job, valid, lower="4/5", upper="4/5")
    reject(job, valid, lower="1", upper="1")
    # Removing the interior cut leaves this certificate too weak to prove
    # the true upper bound. Failure here does not refute that bound.
    reject(job, valid, cuts=["1/4", "3/4"])
    print("Rejected 12 altered or insufficient private-draw certificates")


if __name__ == "__main__":
    main()
