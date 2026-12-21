"""Compare offset + positive rational root without floating-point tie breaks."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache, total_ordering


def _floor_root(a, n):
    if a < 2 or n == 1:
        return a
    lo, hi = 0, 1 << ((a.bit_length() + n - 1) // n)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid**n <= a:
            lo = mid
        else:
            hi = mid
    return lo


@lru_cache(maxsize=16384)
def _bounds(r, n, bits):
    scale = 1 << bits
    k = _floor_root((r.numerator << (bits * n)) // r.denominator, n)
    return F(k, scale), F(k + 1, scale)


@total_ordering
@dataclass(frozen=True, eq=False)
class Value:
    """A rational plus a nonnegative nth root. Use radical() to build surds."""
    base: F
    rad: F = F(0)
    n: int = 1

    def interval(self, bits=80):
        if not self.rad:
            return self.base, self.base
        lo, hi = _bounds(self.rad, self.n, bits)
        return self.base + lo, self.base + hi

    def shifted(self, delta):
        return Value(self.base + delta, self.rad, self.n)

    def _cmp(self, other):
        if self.base == other.base:
            a, b = self.rad ** other.n, other.rad ** self.n
            return (a > b) - (a < b)
        if not self.rad and not other.rad:
            return (self.base > other.base) - (self.base < other.base)
        for bits in (48, 96, 192, 384, 768, 1536, 3072, 6144):
            a, b = self.interval(bits)
            x, y = other.interval(bits)
            if a > y:
                return 1
            if b < x:
                return -1
        raise ArithmeticError("Unresolved comparison at 6144 bits")

    def __eq__(self, other):
        if not isinstance(other, Value):
            return NotImplemented
        return self._cmp(other) == 0

    def __lt__(self, other):
        if not isinstance(other, Value):
            return NotImplemented
        return self._cmp(other) < 0

    def __str__(self):
        if not self.rad:
            return str(self.base)
        return f"{self.base} + root({self.rad}, {self.n})"


def radical(offset, radicand, degree):
    """Normalize rational roots, including zero, before comparison."""
    r = F(radicand)
    if r < 0 or degree < 1:
        raise ValueError("Expected positive degree and nonnegative radicand")
    if degree == 1:
        return Value(offset + r)
    a, b = _floor_root(r.numerator, degree), _floor_root(r.denominator, degree)
    if a**degree == r.numerator and b**degree == r.denominator:
        return Value(offset + F(a, b))
    return Value(offset, r, degree)
