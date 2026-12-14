import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from convbr.brazil import Base, calibrate, DATA_DIR
from planbr.closure import plan_closure
from planbr.data import load_economy


class BaseTests(unittest.TestCase):
    def test_checked_in_snapshot_is_self_contained(self):
        base = Base.load()
        self.assertEqual(len(set(base.codes)), 69)
        self.assertAlmostEqual(base.work.sum(), 1000)
        np.testing.assert_allclose(base.inputs.sum(axis=1), [100, 100])
        self.assertAlmostEqual(base.pstar.sum(), 95851.41429817815, places=5)
        self.assertEqual(base.lag[base.codes.index("01911")], 120)
        self.assertEqual(base.lag[base.codes.index("29911")], 90)
        self.assertAlmostEqual(base.close(1000).occupations, 1)
        self.assertAlmostEqual(base.close(1000).d03, 0.6443721557332527)

    def test_new_technique_exchanges_work_and_water_for_ore(self):
        b = Base.load()
        old, new = b.technology(False), b.technology(True)
        self.assertEqual(len(old.work), 69)
        self.assertGreater(len(new.work), 69)
        j = b.codes.index("29911")
        k = np.flatnonzero(new.goods == j)[1]
        self.assertAlmostEqual(new.work[k], 1.06 * b.work[j])
        self.assertAlmostEqual(new.inputs[0, k], 0.60 * b.inputs[0, j])
        self.assertAlmostEqual(new.inputs[1, k], 1.1 * b.inputs[1, j])
        np.testing.assert_allclose(new.base_cost, b.work)


FILES = ("mip2015_67.ods", "tru68_2015.ods", "sidra_employed_2015.json", "sidra_population_2015.json")


@unittest.skipUnless(all((DATA_DIR / name).exists() for name in FILES), "closure-br data absent")
class IbgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.econ = load_economy()

    def test_rebuild_and_cross_check_aggregate_material_requirements(self):
        econ = self.econ
        with TemporaryDirectory() as d:
            dest = Path(d) / "base.json"
            calibrate(econ, dest)
            calc = Base.load(dest)
        b = Base.load()
        self.assertEqual(b.codes, econ.codes)
        np.testing.assert_allclose(b.pstar, econ.pstar, rtol=1e-11)
        np.testing.assert_allclose(calc.inputs, b.inputs, rtol=1e-11)
        # Recompute both totals in a single solve on the entire basket.
        final = np.zeros(len(econ.product_codes))
        final[econ.goods] = econ.cons_dom
        final[econ.margin_index] = econ.margin_dom_total
        gross = np.linalg.solve(np.eye(len(econ.mip.A)) - econ.mip.A, econ.mip.D @ final)
        totals = (econ.mip.Bn + econ.mip.Bm) @ gross
        np.testing.assert_allclose(
            b.resource_totals, [totals[econ.product_codes.index(code)] for code in ("07911", "36801")]
        )

    def test_shortcut_matches_plan_br_even_away_from_base(self):
        b = Base.load()
        for plan in (np.zeros(69), np.linspace(0.65, 1.25, 69), np.ones(69)):
            expected = plan_closure(self.econ, plan)
            actual = b.close(b.work @ plan)
            self.assertAlmostEqual(actual.occupations, expected.ratio, places=11)
            self.assertAlmostEqual(actual.d03, expected.d[0.3], places=11)
