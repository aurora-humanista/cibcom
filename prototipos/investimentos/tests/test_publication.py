import csv
import json
from pathlib import Path
import re
import tempfile
import unittest

from ferrovia.experiments import build, cases, grid, grid_summary, reviews

ROOT = Path(__file__).resolve().parents[1]


class PublicChecks(unittest.TestCase):
    def test_all_menus_offer_only_feasible_choices(self):
        data, ledger = cases(priors=(0.65,))
        self.assertEqual(len(data), 4)
        self.assertTrue(len(ledger) > 0)
        first = data["8-65-1"]
        self.assertEqual(first["initial"], "start")
        self.assertAlmostEqual(first["baseline"], 1168.3567434025)
        self.assertAlmostEqual(first["no_rail"], 1114.5144722495)
        self.assertAlmostEqual(first["baseline"] - first["choices"][0]["cost"], first["planned"])
        for group in data.values():
            self.assertGreaterEqual(group["no_rail"] + 1e-8, group["choices"][0]["cost"])
            self.assertGreaterEqual(group["baseline"] + 1e-8, group["no_rail"])
        self.assertEqual(first["signals"][0]["menu"][0]["move"], "protect")
        self.assertEqual(first["signals"][1]["menu"][0]["move"], "line")
        self.assertEqual(data["20-65-1"]["signals"][0]["menu"][0]["move"], "spur+dryer")
        for case in data.values():
            for signal in case["signals"]:
                self.assertEqual(signal["menu"][0]["gap"], 0)
                for option in signal["menu"]:
                    self.assertEqual(len(option["paths"]), 2)
                    for path in option["paths"]:
                        self.assertEqual(len(path["years"]), 6)
                        self.assertAlmostEqual(
                            path["net"], case["planned"] - option["gap"] + path["news"], places=4
                        )

    def test_sensitivity_grid_is_paired(self):
        subset = list(grid(priors=(0.65,), horizons=(6,), rates=(0.02,), stocks=(6,)))
        self.assertEqual(len(subset), 6)
        for r in subset:
            self.assertLessEqual(r["cost"], r["without_rail"] + 1e-7)
            self.assertLessEqual(r["cost"], r["without_spur"] + 1e-7)
        self.assertEqual(grid_summary(subset)["count"], 6)

    def test_audit_examples_cannot_grade_disputed_records(self):
        data = reviews()
        self.assertTrue(
            {"publish", "verify", "review", "explain", "reconcile"} <= {x["status"] for x in data}
        )
        self.assertTrue(all(x["score"] is None for x in data if x["status"] == "verify"))
        self.assertTrue(any(x["gap"] > 0 and x["net"] > 0 for x in data))

    def test_offline_publication_is_generated_from_the_record(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            build(out, small=True)
            page = (out / "painel.html").read_text("utf8")
            self.assertIn("Cibcom", page)
            self.assertNotIn("CiberCom", page)
            self.assertNotIn("fetch(", page)
            self.assertNotIn("{{", page)
            data = json.loads(
                re.search(r'<script type="application/json" id="model">(.*?)</script>', page, re.S)[1]
            )
            for key, name in [("audit", "revisao"), ("summaries", "previsoes")]:
                with (out / (name + ".csv")).open(encoding="utf8") as f:
                    items = list(csv.DictReader(f))
                if key == "summaries":
                    self.assertEqual(len(items), sum(r["count"] for r in data[key]))
                else:
                    self.assertEqual([r["status"] for r in data[key]], [r["status"] for r in items])
            self.assertEqual(data["packages"]["10"]["best"]["names"], "BC")
            self.assertEqual(data["packages"]["10"]["loss"], 50)
            self.assertIn("B + C", (out / "resumo.md").read_text("utf8"))
