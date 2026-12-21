"""Synthetic oracle checks. Run python3 -B -m unittest -v in this folder."""

import unittest
from fractions import Fraction as F
from random import Random

from reference import enumerate_values, full_best, minimax, worst_regret


def one_fact(**changes):
    g = dict(t=["1/2"], c=["1"], R="2", p="1/2", d="1", B="1", H="10", h=2)
    return dict(g, **changes)


def interior(n):
    return dict(t=["1/2"] * n, c=["9/5"] * n, R="0", p="9/10", d="0",
                B="25", H=str(25 * 2**n), h=n+1)


class ReferenceTests(unittest.TestCase):
    def test_hand_replay(self):
        expected = {
            ("stop",): F(5), ("book",): F(9, 2),
            (0, "book"): F(9, 2), ("?", "rescue"): F(7, 2),
            ("?", 0, "rescue"): F(39, 8), (0, "?", "rescue"): F(11, 4),
        }
        for h in range(3):
            g = one_fact(h=h)
            feasible = {p: v for p, v in expected.items()
                        if sum(isinstance(x, int) or x == "?" for x in p) <= h}
            self.assertEqual(enumerate_values(g, F(1, 2)), feasible)
            self.assertEqual(full_best(g, F(1, 2)), min(feasible.values()))

    def test_kills_only_after_observation(self):
        g = dict(t=["1", "1"], c=["1", "2"], R="3", p="0", d="1",
                 B="4", H="20", h=3)
        costs = enumerate_values(g, F(1, 2))
        # The common cost is 7. Rescue costs another 4 when available,
        # otherwise harm costs 20 and no rescue fee is paid.
        self.assertEqual(costs[(0, 1, "?", "rescue")], 11)
        self.assertEqual(costs[(0, "?", 1, "rescue")], 19)
        self.assertEqual(costs[("?", 0, 1, "rescue")], 23)

    def test_unverified_coverage_and_false_answer(self):
        self.assertEqual(enumerate_values(one_fact(p="1"), 0)[("book",)], 2)
        g = one_fact(p="0", t=["0"])
        self.assertEqual(enumerate_values(g, 0)[("?", 0, "rescue")], 4)
        self.assertEqual(enumerate_values(g, 1)[(0, "book")], 1)
        self.assertEqual(full_best(g, 1), 0)

    def test_full_game_matches_library_on_small_inputs(self):
        rng = Random(843)
        for n in (1, 2, 3):
            for h in range(n + 2):
                for e in (F(0), F(1, 3), F(1)):
                    g = dict(t=[str(rng.randrange(5)) + "/4" for _ in range(n)],
                             c=[str(rng.randrange(7)) for _ in range(n)],
                             p=str(rng.randrange(6)) + "/5", R=str(rng.randrange(6)),
                             d=str(rng.randrange(4)), B=str(rng.randrange(40)),
                             H=str(rng.randrange(101)), h=h)
                    with self.subTest(game=g, e=e):
                        values = enumerate_values(g, e)
                        self.assertEqual(full_best(g, e), min(values.values()))

    def test_interior_quadratic_maximum(self):
        g = interior(2)
        plan, value, witness = minimax(g, 0, 1)
        self.assertIn(plan, (("?", 0, 1, "rescue"), ("?", 1, 0, "rescue")))
        self.assertLess(abs(F(value) - F(179, 600)), F(1, 10**25))
        self.assertLess(abs(F(witness) - F(2, 3)), F(1, 10**25))
        for e in (F(0), F(1)):
            endpoint = enumerate_values(g, e)[plan] - full_best(g, e)
            self.assertLess(endpoint, F(value))

    def test_interior_cubic_maximum(self):
        g = interior(3)
        scores = worst_regret(g, 0, 1)
        self.assertEqual(len(scores), 66)
        plan = ("?", 0, 1, 2, "rescue")
        value, witness = map(F, scores[plan])
        self.assertLess(abs((1 - witness)**2 - F(4, 21)), F(1, 10**25))
        replayed = enumerate_values(g, witness)[plan] - full_best(g, witness)
        self.assertLess(abs(value - replayed), F(1, 10**25))

    def test_singleton_interval(self):
        g, e = interior(2), F(3, 7)
        optimum = full_best(g, e)
        costs = enumerate_values(g, e)
        for plan, (value, witness) in worst_regret(g, e, e).items():
            self.assertLess(abs(F(value) - costs[plan] + optimum), F(1, 10**25))
            self.assertLess(abs(F(witness) - e), F(1, 10**25))


if __name__ == "__main__":
    unittest.main()
