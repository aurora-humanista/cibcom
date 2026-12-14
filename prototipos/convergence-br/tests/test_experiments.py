import csv
from dataclasses import replace
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from convbr.experiments import design, export, evaluate, pilot_rows
from convbr.scenarios import RULES, SCENARIOS, Spec


class ExperimentTests(unittest.TestCase):
    def test_design_is_paired_unique_and_covers_each_question(self):
        cases = design()
        self.assertEqual(len({s for _, s in cases}), len(cases))
        main = [s for section, s in cases if section == "reference"]
        self.assertEqual({(s.rule, s.scenario) for s in main}, {(r, c) for r in RULES for c in SCENARIOS})
        self.assertEqual(len(main), len(RULES) * len(SCENARIOS))
        stress = [s for section, s in cases if section == "stress"]

        def keys(r):
            return {(s.seed, s.gain, s.lag_scale, s.elasticity_error) for s in stress if s.rule == r}

        self.assertEqual(len(keys("curves")), 5 * 3**3)
        self.assertEqual(keys("curves"), keys("transfer"))
        self.assertEqual(keys("curves"), keys("band"))
        for rule in ("curves", "band"):
            for window in (90, 180):
                followup = {
                    s for section, s in cases if section == "window" and s.rule == rule and s.window == window
                }
                self.assertEqual(followup, {replace(s, window=window) for s in stress if s.rule == rule})
        others = [s for section, s in cases if section == "sensitivity"]
        self.assertTrue({0, 5, 15} <= {s.reserve_days for s in others})
        self.assertTrue({0, 1} <= {s.substitution for s in others})
        self.assertTrue({60, 365} <= {s.replan for s in others})

    def test_pilot_keeps_failures_and_their_last_valid_state(self):
        summary, paths = pilot_rows()
        self.assertTrue(any(d["status"] == "outside_domain" for d in summary))
        self.assertTrue(any(d["status"] == "cycle" for d in summary))
        self.assertIn(16, [d["settled_at"] for d in summary])
        self.assertEqual(sum(d["observations"] for d in summary), len(paths))

    def test_reference_exports_preserve_units_and_review_dates(self):
        sample = Spec(scenario="combined", rule="curves", horizon=720)
        result = evaluate(("reference", sample))
        self.assertEqual(len(result.goods), 69)
        self.assertEqual(len(result.periods), 6)
        self.assertEqual(sum(r["days"] for r in result.periods), 720)
        self.assertEqual(result.summary["rule"], "curves")
        self.assertEqual(result.summary["section"], "reference")
        self.assertAlmostEqual(sum(r["weight"] for r in result.goods), 1)
        self.assertAlmostEqual(
            sum(r["weight"] * r["withdrawn"] for r in result.goods), result.summary["consumed"]
        )
        with TemporaryDirectory() as d:
            export(Path(d), [result])
            for name, count in (("economies", 1), ("periods", 6), ("goods", 69)):
                with (Path(d) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
                    self.assertEqual(len(list(csv.DictReader(f))), count)
            self.assertTrue((Path(d) / "pilot.csv").exists())
            self.assertTrue((Path(d) / "pilot_paths.csv").exists())
