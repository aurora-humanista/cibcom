import unittest
from dataclasses import replace
import numpy as np
from duelo.design import base
from instituicoes.config import policies
from instituicoes.sinais import Forecast
from instituicoes.producao import dispatch, bids


class Producao(unittest.TestCase):
    def setUp(self):
        b = self.b = base()
        self.q = np.ones((3, b.n)) / 3
        self.work = np.broadcast_to(b.work, self.q.shape).copy()
        self.mat = np.broadcast_to(b.inputs[:, None, :], (2, 3, b.n)).copy()
        self.fc = Forecast(self.q.copy(), b.work.copy(), np.ones_like(self.q), np.zeros(b.n), 0)
        self.left = np.array([850.0, 85.0, 92.0])
        self.p = policies()

    def run_it(self, p, contract, limits=None):
        return dispatch(
            p,
            self.fc,
            self.work,
            self.mat,
            self.q * 0,
            self.q * 1.15,
            contract,
            self.left if limits is None else limits,
            1.0,
            np.zeros(3),
        )

    def test_tetos_e_dual(self):
        f = np.zeros(69)
        f[0] = 0.80
        for p in self.p.values():
            a = self.run_it(p, f)
            self.assertGreaterEqual(a.quantity.min(), 0)
            self.assertLessEqual((a.use - self.left).max(), 1.0e-6)
            self.assertLessEqual((a.quantity - self.q * 1.15).max(), 1.0e-7)
            self.assertAlmostEqual((a.quantity * self.work).sum(), a.use[0])
            if p.procurement == "contrato":
                self.assertGreaterEqual(a.quantity[:, 0].sum(), 0.8 - 1.0e-7)
            if p.coordination == "leilao":
                self.assertLess(a.error, 1.0e-5)

    def test_firmas_podem_parar_e_recusar_a_compra(self):
        f = np.full(69, 0.8)
        self.work *= 50
        for method in ("rodadas", "leilao"):
            p = replace(self.p["firmas"], coordination=method)
            a = self.run_it(p, f)
            self.assertEqual(a.quantity.sum(), 0.0)

    def test_pagamento_monetario_limita_a_oferta_extra(self):
        p = self.p["firmas"]
        # Com renda prevista inferior aos custos, nem a existência de uma família excluída induz produção.
        self.work *= 80.0
        a = self.run_it(p, np.zeros(69))
        self.fc = replace(self.fc, gap=np.full(69, 9.0))
        b = self.run_it(p, np.zeros(69))
        self.assertEqual(a.quantity.sum(), 0.0)
        np.testing.assert_array_equal(a.quantity, b.quantity)

    def test_licitacao_forte_nao_resta_bloco_lucrativo_sem_capacidade_ocupada(self):
        p = replace(self.p["firmas"], coordination="leilao")
        a = self.run_it(p, np.zeros(69))
        self.assertLess(a.error, 1.0e-5)
        self.assertGreater(a.quantity.sum(), 0.0)
        qty, value = bids(p, self.fc, self.q * 1.15, np.zeros(69), 1.0)
        self.assertLessEqual((qty.sum(2) - self.q * 1.15).max(), 1.0e-8)
        self.assertLessEqual(np.diff(value, axis=2).max(), 1.0e-8)

    def test_plano_prioriza_a_tecnica_ja_instalada(self):
        self.work[1] *= 0.45
        a = self.run_it(self.p["cibcom"], np.zeros(69))
        self.assertGreater(a.quantity[1].mean(), a.quantity[0].mean())

    def test_piso_impossivel_nao_cria_horas(self):
        for p in (self.p["cibcom"], self.p["leilao"]):
            a = self.run_it(p, np.ones(69) * 0.8, np.array([200.0, 100.0, 100.0]))
            self.assertLessEqual(a.use[0], 200 + 1.0e-6)
            self.assertLess(a.quantity.sum(), 0.8 * 69)

    def test_lance_privado_nao_promete_receber_mais_que_o_preco_anunciado(self):
        for multiplier in (0.3, 1.0, 2.6):
            sale = replace(self.fc, price=self.fc.price * multiplier, delivery=self.fc.delivery * 0.76)
            for key in ("firmas", "leilao"):
                _, value = bids(self.p[key], sale, self.q * 1.15, np.zeros(69), 1.0)
                self.assertLessEqual(
                    (
                        (value[..., :9] if key == "leilao" else value[..., :-1])
                        - np.maximum(self.b.work if key == "firmas" else 0, sale.price)[None, :, None] * 0.76
                    ).max(),
                    1.0e-8,
                )
