"""Abrir cinco contas em tempo real. Mesmos saldos e filas do cálculo em bloco."""

import unittest
import numpy as np
from duelo.design import Config, base, world
from reserva.ensaio import execute
from transicao.regra import Rule, PROTECTION
from transicao.medida import assess, measure
from transicao.perfis import Households, distribute, profiles


class Perfis(unittest.TestCase):
    def test_substituicao_gasta_so_o_saldo_de_quem_nao_recebeu(self):
        wants = np.array([[2.0, 0.0, 0.0], [0.0, 1.0, 1.0]])
        offers = np.array([1.0, 2.0, 2.0])
        prices = np.array([2.0, 1.0, 2.0])
        sale, individual = distribute(wants, offers, prices, [np.array([0, 1])])
        np.testing.assert_allclose(individual, [[1.0, 1.0, 0.0], [0.0, 1.0, 1.0]])
        np.testing.assert_allclose(individual.sum(0), sale.withdrawn)
        self.assertAlmostEqual(sale.unspent, 1.0)
        self.assertAlmostEqual(sale.switched, 1.0)

    def test_perfis_centrados_e_invertidos(self):
        a = profiles("alimentos", 87202)
        b = profiles("inverso", 87202)
        c = profiles("variados", 87202)
        np.testing.assert_allclose(a.mean(0), 1.0)
        np.testing.assert_allclose(c.mean(0), 1.0)
        np.testing.assert_allclose(a[::-1], b)
        np.testing.assert_array_equal(c, profiles("variados", 87202))
        self.assertGreater(np.max(abs(c - profiles("variados", 87203))), 0.1)
        with self.assertRaises(ValueError):
            profiles("?", 1)

    def test_cinco_contas_iguais_reproduzem_cada_dia_da_regra_fechada(self):
        w = world(Config(case="combined", seed=87202, horizon=630))
        a = execute(w, "proposta", 90, activate=180)
        h = Households("comum", 180, PROTECTION)
        b = execute(w, "proposta", 90, activate=180, shop=h)
        pa = assess(a, 180, PROTECTION)
        pb = b.store.access()
        # A entrada em operação não pode alterar nem os lotes nem as vendas.
        for k in ("choice", "posted", "stock", "output", "held", "requested"):
            np.testing.assert_allclose(a.store.data[k], b.store.data[k], rtol=1.0e-8, atol=1.0e-8, err_msg=k)
        for k in ("coverage", "volume", "fraction", "parts", "deficit"):
            np.testing.assert_allclose(getattr(pa, k), getattr(pb, k), atol=1.0e-8)
        self.assertLess(pb.error, 1.0e-7)
        with self.assertRaises(ValueError):
            assess(b, 180, PROTECTION)

    def test_gostos_alteram_pedidos_e_producao_somente_depois_da_troca(self):
        w = world(Config(case="supply_cut", seed=87201, horizon=630))
        r, s = [
            execute(w, "proposta", 90, activate=180, shop=Households("alimentos", 180, rule))
            for rule in (Rule(), PROTECTION)
        ]
        a, b = r.store.access(), s.store.access()
        np.testing.assert_array_equal(r.store.data["choice"][:180], s.store.data["choice"][:180])
        np.testing.assert_allclose(r.store.data["output"][:210], s.store.data["output"][:210])
        self.assertGreater(np.abs(s.store.data["first"][180] - r.store.data["first"][180]).max(), 1.0e-5)
        self.assertGreater(np.abs(s.store.data["output"][210:] - r.store.data["output"][210:]).max(), 1.0e-5)
        self.assertGreater(b.coverage[180, 0], a.coverage[180, 0])
        np.testing.assert_allclose(b.coverage.mean(1), s.store.scored["service"] * 100.0)
        np.testing.assert_allclose(b.coverage[:, 0], s.store.scored["service20"] * 100.0)
        np.testing.assert_allclose(b.volume.mean(1), s.store.received @ base().work / 10.0)
        self.assertLess(b.error, 1.0e-7)
        self.assertAlmostEqual(measure(s, b, 180)["service20"], b.coverage[:, 0].mean())
        with self.assertRaises(ValueError):
            execute(w, "leilao", 95, shop=Households("variados", 0, PROTECTION, release_food=True))
        with self.assertRaises(ValueError):
            execute(w, "voluntario", 95, shop=Households("variados", 0, PROTECTION, release_food=True))
