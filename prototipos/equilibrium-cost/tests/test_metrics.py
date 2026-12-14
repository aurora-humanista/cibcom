import unittest

import numpy as np

from eqcost.analysis import fast_loop_factor, slow_loop_factor
from eqcost.metrics import (
    detection,
    equilibrium_cost,
    late_max_error,
    overshoot,
    q_error_ratios,
    replans_to_settle,
    settle_day,
    sign_reversals,
)
from eqcost.model import Config, simulate

F, T = False, True


def cfg(**kw) -> Config:
    base = dict(variant="timed", epsilon=1.0, g=0.5, lag=0, replan=0, reset=False,
                scenario="demand_up", stock_days=1000.0, noise=0.0)
    return Config(**{**base, **kw})


class UnitTest(unittest.TestCase):
    def test_settle_day(self):
        self.assertEqual(settle_day(np.array([1.2, 1.1, 1.04, 0.97, 1.01])), 2)
        self.assertIsNone(settle_day(np.array([1.2, 1.01, 1.2])))

    def test_overshoot(self):
        self.assertAlmostEqual(overshoot(np.array([0.8, 0.95, 1.06, 1.0]), from_below=True), 0.06, places=12)
        self.assertEqual(overshoot(np.array([0.8, 0.9, 0.99]), from_below=True), 0.0)

    def test_sign_reversals(self):
        self.assertEqual(sign_reversals(np.array([0.1, 0, -0.1, -0.2, 0.3])), 2)

    def test_detection(self):
        self.assertEqual(detection(np.array([F, T, T, F]), np.array([F, T, F, F])), (1.0, 1))
        self.assertEqual(detection(np.array([F, F]), np.array([F, F])), (None, 0))

    def test_q_error_ratios_skip_converged_errors(self):
        # once an error is below 1e-6 the plan has converged; ratios of rounding noise are dropped
        r = q_error_ratios(np.array([-0.2, 1e-12, 1e-20, np.nan]))
        np.testing.assert_allclose(r, [-5e-12])

    def test_plan_error_measures_see_alternation(self):
        # the baseline ε 0.5 pattern: on target every other year, 12-33% short in between
        alternating = np.array([0.0, -0.328, 0.0, -0.169, 0.0, -0.124, np.nan])
        self.assertIsNone(replans_to_settle(alternating))
        self.assertAlmostEqual(late_max_error(alternating), 0.169)
        self.assertEqual(replans_to_settle(np.array([-0.223, -0.11, -0.05, -0.02, -0.01])), 4)

    def test_sign_reversals_ignore_rounding_noise(self):
        noisy = np.array([0.1, -1e-9, 0.1, -2e-7, 0.2])  # real errors all positive; tiny ones flip sign
        self.assertEqual(sign_reversals(noisy), 4)
        self.assertEqual(sign_reversals(noisy, dead=1e-6), 0)

    def test_analysis_factors(self):
        self.assertAlmostEqual(fast_loop_factor(0.5, 1.0), 0.5)
        self.assertAlmostEqual(slow_loop_factor(0.5, 0.2), 0.9)


class AnalysisAgreementTest(unittest.TestCase):
    def test_fast_loop_matches_analysis(self):
        target = equilibrium_cost(1.2, 1.0, 1.0)
        self.assertAlmostEqual(target, 1.2)
        t = simulate([cfg(g=g, delta_max=0.9) for g in (0.5, 1.5, 2.5)])
        ratios = t.cost[:, 180:] / target
        self.assertIsNotNone(settle_day(ratios[0]))
        self.assertLessEqual(overshoot(ratios[0], from_below=True), 1e-9)   # g·ε = 0.5: no overshoot
        self.assertIsNotNone(settle_day(ratios[1]))
        self.assertGreater(overshoot(ratios[1], from_below=True), 0.01)     # g·ε = 1.5: overshoots, settles
        self.assertIsNone(settle_day(ratios[2]))                             # g·ε = 2.5: never settles

    def test_slow_loop_matches_analysis(self):
        t = simulate([cfg(scenario="plan_short", replan=365, g=0.3, epsilon=e) for e in (1.0, 0.2)])
        for k, eps in enumerate((1.0, 0.2)):
            ratios = q_error_ratios(t.q_errors[k])
            for r in ratios[:2]:
                self.assertAlmostEqual(r, slow_loop_factor(0.5, 1.0), delta=0.05, msg=f"ε {eps}")


if __name__ == "__main__":
    unittest.main()
