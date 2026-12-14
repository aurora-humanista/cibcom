import unittest

import numpy as np

from convbr.planner import Limits, Infeasible, Technology


def technique():
    # Includes the labour of extracting ore (0.5 hours per unit).
    return Technology([0, 0], [9, 9.5], [[2, 1]])


class PlannerTests(unittest.TestCase):
    def test_article_technique_mix_and_one_sided_finite_differences(self):
        tech = technique()

        def make(n, ore):
            return tech.minimum([n], Limits(1000, [ore], [120]))

        x = make(80, 100)
        np.testing.assert_allclose(x.activities, [20, 60])
        self.assertAlmostEqual(x.work, 750)
        self.assertAlmostEqual(x.work / 80, 9.375)
        self.assertAlmostEqual(x.material_value[0], 0.5)
        self.assertAlmostEqual(x.material_value[0], x.work - make(80, 101).work)
        self.assertAlmostEqual(x.marginal_work[0], 10)
        self.assertAlmostEqual(x.marginal_work[0], make(81, 100).work - x.work)
        self.assertAlmostEqual(make(80, 160).work, 720)
        self.assertAlmostEqual(make(80, 161).work, 720)
        self.assertAlmostEqual(make(80, 159).work, 720.5)

    def test_fixed_output_fails_explicitly_on_each_physical_limit(self):
        for limits in [Limits(749, [100], [120]), Limits(900, [79], [120]), Limits(900, [100], [79])]:
            with self.subTest(limits=limits), self.assertRaises(Infeasible):
                technique().minimum([80], limits)

    def test_joint_duals_and_no_second_ore_charge(self):
        # At bids 13, 12 and 1 the flexible optimum is 0 P, 400 Q, 1400 R.
        # One more hour brings 1, one more ore brings 12 - 10*1 = 2.
        t = Technology([0, 1, 2], [10, 10, 1], [[2, 1, 0]])
        result = t.values([13, 12, 1], Limits(5400, [400], [300, 500, 5500]))
        self.assertAlmostEqual(result.work_price, 1)
        np.testing.assert_allclose(result.material_price, [2])
        np.testing.assert_allclose(result.full_cost, [14, 12, 1])
        np.testing.assert_allclose(result.capacity_price, 0)
        self.assertAlmostEqual(result.value, 6200)
        self.assertAlmostEqual(
            t.values([13, 12, 1], Limits(5400, [401], [300, 500, 5500])).value - result.value, 2
        )

    def test_two_materials_and_a_binding_capacity_have_separate_rents(self):
        t = Technology([0, 1, 2, 3], [1] * 4, [[1, 0, 0, 0], [0, 1, 0, 0]])
        result = t.values([8, 6, 4, 2], Limits(10, [2, 3], [10, 10, 1, 10]))
        self.assertAlmostEqual(result.work_price, 2)
        np.testing.assert_allclose(result.material_price, [6, 4])
        np.testing.assert_allclose(result.capacity_price, [0, 0, 2, 0])
        np.testing.assert_allclose(result.full_cost, [4, 3, 2, 1])
        self.assertAlmostEqual(result.value, 46)

    def test_slack_labour_is_detected_instead_of_dividing_by_zero(self):
        t = technique()
        result = t.values([10], Limits(1000, [120], [50]))
        self.assertAlmostEqual(result.work_price, 0)
        self.assertIsNone(result.full_cost)

    def test_projection_preserves_attainable_target_and_uses_saving_technique(self):
        result = technique().schedule([80], Limits(750, [100], [90]), [50])
        self.assertAlmostEqual(result.work, 750)
        np.testing.assert_allclose(result.output, [80])
        np.testing.assert_allclose(result.used, [100])
        np.testing.assert_allclose(result.activities, [20, 60])

    def test_shortage_guarantees_common_share_after_floor_and_fills_available_slack(self):
        # Only A needs ore. Each good would like ten. A is limited to 4.
        # The other six hours go to B. A's floor of 2 is protected.
        t = Technology([0, 1], [1, 1], [[1, 0]])
        limits = Limits(10, [4], [12, 12])
        result = t.schedule([10, 10], limits, [2, 0])
        np.testing.assert_allclose(result.output, [4, 6])
        np.testing.assert_allclose(t.schedule([5, 7], Limits(6, [6], [8, 8]), [1, 1]).output, [2.6, 3.4])
        with self.assertRaises(Infeasible):
            t.schedule([10, 10], limits, [5, 1])

    def test_capacity_caps_but_does_not_force_surplus(self):
        x = technique().schedule([100], Limits(2000, [400], [30]), [0])
        np.testing.assert_allclose(x.output, [30])
        y = technique().schedule([10], Limits(2000, [400], [30]), [0])
        np.testing.assert_allclose(y.output, [10])

    def test_invalid_data_are_rejected(self):
        with self.assertRaises(ValueError):
            Technology([0, 2], [1, 1], [[1, 1]])
        with self.assertRaises(ValueError):
            Technology([0], [1], [[-1]])
        with self.assertRaises(ValueError):
            technique().schedule([float("nan")], Limits(100, [100], [50]), [0])
        with self.assertRaises(ValueError):
            technique().values([1, 2], Limits(100, [100], [50]))
