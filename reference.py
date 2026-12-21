"""Small-game reference oracle. Standard library only, Python 3.9+.

Supply a dict with independent truth probabilities t, question prices c,
booking price R, success probability p, probe price d, available rescue
price B, uncovered all-true harm H, and integer tick limit h. Use exact
rational strings or Fractions for monetary values and probabilities.
Questions and the probe consume a tick. Booking, rescue and stop are instant.

enumerate_values prices the reduced plan library by direct world replay.
full_best solves the wider game by branching on each legal action and
observable result. Only input parsing and world generation are shared.
worst_regret and minimax use exact interpolation of replay results.

With n questions there are 2^(2n+1) worlds before dropping zero weights.
There are at most 1 + sum_{k=0}^n (k+2) * n!/(n-k)! canonical plans.
Replay takes O(worlds * plans * (n+1)) arithmetic steps. The wider search
is intentionally exhaustive, with up to O((n+1)^2 * n!) histories before
terminal actions. This is a test oracle for tiny cases. The continuous
regret check is restricted to 1..3 questions and compares all plan pairs.
"""

from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import permutations, product
from math import prod
from typing import NamedTuple


class _Game(NamedTuple):
    t: tuple
    c: tuple
    R: Fraction
    p: Fraction
    d: Fraction
    B: Fraction
    H: Fraction
    h: int


def _read(game):
    g = _Game(tuple(map(Fraction, game["t"])),
              tuple(map(Fraction, game["c"])),
              *(Fraction(game[k]) for k in ("R", "p", "d", "B", "H")),
              game["h"])
    if len(g.t) != len(g.c) or not g.t:
        raise ValueError("t and c must have the same positive length")
    if type(g.h) is not int or g.h < 0:
        raise ValueError("h must be a nonnegative integer")
    if any(not 0 <= x <= 1 for x in (*g.t, g.p)):
        raise ValueError("probabilities must lie in [0, 1]")
    if min(*g.c, g.R, g.d, g.B, g.H) < 0:
        raise ValueError("costs must be nonnegative")
    return g


class _World(NamedTuple):
    weight: Fraction
    truth: tuple
    success: bool
    kills: tuple


def _worlds(g, e):
    """One independent expiry coin per possible post-failure tick."""
    e = Fraction(e)
    if not 0 <= e <= 1:
        raise ValueError("expiry probability must lie in [0, 1]")
    n = len(g.t)
    chances = g.t + (g.p,) + (e,) * n
    for outcomes in product((False, True), repeat=len(chances)):
        weight = prod(q if x else 1 - q for x, q in zip(outcomes, chances))
        if weight:
            yield _World(weight, outcomes[:n], outcomes[n], outcomes[n+1:])


def _plans(n, h):
    yield ("stop",)
    for k in range(min(h, n) + 1):
        for order in permutations(range(n), k):
            yield order + ("book",)
            if k < h:
                for i in range(k + 1):
                    yield order[:i] + ("?",) + order[i:] + ("rescue",)


def _replay(g, plan, world):
    cost = Fraction(0)
    available = True
    probed = False
    coins = iter(world.kills)
    for step in plan:
        if step == "stop":
            break
        if step == "book":
            cost += g.R
            if world.success:
                return cost
            break
        if step == "?":
            cost += g.R + g.d
            if world.success:
                return cost
            probed = True
        elif step == "rescue":
            if available:
                return cost + g.B
            break
        else:
            cost += g.c[step]
            if probed and next(coins):
                available = False
            if not world.truth[step]:
                return cost
    return cost + (g.H if all(world.truth) else 0)


def enumerate_values(game, e):
    """Return {plan_tuple: Fraction(expected_cost)} for every canonical plan.

    Integers index questions from zero. '?' books and probes together.
    All subsequent steps are conditional on failure and all questions so
    far being true. ('book',) buys unverified cover. ('stop',) buys none.
    """
    g = _read(game)
    worlds = list(_worlds(g, e))
    return {plan: sum(w.weight * _replay(g, plan, w) for w in worlds)
            for plan in _plans(len(g.t), g.h)}


