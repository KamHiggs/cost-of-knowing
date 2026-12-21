"""Finite witnesses. Limits and quantifiers are proved in the note."""
from fractions import Fraction as F
from math import prod
import unittest

from algebra import Value
from bounds import bound, phi
from plans import Game, ONE, ZERO, all_plans, subset_plans
from solver import grid, score


def screen(m, p, spare=0, extra=0):
    """Degree m under the Z screens construction, plus optional padding."""
    q = 1-p
    lam = (p*q)**2 / (100*m*m)
    z = (1-lam)**(m-1)
    t = (lam**2, q/(1+lam**2)) + (1-lam,)*(m-1)
    c = ((1+5*lam**2)/z, (p+5*lam**2)/z) + tuple(
        (1+F(i, m))*lam**2 for i in range(1, m))
    loss = 1/q + lam**2
    t += (F(1, 2),)*extra
    c += ((loss+3)/(q*prod(t)),)*extra
    return Game(t, c, lam**2, p, ZERO, (1+lam**2)/(q*z),
                loss/prod(t), m+1+spare)


def full(m, p):
    eps = F(1, 10**6)
    b = 2**m/(1-p)
    c = tuple(eps*(1+i)/(2*p) for i in range(1, m)) + (2**(m-1)*(1+eps),)
    return Game((F(1, 2),)*m, c, eps, p, ZERO, b, 2*b, m+1)


class ThresholdTests(unittest.TestCase):
    def test_thresholds(self):
        for m in range(2, 18):
            for n, cutoff in [(m+1, F(1, m)), (m, F(3, 4) if m == 2 else F(1, m-1))]:
                self.assertEqual(bound(n, m+1, cutoff), Value(ZERO))
                self.assertGreater(bound(n, m+1, cutoff+F(1, 10000)), Value(ZERO))
        self.assertEqual(bound(2, 3, F(3, 5)), Value(ZERO))
        self.assertEqual(bound(3, 3, F(3, 5)), Value(F(1, 60)))

    def confirm(self, game):
        n, p = len(game.t), game.p
        limit = bound(n, game.h, p)
        units = (1-p)*prod(game.t)*(game.H-game.B)
        cap = Value(limit.base*units, limit.rad*units**limit.n, limit.n)
        compact = subset_plans(game)
        edges = grid(compact, (ZERO, ONE))
        exact, _ = score(compact, ZERO, ONE)
        endpoint = min(edges, key=edges.get)
        if n <= 4:
            full_edges = grid(list(all_plans(game)), (ZERO, ONE))
            self.assertEqual([t for t in full_edges if full_edges[t] == min(full_edges.values())],
                             [endpoint])
        best = min(v.gap for v in exact.values())
        for t, e in edges.items():
            self.assertLessEqual(exact[t].gap, cap.shifted(e))
        # For these samples the affine optimum is rational.
        self.assertEqual(best.rad, 0)
        self.assertGreaterEqual(exact[endpoint].gap, cap.shifted(best.base-units/1000))

    def test_limits(self):
        for m in range(2, 8):
            for p in (F(1, 5), F(2, 5), F(1, 2), F(3, 5), F(4, 5), F(99, 100)):
                self.confirm(screen(m, p))
                if phi(m, ONE).shifted(p-1) > phi(m-1, p):
                    self.confirm(full(m, p))
                elif m > 2:
                    self.confirm(screen(m-1, p, spare=1))
        for m in range(2, 6):
            for p in (F(2, 5), F(4, 5)):
                self.confirm(screen(m, p, extra=1))
