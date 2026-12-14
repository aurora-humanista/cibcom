import tempfile
import unittest
from pathlib import Path

import numpy as np

from closure.categories import CATEGORIES, load_rules, split
from closure.ibge import FINAL_USES, Mip, load_mip, load_tru_va
from closure.model import (
    FinalUseCosts,
    embodied_by_product,
    final_use_costs,
    imports_per_unit,
    labour_coefficients,
    leontief_inverse,
)
from closure.sources import DATA_FILES

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RULES = ROOT / "categories.csv"
HAVE_DATA = all((DATA / name).exists() for name in DATA_FILES.values())


class ToyModelTest(unittest.TestCase):
    def test_embodied_toy(self):
        A = np.array([[0.1, 0.2], [0.3, 0.1]])
        l = labour_coefficients(np.array([100.0, 200.0]), np.array([10.0, 40.0]), ["0191", "0192"])
        np.testing.assert_allclose(l, [0.1, 0.2])
        h = embodied_by_product(l, leontief_inverse(A), np.eye(2))
        np.testing.assert_allclose(h, [0.2, 0.2666667], atol=1e-7)

    def test_labour_coefficients_rejects_zero_output(self):
        with self.assertRaises(ValueError) as cm:
            labour_coefficients(np.array([100.0, 0.0]), np.array([10.0, 40.0]), ["0191", "0192"])
        self.assertIn("0192", str(cm.exception))

    def test_split_toy(self):
        zero = np.zeros(2)
        domestic = {k: zero for k in FINAL_USES}
        imported = {k: zero for k in FINAL_USES}
        # inventories fall by 1, as they did in 2015
        domestic = {**domestic, "households": np.array([10.0, 20.0]), "gfcf": np.array([5.0, 0.0]),
                    "inventories": np.array([-1.0, 0.0]), "exports": np.array([8.0, 0.0])}
        imported = {**imported, "households": np.array([4.0, 0.0]), "exports": np.array([2.0, 0.0])}
        costs = FinalUseCosts(domestic=domestic, imported=imported, e=2.0)
        rules = {(k, "*"): "administration" for k in FINAL_USES}
        rules.update({("households", "*"): "individual", ("gfcf", "*"): "investment",
                      ("inventories", "*"): "investment"})
        s = split(costs, rules, ["p1", "p2"])
        self.assertAlmostEqual(s.occupation_years["individual"], 30.0 + 4.0 / 2.0)
        self.assertAlmostEqual(s.occupation_years["investment"], 5.0 - 1.0)
        # e is net of the exports' own imported content, so only other uses' imports are paid
        self.assertAlmostEqual(s.occupation_years["external_balance"], 8.0 - 4.0 / 2.0)
        self.assertAlmostEqual(s.total, 10.0 + 20.0 + 5.0 - 1.0 + 8.0)
        self.assertAlmostEqual(s.c, 32.0 / 42.0)
        self.assertAlmostEqual(s.i, 4.0 / 42.0)
        self.assertAlmostEqual(s.f, 1.0 - 32.0 / 42.0)
        self.assertAlmostEqual(s.i_fixed, 5.0 / 42.0)  # gross fixed capital formation only

    def test_unknown_variant_raises(self):
        with self.assertRaises(ValueError):
            load_rules(RULES, "nope")

    def _rules_file(self, extra_rows: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "rules.csv"
        path.write_text(RULES.read_text(encoding="utf-8") + extra_rows, encoding="utf-8")
        return path

    def test_rules_reject_typos(self):
        for row in ("base,household,85921,minimos\n",       # final use misspelt
                    "base,exports,*,individual\n",           # exports are never a category
                    "base,households,8692,minimos\n",        # product code with 4 digits
                    "base,households,85921,minimo\n"):       # category misspelt
            with self.subTest(row=row), self.assertRaises(ValueError) as cm:
                load_rules(self._rules_file(row), "base")
            self.assertIn(row.strip(), str(cm.exception))

    def test_rules_require_a_wildcard_for_every_use(self):
        text = "".join(l + "\n" for l in RULES.read_text(encoding="utf-8").splitlines()
                       if l != "base,inventories,*,investment")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "rules.csv"
        path.write_text(text, encoding="utf-8")
        with self.assertRaises(ValueError) as cm:
            load_rules(path, "base")
        self.assertIn("inventories", str(cm.exception))

    def test_split_rejects_unknown_product(self):
        zero = np.zeros(2)
        costs = FinalUseCosts(domestic={k: zero for k in FINAL_USES}, imported={k: zero for k in FINAL_USES}, e=1.0)
        rules = {(k, "*"): "administration" for k in FINAL_USES if k != "exports"}
        rules[("households", "99999")] = "minimos"
        with self.assertRaises(ValueError) as cm:
            split(costs, rules, ["p1", "p2"])
        self.assertIn("99999", str(cm.exception))

    def test_final_use_costs_toy(self):
        # one activity, two products; product 0 is exported, product 1 consumed by households
        mip = Mip(products=[("00001", "a"), ("00002", "b")], activities=[("0001", "x")],
                  Bn=np.array([[0.2], [0.0]]), Bm=np.array([[0.1], [0.05]]), D=np.array([[1.0, 1.0]]),
                  A=np.array([[0.2]]), leontief=np.array([[1.25]]), production=np.array([100.0, 0.0]),
                  final_dom={**{k: np.zeros(2) for k in FINAL_USES},
                             "exports": np.array([40.0, 0.0]), "households": np.array([0.0, 40.0])},
                  final_imp={**{k: np.zeros(2) for k in FINAL_USES},
                             "exports": np.array([5.0, 0.0]), "households": np.array([0.0, 10.0])})
        linv = leontief_inverse(mip.A)
        m = imports_per_unit(mip.Bm, linv, mip.D)
        np.testing.assert_allclose(m, [0.1875, 0.1875])  # (0.1 + 0.05) * 1.25
        h = embodied_by_product(np.array([0.5]), linv, mip.D)  # 0.625 per R$ million
        costs = final_use_costs(mip, h, m)
        export_labour = 0.625 * 40.0
        # net earnings: exports 40 + re-exports 5 - imports in exports (5 + 0.1875 * 40)
        self.assertAlmostEqual(costs.e, (40.0 + 5.0 - (5.0 + 0.1875 * 40.0)) / export_labour)
        self.assertAlmostEqual(costs.imported["households"].sum(), 10.0 + 0.1875 * 40.0)


@unittest.skipUnless(HAVE_DATA, "run scripts/fetch.py")
class RealModelTest(unittest.TestCase):
    def test_identity_on_real_data(self):
        mip = load_mip(DATA / DATA_FILES["mip"])
        codes = [code for code, _ in mip.activities]
        output, occupations = load_tru_va(DATA / DATA_FILES["tru"], codes)
        linv = leontief_inverse(mip.A)
        implied = linv @ mip.D @ sum(mip.final_dom.values())
        self.assertLessEqual((np.abs(implied - output) / output).max(), 1e-6)
        h = embodied_by_product(labour_coefficients(output, occupations, codes), linv, mip.D)
        costs = final_use_costs(mip, h, imports_per_unit(mip.Bm, linv, mip.D))
        products = [code for code, _ in mip.products]
        for variant in ("base", "private_in_minimos"):
            s = split(costs, load_rules(RULES, variant), products)
            self.assertAlmostEqual(s.total / occupations.sum(), 1.0, places=9)
            self.assertTrue(0 < s.c < 1)
            self.assertEqual(set(s.occupation_years), set(CATEGORIES) | {"external_balance"})
            # inventories fell in 2015, so fixed capital alone is a larger share than all investment
            self.assertGreater(s.i_fixed, s.i)
        # the external balance is the R$ trade balance converted at e
        trade = (mip.final_dom["exports"].sum() + mip.final_imp["exports"].sum()
                 - sum(v.sum() for v in mip.final_imp.values())
                 - sum((imports_per_unit(mip.Bm, linv, mip.D) * y).sum() for y in mip.final_dom.values()))
        self.assertAlmostEqual(s.occupation_years["external_balance"] * costs.e / trade, 1.0, places=9)


if __name__ == "__main__":
    unittest.main()
