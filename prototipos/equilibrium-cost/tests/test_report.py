import csv
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import eqcost.report as report
from eqcost.model import simulate as real_simulate

SECTIONS = ("Does the cost rise during a shortage?", "Informal-market diagnostic", "Fast loop",
            "Slow loop", "Sensitivities", "Waiting list")
CLASS_SECTIONS = ("## Overproduction alarm by product class", "## Shortages by product class",
                  "## Clearing excess stock: through the cost or by producing less",
                  "## A supply cut absorbed by the stock", "## Semi-annual replanning")


class ReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.largest = 0

        def recording(configs):
            cls.largest = max(cls.largest, len(configs))
            return real_simulate(configs)

        real_summary = report._summary

        def keep_summary(rows, sens):
            cls.current_summary = real_summary(rows, sens)
            return cls.current_summary

        with mock.patch.object(report, "simulate", side_effect=recording), \
                mock.patch.object(report, "_summary", side_effect=keep_summary):
            report.run(cls.out, chunk=512)
        with open(cls.out / "runs.csv", encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f))
        with open(cls.out / "classes.csv", encoding="utf-8", newline="") as f:
            cls.classes = list(csv.DictReader(f))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_run_grid_counts_and_memory(self):
        self.assertEqual(set(report.VARIANTS), {"timed","stockout","stock_target","oracle","proposed"})
        self.assertEqual(len(set(report.grid())), 8640)
        self.assertEqual(len(self.rows), 8640)
        self.assertTrue((self.out / "summary.md").exists())
        self.assertLessEqual(self.largest, 512)

    def test_proposed_outputs(self):
        self.assertIn("detect_persist", self.rows[0])
        self.assertIn("false_persist", self.rows[0])
        with open(self.out / "proposed_sensitivity.csv", encoding="utf-8", newline="") as f:
            sens = list(csv.DictReader(f))
        # q × m × replanning (1024 runs); the ablation: no stock term, or a 3-day safety stock, each with
        # q 0 / 0.5 / 1 (192), and the
        # step λ × averaging window for m 1 and 2, yearly (7, 30, 90 days) and monthly (7, 30), less the 128
        # with λ 0.5 and a 30-day window, which are the q × m runs with q 0.5 (832)
        self.assertEqual(len(sens), 1024 + 192 + 832)
        self.assertEqual({r["replan_step"] for r in sens}, {"0.25", "0.5", "1.0"})
        self.assertEqual({r["smooth_days"] for r in sens}, {"7", "30", "90"})
        self.assertEqual({r["queue_capture"] for r in sens}, {"0.0", "0.25", "0.5", "1.0"})
        self.assertEqual({r["elasticity_error"] for r in sens}, {"0.5", "1.0", "2.0", "3.0"})
        self.assertEqual({r["replan"] for r in sens}, {"365", "30"})
        self.assertEqual({(r["kappa"], r["safety_days"]) for r in sens}, {("0.1", "7.0"), ("0.0", "7.0"), ("0.1", "3.0")})
        for col in ("served_at_pstar", "stock_days_mean", "cost_min", "cost_max"):
            self.assertIn(col, self.rows[0])
        self.assertTrue(all(r["variant"] == "proposed" for r in sens))
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        self.assertIn("Ablation", text)

    def test_no_negative_zero_and_reversals_column(self):
        self.assertEqual(report._fmt(-0.00001), "0.0000")
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        self.assertNotIn("-0.0000", text)
        fast = text.split("## Fast loop")[1].split("## Slow loop")[0]
        self.assertIn("reversals per year", fast)
        self.assertIn("step λ", text)

    def test_summary_has_sections(self):
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        for title in SECTIONS:
            self.assertIn(title, text)

    def _baseline(self, **change):
        want = {k: str(v) for k, v in {**report.BASELINE, "scenario": "plan_short", "noise": 0.0, **change}.items()}
        for r in self.rows:
            if all(r[k] == v for k, v in want.items()):
                return r
        raise AssertionError(f"no row for {want}")

    def test_single_good_forecast_tracks_a_stable_target(self):
        r = self._baseline()
        self.assertEqual(r["variant"],"timed")
        self.assertNotEqual(r["q_settle_replans"], "")
        self.assertLess(float(r["q_late_max"]), 0.05)

    def test_slow_loop_table_compares_measurements(self):
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        section = text.split("## Slow loop")[1].split("## Sensitivities")[0]
        for label in report.VARIANTS:
            self.assertIn(label, section)

    def test_fast_loop_runs_do_not_repeat_irrelevant_lags_or_resets(self):
        for r in self.rows:
            if int(r["replan"]) == 0:
                self.assertEqual((int(r["lag"]),r["reset"]),(0,"False"))

    def _class(self, product_class, rule, scenario, noise="0.05", start="safety", epsilon="0.5", replan="365"):
        cls = report.CLASSES[product_class]
        stock = {"safety": cls["safety_days"], "band": (cls["safety_days"] + cls["limit_days"]) / 2,
                 "inherited": 2 * cls["limit_days"]}[start]
        for r in self.classes:
            if (r["group"] == "classes" and r["product_class"] == product_class and r["rule"] == rule
                    and r["scenario"] == scenario and r["noise"] == noise and r["epsilon"] == epsilon
                    and r["replan"] == replan and r["stock_days"] == str(stock)):
                return r
        raise AssertionError(f"no class row for {product_class} {rule} {scenario}")

    def test_summary_keeps_the_current_text_as_its_start(self):
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(self.current_summary))
        for title in CLASS_SECTIONS:
            self.assertIn(title, text[len(self.current_summary):])

    def test_class_outputs(self):
        self.assertEqual(len(self.classes), 4608 + 256)
        # a 7-day safety stock trips the documents' 3-day alarm; a durable's own limit does not
        r = self._class("durable", "proposed", "noise")
        self.assertGreater(int(r["false_over_ks"]), 0)
        self.assertEqual(int(r["false_over_limit"]), 0)
        # the band leaves the glut's extra stock in place
        band = self._class("durable", "proposed with band", "demand_down", noise="0.0")
        plain = self._class("durable", "proposed", "demand_down", noise="0.0")
        self.assertGreater(float(band["stock_days_end"]), float(plain["stock_days_end"]))
        # an inherited stock of 10 days outlives a 7-day shelf life (after a glut alone, the proposed rule's
        # stock reaches the 6-day ceiling only at ε 0.2, and little spoils)
        self.assertGreater(float(self._class("perishable", "proposed", "noise", start="inherited")["spoiled_share"]),
                           0.0)
        self.assertNotEqual(self._class("semidurable", "proposed with band", "noise", noise="0.0",
                                        start="inherited")["clear_days"], "")

    def test_buffer_outputs(self):
        # a perishable glut held at the plan cost spoils more than one discounted away
        held = self._class("perishable", "proposed with buffer", "demand_down")
        discounted = self._class("perishable", "proposed with band", "demand_down")
        self.assertGreater(float(held["spoiled_share"]), float(discounted["spoiled_share"]))
        # an inherited durable stock is cleared by producing less, at about the plan cost
        r = self._class("durable", "proposed with buffer", "noise", noise="0.0", start="inherited")
        self.assertGreater(float(r["cost_min"]), 0.95)
        self.assertAlmostEqual(float(r["plan_min"]), 0.5, places=4)
        self.assertLess(float(r["produced_share"]), 1.0)
        # a supply cut met from a stock inside the band moves the cost less than under the band rule
        self.assertLess(float(self._class("durable", "proposed with buffer", "supply_shock", start="band")["cost_max"]),
                        float(self._class("durable", "proposed with band", "supply_shock", start="band")["cost_max"]))


if __name__ == "__main__":
    unittest.main()
