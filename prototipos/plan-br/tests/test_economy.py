"""Economies of 69 goods: per-good scenarios, configs, metrics and batches."""
import math
import unittest
from unittest import mock

import numpy as np

import planbr  # noqa: F401
from eqcost import model
from eqcost.model import simulate
from planbr import economy
from planbr.closure import plan_closure
from planbr.data import DATA_DIR, align_table, load_economy, load_goods_table
from planbr.economy import EconomySpec, economy_configs, economy_metrics, good_scenario, run_economies

HAVE_DATA = (DATA_DIR / "mip2015_67.ods").exists()


class ScenarioTest(unittest.TestCase):
    def test_good_scenario(self):
        self.assertEqual(good_scenario("demand_shift", "perishable", "10911", 0), "demand_down")
        self.assertEqual(good_scenario("demand_shift", "perishable_slow", "01911", 0), "demand_down")
        self.assertEqual(good_scenario("demand_shift", "durable", "29911", 0), "demand_up")
        self.assertEqual(good_scenario("demand_shift", "semidurable", "14001", 0), "noise")
        self.assertEqual(good_scenario("supply_cut", "perishable", "10911", 0), "supply_shock")
        self.assertEqual(good_scenario("supply_cut", "perishable_slow", "01922", 0), "supply_shock")
        self.assertEqual(good_scenario("supply_cut", "semidurable", "14001", 0), "noise")
        self.assertEqual(good_scenario("plan_mix", "durable", "29911", 4), "plan_short")
        self.assertEqual(good_scenario("plan_mix", "durable", "29911", 5), "plan_long")
        self.assertEqual(good_scenario("noise", "durable", "29911", 5), "noise")


