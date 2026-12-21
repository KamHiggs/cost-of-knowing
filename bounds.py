"""Threshold and supremum for the FULL survival interval only.

See docs/CLASSIFICATION.md. Arguments n and h count facts and ticks.
p is the primary success probability. The answer is normalized by
(1-p) * Pr(all true) * (H-B), under the proof's strict assumptions.
"""
import sys
from fractions import Fraction as F

from algebra import Value
from plans import Curve, ONE, ZERO, number
from solver import pair


def phi(k, p):
    """Maximum of s - (1-p) - p*s^k on [0,1]."""
    return pair(Curve((), p-1, p, k), Curve((), ZERO, ONE, 1), ZERO, ONE).gap


def bound(n, h, p):
    if not (1 <= n <= 100 and h >= 0 and 0 < p < 1):
        raise ValueError("Use 1..100 facts, nonnegative ticks and 0 < p < 1")
    m = min(n, max(0, h-1))
    if m <= 1:
        return Value(ZERO)
    if n > m:
        return phi(m, p)
    return max(phi(m-1, p), phi(m, ONE).shifted(p-1))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 bounds.py FACTS TICKS SUCCESS_FRACTION")
    try:
        answer = bound(int(sys.argv[1]), int(sys.argv[2]), number(sys.argv[3]))
        print("Full [0, 1] interval only. Normalized supremum:", answer)
        print("Endpoints guaranteed across these games:", answer == Value(ZERO))
    except (ValueError, ArithmeticError) as exc:
        sys.exit(str(exc))
