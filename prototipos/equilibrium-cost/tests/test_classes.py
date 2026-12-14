"""Shelf life, the glut scenarios, the over-planning truth and the pinned columns of the current outputs."""
import csv
import unittest
from pathlib import Path

import numpy as np

from eqcost import model
from eqcost.model import GRID_SCENARIOS, Config, buffer_weight, simulate, stock_push
from eqcost.metrics import days_to_clear
from eqcost.report import RUN_FIELDS, class_grid, grid, sensitivity_grid

ROOT = Path(__file__).resolve().parents[1]


def cfg(**kw) -> Config:
    base = dict(variant="timed", epsilon=0.5, g=0.2, lag=0, replan=0, reset=False,
                scenario="noise", stock_days=3.0, noise=0.0)
    return Config(**{**base, **kw})


class ShelfLifeTest(unittest.TestCase):
    def test_defaults_keep_current_behaviour(self):
        c = cfg(noise=0.05)
        self.assertEqual(c.shelf_days, 0)
        self.assertEqual(c.limit_days, 3.0)
        t = simulate([c])
        self.assertTrue(np.all(t.spoiled == 0))

    def test_spoilage_is_fifo(self):
        # demand 1 a day, deliveries 1 a day, the cost stays at 1; the 11 units of day 0 can be sold on
        # days 0 and 1, so the 9 left at the end of day 1 spoil then
        t = simulate([cfg(stock_days=10.0, shelf_days=2)])
        self.assertAlmostEqual(t.stock[0, 0], 10.0)
        self.assertAlmostEqual(t.spoiled[0, 1], 9.0)
        self.assertAlmostEqual(t.stock[0, 1], 1.0)
        rest = np.delete(t.spoiled[0], 1)
        self.assertTrue(np.all(rest == 0), rest[rest != 0][:5])

    def test_inherited_stock_spoils_on_its_last_day(self):
        t = simulate([cfg(stock_days=20.0, shelf_days=7)])
        self.assertEqual(t.spoiled[0, :6].sum(), 0.0)
        self.assertGreater(t.spoiled[0, 6], 0.0)

    def test_conservation_with_spoilage(self):
        c = cfg(variant="proposed", scenario="demand_down", shelf_days=3, safety_days=1.5, noise=0.05, lag=30,
                replan=365)
        t = simulate([c])
        before = np.concatenate([[c.stock_days * 1.0], t.stock[0, :-1]])
        np.testing.assert_allclose(before + t.deliveries[0] - t.withdrawn[0] - t.spoiled[0], t.stock[0], atol=1e-9)
        arrivals = t.deliveries[0].copy()
        arrivals[0] += c.stock_days
        recent = arrivals + np.concatenate([[0.0], arrivals[:-1]])  # days t-1 and t (V = 3)
        self.assertTrue(np.all(t.stock[0] <= recent + 1e-9))

    def test_mixed_batch_matches_single_runs(self):
        a = cfg(variant="proposed", scenario="demand_down", noise=0.05, lag=30, replan=365, stock_days=7.0)
        b = cfg(variant="proposed", scenario="demand_down", noise=0.05, lag=30, replan=365, stock_days=7.0,
                shelf_days=3, safety_days=1.5)
        both = simulate([a, b])
        for k, single in enumerate((simulate([a]), simulate([b]))):
            for name in ("stock", "cost", "spoiled"):
                np.testing.assert_array_equal(getattr(both, name)[k], getattr(single, name)[0], name)

    def test_glut_scenarios_overplan(self):
        self.assertTrue(simulate([cfg(scenario="plan_long")]).overplanned[0, 0])
        t = simulate([cfg(scenario="demand_down")])
        self.assertFalse(t.overplanned[0, 179])
        self.assertTrue(t.overplanned[0, 180])

    def test_validation(self):
        # with a shelf life of V days the stock never holds more than V − 1 days of deliveries, so a safety
        # stock of 6.5 days with V = 7 could never be reached
        for bad in (dict(shelf_days=-1), dict(limit_days=0.0),
                    dict(variant="proposed", shelf_days=7, safety_days=7.0),
                    dict(variant="proposed", shelf_days=7, safety_days=6.5)):
            with self.assertRaises(ValueError, msg=str(bad)):
                cfg(**bad)


