import json
import re
import unittest

from convbr.report import assemble, count_passes, read_table, render
from convbr.experiments import design
from convbr.brazil import ROOT

RESULTS = ROOT / "results"


class ThresholdTests(unittest.TestCase):
    def test_relaxing_gap_alone_cannot_pass_a_moving_plan(self):
        rows = [
            dict(status="settled", late_gap=0.009),
            dict(status="moving", late_gap=0.001),
            dict(status="quiet_gap", late_gap=0.018),
        ]
        self.assertEqual([count_passes(rows, threshold) for threshold in (0.005, 0.01, 0.02)], [0, 1, 2])


@unittest.skipUnless((RESULTS / "economies.csv").is_file(), "no archived results")
class ResultsTests(unittest.TestCase):
    def test_grid_is_complete_and_the_full_set_was_audited(self):
        rows = read_table(RESULTS, "economies")
        cases = design()
        self.assertEqual(len(rows), len(cases))
        for row, (section, spec) in zip(rows, cases):
            self.assertEqual(row["section"], section)
            for k, v in vars(spec).items():
                self.assertEqual(row[k], v)
            self.assertLessEqual(row["max_violation"], 1e-6)
            self.assertLessEqual(
                max(row[k] for k in ("ore_peak", "water_peak", "work_peak", "capacity_peak")), 1.000001
            )
            self.assertGreaterEqual(row["min_reserve_days"], 0.2 * spec.reserve_days - 1e-6)
            self.assertAlmostEqual(row["draw_days"], row["refill_days"], places=6)

    def test_panel_is_standalone_and_data_come_from_the_csv(self):
        data = assemble(RESULTS)
        summary, page = render(RESULTS)
        self.assertIn("equilíbrio", page)
        self.assertIn("Mercados", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("fetch(", page)
        self.assertNotIn("{{", page)
        embedded = re.search(r'<script type="application/json" id="model">(.*?)</script>', page, flags=re.S)
        self.assertIsNotNone(embedded)
        self.assertEqual(json.loads(embedded.group(1)), data)
        self.assertEqual(len(data["ref"]), 30)
        self.assertEqual(len(data["stress"]), 1215)
        self.assertEqual(len(data["pilot"]), 10)
        self.assertEqual(len(data["project"]), 6)
        self.assertEqual(len(data["cross"]), 6)
        self.assertEqual(len(data["holdout"]), 6)
        self.assertEqual(len(data["shortage"]), 3)
        self.assertIn("Trocas simultâneas", summary)
        for name, text in (("summary.md", summary), ("painel.html", page)):
            if (RESULTS / name).exists():
                self.assertEqual((RESULTS / name).read_text(encoding="utf-8"), text, name)

    def test_published_comparisons_match_the_aggregated_rows(self):
        records = assemble(RESULTS)
        control = {(c["shop"], c["rule"]): c["passes"] for c in records["cross"]}
        self.assertEqual(
            control,
            {
                ("timed", "curves"): 26,
                ("arrivals", "curves"): 26,
                ("band", "curves"): 27,
                ("timed", "band"): 9,
                ("arrivals", "band"): 9,
                ("band", "band"): 9,
            },
        )
        fresh = {(r["shop"], r["rule"]): r for r in records["holdout"]}
        self.assertEqual(set(fresh), set(control))
        self.assertTrue(all(r["n"] == 20 for r in fresh.values()))
        self.assertEqual(fresh["timed", "curves"]["passes"], 20)
        self.assertEqual(fresh["band", "band"]["passes"], 20)
        for window, expected in ((30, 66), (90, 87), (180, 88)):
            block = [r for r in records["stress"] if r["rule"] == "curves" and r["window"] == window]
            self.assertEqual((count_passes(block), len(block)), (expected, 135))
        focus = next(r for r in records["project"] if r["scenario"] == "combined")
        self.assertEqual(focus["settled_day"], 1080)
        self.assertAlmostEqual(focus["consumed"], 0.9911278, places=6)
        self.assertAlmostEqual(focus["end_gap"], 0.000257707, places=7)

    def test_service_and_stability_are_separate_measurements(self):
        data = assemble(RESULTS)
        groups = data["outcomes"]
        self.assertEqual(
            [(x["status"], x["count"]) for x in groups], [("settled", 87), ("moving", 25), ("quiet_gap", 23)]
        )
        for x in groups:
            self.assertTrue(0 < x["consumed"] < 1)
        window = [r for r in data["stress"] if r["rule"] == "curves" and r["window"] == 90]
        from statistics import median

        outside = [r["consumed"] for r in window if r["status"] != "settled"]
        self.assertAlmostEqual(median(outside), 0.990576497, places=8)
        self.assertAlmostEqual(groups[0]["consumed"], 0.9913821082, places=8)

    def test_pilot_keeps_ore_and_hours_and_the_two_step_cycle(self):
        rows = read_table(RESULTS, "pilot_paths")
        for r in rows:
            self.assertAlmostEqual(2 * r["p"] + r["q"], 400.0, places=5)
            self.assertAlmostEqual(10 * (r["p"] + r["q"]) + r["other"], 5400.0, places=4)
            if r["method"] == "fixed":
                self.assertEqual(r["p"], 100 if r["period"] % 2 == 0 else 96)
