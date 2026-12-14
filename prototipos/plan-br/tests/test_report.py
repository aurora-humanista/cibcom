"""The grid, the outputs of a run, the chart and the per-plan path."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import planbr  # noqa: F401
from planbr import report
from planbr.closure import plan_closure
from planbr.data import DATA_DIR, load_economy, load_goods_table
from planbr.economy import EconomySpec, goods_rows, plan_path

HAVE_DATA = (DATA_DIR / "mip2015_67.ods").exists()
SECTIONS = ("## Setup", "## Does the aggregate plan drift?", "## The deduction d plan by plan",
            "## Shortages and rationing", "## The reserve fund and unspent vouchers", "## Do the goods' plans settle?",
            "## Sensitivity to the elasticities", "## Without the budget")


class GridTest(unittest.TestCase):
    def test_grid(self):
        g = report.grid()
        self.assertEqual({case.rule for case in g}, {"band", "per_class"})
        self.assertEqual(len(g), 288)
        self.assertEqual(len(set(g)), 288)


@unittest.skipUnless(HAVE_DATA, "closure-br data missing: run closure-br's scripts/fetch.py")
class RunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.econ, cls.table = load_economy(DATA_DIR), load_goods_table()
        small = [EconomySpec(r, m, s, 365, 1.0, n) for r in ("band", "per_class") for m in ("plan", "none")
                 for s in ("noise", "supply_cut") for n in (0.05, 0.0)]
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        with mock.patch.object(report, "grid", return_value=small):
            report.run(cls.out, DATA_DIR)
        cls.small = small

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_outputs(self):
        with open(self.out / "economies.csv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.small))
        text = (self.out / "summary.md").read_text(encoding="utf-8")
        for title in SECTIONS:
            self.assertIn(title, text)
        for theme in ("light", "dark"):
            self.assertTrue((self.out / "charts" / f"d-path-{theme}.svg").exists())
        self.assertTrue((self.out / "goods_detail.csv").exists())

    def test_plan_path_at_rest(self):
        path = plan_path(self.econ, self.table, EconomySpec("per_class", "plan", "noise", 365, 1.0, 0.0))
        self.assertEqual(len(path["d03"]), 10)
        np.testing.assert_allclose(path["d03"], plan_closure(self.econ, np.ones(69)).d[0.3], atol=1e-6)

    def test_goods_rows(self):
        rows = goods_rows(self.econ, self.table, EconomySpec("per_class", "plan", "supply_cut", 365, 1.0, 0.05))
        self.assertEqual(len(rows), 69)
        cut = next(r for r in rows if r["code"] == "10911")
        self.assertGreater(cut["cost_max"], 1.05)


if __name__ == "__main__":
    unittest.main()
