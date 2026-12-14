"""Independent small-tree check: first enumerate complete physical paths.
Only then group them by what could have been known at the two decisions.
"""

from collections import defaultdict
import unittest

from ferrovia.model import Case, Policy, feasible


def paths(c, high, opening, t=0, head=(), cost=0):
    if t == c.years:
        yield head, cost
        return
    use = 40 if t < 2 else (c.high if high else c.low)
    for step in feasible(c, t, opening, None if t < 2 else high):
        assert step.freight == use
        assert step.end.steel == opening.steel - step.used + step.recovered
        assert step.used <= opening.steel and step.crews <= c.crews
        assert step.total == step.build + step.drying + step.maintenance + use * 3 - 2 * step.train
        prefix = head + (step.move,) if t < 2 else head
        yield from paths(c, high, step.end, t + 1, prefix, cost + step.total / (1 + c.rate) ** t)


def direct(c):
    tree = defaultdict(dict)
    for high in (True, False):
        for pair, cost in paths(c, high, c.initial):
            tree[pair][high] = min(tree[pair].get(high, float("inf")), cost)
    # Move 1 cannot depend on either observation. Move 2 sees only the survey.
    root = []
    for first in {k[0] for k in tree}:
        total = 0
        for positive in (True, False):
            p = c.accuracy if positive else 1 - c.accuracy
            total += min(
                c.prior * p * values[True] + (1 - c.prior) * (1 - p) * values[False]
                for (a, b), values in tree.items()
                if a == first and len(values) == 2
            )
        root.append(total)
    return min(root)


class IndependentCheck(unittest.TestCase):
    def test_full_paths_and_backward_induction(self):
        for c in (
            Case(),
            Case(prior=0.4, years=4, accuracy=0.5),
            Case(prior=0.3, steel=7, low=20),
            Case(prior=0.82, steel=4, crews=7),
            Case(prior=0.63, accuracy=0.97, rate=0.08, spur=False),
        ):
            self.assertAlmostEqual(direct(c), Policy(c).value(), places=8)

    def test_closed_form_when_transport_is_by_road(self):
        case = Case(rail=False, dryer=False, rate=0, years=6, prior=0.5)
        self.assertEqual(Policy(case).value(), 2 * (40 * 3 + 30) + 4 * ((100 + 8) * 1.5 + 30))
