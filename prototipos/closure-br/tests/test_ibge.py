import tempfile
import unittest
from pathlib import Path

import numpy as np

from closure.ibge import (
    FINAL_USES,
    find_column,
    load_employed,
    load_mip,
    load_population,
    load_tru_va,
)
from closure.sources import DATA_FILES

DATA = Path(__file__).resolve().parents[1] / "data"
HAVE_DATA = all((DATA / name).exists() for name in DATA_FILES.values())


class LoaderErrorTest(unittest.TestCase):
    def test_loader_errors_name_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_json = Path(tmp) / "sidra_population_2015.json"
            bad_json.write_text('{"error": "service unavailable"}', encoding="utf-8")
            with self.assertRaises(ValueError) as cm:
                load_population(bad_json)
            self.assertIn("sidra_population_2015.json", str(cm.exception))
            empty = Path(tmp) / "sidra_employed_2015.json"
            empty.write_text('[{"V": "Valor"}]', encoding="utf-8")  # the header and no quarter
            with self.assertRaises(ValueError) as cm:
                load_employed(empty)
            self.assertIn("sidra_employed_2015.json", str(cm.exception))
            three = Path(tmp) / "sidra_employed_2015.json"
            three.write_text('[{"V": "Valor"}, {"V": "1"}, {"V": "2"}, {"V": "3"}]', encoding="utf-8")
            with self.assertRaises(ValueError) as cm:  # a quarter missing: not the mean of the four
                load_employed(three)
            self.assertIn("sidra_employed_2015.json", str(cm.exception))
            three.write_text('[{"V": "Valor"}, {"V": "1"}, {"V": "2"}, {"V": "3"}, {"V": "6"}]', encoding="utf-8")
            self.assertEqual(load_employed(three), 3000)
            two = Path(tmp) / "sidra_population_2015.json"
            two.write_text('[{"V": "Valor"}, {"V": "1"}, {"V": "2"}]', encoding="utf-8")
            with self.assertRaises(ValueError) as cm:
                load_population(two)
            self.assertIn("sidra_population_2015.json", str(cm.exception))
            bad_ods = Path(tmp) / "mip2015_67.ods"
            bad_ods.write_bytes(b"truncated")
            with self.assertRaises(ValueError) as cm:
                load_mip(bad_ods)
            self.assertIn("mip2015_67.ods", str(cm.exception))


class FindColumnTest(unittest.TestCase):
    def test_missing_header_raises(self):
        with self.assertRaises(ValueError) as cm:
            find_column(["a", "Consumo do governo"], "Consumo das famílias")
        self.assertIn("Consumo das famílias", str(cm.exception))

    def test_matches_label_or_label_with_code(self):
        self.assertEqual(find_column(["x", " Consumo do governo "], "Consumo do governo"), 1)
        self.assertEqual(find_column(["x", "4580 Comércio"], "4580"), 1)


@unittest.skipUnless(HAVE_DATA, "run scripts/fetch.py")
class IbgeDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mip = load_mip(DATA / DATA_FILES["mip"])
        codes = [code for code, _name in cls.mip.activities]
        cls.output, cls.occupations = load_tru_va(DATA / DATA_FILES["tru"], codes)

    def test_mip_shapes(self):
        m = self.mip
        self.assertEqual(m.Bn.shape, (127, 67))
        self.assertEqual(m.Bm.shape, (127, 67))
        self.assertEqual(m.D.shape, (67, 127))
        self.assertEqual(m.A.shape, (67, 67))
        self.assertEqual(m.leontief.shape, (67, 67))
        self.assertEqual(len(m.production), 127)
        self.assertEqual(set(m.final_dom), set(FINAL_USES))
        self.assertEqual(set(m.final_imp), set(FINAL_USES))

    def test_A_is_D_times_Bn(self):
        m = self.mip
        self.assertLessEqual(np.abs(m.D @ m.Bn - m.A).max(), 1e-12 * m.A.max())

    def test_leontief_matches_ibge(self):
        m = self.mip
        linv = np.linalg.inv(np.eye(67) - m.A)
        rel = np.abs(linv - m.leontief) / np.maximum(np.abs(m.leontief), 1e-12)
        self.assertLessEqual(rel.max(), 1e-6)

    def test_tru_matches_mip(self):
        self.assertEqual(self.output.sum(), 10226869.0)
        self.assertEqual(self.mip.production.sum(), 10226869.0)
        self.assertEqual(self.occupations.sum(), 101945076)
        self.assertEqual(len(self.output), 67)
        self.assertIn("4580", [code for code, _name in self.mip.activities])

    def test_sidra(self):
        self.assertEqual(load_population(DATA / DATA_FILES["population"]), 204450049)
        self.assertEqual(load_employed(DATA / DATA_FILES["employed"]), 91479000)


if __name__ == "__main__":
    unittest.main()