@unittest.skipUnless(HAVE_DATA, "closure-br data missing: run closure-br's scripts/fetch.py")
class EconomyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.econ = load_economy(DATA_DIR)
        cls.table = load_goods_table()

    def spec(self, **kw) -> EconomySpec:
        base = dict(rule="per_class", budget_mode="plan", scenario="noise", replan=365, elasticity_scale=1.0, noise=0.0)
        return EconomySpec(**{**base, **kw})

    def test_goods_table_is_matched_by_code(self):
        # goods.csv says "edit freely": reordered rows must not hand a good another good's plan cost
        shuffled = list(reversed(self.table))
        with self.assertRaises(ValueError):
            economy_configs(self.econ, shuffled, self.spec(), group=0)
        self.assertEqual([r["code"] for r in align_table(self.econ, shuffled)], self.econ.codes)
        with self.assertRaises(ValueError):
            align_table(self.econ, self.table[1:])

    def test_economy_configs(self):
        per_class = economy_configs(self.econ, self.table, self.spec(), group=3)
        self.assertEqual(len(per_class), 69)
        for c, row in zip(per_class, self.table):
            lasting = row["product_class"] in ("semidurable", "durable")
            self.assertEqual(c.clear_by, "plan" if lasting else "cost")
            self.assertTrue(c.stock_band)
            self.assertEqual(c.budget_group, 3)
        np.testing.assert_array_equal([c.budget_weight for c in per_class], self.econ.pstar)
        band = economy_configs(self.econ, self.table, self.spec(rule="band"), group=0)
        self.assertTrue(all(c.stock_band and c.clear_by == "cost" for c in band))
        independent = economy_configs(self.econ, self.table, self.spec(rule="band", budget_mode="none"), group=0)
        self.assertTrue(all(c.stock_band and c.budget_group == -1 and c.budget_weight == 0 for c in independent))

    def test_metrics_at_rest(self):
        row = run_economies(self.econ, self.table, [self.spec()])[0]
        self.assertAlmostEqual(row["drift_final"], 0.0, places=6)
        self.assertAlmostEqual(row["d03_final"], plan_closure(self.econ, np.ones(69)).d[0.3], places=6)
        self.assertEqual(row["unmet_share"], 0.0)
        self.assertAlmostEqual(row["consumed_vs_2015"], 1.0, places=9)
        self.assertAlmostEqual(row["shortfall_at_pstar"], 0.0, places=9)

    def test_shortfall_has_no_noise_floor(self):
        # the demand of reference carries each good's daily noise, so a day when demand dips below its mean is
        # not a shortfall (without that, noise alone gave about 0.02)
        row = run_economies(self.econ, self.table, [self.spec(rule="band", noise=0.05)])[0]
        self.assertEqual(row["stockout_days"], 0)
        self.assertLess(row["shortfall_at_pstar"], 0.01)  # what is left is rationing by costs of 0.90 to 1.12

    def test_shortfall_is_not_inflated_by_near_free_goods(self):
        # Give one good an extremely low cost in a synthetic counter record.
        # Its reference quantity at plan cost remains finite.
        spec = self.spec(rule="band", budget_mode="fixed", scenario="supply_cut")
        t = simulate(economy_configs(self.econ, self.table, spec, group=0))
        j = int(np.argmax(self.econ.pstar))
        t.cost[j] = 1e-9
        t.latent[j] = 1e9
        t.unmet[j] = t.latent[j] - t.withdrawn[j]
        row = economy_metrics(self.econ, self.table, spec, t, slice(0,69))
        self.assertGreater(row["unmet_share"], 0.9)
        self.assertLess(row["shortfall_at_pstar"], row["unmet_share"])
        self.assertGreater(row["shortfall_at_pstar"], 0.0)

    def test_consumption_is_against_2015_and_small_excess_is_not_counted(self):
        spec = self.spec(rule="band", scenario="demand_shift", noise=0.05)
        t = simulate(economy_configs(self.econ, self.table, spec, group=0))
        row = economy_metrics(self.econ, self.table, spec, t, slice(0, 69))
        w = self.econ.pstar[:, None]
        self.assertAlmostEqual(row["consumed_vs_2015"], (w * t.withdrawn).sum() / (w.sum() * t.cost.shape[1]), places=12)
        at_rest = run_economies(self.econ, self.table, [self.spec(noise=0.05)])[0]
        self.assertEqual(at_rest["ratio_over_1pct"], 0)  # the noise moves the ratio by hundredths of a percent

    def test_consumption_uses_a_fixed_denominator_even_when_the_budget_contracts(self):
        spec = self.spec(rule="band", scenario="noise")
        t = simulate(economy_configs(self.econ, self.table, spec, group=0))
        t.o_base *= 0.65
        t.withdrawn *= 0.65
        row = economy_metrics(self.econ, self.table, spec, t, slice(0,69))
        self.assertAlmostEqual(row["drift_final"], -0.35)
        self.assertAlmostEqual(row["consumed_vs_2015"], 0.65)
        self.assertAlmostEqual(row["served_at_pstar"], 1.0)

    def test_supply_cut_shows_and_spreads(self):
        configs = economy_configs(self.econ, self.table, self.spec(scenario="supply_cut"), group=0)
        t = simulate(configs)
        cut = self.econ.codes.index("10911")
        spared = next(i for i, r in enumerate(self.table) if r["product_class"] == "durable")
        self.assertGreater(t.cost[cut, 180:300].max(), 1.05)
        self.assertLess(t.cost[spared, 180:300].min(), 1.0)  # the budget moves the other goods too
        metrics = economy_metrics(self.econ, self.table, self.spec(scenario="supply_cut"), t, slice(0, 69))
        self.assertLess(metrics["served_at_pstar"], 1.0)

    def test_batches_match(self):
        specs = [self.spec(scenario=s, noise=0.05) for s in ("noise", "supply_cut", "plan_mix")]
        one = run_economies(self.econ, self.table, specs, per_batch=1)
        three = run_economies(self.econ, self.table, specs, per_batch=3)
        self.assertEqual(one, three)

    def test_collapsed_good_is_finite(self):
        model.SCENARIOS["vanish"] = {"demand_step": 0.0, "plan_error": 1.0, "supply_factor": 1.0}
        real = economy.good_scenario
        try:
            with mock.patch.object(economy, "good_scenario",
                                   side_effect=lambda s, cls, code, i: "vanish" if i == 0 else real(s, cls, code, i)):
                row = run_economies(self.econ, self.table, [self.spec(replan=182)])[0]
        finally:
            del model.SCENARIOS["vanish"]
        for key, value in row.items():
            if isinstance(value, float):
                self.assertTrue(math.isfinite(value), key)


if __name__ == "__main__":
    unittest.main()
