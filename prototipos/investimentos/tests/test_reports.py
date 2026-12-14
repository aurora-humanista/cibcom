import unittest
from math import fsum
from ferrovia.model import Case, Policy
from ferrovia.reports import loss, blend, History, series, summarize, experiment
from ferrovia.review import evaluate


class ReportTests(unittest.TestCase):
    def test_expected_brier_penalty_is_squared_distortion(self):
        for true in (0, 0.1, 0.4, 0.9, 1):
            for p in (0, 0.25, 0.45, 0.85, 1):
                score = true * loss(p, True) + (1 - true) * loss(p, False)
                self.assertAlmostEqual(score, true * (1 - true) + (p - true) ** 2)
        for p in (-0.01, 1.01, float("nan")):
            with self.assertRaises(ValueError):
                loss(p, True)

    def test_only_resolved_comparable_events_affect_future_weights(self):
        h = History()
        reports = (0.9, 0.1, 0.4)
        first = h.weights()
        self.assertEqual(first[0], first[1])
        h.resolve(reports, None)
        self.assertEqual(h.weights(), first)
        h.resolve(reports, False)
        self.assertLess(h.weights()[0], h.weights()[1])
        self.assertAlmostEqual(fsum(h.weights()), 1.0)
        self.assertAlmostEqual(blend(reports, first), sum(reports) / 3)
        self.assertAlmostEqual(blend(reports, first, exclude=0), 0.25)

    def test_evaluation_does_not_replace_reported_prior(self):
        real = Case(prior=0.15)
        plan = Policy(Case(prior=0.9))
        self.assertGreater(evaluate(plan, real), Policy(real).value())
        self.assertAlmostEqual(evaluate(Policy(real), real), Policy(real).value())

    def test_identical_conditions_in_all_arms_and_no_future_leakage(self):
        draws = series(n=12, seed=24)
        rows = experiment(draws)
        self.assertEqual(rows, experiment(draws))
        results = summarize(rows)
        self.assertEqual(
            {r["rule"] for r in results},
            {"sponsor", "equal", "history", "independent", "joint_bias", "honest"},
        )
        self.assertTrue(all(r["count"] == 12 for r in results))
        for i, event in enumerate(draws):
            same = [x for x in rows if x["episode"] == i + 1]
            self.assertEqual(len({(x["signal"], x["high"], x["true_prob"]) for x in same}), 1)
            clean = next(x for x in same if x["rule"] == "honest")
            self.assertAlmostEqual(clean["report_1"], event.reports[0])
            self.assertAlmostEqual(next(x for x in same if x["rule"] == "independent")["weight_1"], 0.0)
            self.assertTrue(all(x["excess"] >= -1e-7 for x in same))
        from dataclasses import replace

        altered = [replace(draws[0], high=not draws[0].high), *draws[1:]]
        rerun = experiment(altered)
        for a, b in zip(rows, rerun):
            if a["episode"] == 1:
                for key in ("forecast", "choice", "expected_cost", "weight_1"):
                    self.assertEqual(a[key], b[key])
        self.assertNotEqual(
            [a["weight_1"] for a in rows if a["rule"] == "history"],
            [a["weight_1"] for a in rerun if a["rule"] == "history"],
        )
