from dataclasses import replace
from math import fsum
import unittest

from ferrovia.model import Case, State, Move, Policy, feasible, information, outcomes, posterior, service
from ferrovia.review import simulate


class RailwayTests(unittest.TestCase):
    def setUp(self):
        self.c = Case()

    def test_information_arrives_in_the_right_order(self):
        self.assertEqual(information(0, True, True), information(0, False, False))
        self.assertEqual(information(1, False, True), information(1, False, False))
        self.assertNotEqual(information(2, False, True), information(2, False, False))
        c = replace(self.c, prior=0.5, accuracy=0.8)
        self.assertAlmostEqual(posterior(c, True), 0.8)
        self.assertAlmostEqual(posterior(c, False), 0.2)
        self.assertAlmostEqual(sum(p for h, d, p in outcomes(c)), 1.0)
        self.assertAlmostEqual(sum(p for h, d, p in outcomes(c) if d), 0.5)
        self.assertAlmostEqual(sum(p for h, d, p in outcomes(c) if d and not h), 0.1)

    def test_stock_is_recovered_only_in_the_next_period(self):
        s = State("base", False, 0)
        offers = {step.move: step for step in feasible(self.c, 1, s, None)}
        self.assertNotIn(Move("remove", True), offers)
        back = offers[Move("remove")]
        self.assertEqual(back.end.steel, 2)
        self.assertGreater(back.build, 0)
        self.assertIn(Move("wait", True), [r.move for r in feasible(self.c, 2, back.end, False)])

    def test_construction_takes_time_and_no_sunk_payment_returns(self):
        s = self.c.initial
        a = next(k for k in feasible(self.c, 0, s, None) if k.move == Move("start"))
        b = next(k for k in feasible(self.c, 1, a.end, None) if k.move == Move("line"))
        self.assertEqual(a.service + b.service, 2 * service(self.c, s, None))
        self.assertLess(service(self.c, b.end, True), service(self.c, s, True))
        self.assertGreater(service(self.c, b.end, False), service(self.c, s, False))
        # Changing the price in hours of *future* earthworks matters if we
        # dismantle and rebuild. Isolate sunk cost by closing that option.
        short = replace(self.c, years=3)
        c2 = replace(short, ground_hours=200)
        self.assertEqual(Policy(short).menu(1, a.end, "+"), Policy(c2).menu(1, a.end, "+"))
        for case in (short, c2):
            open_cost = Policy(case).menu(0, case.initial, "?")
            start = next(i for i in open_cost if i.step.move == Move("start"))
            self.assertEqual(start.step.build, case.ground_hours)
            self.assertEqual(start.step.end, a.end)

    def test_compare_all_paths_without_clairvoyance(self):
        for p in (0.05, 0.35, 0.65, 0.95):
            for r in (0.5, 0.8, 1.0):
                case = replace(self.c, prior=p, accuracy=r)
                plan = Policy(case)
                rows = [(simulate(plan, h, d), prob) for h, d, prob in outcomes(case) if prob > 0]
                self.assertAlmostEqual(fsum(x.pv * w for x, w in rows), plan.value(), places=7)
                self.assertEqual(len({x.steps[0].move for x, w in rows}), 1)
                for x, w in rows:
                    for y, v in rows:
                        if x.signal == y.signal:
                            self.assertEqual(x.steps[1].move, y.steps[1].move)
                    self.assertTrue(all(a.crews <= case.crews and a.end.steel >= 0 for a in x.steps))
                    self.assertAlmostEqual(x.surprise + x.avoidable, x.pv - plan.value(), places=7)
                    self.assertAlmostEqual(x.avoidable, 0, places=7)
                    self.assertAlmostEqual(
                        x.pv, sum(t.total / (1 + case.rate) ** i for i, t in enumerate(x.steps))
                    )

    def test_no_perfect_foresight_and_no_implicit_credit(self):
        c = replace(self.c, prior=0.5)
        v = Policy(c).value()
        clairvoyant = sum(Policy(replace(c, prior=p)).value() for p in (0.0, 1.0)) / 2
        self.assertGreater(v, clairvoyant)
        self.assertLessEqual(v, Policy(replace(c, spur=False)).value() + 1e-8)
        self.assertLessEqual(v, Policy(replace(c, rail=False)).value() + 1e-8)
        self.assertLessEqual(v, Policy(replace(c, crews=0)).value() + 1e-8)
        self.assertAlmostEqual(Policy(replace(c, crews=0)).value(), Policy(replace(c, steel=0)).value())

    def test_invalid_inputs_and_infeasibility(self):
        for kw in (
            dict(prior=1.1),
            dict(rate=-1),
            dict(accuracy=0.4),
            dict(years=2),
            dict(steel=-4),
            dict(crews=0.5),
            dict(ground_hours=float("nan")),
        ):
            with self.assertRaises(ValueError):
                replace(self.c, **kw)
        with self.assertRaises(ValueError):
            Policy(replace(self.c, work_limit=5)).value()
