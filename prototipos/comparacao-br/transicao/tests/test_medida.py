"""A mesma retirada agregada precisa ter seus compradores, pagamentos e saldos."""

import unittest
import numpy as np
from duelo.design import Config, base, world
from reserva.ensaio import execute, metrics
from transicao.regra import Rule, PROTECTION, index_gap
from transicao.medida import assess, compare_days, measure


class Consumo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        w = world(Config(case="supply_cut", seed=87201))
        cls.r = execute(w, "proposta", 90, activate=180)
        cls.ref = execute(w, "atual", 90)

    def test_identidade_dos_resultados_sem_parcela_comum(self):
        a = assess(self.r, 180)
        np.testing.assert_allclose(a.coverage[:, 0], 100 * self.r.store.scored["service20"], atol=1e-10)
        np.testing.assert_allclose(a.coverage.mean(1), 100 * self.r.store.scored["service"], atol=1e-10)
        expected = metrics(self.r, 180)
        found = measure(self.r, a, 180)
        for k in (
            "service",
            "service20",
            "service20_60",
            "group5",
            "d20_60",
            "labor_per_service",
            "spoil",
            "effort",
        ):
            self.assertAlmostEqual(found[k], expected[k], places=9, msg=k)
        self.assertEqual(found["moved"], 0.0)
        with self.assertRaises(ValueError):
            measure(self.r, a, 540)

    def test_estoque_de_abertura_e_suficiente_e_ninguem_cria_bens(self):
        a = assess(self.r, 180, PROTECTION)
        b = assess(self.r, 180)
        d = self.r.store.data
        w = base().work
        opening = d["stock"][179] + d["arrivals"][180] - d["held"][180]
        self.assertAlmostEqual(a.fraction[180], min(0.2, 0.1 + 2 * index_gap(opening, w)))
        np.testing.assert_allclose(a.coverage[:180], b.coverage[:180])
        np.testing.assert_allclose(a.coverage[540:], b.coverage[540:])
        np.testing.assert_allclose(a.volume.mean(1), b.volume.mean(1))
        np.testing.assert_allclose(a.volume[:, 2], b.volume[:, 2])
        np.testing.assert_allclose(a.moved, 0.12 * a.fraction)
        self.assertTrue(np.all(a.volume[180:240, 0] > b.volume[180:240, 0]))
        self.assertTrue(np.all(a.volume[180:240, 4] < b.volume[180:240, 4]))
        np.testing.assert_allclose(a.deficit, b.deficit)
        self.assertLess(a.error, 1.0e-7)
        # A decisão não pode depender dos gostos, metas, vendas ou fechamentos de hoje.
        saved = d["stock"][180].copy()
        try:
            d["stock"][180] += 1.0
            c = assess(self.r, 180, PROTECTION)
            np.testing.assert_allclose(a.fraction[:181], c.fraction[:181])
        finally:
            d["stock"][180] = saved

    def test_mercados_com_redistribuicao_antes_das_compras(self):
        for key in ("leilao_reserva", "voluntario"):
            r = execute(self.ref.world, key, 95)
            z = assess(r, 0)
            a = assess(r, 0, PROTECTION)
            self.assertLess(a.error, 1.0e-7)
            self.assertGreater(a.balance, 0.0)
            np.testing.assert_allclose(z.volume.mean(1), a.volume.mean(1))
            np.testing.assert_allclose(z.deficit, 100 * r.store.scored["d20"], atol=1.0e-9)
            self.assertAlmostEqual(a.parts[0].sum(), 1.0)
            self.assertAlmostEqual(a.moved[0], 0.12 * a.fraction[0])

    def test_igualdade_de_renda_e_controle_negativo(self):
        r = execute(world(Config(case="combined", seed=87202, heterogeneous=False)), "proposta", 90)
        z = assess(r, 0)
        a = assess(r, 0, PROTECTION)
        np.testing.assert_allclose(a.coverage, z.coverage)
        self.assertAlmostEqual(a.moved.sum(), 0.0)

    def test_periodos_negativos_nao_desaparecem_na_media(self):
        diff = np.ones(900)
        diff[:180] = -22.0
        diff[181] = -2.0
        diff[540:600] = -3.0
        x = compare_days(diff, 180)
        self.assertEqual(x["min60"], -2.0)
        self.assertEqual(x["bad60"], 1)
        self.assertEqual(x["bad240"], 1)
        self.assertEqual(x["bad_late"], 60)
        self.assertEqual(x["worst_start"], 540)
        self.assertAlmostEqual(x["worst60"], -3.0)
        self.assertAlmostEqual(x["minimum_sum"], -1.0)
        self.assertEqual(x["bad_all"], 61)
        for t in [-1, 899]:
            with self.assertRaises(ValueError):
                compare_days(diff, t)

    def test_guardas_de_dados(self):
        for t in (-1, 1.5, 901):
            with self.assertRaises(ValueError):
                assess(self.r, t, Rule(0.15))
        s = self.r.store
        old = s.scalars["unspent"][30]
        try:
            s.scalars["unspent"][30] += 3
            with self.assertRaises(ArithmeticError):
                assess(self.r, 180, PROTECTION)
        finally:
            s.scalars["unspent"][30] = old
