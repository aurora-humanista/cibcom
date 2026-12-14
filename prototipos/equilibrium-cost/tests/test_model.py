import unittest

import numpy as np

import eqcost.model as model
from eqcost.model import SCENARIOS, VARIANTS, Config, deliveries_on_plan, simulate

DEFAULTS = dict(variant="timed", epsilon=0.5, g=0.2, lag=30, replan=365, reset=False,
                scenario="plan_short", stock_days=3.0, noise=0.05)


def cfg(**kw) -> Config:
    return Config(**{**DEFAULTS, **kw})


class ModelTest(unittest.TestCase):
    def test_conservation(self):
        configs = [cfg(scenario=s, variant=v) for s in SCENARIOS for v in VARIANTS]
        t = simulate(configs)
        for k, c in enumerate(configs):
            o0 = SCENARIOS[c.scenario]["plan_error"]  # initial planned supply per day
            initial = c.stock_days * o0
            expected = initial + t.deliveries[k].sum() - t.withdrawn[k].sum()
            # absolute tolerance scaled by the total flow: the final stock may be (almost) zero
            self.assertLessEqual(abs(t.stock[k, -1] - expected), 1e-9 * t.deliveries[k].sum(),
                                 msg=f"{c.scenario} {c.variant}")

    def test_deterministic(self):
        configs = [cfg(), cfg(variant="oracle", scenario="supply_shock")]
        a, b = simulate(configs), simulate(configs)
        for name in ("cost", "delta", "latent", "withdrawn", "stock", "deliveries", "o_planned"):
            np.testing.assert_array_equal(getattr(a, name), getattr(b, name))

    def test_observation_uses_only_demand_while_stock_is_available(self):
        # Half the normal supply and no initial stock. Everything sells by noon.
        model.SCENARIOS["half"] = dict(demand_step=1., plan_error=0.5, supply_factor=1.)
        try:
            t = simulate([cfg(scenario="half", lag=0, replan=0, noise=0, stock_days=0, horizon=2)])
        finally:
            del model.SCENARIOS["half"]
        self.assertEqual(t.withdrawn[0,0], 0.5)
        self.assertEqual(t.observed[0,0], 1.0)
        self.assertAlmostEqual(t.cost[0,1],1.1)

    def test_no_delivery_preserves_the_cost_and_no_reading_preserves_orders(self):
        model.SCENARIOS["stop"] = dict(demand_step=1., plan_error=1., supply_factor=0.)
        try:
            t = simulate([cfg(scenario="stop", lag=0, replan=30, noise=0, stock_days=0, horizon=252)])
        finally:
            del model.SCENARIOS["stop"]
        self.assertTrue(np.isnan(t.observed[0,180:240]).all())
        np.testing.assert_allclose(t.cost[0,180:241],1)
        np.testing.assert_allclose(t.o_planned,1)
        self.assertFalse(t.collapsed[0])

    def test_timing_estimate_respects_clock_resolution(self):
        t = simulate([cfg(scenario="plan_short", lag=0, replan=0, stock_days=0, noise=0,
                          horizon=3,variant=v) for v in ("timed","oracle")])
        # 80% of a day rounded up to twenty of twenty-four intervals.
        self.assertAlmostEqual(t.observed[0,0],0.96)
        self.assertAlmostEqual(t.observed[1,0],1)
        self.assertLess(t.cost[0,1],t.cost[1,1])

    def test_stockout_variant_goes_to_the_cap(self):
        t = simulate([cfg(scenario="plan_short", variant="stockout", stock_days=0.0)])
        so = t.stockout[0]
        self.assertTrue(so.any())
        self.assertTrue(np.allclose(t.delta[0, so], 0.10))

    def test_lag_and_reset(self):
        t = simulate([cfg(scenario="plan_short", replan=365, lag=30, reset=True, noise=0.0)])
        o, dlv = t.o_planned[0], t.deliveries[0]
        self.assertEqual(o[364], o[0])
        self.assertNotEqual(o[365], o[364])
        self.assertTrue(np.all(dlv[365:395] == dlv[364]))
        self.assertNotEqual(dlv[395], dlv[394])
        self.assertEqual(t.cost[0, 365], 1.0)

    def test_diagnostic_and_ground_truth(self):
        t = simulate([cfg(scenario="noise", noise=0.0), cfg(scenario="plan_short")])
        self.assertFalse(t.underplanned[0].any())
        self.assertTrue(t.underplanned[1, :365].all())
        for k in range(2):
            for d in np.flatnonzero(t.fired_rate[k]):
                self.assertTrue(t.stockout[k, d - 1] and t.stockout[k, d])

    def test_deliveries_on_plan_accounts_for_lag(self):
        # a plan raised on day 2 is delivered one day later: deliveries are on plan throughout
        d = np.array([[1.0, 1.0, 1.0, 1.2, 1.2]])
        o = np.array([[1.0, 1.0, 1.2, 1.2, 1.2]])
        np.testing.assert_array_equal(deliveries_on_plan(d, o, np.array([1]), np.array([1.0])), [[True] * 5])
        np.testing.assert_array_equal(deliveries_on_plan(d, o, np.array([0]), np.array([1.0])),
                                      [[True, True, False, True, True]])

    def test_underplanned_has_a_dead_band(self):
        # a plan within 1% of demand at P* is not under-planning; 2% short is
        model.SCENARIOS["near"] = {"demand_step": 1.0, "plan_error": 0.995, "supply_factor": 1.0}
        model.SCENARIOS["short2"] = {"demand_step": 1.0, "plan_error": 0.98, "supply_factor": 1.0}
        try:
            t = simulate([cfg(scenario="near", noise=0.0, replan=0), cfg(scenario="short2", noise=0.0, replan=0)])
        finally:
            del model.SCENARIOS["near"], model.SCENARIOS["short2"]
        self.assertFalse(t.underplanned[0].any())
        self.assertTrue(t.underplanned[1].all())

    def test_config_rejects_bad_values(self):
        for bad in (dict(variant="x"), dict(scenario="x"),
                    dict(delta_max=1.0), dict(epsilon=0.0)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cfg(**bad)

    def test_all_signals_keep_unavailable_days_out_of_the_window(self):
        model.SCENARIOS["stop"] = dict(demand_step=1., plan_error=1., supply_factor=0.)
        try:
            t = simulate([cfg(scenario="stop", lag=0, replan=30, noise=0, horizon=246,
                              variant=v) for v in VARIANTS])
        finally:
            del model.SCENARIOS["stop"]
        self.assertTrue(np.isnan(t.observed[:,180:240]).all())
        np.testing.assert_array_equal(t.delta[:,180:240],0.0)
        self.assertTrue(np.all(t.o_planned > 0))
        self.assertTrue(np.isfinite(t.cost).all())


if __name__ == "__main__":
    unittest.main()
