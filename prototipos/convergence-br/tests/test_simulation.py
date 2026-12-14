import unittest
from dataclasses import replace

import numpy as np

from convbr.brazil import Base, WORK
from convbr.scenarios import Spec, RULES
from convbr.simulation import simulate, propose
from convbr.shop import Flow


class FeedbackTests(unittest.TestCase):
    def test_relative_signal_uses_paid_totals_and_elasticity_estimate(self):
        f = Flow(2)
        f.units[:] = [1, 1]
        f.paid[:] = [12, 8]
        f.posted[:] = [14, 6]
        f.days = 1
        current = np.ones(2)
        cost = np.full(2, 10.0)
        s = Spec(rule="limits", gain=0.5, elasticity_error=2)
        args = (current, cost, f, np.ones(2))
        np.testing.assert_allclose(
            propose(s, *args, np.array([14.0, 11.0])), [12 / (0.8 * 14), 8 / (0.8 * 11)]
        )
        np.testing.assert_allclose(propose(replace(s, rule="hours"), *args, None), [1.2, 0.8])
        # No labour numeraire: hold instead of making up a conversion rate.
        np.testing.assert_allclose(propose(s, *args, None), current)


class EconomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = Base.load()
        cls.s = Spec(rule="limits", window=30, horizon=720, replan=90, noise=0.025, seed=7)
        cls.run_ = simulate(cls.b, cls.s)

    def test_unshocked_basket_remains_stationary_under_each_rule(self):
        for rule in RULES:
            with self.subTest(rule=rule):
                r = simulate(self.b, Spec(rule=rule, scenario="steady", horizon=360, replan=60))
                np.testing.assert_allclose(r.day.orders, 1, atol=1e-8)
                np.testing.assert_allclose(r.day.withdrawn, 1, atol=1e-8)
                np.testing.assert_allclose(r.day.spoiled, 0, atol=1e-8)
                np.testing.assert_allclose(r.day.posted / self.b.work, 1, atol=1e-8)
                self.assertAlmostEqual(r.periods[-1].gain_available, 0, places=7)

    def test_every_plan_including_replenishment_is_physically_feasible(self):
        r = self.run_
        for period in r.periods:
            x, limits = period.plan, period.limits
            self.assertLessEqual(x.work, limits.work + 1e-6)
            self.assertTrue(np.all(x.used <= limits.materials + 1e-6))
            self.assertTrue(np.all(x.output <= limits.capacity + 1e-6))
            self.assertTrue(np.all(x.output >= self.s.floor - 1e-6))
            self.assertAlmostEqual(x.work, x.output @ period.unit_work)
            self.assertGreaterEqual(period.gain_available, -1e-8)
            self.assertLessEqual(period.closure.occupations, 1 + 1e-8)
        self.assertGreater(sum(p.reserve.draw for p in r.periods), 0)
        self.assertAlmostEqual(sum(p.reserve.draw - p.reserve.refill for p in r.periods), 0, places=5)
        self.assertAlmostEqual(r.periods[-1].reserve.balance, 1000, places=5)

    def test_every_day_conserves_goods_and_certificates(self):
        d = self.run_.day
        open_ = np.vstack((self.b.safety, d.stock[:-1]))
        np.testing.assert_allclose(open_ + d.arrivals, d.withdrawn + d.spoiled + d.stock, atol=1e-9)
        spent = np.sum(d.posted * d.withdrawn, axis=1)
        np.testing.assert_allclose(spent + d.unspent, d.budget, atol=1e-7)
        np.testing.assert_allclose(np.sum(d.posted * d.wanted, axis=1), d.budget, atol=1e-7)
        self.assertTrue(np.all(d.unspent >= -1e-9))
        self.assertLessEqual(np.max(np.abs(d.posted[1:] / d.posted[:-1] - 1)), 0.10000001)
        self.assertGreater(d.loss.sum(), 0)
        self.assertAlmostEqual(float(d.loss[240:].sum()), 0)
        self.assertLess(self.run_.audit(), 1e-6)

    def test_substitution_is_conditional_on_stockouts(self):
        self.assertEqual(self.run_.day.switched.sum(), 0)
        # Only 30% of deliveries arrive during the disruption.
        s = replace(self.s, rule="curves", delivery_share=0.3, scenario="supply_cut")
        r = simulate(self.b, s)
        self.assertGreater(r.day.switched.sum(), 0)
        self.assertLess(r.audit(), 1e-6)
        off = simulate(self.b, replace(s, substitution=0))
        self.assertEqual(off.day.switched.sum(), 0)
        self.assertFalse(np.array_equal(off.day.withdrawn, r.day.withdrawn))

    def test_lag_and_loss_preserve_the_source_order(self):
        d = self.run_.day
        for j, lag in enumerate(self.b.lag):
            expected = np.r_[np.ones(lag), d.orders[:-lag, j]]
            np.testing.assert_allclose(d.arrivals[:, j] + d.loss[:, j], expected)
        z = simulate(self.b, replace(self.s, horizon=270, lag_scale=0, budget="fixed"))
        np.testing.assert_allclose(z.day.arrivals + z.day.loss, z.day.orders)
        np.testing.assert_allclose(z.day.budget, WORK)

    def test_technology_switch_and_repeated_seed(self):
        s = replace(self.s, scenario="innovation", horizon=450, rule="band")
        r = simulate(self.b, s)
        self.assertFalse(any(p.alternative_work > 0 for p in r.periods if p.start < 270))
        self.assertTrue(any(p.alternative_work > 0 for p in r.periods if p.start >= 270))
        repeat = simulate(self.b, s)
        np.testing.assert_array_equal(r.day.withdrawn, repeat.day.withdrawn)
        other = simulate(self.b, replace(s, seed=8))
        self.assertFalse(np.array_equal(r.day.withdrawn, other.day.withdrawn))

    def test_observation_window_is_trailing_and_never_crosses_the_regular_review(self):
        for window in (30, 90, 180):
            r = simulate(self.b, replace(self.s, horizon=360, window=window))
            days = min(window, self.s.replan)
            p = r.periods[-1]
            self.assertEqual(p.flow.days, days)
            self.assertEqual(p.evaluation.days, 30)
            np.testing.assert_allclose(p.evaluation.units, r.day.withdrawn[-30:].sum(0))
            np.testing.assert_allclose(p.flow.units, r.day.withdrawn[-days:].sum(0))
            np.testing.assert_allclose(p.flow.paid, (r.day.posted[-days:] * r.day.withdrawn[-days:]).sum(0))
        with self.assertRaises(ValueError):
            replace(self.s, window=0)

    def test_audit_detects_a_missing_shipment_and_an_unplanned_reserve_draw(self):
        r = simulate(self.b, replace(self.s, horizon=270))
        r.day.loss[-1, 3] += 0.04
        self.assertGreater(r.audit(), 0.03)
        r.day.loss[-1, 3] -= 0.04
        p = r.periods[-1]
        r.periods[-1] = replace(
            p, reserve=replace(p.reserve, draw=p.reserve.draw - 1, balance=p.reserve.balance + 1)
        )
        self.assertGreater(r.audit(), 1e-4)

    def test_no_lookahead_and_no_midperiod_reset_of_regular_review(self):
        # Up to day 180 the common random draws and information sets coincide.
        other = simulate(self.b, replace(self.s, scenario="steady", horizon=180))
        np.testing.assert_allclose(other.day.wanted, self.run_.day.wanted[:180])
        r = simulate(self.b, replace(self.s, replan=365))
        self.assertEqual([p.start for p in r.periods if p.review], [365])
        for p in r.periods[1:4]:
            np.testing.assert_array_equal(p.requested, np.ones(69))
