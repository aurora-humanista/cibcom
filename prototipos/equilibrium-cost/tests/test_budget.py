"""The budget that couples the runs of a group (one economy of many goods) and per-run noise paths."""
import csv
import unittest
from pathlib import Path

import numpy as np

from eqcost.model import Config, simulate
from eqcost.report import CLASS_COLUMNS, CLASS_METRICS

ROOT = Path(__file__).resolve().parents[1]


def cfg(**kw) -> Config:
    base = dict(variant="proposed", epsilon=0.5, g=0.2, lag=30, replan=365, reset=False,
                scenario="noise", stock_days=7.0, noise=0.05)
    return Config(**{**base, **kw})


def group(weights, scenarios, mode="plan", group_id=0, **kw) -> list[Config]:
    return [cfg(scenario=s, budget_group=group_id, budget_weight=w, budget_mode=mode, noise_stream=i + 1 + 10 * group_id,
                **kw) for i, (w, s) in enumerate(zip(weights, scenarios))]


class BudgetTest(unittest.TestCase):
    def test_class_columns_frozen(self):
        with open(ROOT / "results" / "classes.csv", encoding="utf-8") as f:
            header = next(csv.reader(f))
        self.assertEqual(list(CLASS_COLUMNS), header[:len(header) - len(CLASS_METRICS)])

    def test_stream_zero_is_the_shared_path(self):
        a, b = simulate([cfg()]), simulate([cfg(noise_stream=0)])
        np.testing.assert_array_equal(a.latent, b.latent)

    def test_streams_differ(self):
        t = simulate([cfg(noise_stream=1), cfg(noise_stream=2)])
        self.assertFalse(np.array_equal(t.latent[0], t.latent[1]))

    def test_decoupled_equivalence(self):
        runs = [cfg(noise_stream=k, scenario=s) for k, s in ((1, "noise"), (2, "supply_shock"), (3, "plan_short"))]
        both = simulate(runs)
        for k, c in enumerate(runs):
            alone = simulate([c])
            for name in ("cost", "stock", "latent"):
                np.testing.assert_array_equal(getattr(both, name)[k], getattr(alone, name)[0], name)

    def test_budget_identity(self):
        weights = (0.5, 1.0, 2.0, 4.0)
        scenarios = ("noise", "supply_shock", "demand_up", "plan_short")
        for mode in ("plan", "fixed"):
            t = simulate(group(weights, scenarios, mode=mode))
            w = np.array(weights)[:, None]
            spent = (w * t.cost * t.latent).sum(0)
            budget = (w * t.o_base).sum(0) if mode == "plan" else np.full(spent.shape, sum(weights))
            np.testing.assert_allclose(spent, budget, rtol=1e-12, err_msg=mode)

    def test_fixed_mode_keeps_plan_value(self):
        weights = (1.0, 2.0, 3.0, 4.0)
        t = simulate(group(weights, ("plan_short", "plan_long", "plan_short", "plan_long"), mode="fixed", noise=0.0))
        value = (np.array(weights)[:, None] * t.o_base).sum(0)
        for day in range(365, 3650, 365):
            self.assertAlmostEqual(value[day], sum(weights), places=9, msg=day)

    def test_budget_cross_effect(self):
        coupled = simulate(group((1.0, 1.0), ("supply_shock", "noise"), noise=0.0))
        self.assertLess(coupled.cost[1, 180:240].min(), 0.99)
        alone = simulate([cfg(scenario="noise", noise=0.0)])
        np.testing.assert_allclose(alone.cost[0, 180:240], 1.0)

    def test_economies_in_one_batch(self):
        g0 = group((1.0, 2.0, 3.0), ("noise", "supply_shock", "plan_short"), group_id=0)
        g1 = group((3.0, 1.0, 1.0), ("demand_up", "noise", "plan_long"), group_id=1, epsilon=1.0)
        both = simulate(g0 + g1)
        for runs, rows in ((g0, slice(0, 3)), (g1, slice(3, 6))):
            alone = simulate(runs)
            for name in ("cost", "stock", "latent", "lam"):
                np.testing.assert_array_equal(getattr(both, name)[rows], getattr(alone, name), name)

    def test_exploding_costs_stay_finite(self):
        # Tiny budget shares let costs climb far before the common budget binds.
        runs = group((1e-12, 1.0, 1e-12), ("supply_shock", "plan_long", "noise"),
                     variant="stockout", epsilon=0.02, g=0.1, replan=0,
                     reset=False, stock_days=0.0, horizon=500)
        t = simulate(runs)
        self.assertGreater(t.cost.max(), 1e3)
        for name in ("cost", "latent", "lam"):
            self.assertTrue(np.all(np.isfinite(getattr(t, name))), name)

    def test_group_needs_one_replan_interval(self):
        runs = group((1.0, 1.0), ("noise", "noise"))
        runs[1] = cfg(budget_group=0, budget_weight=1.0, budget_mode="plan", noise_stream=2, replan=182)
        with self.assertRaises(ValueError):
            simulate(runs)

    def test_budget_validation(self):
        for bad in (dict(noise_stream=-1), dict(budget_mode="price", budget_group=0, budget_weight=1.0),
                    dict(budget_mode="plan"), dict(budget_mode="plan", budget_group=0),
                    dict(budget_group=0, budget_weight=1.0)):
            with self.assertRaises(ValueError, msg=str(bad)):
                cfg(**bad)

    def test_ungrouped_lambda_is_one(self):
        t = simulate([cfg()])
        np.testing.assert_array_equal(t.lam, 1.0)


if __name__ == "__main__":
    unittest.main()