def push(stock, deliveries=1.0, planned=1.0, safety=7.0, limit=10.0, band=True, kappa=0.1, share=0.25):
    one = lambda x: np.array([float(x)])  # noqa: E731
    return float(stock_push(one(stock), one(deliveries), one(planned), one(safety), one(limit), one(kappa),
                            one(share), np.array([band]))[0])


class BandTest(unittest.TestCase):
    def test_stock_push_values(self):
        self.assertAlmostEqual(push(24.0), -0.1 * 0.25 * 14 / 7)
        self.assertAlmostEqual(push(24.0, band=False), 0.1 * (7 - 24) / 7)
        self.assertEqual(push(9.0), 0.0)  # inside the band: between 7 and 10
        self.assertAlmostEqual(push(3.0), 0.1 * 4 / 7)

    def test_stock_push_band_closes_after_contraction(self):
        # S_safe = 7 · 1.2 = 8.4 and limit · planned = 7 · 0.8 = 5.6, so S_lim = 8.4: no inverted band
        self.assertAlmostEqual(push(8.0, deliveries=1.2, planned=0.8, limit=7.0), 0.1 * 0.4 / 8.4)
        self.assertAlmostEqual(push(9.0, deliveries=1.2, planned=0.8, limit=7.0), -0.1 * 0.25 * 0.6 / 8.4)

    def test_no_push_inside_the_band(self):
        band = simulate([cfg(variant="proposed", stock_band=True, limit_days=30.0, stock_days=15.0)])
        np.testing.assert_allclose(band.cost[0], 1.0)
        self.assertAlmostEqual(band.stock[0, -1], 15.0)
        plain = simulate([cfg(variant="proposed", limit_days=30.0, stock_days=15.0)])
        self.assertLess(plain.cost[0, 30], 1.0)

    def test_first_day_clearing_delta(self):
        t = simulate([cfg(variant="proposed", stock_band=True, limit_days=10.0, stock_days=24.0)])
        self.assertAlmostEqual(t.delta[0, 0], 0.2 * -0.05, places=12)

    def test_inherited_stock_drains_slowly(self):
        t = simulate([cfg(variant="proposed", stock_band=True, limit_days=30.0, stock_days=60.0, lag=30,
                          replan=365)])
        days = t.stock[0] / t.o_planned[0]
        self.assertLess(days[730], days[0])
        self.assertGreater(days[180], 30.0)
        self.assertGreater(t.cost[0].min(), 0.5)

    def test_band_with_zero_deliveries_is_finite(self):
        model.SCENARIOS["supply_zero"] = {"demand_step": 1.0, "plan_error": 1.0, "supply_factor": 0.0}
        try:
            t = simulate([cfg(variant="proposed", stock_band=True, limit_days=30.0, scenario="supply_zero",
                              noise=0.05, replan=365)])
        finally:
            del model.SCENARIOS["supply_zero"]
        for name in ("cost", "stock", "delta"):
            self.assertTrue(np.all(np.isfinite(getattr(t, name))), name)

    def test_band_validation(self):
        for bad in (dict(variant="timed", stock_band=True, limit_days=30.0),
                    dict(variant="proposed", stock_band=True, limit_days=5.0, safety_days=7.0),
                    dict(variant="proposed", clear_share=0.0)):
            with self.assertRaises(ValueError, msg=str(bad)):
                cfg(**bad)


def buffered(**kw) -> Config:
    return cfg(variant="proposed", stock_band=True, clear_by="plan", limit_days=30.0, **kw)


