"""One-pass AND problem. The failure branch is the only continuing branch."""
from fractions import Fraction as F
from itertools import permutations
from math import prod
import re
from typing import NamedTuple

ZERO, ONE = F(0), F(1)


def number(s):
    if (type(s) is not str or len(s) > 32 or
            not re.fullmatch(r"(0|[1-9][0-9]*)(/[1-9][0-9]*)?", s)):
        raise ValueError("Use a nonnegative rational string, e.g. 2/5")
    return F(s)


class Game(NamedTuple):
    t: tuple
    c: tuple
    R: F
    p: F
    d: F
    B: F
    H: F
    h: int

    @classmethod
    def parse(cls, g):
        if type(g) is not dict or set(g) != set(cls._fields):
            raise ValueError("Unexpected game fields")
        if type(g["t"]) is not list or type(g["c"]) is not list:
            raise ValueError("Expected two arrays")
        n = len(g["t"])
        if not 1 <= n <= 10 or n != len(g["c"]):
            raise ValueError("Use 1 to 10 matched facts and costs")
        if type(g["h"]) is not int or not 0 <= g["h"] <= n+1:
            raise ValueError("Tick budget must be an integer from 0 to n+1")
        obj = cls(tuple(map(number, g["t"])), tuple(map(number, g["c"])),
                  *(number(g[k]) for k in ("R", "p", "d", "B", "H")), g["h"])
        if max(*obj.t, obj.p) > 1:
            raise ValueError("Invalid probability")
        return obj

    @property
    def loss(self):
        return prod(self.t) * self.H


class Curve(NamedTuple):
    plan: tuple
    a: F
    w: F
    j: int

    def at(self, s):
        return self.a - self.w * s**self.j


def curve(g, steps):
    """Price a valid canonical plan. The solver constructs all steps internally."""
    cost, reach, mass = ZERO, ONE, ONE
    j, probed = 0, False
    q = ONE - g.p
    for i in steps[:-1]:
        if i == "?":
            cost += reach * (g.R + g.d)
            probed = True
            reach *= q
        else:
            cost += reach * g.c[i]
            mass *= g.t[i]
            reach *= g.t[i]
            j += int(probed)
    if steps[-1] == "stop":
        return Curve(steps, g.loss, ZERO, 0)
    if steps[-1] == "book":
        return Curve(steps, cost + reach*g.R + q*g.loss, ZERO, 0)
    w = q * (g.loss - mass*g.B)
    a = cost + q*g.loss
    return Curve(steps, a, w, j) if j else Curve(steps, a-w, ZERO, 0)


def all_plans(g):
    """All canonical plans, including dominated ones. Small games only."""
    n = len(g.t)
    if n > 5:
        raise ValueError("Use subset_plans above five facts")
    yield curve(g, ("stop",))
    for k in range(min(n, g.h) + 1):
        for order in permutations(range(n), k):
            yield curve(g, order + ("book",))
            if k < g.h:
                for split in range(k+1):
                    yield curve(g, order[:split] + ("?",) + order[split:] + ("rescue",))


def subset_plans(g):
    """Keep one cheapest path per tested subset, probe status and exposure.

    Equal states have equal continuation mass and equal remaining choices.
    Also merge identical (j, W) slopes. Never drop a candidate just because
    it does not win for any particular known parameter.
    """
    n = len(g.t)
    q, loss = ONE - g.p, g.loss
    masks = 1 << n
    mass = [ONE] * masks
    pre = {}
    post = {}
    table = {(0, ZERO): Curve(("stop",), loss, ZERO, 0)}

    def offer(row):
        key = row.j, row.w
        if key not in table or row.a < table[key].a:
            table[key] = row

    for s in range(masks):
        bits = [i for i in range(n) if (s >> i) & 1]
        if len(bits) > g.h:
            continue
        if not bits:
            pre[s] = ZERO, ()
        else:
            mass[s] = mass[s ^ (1 << bits[0])] * g.t[bits[0]]
            pre[s] = min(((pre[z][0] + mass[z]*g.c[i], pre[z][1] + (i,))
                          for i in bits for z in (s ^ (1 << i),)), key=lambda x: x[0])
        cost, path = pre[s]
        offer(Curve(path + ("book",), cost + mass[s]*g.R + q*loss, ZERO, 0))
        if len(bits) == g.h:
            continue
        cost += mass[s] * (g.R + g.d)
        path += ("?",)
        post[s, 0] = cost, path
        offer(Curve(path + ("rescue",), cost + q*mass[s]*g.B, ZERO, 0))
        w = q * (loss - mass[s]*g.B)
        for j in range(1, len(bits)+1):
            cost, path = post[s, j] = min(
                ((post[z, j-1][0] + q*mass[z]*g.c[i], post[z, j-1][1] + (i,))
                 for i in bits for z in (s ^ (1 << i),)), key=lambda x: x[0])
            # Even a prefix with w <= 0 can lead to a useful longer plan.
            if w > 0:
                offer(Curve(path + ("rescue",), cost + q*loss, w, j))
    return list(table.values())
