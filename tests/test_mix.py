"""Check the follow-up, including a tie beyond the original 211 jobs."""
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import unittest

from plans import Game, ZERO, ONE, all_plans
from private_mix import bernstein, record, certify
from solver import solve

DATA = Path(__file__).resolve().parents[1]/"data"


class MixTests(unittest.TestCase):
    def test_known_cases(self):
        rows = {r["id"]: r for r in json.loads((DATA/"mixes.json").read_bytes())}
        self.assertEqual(rows["b-4-4-1-1"]["mix"], {"1,U": "625/1197", "1,Q,2,0": "572/1197"})
        self.assertEqual(rows["s-original"]["mix"], {"Q,0,1": "3/10", "0,Q,1": "7/10"})
        self.assertTrue(all(r["lower"] == r["upper"] for r in rows.values()))
        for tag, wins, ties in [("b-", 26, 166), ("s-", 19, 0)]:
            jobs = [r for k, r in rows.items() if k.startswith(tag)]
            self.assertEqual(sum(r["upper"] != "0" and len(r["mix"]) == 2 for r in jobs), wins)
            self.assertEqual(sum(r["upper"] == "0" for r in jobs), ties)

    def test_tie_at_positive_regret(self):
        job = json.loads((DATA/"positive-tie.json").read_bytes())
        self.assertEqual(solve(job)["worst_regret"], "3/5")
        self.assertEqual(record(dict(job, id="extra"))["upper"], "3/5")
        rows = list(all_plans(Game.parse(job["game"])))
        self.assertEqual(len(rows), 11)
        self.assertTrue(all(r.j <= 1 for r in rows))
        # A uniform draw over the two extremes certifies the lower bound.
        best = {s: min(r.at(s) for r in rows) for s in [ZERO, ONE]}
        self.assertEqual(best, {ZERO: 9, ONE: 7})
        gaps = {r.plan: [r.at(s)-best[s] for s in best] for r in rows}
        plan = ("?", 0, "rescue")
        self.assertEqual(gaps[plan], [F(3, 5)]*2)
        self.assertTrue(all(sum(g)/2 >= 1 for k, g in gaps.items() if k != plan))
        self.assertEqual(certify(rows, ZERO, ONE)[-2:], (F(3, 5),)*2)

    def test_coefficients(self):
        a, b = F(2, 7), F(7, 8)
        for d in range(6):
            poly = [F((-1)**k, k+1) for k in range(d+1)]
            beta = bernstein(poly, a, b)
            for i in range(10):
                x = F(i, 9)
                s = a+(b-a)*x
                y = sum(c*s**j for j, c in enumerate(poly))
                self.assertEqual(y, sum(c*comb(d, j)*x**j*(1-x)**(d-j)
                                        for j, c in enumerate(beta)))
                self.assertTrue(min(beta) <= y <= max(beta))
