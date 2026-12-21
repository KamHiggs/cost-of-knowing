"""Post-score check for the sole broad midpoint miss. Fractions only.

Reuses hidden-world plan prices from reference.py, not its continuous solver.
See RESULTS.md for the argument extending the endpoint bound to the interval.
"""
from fractions import Fraction as F

from generate import cases
from reference import curves

CASE = "b-4-4-1-1"
W, U, A = "1,Q,0", "1,U", "1,Q,2,0"


def check():
    case = next(x for x in cases() if x["id"] == CASE)
    assert (case["lo"], case["hi"]) == ("0", "1/10")
    scale, groups = curves(case["game"])
    prices = {label: (F(a, scale), F(b, scale), k)
              for (a, b, k), labels in groups.items() for label in labels}
    assert len(prices) == 207
    assert prices[W] == (F(893, 32), -F(305, 32), 1)
    assert prices[U] == (F(597, 32), 0, 0)
    assert prices[A] == (F(4417, 160), -F(315, 32), 2)

    def regrets(e, expected):
        costs = {name: a + b * (1 - e) ** k for name, (a, b, k) in prices.items()}
        best = min(costs.values())
        assert [name for name, cost in costs.items() if cost == best] == [expected]
        return {name: cost - best for name, cost in costs.items()}

    start = regrets(F(0), A)
    regrets(F(1, 20), U)
    end = regrets(F(1, 10), U)
    worst = {name: max(start[name], end[name]) for name in prices}
    assert worst[W] == F(43, 64) < min(v for name, v in worst.items() if name != W)
    assert worst[U] == F(143, 160)
    assert worst[U] - worst[W] == F(71, 320)

    # For s below threshold W costs more than U. From threshold upwards
    # W-A = 3/10 + s*(315*s-305)/32 is strictly positive.
    threshold = (prices[W][0] - prices[U][0]) / -prices[W][1]
    assert threshold == F(296, 305)
    assert prices[W][0] - prices[A][0] == F(3, 10)
    assert 315 * threshold > 305
    print(f"{CASE}: {len(prices)} plans, unique endpoint winner {W} at {worst[W]}")
    print(f"Midpoint winner {U} has endpoint regret {worst[U]}, excess {worst[U]-worst[W]}")


if __name__ == "__main__":
    check()
