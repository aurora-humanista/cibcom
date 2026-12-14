import unittest
import numpy as np
from dataclasses import replace
from instituicoes.config import POP, policies, weights
from instituicoes.loja import Shop, split_orders
from instituicoes.contas import Accounts
from instituicoes.sinais import Channel
from duelo.design import world, Config, base


class Loja(unittest.TestCase):
    def test_troca_no_mesmo_grupo_sem_reaplicar_orcamento(self):
        x = np.array([[1.0, 0, 0], [0.0, 1, 0], [1.0, 1, 0]])
        p = np.array([2.0, 1.0, 1.0])
        sale, missing, sub = split_orders(x, np.array([0.0, 0.0, 10.0]), p, (np.arange(3),))
        np.testing.assert_allclose(sale[:, 2], [1.0, 0.5, 1.5])
        np.testing.assert_allclose(missing, x)
        self.assertEqual(sub, 3.0)
        self.assertTrue((sale @ p <= x @ p).all())

    def test_bens_pagamentos_e_coberturas(self):
        w = world(Config(case="combined", seed=89102, horizon=240))
        for p in policies().values():
            s = Shop(w.minimum, p, weights("alimentos"))
            c = Channel(p, w.minimum)
            a = Accounts(p, w.minimum @ base().work)
            due = np.full((3, 69), 1 / 3)
            for t in range(20):
                start = s.stock.copy()
                budget = a.budget(0)
                r = s.trade(w.tastes[t], due, 0.35 * due, budget, c)
                self.assertLessEqual((r.paid - budget).max(), 1.0e-7)
                self.assertEqual(r.sales.shape, (3, 69))
                self.assertAlmostEqual(r.paid.sum() + r.public, r.sales.sum())
                np.testing.assert_allclose(start + 0.35 * due, r.release + r.spoiled + s.stock, atol=1.0e-7)
                np.testing.assert_allclose(r.received.sum(0), r.release.sum(0))
                self.assertGreaterEqual(r.deficit, 0.0)
                self.assertLessEqual(r.coverage.max(), 100 + 1.0e-8)
                self.assertAlmostEqual(r.volume @ POP, r.release.sum(0) @ base().work / 10.0)
                c.send(t, r.notice)

    def test_recusa_depende_da_receita_alternativa(self):
        w = world(Config(case="steady", seed=89103, horizon=240))
        p = policies()["firmas"]
        q = Channel(p, w.minimum)
        sales = []
        for mult in (0.7, 1.5):
            q.level[:] = base().work * mult
            q.want[:] = 1.4
            shop = Shop(w.minimum, p, weights("comum"))
            shop.inv.stock[:] = 0.0
            x = np.full((3, 69), 1 / 3)
            sales.append(shop.trade(w.tastes[0], x, x, 700 * POP, q).public)
        self.assertGreater(sales[0], sales[1])
        self.assertLess(sales[1], 1.0e-7)

    def test_registro_de_pedidos_frustrados_nao_revela_metas(self):
        w = world(Config(case="steady", seed=89103, horizon=240))
        records = []
        for report in (0.0, 1.0):
            p = replace(policies()["cibcom"], report=report)
            s = Shop(w.minimum, p, weights("comum"))
            s.inv.stock[:] = 0.0
            x = np.zeros((3, 69))
            a = s.trade(w.tastes[0], x, x, 700 * POP, Channel(p, w.minimum))
            self.assertEqual(a.paid.sum(), 0.0)
            self.assertFalse(hasattr(a.notice, "coverage"))
            records.append(a.notice.registered.sum())
        self.assertGreater(records[1], records[0])

    def test_fila_informada_influencia_reserva_so_depois_de_chegar(self):
        w = world(Config(case="steady", seed=89103, horizon=240))
        p = replace(policies()["cibcom"], adaptive=True, delay=2)
        s = Shop(w.minimum, p, weights("comum"))
        channel = Channel(p, w.minimum)
        original = s.target(channel)
        x = np.zeros((3, 69))
        s.inv.stock.fill(0)
        for t in range(2):
            notice = s.trade(w.tastes[t], x, x, 700 * POP, channel).notice
            channel.send(t, notice)
            np.testing.assert_array_equal(s.target(channel), original)
        channel.send(2, notice)
        self.assertTrue((s.target(channel) < original).any())
        self.assertTrue((s.target(channel) >= 0).all())