def full_best(game, e):
    """Minimum Fraction cost over the wider adaptive game at known e.

    Rows retain unconditional probability mass. The agent can observe only
    test results and a requested probe. In particular, neither an unprobed
    success nor an expiry coin can select a different continuation.
    """
    g = _read(game)

    def visit(rows, unasked, ticks, booking, elapsed):
        if not rows:
            return Fraction(0)
        mass = sum(w.weight for w in rows)

        # Stop is legal at every history, including before a probe.
        lost = sum((w.weight for w in rows
                    if all(w.truth) and (booking == "none" or not w.success)),
                   Fraction(0))
        choices = [lost * g.H]

        if booking == "none":
            # Purchase and observation are distinct actions here.
            choices.append(mass * g.R +
                           visit(rows, unasked, ticks, "pending", 0))
        if booking == "failed":
            # Attempting rescue ends play even if the option has expired.
            rescue = Fraction(0)
            for w in rows:
                if not any(w.kills[:elapsed]):
                    rescue += w.weight * g.B
                elif all(w.truth):
                    rescue += w.weight * g.H
            choices.append(rescue)

        if ticks:
            if booking == "pending":
                probe = mass * g.d
                for result, state in ((True, "covered"), (False, "failed")):
                    branch = [w for w in rows if w.success == result]
                    probe += visit(branch, unasked, ticks - 1, state, 0)
                choices.append(probe)
            for i in unasked:
                # A false answer ends play with no further cost.
                branch = [w for w in rows if w.truth[i]]
                rest = tuple(j for j in unasked if j != i)
                lag = elapsed + int(booking == "failed")
                choices.append(mass * g.c[i] +
                               visit(branch, rest, ticks - 1, booking, lag))
        return min(choices)

    return visit(list(_worlds(g, e)), tuple(range(len(g.t))), g.h, "none", 0)


def _interpolate(game, n):
    """Lagrange interpolation from world replay, ascending powers of e."""
    xs = [Fraction(j, n) for j in range(n + 1)]
    rows = [enumerate_values(game, x) for x in xs]
    polynomials = {plan: [Fraction(0)] * 4 for plan in rows[0]}
    for x, row in zip(xs, rows):
        basis = [Fraction(1)]
        for y in xs:
            if y == x:
                continue
            # Multiply by (e - y) / (x - y).
            basis = [(a - y * b) / (x - y)
                     for a, b in zip([0] + basis, basis + [0])]
        for plan, value in row.items():
            for k, coefficient in enumerate(basis):
                polynomials[plan][k] += coefficient * value
    return polynomials


def _stationary(a, b, c, lo, hi, width):
    """Find roots of a*x^2 + b*x + c in [lo, hi] with rational arithmetic."""
    if not a:
        if b and lo <= -c / b <= hi:
            yield -c / b
        return

    def derivative(x):
        return (a * x + b) * x + c

    # Split at the vertex so each interval contains at most one crossing.
    vertex = -b / (2 * a)
    cuts = [lo, hi]
    if lo < vertex < hi:
        cuts.insert(1, vertex)
        if derivative(vertex) == 0:
            yield vertex
    for left, right in zip(cuts, cuts[1:]):
        left_value = derivative(left)
        if left_value * derivative(right) >= 0:
            continue
        while right - left > width:
            mid = (left + right) / 2
            mid_value = derivative(mid)
            if not mid_value:
                left = right = mid
            elif (mid_value < 0) == (left_value < 0):
                left = mid
            else:
                right = mid
        yield (left + right) / 2


def worst_regret(game, lo, hi):
    """Return {plan: (Decimal worst_regret, Decimal witness_e)} on [lo, hi].

    For a fixed plan, max_e(cost - min_j cost_j) equals the largest
    max_e(cost - cost_j) over competitors j. Each world has at most n
    expiry coins, so interpolation at n+1 distinct points is exact.
    On [0, 1] every cubic difference reaches its maximum at an endpoint
    or a derivative root. The absolute tolerance is 1e-25 in cost,
    including witness rounding. Ties may have several valid witnesses.
    """
    g = _read(game)
    n = len(g.t)
    if n > 3:
        raise ValueError("continuous oracle supports only 1..3 facts")
    lo, hi = Fraction(lo), Fraction(hi)
    if not 0 <= lo <= hi <= 1:
        raise ValueError("expected 0 <= lo <= hi <= 1")
    polys = _interpolate(game, n)

    # For any pair difference q, both |q| and |q'| are at most this
    # bound on [0, 1]. Root approximation then costs at most 1e-32.
    bound = 1 + 6 * max(sum(map(abs, poly)) for poly in polys.values())
    width = Fraction(1, 10**32) / bound
    roots = {}
    results = {}
    with localcontext() as ctx:
        ctx.prec = 40 + (bound.numerator // bound.denominator).bit_length()

        def decimal(x):
            return Decimal(x.numerator) / Decimal(x.denominator)

        for plan, poly in polys.items():
            best, witness = Fraction(0), lo
            for competitor in polys.values():
                a, b, c, d = (x - y for x, y in zip(poly, competitor))
                key = (3 * d, 2 * c, b)
                if key not in roots:
                    roots[key] = tuple(_stationary(*key, lo, hi, width))
                for x in (lo, hi, *roots[key]):
                    value = ((d * x + c) * x + b) * x + a
                    if value > best or (value == best and x < witness):
                        best, witness = value, x
            results[plan] = decimal(best), decimal(witness)
    return results


def minimax(game, lo, hi):
    """Return (canonical plan, Decimal worst regret, Decimal witness e).

    Exact ties in the reported numbers use enumeration order. Differences
    below the stated tolerance should be treated as unresolved.
    """
    scores = worst_regret(game, lo, hi)
    plan = min(scores, key=lambda p: scores[p][0])
    return plan, *scores[plan]