class BufferTest(unittest.TestCase):
    def test_buffer_weight(self):
        one = lambda x: np.array([float(x)])  # noqa: E731
        for stock, want in ((7.0, 0.0), (10.5, 0.5), (14.0, 1.0), (40.0, 1.0)):
            self.assertAlmostEqual(float(buffer_weight(one(stock), one(7.0), one(30.0))[0]), want)
        self.assertAlmostEqual(float(buffer_weight(one(4.0), one(3.0), one(5.0))[0]), 0.5)

    def test_buffer_holds_the_cost_in_a_glut(self):
        t = simulate([buffered(stock_days=15.0, scenario="demand_down")])
        np.testing.assert_allclose(t.cost[0], 1.0)
        self.assertGreater(t.stock[0, 400], t.stock[0, 179] + 40)

    def test_buffer_clears_by_producing_less(self):
        t = simulate([buffered(stock_days=60.0, replan=365)])
        self.assertAlmostEqual(t.o_planned[0, 365], 1 - 30 / 365, places=9)
        self.assertAlmostEqual(t.q_errors[0, 0], 0.0, places=9)  # the deliberate cut is not a plan error
        np.testing.assert_allclose(t.cost[0, :365], 1.0, atol=1e-9)
        self.assertLess(t.stock[0, 729], t.stock[0, 365] - 20)

    def test_buffer_cut_is_capped(self):
        t = simulate([buffered(stock_days=400.0, replan=365)])
        self.assertAlmostEqual(t.o_planned[0, 365], 0.5, places=9)

    def test_buffer_cuts_do_not_compound(self):
        # the second replanning starts from the base plan (1), not from the cut one (0.5)
        t = simulate([buffered(stock_days=800.0, replan=365)])
        self.assertAlmostEqual(t.o_base[0, 730], 1.0, places=9)
        self.assertAlmostEqual(t.o_planned[0, 730], 0.5, places=9)

    def test_buffer_cost_returns_to_plan_cost(self):
        t = simulate([buffered(scenario="supply_shock")])
        self.assertGreater(t.cost[0].max(), 1.1)
        self.assertLess(abs(t.cost[0, -1] - 1.0), 0.01)

    def test_buffer_with_zero_deliveries_is_finite(self):
        model.SCENARIOS["supply_zero"] = {"demand_step": 1.0, "plan_error": 1.0, "supply_factor": 0.0}
        try:
            t = simulate([buffered(scenario="supply_zero", stock_days=60.0, noise=0.05, replan=365)])
        finally:
            del model.SCENARIOS["supply_zero"]
        for name in ("cost", "stock", "delta", "o_planned"):
            self.assertTrue(np.all(np.isfinite(getattr(t, name))), name)

    def test_buffer_validation(self):
        for bad in (dict(variant="proposed", clear_by="plan"), dict(variant="proposed", stock_band=True,
                                                                   limit_days=30.0, clear_by="price"),
                    dict(variant="proposed", stock_band=True, limit_days=30.0, clear_by="plan", max_cut=0.0),
                    dict(variant="proposed", stock_band=True, limit_days=30.0, clear_by="plan", max_cut=1.5)):
            with self.assertRaises(ValueError, msg=str(bad)):
                cfg(**bad)


class ClassGridTest(unittest.TestCase):
    def test_days_to_clear(self):
        self.assertEqual(days_to_clear(np.array([10.0, 8.0, 5.2, 5.0]), 5.0), 2)  # 5.2 is within 5% of 5
        self.assertIsNone(days_to_clear(np.array([4.0, 6.0]), 5.0))   # did not start above the limit
        self.assertIsNone(days_to_clear(np.array([10.0, 9.0]), 5.0))  # never cleared

    def test_class_grid_counts(self):
        entries = class_grid()
        groups = [e[0] for e in entries]
        self.assertEqual(groups.count("classes"), 4608)
        self.assertEqual(groups.count("semester"), 256)
        self.assertEqual(len(set(entries)), len(entries))
        band = [c for g, _cls, rule, c in entries if rule == "proposed with band"]
        self.assertTrue(band and all(c.stock_band and c.clear_by == "cost" for c in band))
        buffer = [c for g, _cls, rule, c in entries if rule == "proposed with buffer"]
        self.assertTrue(buffer and all(c.stock_band and c.clear_by == "plan" for c in buffer))
        durable = {c.stock_days for g, name, _r, c in entries if name == "durable"}
        self.assertEqual(durable, {7.0, 186.0, 730.0})  # safety stock, inside the band, inherited
        self.assertEqual({c.replan for _g, _cls, _r, c in entries}, {365, 182})
        self.assertEqual({c.scenario for g, _cls, _r, c in entries if g == "semester"}, set(GRID_SCENARIOS))


class CurrentOutputsTest(unittest.TestCase):
    def test_current_grids_keep_four_scenarios_and_columns(self):
        g = grid()
        self.assertEqual(len(g), 8640)
        self.assertEqual({c.scenario for c in g}, set(GRID_SCENARIOS))
        self.assertEqual({c.scenario for c in sensitivity_grid()}, set(GRID_SCENARIOS))
        with open(ROOT / "results" / "runs.csv", encoding="utf-8") as f:
            header = next(csv.reader(f))
        self.assertEqual(list(RUN_FIELDS), header[:len(RUN_FIELDS)])


if __name__ == "__main__":
    unittest.main()
