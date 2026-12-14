import unittest

import numpy as np

from eqcost.model import SCENARIOS, Config, replan_target, simulate
from eqcost.report import sensitivity_grid


def cfg(**kw) -> Config:
    base = dict(variant="proposed", epsilon=0.5, g=0.2, lag=30, replan=365, reset=False,
                scenario="supply_shock", stock_days=3.0, noise=0.05)
    return Config(**{**base, **kw})


class ProposedTest(unittest.TestCase):
    def test_rises_in_supply_cut(self):
        t = simulate([cfg()])
        self.assertGreater(t.cost[0, 239], 1.1)
        window = slice(180, 300)
        self.assertLess(t.unmet[0, window].sum() / t.latent[0, window].sum(), 0.02)

    def test_plan_settles_inelastic(self):
        t = simulate([cfg(epsilon=0.2, scenario="plan_short", noise=0.0)])
        e = t.q_errors[0][~np.isnan(t.q_errors[0])]
        self.assertTrue(np.all(np.abs(e[-2:]) < 0.05), e)

    def test_full_queue_exact_elasticity_one_step(self):
        t = simulate([cfg(scenario="plan_short", noise=0.0, lag=0, stock_days=1000.0, queue_capture=1.0,
                          elasticity_error=1.0, replan_step=1.0, kappa=0.0)])
        self.assertAlmostEqual(t.q_errors[0, 0], 0.0, delta=0.01)

    def test_zero_deliveries_and_zero_demand_are_safe(self):
        t = simulate([cfg(epsilon=0.2, g=0.3, lag=0, replan=30, scenario="demand_up", queue_capture=0.0)])
        for name in ("cost", "delta", "o_planned", "deliveries"):
            self.assertTrue(np.all(np.isfinite(getattr(t, name))), name)
        self.assertTrue(np.all(t.o_planned >= 1e-9))

    def test_zero_supply_raises_cost(self):
        # deliveries fall to zero during the cut: the good is scarcer than ever, the cost must rise
        import eqcost.model as model
        model.SCENARIOS["supply_zero"] = {"demand_step": 1.0, "plan_error": 1.0, "supply_factor": 0.0}
        try:
            t = simulate([cfg(scenario="supply_zero", queue_capture=0.0)])
        finally:
            del model.SCENARIOS["supply_zero"]
        self.assertGreater(t.cost[0, 239], 1.0)
        self.assertTrue(np.all(np.isfinite(t.cost)))

    def test_queue_changes_the_replanning_target(self):
        # stockouts inside the replanning window: what the waiting list records changes the target
        t = simulate([cfg(scenario="plan_short", noise=0.0, epsilon=0.2, replan=30, kappa=0.0, queue_capture=q)
                      for q in (0.0, 1.0)])
        self.assertGreater(abs(t.q_errors[0, 0] - t.q_errors[1, 0]), 1e-3)

    def test_queue_changes_the_daily_cost(self):
        # inelastic demand, no stock term, no replanning: the stock runs out, and only what the list
        # records lets the cost keep climbing
        t = simulate([cfg(scenario="plan_short", noise=0.0, epsilon=0.2, replan=0, kappa=0.0, queue_capture=q)
                      for q in (0.0, 1.0)])
        self.assertGreater(t.cost[1, 179], t.cost[0, 179] * 1.05)

    def test_averaging_window_matters(self):
        t = simulate([cfg(scenario="plan_short", smooth_days=w) for w in (30, 1)])
        self.assertGreater(abs(t.q_errors[0, 0] - t.q_errors[1, 0]), 1e-4)

    def test_replanning_error_factor(self):
        # yearly replanning, nothing censored: the plan error is multiplied by 1 − λ·m per plan
        t = simulate([cfg(scenario="plan_short", noise=0.0, lag=0, stock_days=1000.0, kappa=0.0, elasticity_error=m)
                      for m in (0.5, 1.0)])
        for k, m in enumerate((0.5, 1.0)):
            e = t.q_errors[k][~np.isnan(t.q_errors[k])]
            for r in (e[1:] / e[:-1])[:2]:
                self.assertAlmostEqual(r, 1 - 0.5 * m, delta=0.02)

    def test_measured_queue_adds_only_the_captured_share(self):
        runs = [cfg(scenario="plan_short",stock_days=0, noise=0, horizon=1,
                    queue_capture=q) for q in (0,0.5,1)]
        t = simulate(runs)
        np.testing.assert_allclose(t.observed[:,0],[0.8,0.9,1.0])
        np.testing.assert_allclose(t.withdrawn[:,0],0.8)

    def test_persistent_monitor(self):
        base = dict(variant="timed", replan=0, lag=0)
        t = simulate([cfg(**base, scenario="plan_short", epsilon=0.2), cfg(**base, scenario="supply_shock")])
        self.assertTrue((t.fired_persist[0] & t.underplanned[0]).any())
        self.assertFalse(t.fired_persist[1, 180:240].any())   # the supply cut is not under-planning

    def test_mixed_variants_match_independent_runs(self):
        configs = [cfg(variant=variant, horizon=430) for variant in
                   ("timed","stockout","oracle","stock_target","proposed")]
        batch = simulate(configs)
        for i,c in enumerate(configs):
            single = simulate([c])
            for field in ("cost","o_planned","q_errors","withdrawn","observed"):
                np.testing.assert_allclose(getattr(batch,field)[i],getattr(single,field)[0])

    def test_replan_target_is_bounded(self):
        for cost, eps in ((1e6, 100.0), (1e-6, 100.0), (1.0, 1.0)):
            target = replan_target(np.array([1.0]), np.array([cost]), np.array([eps]))
            self.assertTrue(np.all(np.isfinite(target)) and np.all(target >= 1e-9) and np.all(target <= 1e12))

    def test_collapse_is_flagged_when_the_plan_chases_zero_demand(self):
        # demand vanishes at the shock: the replanning target heads for the floor, and the run says so
        SCENARIOS["vanishes"] = {"demand_step": 0.0, "plan_error": 1.0, "supply_factor": 1.0}
        try:
            t = simulate([cfg(scenario="vanishes", replan=30, noise=0.0), cfg(scenario="noise", replan=30, noise=0.0)])
        finally:
            del SCENARIOS["vanishes"]
        self.assertTrue(t.collapsed[0])
        self.assertTrue(np.isposinf(t.q_errors[0]).any())
        self.assertFalse(t.collapsed[1])
        # q_errors is NaN-padded after the last completed review.
        count = (t.cost.shape[1] - 1) // 30
        self.assertTrue(np.isfinite(t.q_errors[1, :count]).all())

    def test_window_cannot_outlast_the_replanning_interval(self):
        # the averages at a replanning cover at most the days since the last one
        with self.assertRaises(ValueError):
            cfg(replan=30, smooth_days=90)
        for ok in (dict(replan=30, smooth_days=30), dict(replan=365, smooth_days=90), dict(replan=0, smooth_days=90),
                   dict(variant="timed", replan=7, smooth_days=7)):
            cfg(**ok)

    def test_sensitivity_grid_has_no_repeats_and_no_window_past_its_replanning(self):
        configs = sensitivity_grid()
        self.assertEqual(len(configs), len(set(configs)))
        self.assertEqual([c for c in configs if 0 < c.replan < c.smooth_days], [])
        # q × m × replanning, the stock sensitivity and step λ × window (7, 30, 90 days yearly; 7 and 30
        # monthly) less the 128 runs with λ 0.5 and a 30-day window, which are q × m runs with q 0.5
        self.assertEqual(len(configs), 1024 + 192 + 960 - 128)

    def test_config_validates_new_fields(self):
        for bad in (dict(queue_capture=1.5), dict(queue_capture=-0.1), dict(elasticity_error=0.0),
                    dict(replan_step=0.0), dict(replan_step=1.5), dict(safety_days=0.0), dict(smooth_days=0)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cfg(**bad)


if __name__ == "__main__":
    unittest.main()
