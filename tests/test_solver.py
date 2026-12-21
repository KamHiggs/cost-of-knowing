"""Regressions and cross-checks against direct world replay."""
import json
from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest

from algebra import Value, radical
from plans import Game, Curve, all_plans, subset_plans, ONE, ZERO
from solver import solve, pair, score, exhaustive, grid, certified_choice, unique
from certificates import trap, compromise
from reference import enumerate_values, full_best, worst_regret
from pilot import MENUS, solve_menu

DATA = Path(__file__).resolve().parents[1]/"data"


class SolverTests(unittest.TestCase):
    def test_certificates(self):
        trap()
        compromise()

    def test_negative_exposures(self):
        # Neither backup is useful, but pair() should still maximize their difference.
        g = Game((F(1, 2),)*3, (ONE,)*3, ONE, F(1, 2), ZERO, F(12), F(16), 3)
        rows = {c.plan: c for c in all_plans(g)}
        a = rows[0, "?", 1, "rescue"]
        b = rows["?", 0, 1, "rescue"]
        peak = pair(a, b, ZERO, ONE)
        self.assertEqual(peak.gap, Value(F(1, 8)))
        self.assertEqual(peak.survival, Value(F(1, 2)))
        self.assertEqual(pair(b, a, ZERO, ONE).gap, Value(ZERO))

    def test_lead_example(self):
        item = json.loads((DATA/"compromise.json").read_text())
        original = next(c for c in json.loads((DATA/"cases.json").read_text())
                        if c["id"] == "b-4-4-1-1")
        self.assertEqual(item, {k: original[k] for k in ("game", "lo", "hi")})
        answer = solve(item)
        self.assertEqual(answer["plan"], (1, "?", 0, "rescue"))
        self.assertEqual(answer["worst_regret"], "43/64")

    def test_example(self):
        item = json.loads((DATA/"example.json").read_text())
        answer = solve(item)
        self.assertEqual(answer["plan"], (0, "?", 1, "rescue"))
        self.assertEqual(answer["worst_regret"], "6/5")
        item["game"]["h"] = 0
        self.assertEqual(solve(item)["plan"], ("book",))

    def test_radicals(self):
        self.assertEqual(radical(F(1), F(1, 81), 4), Value(F(4, 3)))
        self.assertEqual(radical(ZERO, 2, 2), radical(ZERO, 8, 6))
        x = radical(ZERO, 2, 2)
        self.assertLess(x, x.shifted(F(1, 10**80)))
        self.assertRaises(ArithmeticError, x.__lt__, x.shifted(F(1, 2**6500)))
        self.assertEqual(pair(Curve((1,), 0, 3, 2), Curve((0,), 0, 1, 1),
                              ZERO, ONE).survival, Value(F(1, 6)))

    def test_bad_inputs(self):
        self.assertRaises(ValueError, grid, [], [])
        self.assertRaises(ValueError, json.loads, '{"lo":"0","lo":"1"}', object_pairs_hook=unique)
        item = json.loads((DATA/"example.json").read_text())
        for bad in ("1e90000", "-1", "1/0", True, "1/01", "0.75", ["1"]):
            self.assertRaises(ValueError, solve, dict(item, hi=bad))
        self.assertRaises(ValueError, solve, dict(item, game=dict(item["game"], h=True)))

    def test_menus(self):
        others = json.loads((DATA/"menu_key.json").read_text())
        self.assertEqual(len(others), len(MENUS))
        for x, y in zip(MENUS, others):
            values = solve_menu(x)
            self.assertEqual(min(values, key=values.get), y["winner"])
            for name, v in values.items():
                self.assertLess(abs(v.interval()[0]-F(y["plans"][name]["regret"])), F(1, 10**13))

    def test_complete_worlds(self):
        rng = Random(13207)
        for k in range(18):
            n = 1+k%3
            job = dict(t=[str(F(rng.randrange(5), 4)) for _ in range(n)],
                       c=[str(rng.randrange(7)) for _ in range(n)],
                       R="1", p=str(F(rng.randrange(5), 4)), B="7", H="150",
                       d=str(rng.randrange(2)), h=(k//3) % (n+2))
            g = Game.parse(job)
            rows = list(all_plans(g))
            for s in (ZERO, F(3, 7), ONE):
                prices = {x.plan: x.at(s) for x in rows}
                self.assertEqual(prices, enumerate_values(job, 1-s))
                self.assertEqual(min(prices.values()), full_best(job, 1-s))
            fast, _ = score(rows, ZERO, ONE)
            slow = exhaustive(rows, ZERO, ONE)
            other = worst_regret(job, ZERO, ONE)
            for plan, cost in fast.items():
                self.assertEqual(cost.gap, slow[plan].gap)
                self.assertLess(abs(cost.gap.interval(110)[0] - F(other[plan][0])), F(1, 10**20))
            _, best, _, _ = certified_choice(subset_plans(g), ZERO, ONE)
            self.assertEqual(best.gap, min(v.gap for v in fast.values()))
