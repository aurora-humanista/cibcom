"""The 69 goods, the trade margin, imports at e, the plan cost and the plan's closure."""
import csv
import unittest
from pathlib import Path

import numpy as np

import planbr  # noqa: F401  (puts closure-br and equilibrium-cost on sys.path)
from closure.report import load_inputs
from eqcost.report import CLASSES
from planbr.closure import plan_closure
from planbr.data import DATA_DIR, GOODS_TABLE, load_economy, load_goods_table

ROOT = Path(__file__).resolve().parents[1]
HAVE_DATA = (DATA_DIR / "mip2015_67.ods").exists()


@unittest.skipUnless(HAVE_DATA, "closure-br data missing: run closure-br's scripts/fetch.py")
class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.econ = load_economy(DATA_DIR)
        cls.inputs = load_inputs(DATA_DIR)

    def test_69_goods(self):
        self.assertEqual(len(self.econ.goods), 69)
        self.assertTrue(all(int(c[:2]) <= 33 for c in self.econ.codes))

    def test_margin_spread(self):
        e = self.econ
        self.assertAlmostEqual(e.margin_share.sum(), 1.0, places=12)
        hh_dom = e.mip.final_dom["households"]
        margin = [code for code, _ in e.mip.products].index("45801")
        self.assertAlmostEqual(e.margin_dom_total * 365, hh_dom[margin], delta=1e-6 * hh_dom[margin])

    def test_pstar_reproduces_closure_br(self):
        e = self.econ
        individual = self.inputs.splits["base"].occupation_years["individual"]
        rebuilt = 365 * e.pstar.sum() + e.other_household_labour
        self.assertAlmostEqual(rebuilt / individual, 1.0, places=9)

    def test_closure_at_2015(self):
        pc = plan_closure(self.econ, np.ones(69))
        with open(ROOT.parent / "closure-br" / "results" / "closure.csv", encoding="utf-8") as f:
            base = next(r for r in csv.DictReader(f) if r["scenario"] == "baseline" and r["reading"] == "net"
                        and float(r["b"]) == 0.3)
        self.assertAlmostEqual(pc.d[0.3], float(base["d"]), places=6)
        self.assertAlmostEqual(pc.ratio, 1.0, places=6)

    def test_external_balance_is_held_so_a_plan_of_the_same_value_keeps_d(self):
        # the common uses, the external balance included, keep their 2015 size: exports grow to pay for extra
        # imports. A plan that shifts the mix but keeps its value at plan cost (d fixed) then keeps d exactly
        e = self.econ
        plan = np.where(np.arange(69) % 2 == 0, 1.3, 1.0)
        odd = np.arange(69) % 2 == 1
        plan[odd] = 1.0 - (e.pstar[~odd] * 0.3).sum() / e.pstar[odd].sum()  # Σ P*·plan = Σ P*
        self.assertAlmostEqual(float(e.pstar @ plan), float(e.pstar.sum()), places=6)
        self.assertAlmostEqual(plan_closure(e, plan).d[0.3], plan_closure(e, np.ones(69)).d[0.3], places=9)

    def test_extra_imports_need_export_labour(self):
        e = self.econ
        at_2015, more = plan_closure(e, np.ones(69)), plan_closure(e, np.full(69, 1.1))
        domestic_only = float(e.h_prod @ sum(e.mip.final_dom.values()))
        self.assertAlmostEqual(at_2015.occupations_required, domestic_only, delta=1e-6 * domestic_only)
        self.assertGreater(more.occupations_required - at_2015.occupations_required,
                           0.1 * 365 * float(e.h_prod[e.goods] @ e.cons_dom))  # domestic goods labour alone

    def test_closure_moves_with_the_plan(self):
        at_2015, more = plan_closure(self.econ, np.ones(69)), plan_closure(self.econ, np.full(69, 1.1))
        self.assertLess(more.d[0.3], at_2015.d[0.3])
        self.assertGreater(more.ratio, 1.0)

    def test_goods_table(self):
        table = load_goods_table(GOODS_TABLE)
        self.assertEqual([r["code"] for r in table], self.econ.codes)
        self.assertTrue(all(r["product_class"] in CLASSES and r["elasticity"] > 0 for r in table))

    def test_goods_without_imported_consumption(self):
        # 15 goods have no imported household consumption: their plan cost is their domestic labour (with
        # the imported inputs it pulls) plus their margin share
        e = self.econ
        self.assertTrue(np.all(np.isfinite(e.pstar)) and np.all(e.pstar > 0))
        none = np.flatnonzero(e.cons_imp == 0)
        self.assertEqual(len(none), 15)
        margin_day = (e.h_prod[e.margin_index] * e.margin_dom_total
                      + (e.margin_imp_total + e.m[e.margin_index] * e.margin_dom_total) / e.e)
        p = e.goods[none]
        expected = e.h_prod[p] * e.cons_dom[none] + e.m[p] * e.cons_dom[none] / e.e + margin_day * e.margin_share[none]
        np.testing.assert_allclose(e.pstar[none], expected, rtol=1e-12)


if __name__ == "__main__":
    unittest.main()
