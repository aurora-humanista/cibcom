import unittest

import numpy as np

from convbr.planner import Technology, Limits
from convbr.scenarios import Spec
from convbr.simulation import update_basket, simulate
from convbr.brazil import Base


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.tech = Technology([0, 1, 2], [1, 1, 1], [[1, 1, 0]])
        self.limits = Limits(3, [2], [1.9, 1.9, 1.9])

    def update(self, paid, units=(1, 1, 1), faa=(1.0, 1.0, 1.0), current=(1, 1, 1)):
        return update_basket(
            self.tech, self.limits, [0.1] * 3, current, paid, units, [1.0] * 3, faa=faa, gain=0.5
        )

    def test_new_reference_can_be_run_without_any_overrides(self):
        s = Spec()
        self.assertEqual((s.rule, s.shop_rule, s.window, s.gain, s.replan), ("curves", "timed", 90, 0.5, 180))

    def test_adopted_rule_cannot_request_a_step_beyond_the_feasible_segment(self):
        with self.assertRaises(ValueError):
            Spec(rule="curves", gain=1.01)

    def test_reallocation_uses_only_cancelled_vouchers_per_observed_unit(self):
        # Same total work, unequal first two bids and a binding shared input.
        result = self.update([1.5, 0.5, 1])
        self.assertGreater(result[0], 1)
        self.assertLess(result[1], 1)
        self.assertLessEqual(self.tech.minimum(result, self.limits).work, 3.000001)
        np.testing.assert_allclose(result, self.update([3, 2, 1], [2, 4, 1]))
        np.testing.assert_allclose(result, self.update([15, 5, 10]))

    def test_impact_weight_is_applied_once_and_never_changes_the_hard_limit(self):
        # P equals FAA times hours for all three. No relative demand signal.
        x = self.update([1.5, 0.5, 1], faa=[1.5, 0.5, 1.0])
        np.testing.assert_allclose(x, 1)
        with self.assertRaises(ValueError):
            self.update([1, 1, 1], faa=[0.0, 1.0, 1.0])

    def test_item_without_observations_holds_its_feasible_anchor(self):
        x = self.update([0, 2, 1], units=[0, 1, 1])
        self.assertAlmostEqual(x[0], 1.0)
        y = self.update([0, 0, 0], units=[0, 0, 0], current=[1.4, 1.4, 1.4])
        np.testing.assert_allclose(y, self.tech.schedule([1.4] * 3, self.limits, [0.1] * 3).output)
        with self.assertRaises(ValueError):
            self.update([1, 1, 1], units=[0, 1, 1])

    def test_extreme_supply_cut_exposes_the_censoring_problem(self):
        b = Base.load()
        common = dict(scenario="supply_cut", rule="curves", delivery_share=0.3, horizon=360)
        observed = simulate(b, Spec(**common, shop="arrivals"))
        timed = simulate(b, Spec(**common, shop="timed"))
        j = b.codes.index("10911")
        self.assertLess(timed.day.unspent.sum(), observed.day.unspent.sum())
        self.assertGreater(timed.day.posted[230, j], observed.day.posted[230, j])
        self.assertLess(timed.audit(), 1e-6)
