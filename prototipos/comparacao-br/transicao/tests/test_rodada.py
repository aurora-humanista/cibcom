"""Cada mundo produz controles completos, com a mesma assinatura e o mesmo histórico."""

import unittest
from collections import Counter
import numpy as np
from transicao.blocos import tasks, labels, job, groups, SEEDS, CAPS


class Rodada(unittest.TestCase):
    def test_grade_independente_dos_pilotos(self):
        self.assertEqual(list(SEEDS), list(range(88101, 88131)))
        self.assertEqual(set(CAPS), {90, 95, 100})
        self.assertEqual(len(tasks("principal")), 8 * 3 * 30)
        self.assertEqual(len(tasks("datas")), 8 * 15)
        self.assertEqual(len(tasks("resistencia")), 4 * 15)
        self.assertEqual(len(tasks("preferencias")), 8 * 3 * 15)
        self.assertEqual(len(list(groups())), 8 * 3 * 2 + 8 * 5 + 4 * 2 + 8 * 3 * 2 + 8 * 5 * 2 + 8)
        with self.assertRaises(ValueError):
            tasks("nunca")

    def test_controles_com_mesma_data_e_limite(self):
        batch = job(("principal", "supply_cut", 95, "comum", 87201))
        count = Counter(r["start"] for r in batch.rows)
        self.assertEqual(count, {0: 18, 180: 12})
        self.assertEqual(len(batch.curves), 2)
        self.assertEqual(len(set(r["stamp"] for r in batch.rows)), 1)
        for start in (0, 180):
            d = {r["arm"]: r for r in batch.rows if r["start"] == start}
            self.assertEqual(set(d), set(labels("principal", 95, start)))
            for k in ("atual", "reserva", "protegida", "continua"):
                self.assertAlmostEqual(d[k]["day1"], batch.curves[start][k][start])
            self.assertLessEqual(d["mesmas_horas"]["effort"], d["atual"]["effort"] + 1.0e-7)
            self.assertEqual(d["atual"]["bad_all"], 0)
            self.assertAlmostEqual(d["quinze"]["moved60"], 1.8)
            self.assertLess(d["protegida"]["moved"], d["continua"]["moved"])
            self.assertAlmostEqual(d["reserva"]["volume"], d["protegida"]["volume"])
            self.assertAlmostEqual(d["reserva"]["after"], d["protegida"]["after"])
            self.assertTrue(np.all(batch.curves[start]["moved"][:start] == 0.0))
            self.assertTrue(np.all(batch.curves[start]["moved"][start + 360 :] == 0.0))

    def test_controles_extras_e_identidade_com_verba_igual(self):
        b = job(("resistencia", "iguais", 90, "comum", 87201))
        self.assertFalse(b.curves)
        self.assertEqual(len(b.rows), 8)
        d = {r["arm"]: r for r in b.rows if r["start"] == 0}
        self.assertEqual(d["protegida"]["service20"], d["reserva"]["service20"])
        self.assertEqual(d["protegida"]["moved"], 0.0)
        p = job(("preferencias", "steady", 90, "variados", 87201))
        self.assertEqual(len(p.rows), 8)
        self.assertGreater(max(r["peak"] for r in p.rows), 2.0)
        self.assertNotEqual(p.rows[0]["stamp"], b.rows[0]["stamp"])
