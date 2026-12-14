import unittest
from math import fsum
from ferrovia import experiments
from ferrovia.reports import series, experiment


class DisclosureTests(unittest.TestCase):
    def test_reconstruct_every_forecast_from_sealed_weights(self):
        rows = experiment(series(n=10))
        for r in rows:
            w = [r["weight_" + str(i)] for i in (1, 2, 3)]
            self.assertTrue(all(x >= 0 for x in w))
            self.assertAlmostEqual(fsum(w), 1)
            self.assertAlmostEqual(fsum(x * r[f"report_{i}"] for i, x in enumerate(w, 1)), r["forecast"])
            if r["rule"] in ("independent", "joint_bias"):
                self.assertEqual(w[0], 0)
            if r["episode"] == 1 and r["rule"] == "independent":
                self.assertEqual(w[1], w[2])

    def test_sole_operator_cannot_release_steel_on_paper(self):
        records = experiments.delays()
        self.assertEqual([x["delay"] for x in records], list(range(5)))
        self.assertTrue(all(r["delivered"] == 112 for r in records))
        self.assertEqual(records[0]["dryer_start"], 4)
        self.assertAlmostEqual(records[0]["loss"], 0)
        self.assertAlmostEqual(records[1]["loss"], 32.3292859513)
        self.assertEqual(records[-1]["recovered"], 0)
        self.assertIsNone(records[-1]["available"])
        for d, x in enumerate(records):
            self.assertEqual(x["available"], 4 + d if d < 4 else None)
            self.assertEqual(x["recovered"], 4 if d < 4 else 0)
            self.assertAlmostEqual(x["loss"], records[0]["net"] - x["net"])
            self.assertAlmostEqual(x["extra_expected"], x["loss"])
            if d:
                self.assertGreater(x["loss"], records[d - 1]["loss"])
                self.assertIsNone(x["dryer_start"])

    def test_best_response_when_sponsor_benefits_from_approval(self):
        from ferrovia import reports

        trials = reports.manipulation()
        self.assertEqual(len(trials), 3 * 101)
        for motive in (0, 4, 20):
            choices = reports.responses(trials, motive)
            self.assertEqual(len(choices), 3)
            for opt in choices:
                variants = [t for t in trials if t["rule"] == opt["rule"]]
                self.assertEqual(len(variants), 101)
                self.assertAlmostEqual(
                    max(motive * t["starts"] - t["penalty"] for t in variants),
                    motive * opt["starts"] - opt["penalty"],
                )
                if motive == 0 or opt["rule"] == "independent":
                    self.assertAlmostEqual(opt["report"], 0.4)
                    self.assertAlmostEqual(opt["excess"], 0)
                if motive == 4 and opt["rule"] == "sponsor":
                    self.assertAlmostEqual(opt["report"], 0.46)
                    self.assertAlmostEqual(opt["excess"], 13.9466042443)
                    self.assertAlmostEqual(opt["penalty"], 0.36)
        independent = [r for r in trials if r["rule"] == "independent"]
        self.assertEqual({r["forecast"] for r in independent}, {0.4})
        self.assertFalse(any(r["starts"] for r in independent))
