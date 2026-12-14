"""A oferta complementar respeita o estoque protegido e acaba com o prazo."""

import unittest
import numpy as np
from transicao.perfis import release
from transicao.blocos import job, tasks, labels


class Adendo(unittest.TestCase):
    def test_apenas_sobra_acima_de_tres_minimos_sem_criar_mercadoria(self):
        floor = np.array([0.8, 0.8, 0.8, 0.8, 0.8, 0.0])
        held = np.array([2.4, 2.44, 3.0, 3.0, 1.0, 0.0])
        sale = np.array([0.0, 0.0, 0.05, 0.4, 0.02, 2.0])
        x = release(floor, held, sale, 0)
        np.testing.assert_allclose(x, [0, 0.04, 0.05, 0, 0, 0], atol=1.0e-12)
        self.assertTrue(np.all(held - x >= np.minimum(held, 3 * floor)))
        np.testing.assert_allclose(release(floor, held, sale, 300), [0, 0.04, 0, 0, 0, 0], atol=1.0e-12)
        for d in (-1, 360, 540):
            np.testing.assert_allclose(release(floor, held, sale, d), 0.0)
        np.testing.assert_array_equal(held, [2.4, 2.44, 3.0, 3.0, 1.0, 0.0])

    def test_rodada_independente_e_limite_de_transferencia(self):
        target = tasks("ajuste")
        self.assertEqual(len(target), 8 * 5 * 15)
        self.assertEqual(set(x[-1] for x in target), set(range(88501, 88516)))
        batch = job(("ajuste", "supply_cut", 90, "alimentos", 87202))
        self.assertEqual(len(batch.rows), 14)
        for t in (0, 180):
            records = {x["arm"]: x for x in batch.rows if x["start"] == t}
            self.assertEqual(set(records), set(labels("ajuste", 90, t)))
            for arm, cap in (("protegida", 2.4), ("parcela25", 3.0), ("balcao", 3.0), ("reforco", 4.2)):
                self.assertLessEqual(records[arm]["peak"], cap + 1.0e-7)
                self.assertLess(records[arm]["error"], 1.0e-5)
            self.assertNotEqual(records["parcela25"]["volume"], records["balcao"]["volume"])

    def test_parcelas_iguais_anulam_mudanca_de_emissao(self):
        batch = job(("ajuste", "combined", 90, "iguais", 87201))
        d = {x["arm"]: x for x in batch.rows if x["start"] == 180}
        for x in batch.rows:
            self.assertAlmostEqual(x["moved"], 0.0)
        for k in ("day1", "shock20", "service20", "volume"):
            self.assertAlmostEqual(d["reforco"][k], d["protegida"][k])
            self.assertAlmostEqual(d["atual"][k], d["mensal_reforco"][k])
