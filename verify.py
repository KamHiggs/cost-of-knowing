"""One offline command. Standard library. No credentials or services."""
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys

ROOT = Path(__file__).resolve().parent


def call(script, *args, folder="", expect=None):
    cwd = ROOT / folder
    data = run([sys.executable, "-BS", script, *args], cwd=cwd,
               stdout=-1 if expect else None, check=True, encoding="utf-8")
    if expect:
        match = (cwd / expect).read_text(encoding="utf-8")
        if data.stdout != match:
            raise ValueError(f"{script} differs from {expect}")
        print("Reproduced", expect, flush=True)


def main(full):
    if not __debug__:
        raise RuntimeError("Optimized Python disables checks. Use python3 -BS verify.py")
    for row in (ROOT/"CHECKSUMS.sha256").read_text().splitlines():
        digest, name = row.split("  ", 1)
        path = (ROOT/name).resolve()
        if ROOT not in path.parents or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed or missing file: {name}")
    if (ROOT/"generate.py").read_bytes() != (ROOT/"audit/generate.py").read_bytes():
        raise ValueError("Reference generator mismatch")
    call("generate.py", expect="data/cases.json")
    call("score_menus.py", folder="data", expect="menu_key.json")
    call("-m", "unittest", "discover")
    call("certificates.py")
    call("witness.py", folder="audit")
    call("mixture.py", folder="audit")
    call("benchmark.py", expect="data/results.json")
    call("private_mix.py", expect="data/mixes.json")
    call("check_mix.py", folder="audit")
    call("reject_changes.py", folder="audit")
    call("pilot.py", expect="data/pilot-results.json")
    if full:
        call("reference.py", folder="audit", expect="reference.json")
        call("tests/redteam.py")
    print("PASS. Frozen synthetic evidence replayed offline. No model was called.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--full", action="store_true", help="regenerate the audit and run additional tests")
    main(ap.parse_args().full)
