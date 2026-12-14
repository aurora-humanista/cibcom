import unittest
from dataclasses import replace

import numpy as np

from convbr.brazil import Base
from convbr.experiments import design
from convbr.scenarios import RULES, SHOPS, Spec
from convbr.planner import Limits
from convbr.shop import clear, feedback
from convbr.simulation import simulate, deviation


class CrossTests(unittest.TestCase):
    def test_every_shop_uses_deliveries_and_every_review_uses_a_window(self):
        self.assertEqual(set(SHOPS), {"timed", "arrivals", "band"})
        self.assertEqual(set(RULES), {"band", "hours", "limits", "transfer", "curves"})
        for rule in RULES:
            self.assertIn(Spec(rule=rule).shop_rule, SHOPS)

    def test_stockout_time_recovers_unobserved_demand(self):
        # 100 planned, 70 on the shelf, sold by noon at uniform arrival rates.
        sale = clear(np.array([140.0]), np.array([70.0]), np.ones(1), (), 0.0)
        for shop, change in (("arrivals", 0.0), ("timed", 0.10)):
            with self.subTest(shop=shop):
                diff = deviation(None, shop, sale, np.zeros(1), np.array([100.0]), np.array([70.0]))
                np.testing.assert_allclose(feedback(np.ones(1), diff), 1 + change)
        self.assertEqual(sale.paid[0], 70.0)

    def test_no_delivery_is_not_zero_demand_and_sold_out_is_not_zero_demand(self):
        # No opening inventory or delivery means no usable observation.
        # With positive stock and zero customers, the signal is negative.
        sale = clear(np.array([5.0, 0.0]), np.array([0.0, 5.0]), np.ones(2), (), 0.0)
        with np.errstate(all="raise"):
            diff = deviation(None, "timed", sale, np.zeros(2), np.array([4.0, 5.0]), np.array([0.0, 5.0]))
            np.testing.assert_allclose(diff, [0.0, -1.0])
            np.testing.assert_allclose(feedback(np.ones(2), diff), [1.0, 0.9])

    def test_near_equal_bounds_do_not_reject_a_feasible_plan(self):
        # Near-unit common fill under a tight work constraint. Individual
        # upper bounds are within tolerance, but the total exceeds the cap.
        b = Base.load()
        tech = b.technology(False)
        limits = Limits(1000, [105, 105], np.full(b.n, 1.5))
        x = tech.schedule(np.full(b.n, 1.00000004), limits, np.full(b.n, 0.2))
        self.assertAlmostEqual(x.work, 1000, places=6)
        np.testing.assert_allclose(x.output, 1, atol=1e-7)

    def test_cross_has_identical_pre_review_history_for_each_fixed_shop_rule(self):
        b = Base.load()
        spec = Spec(shop="timed", rule="band", horizon=450, replan=365, noise=0.05)
        a = simulate(b, spec)
        c = simulate(b, replace(spec, rule="curves"))
        np.testing.assert_array_equal(a.day.posted[:366], c.day.posted[:366])
        np.testing.assert_array_equal(a.day.withdrawn[:365], c.day.withdrawn[:365])
        self.assertFalse(np.array_equal(a.day.orders[365:], c.day.orders[365:]))
        w = simulate(b, replace(spec, shop="band"))
        self.assertFalse(np.array_equal(a.day.posted[180:365], w.day.posted[180:365]))

    def test_paired_design_does_not_repeat_the_default_pairings(self):
        data = design()
        self.assertEqual(len(data), 2010)
        project = [s for group, s in data if group == "project"]
        self.assertIn(Spec(), project)
        self.assertEqual(len(project), 6)
        holdout = [s for group, s in data if group == "holdout"]
        self.assertEqual(len(holdout), 120)
        self.assertTrue(all(s.seed >= 101 and s.window == 90 for s in holdout))
        for rule in ("band", "curves"):
            self.assertEqual(
                {(s.seed, s.shop_rule) for s in holdout if s.rule == rule},
                {(seed, shop) for seed in range(101, 121) for shop in SHOPS},
            )
            for shop in SHOPS:
                cases = [
                    s
                    for group, s in data
                    if group in ("stress", "cross_stress")
                    and s.rule == rule
                    and s.shop_rule == shop
                    and s.elasticity_error == 1
                ]
                self.assertEqual(len(cases), 45)
                self.assertEqual(len({(s.seed, s.gain, s.lag_scale) for s in cases}), 45)
        with self.assertRaises(ValueError):
            Spec(shop="unknown")
