"""Finite lower and continuous upper bounds for two hidden-draw examples."""
from fractions import Fraction as F
from generate import cases
from algebra import Value
from plans import Game, ONE, all_plans
from solver import pair, grid, score


def game(case_id):
    item = next(c for c in cases() if c["id"] == case_id)
    return list(all_plans(Game.parse(item["game"])))


def mixture(rows, lo, hi, linear, curved, weight, stress, target):
    """weight on 'linear'. stress is a distribution on survival values.

    The first component must be constant here. A mixture then still has
    one nonconstant term. See the separate algebra for the quadratic
    versus linear example.
    """
    assert linear.j == 0
    mixed = curved._replace(a=weight*linear.a + (1-weight)*curved.a,
                            w=(1-weight)*curved.w)
    peaks = [pair(mixed, r, lo, hi).gap for r in rows]
    assert max(peaks) == Value(target)
    lower_bound(rows, stress, target)
    return mixed


def lower_bound(rows, stress, target):
    """Every pure plan pays at least target in expectation over stress.
    The same lower bound holds for any distribution over plans.
    """
    assert sum(stress.values()) == 1 and min(stress.values()) >= 0
    regret = {s: grid(rows, [s]) for s in stress}
    prices = {r.plan: sum(w * regret[s][r.plan] for s, w in stress.items())
              for r in rows}
    assert min(prices.values()) == target
    return {t for t, cost in prices.items() if cost == target}


def compromise():
    rows = game("b-4-4-1-1")
    assert len(rows) == 207
    a, b = F(9, 10), ONE
    lookup = {r.plan: r for r in rows}
    u = lookup[1, "book"]
    w = lookup[1, "?", 0, "rescue"]
    v = lookup[1, "?", 2, 0, "rescue"]
    edges = grid(rows, (a, b))
    assert min(edges.values()) == F(43, 64)
    assert [t for t in edges if edges[t] == min(edges.values())] == [w.plan]
    # A stronger check than finding a few points at which W loses.
    # Each omitted curve costs strictly more than U on the left AND
    # strictly more than A on the right. U and A can trade places earlier.
    for row in rows:
        if row not in (u, v):
            assert pair(u, row, a, F(19, 20)).gap < Value(F(0))
            assert pair(v, row, F(19, 20), b).gap < Value(F(0))
    scores, _ = score(rows, a, b)
    assert scores[w.plan].gap == Value(F(43, 64))
    assert scores[v.plan].gap == Value(F(125, 128))
    assert scores[u.plan].gap == Value(F(143, 160))
    fair = v._replace(a=(u.a+v.a)/2, w=v.w/2)
    peak = pair(fair, w, a, b)
    assert peak.gap == Value(-F(3239, 20160))
    assert peak.survival == Value(F(61, 63))
    assert max(pair(fair, r, a, b).gap for r in rows) == Value(F(125, 256))
    prob = F(625, 1197)
    target = F(17875, 38304)
    stress = {a: 1-prob, b: prob}
    mixture(rows, a, b, u, v, prob, stress, target)
    assert lower_bound(rows, stress, target) == {u.plan, v.plan}
    return "207 plans | deterministic 43/64 | fair mix 125/256 | optimal mix 17875/38304"


def trap():
    rows = game("s-original")
    assert len(rows) == 17
    a, b = F(1, 4), F(3, 4)
    lookup = {r.plan: r for r in rows}
    p = lookup["?", 0, 1, "rescue"]
    j = lookup[0, "?", 1, "rescue"]
    # Every other plan is costlier than P throughout the interval.
    assert all(pair(p, r, a, b).gap < Value(F(0)) for r in rows if r not in (p, j))
    ep = grid(rows, (a, b))
    assert [t for t in ep if ep[t] == 0] == [p.plan]
    loss_p = pair(p, j, a, b).gap
    loss_j = pair(j, p, a, b).gap
    assert loss_p == Value(F(14, 5)) and loss_j == Value(F(6, 5))
    # Against P the mixed gap is 7/10 times J's. Against J the
    # mixed gap is 3/10 times P's. Other rivals cannot raise it.
    target = F(21, 25)
    assert F(3, 10)*loss_p.base == F(7, 10)*loss_j.base == target
    assert lower_bound(rows, {b: F(7, 10), F(1, 2): F(3, 10)}, target) == {p.plan, j.plan}
    return "17 plans | endpoint pick P reports 0, actual worst 14/5 | exact pick J 6/5 | optimal mix 21/25"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    print(compromise())
    print(trap())
