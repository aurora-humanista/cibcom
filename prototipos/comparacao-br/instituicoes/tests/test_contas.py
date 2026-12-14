import unittest
from dataclasses import replace
import numpy as np
from instituicoes.config import POP, policies
from instituicoes.contas import Accounts, Bill
from duelo.design import base
from convbr.brazil import WORK


class Money(unittest.TestCase):
    def setUp(self):
        self.p = policies()
        self.line = np.tile(base().work / 3, (3, 1))

    def bill(self, lease=0.15, royalty=None):
        x = self.line
        return Bill(0.6 * x, lease * x, 0.01 * x, 0 * x if royalty is None else royalty, 20.0)

    def test_fluxos_reais_e_fundos_fecham(self):
        f = Accounts(self.p["firmas"], 200)
        changes = []
        for day in range(50):
            start = f.total()
            order = f.budget(day)
            purchases = order * 0.95
            revenue = self.line * (200 + purchases.sum()) / WORK
            flow = f.settle(day, revenue, 200.0, purchases, self.bill())
            self.assertAlmostEqual(f.total(), start, places=7)
            self.assertAlmostEqual(flow.wages, 620)
            self.assertEqual(flow.wage_passive, 0.0)
            self.assertAlmostEqual(flow.passive_gross, 0.6 * flow.property)
            self.assertAlmostEqual(flow.property, 150 + 10 + flow.dividends)
            self.assertGreaterEqual(flow.dividends, 0.0)
            self.assertGreaterEqual(f.wallet.min(), 0.0)
            changes.append(flow.passive_gross)
        self.assertGreater(sum(changes), 0)
        self.assertGreater(f.budget(50)[-1], 800 * POP[-1])

    def test_queda_de_renda_permite_usar_fundo_inicial_e_lucros_retidos_voltam(self):
        a = Accounts(self.p["leilao"], 200)
        a.income.fill(0.0)
        self.assertGreater(a.budget(0).sum(), 0)
        bill = Bill(*(np.zeros_like(self.line) for i in range(4)), 0.0)
        a.cash += self.line
        flow = a.settle(0, 0 * self.line, 0.0, np.zeros(6), bill)
        self.assertAlmostEqual(flow.dividends, WORK * a.p.payout)
        self.assertGreater(a.cash.sum(), a.opening.sum())

    def test_cota_publica_anunciada_nao_observa_a_firma(self):
        a = Accounts(replace(self.p["leilao"], share="comum", fade=True), 200)
        b = Accounts(replace(self.p["cibcom"], share="comum", fade=True), 200)
        for t in range(370):
            x = a.budget(t)
            np.testing.assert_allclose(x, b.budget(t))
            self.assertAlmostEqual(x.sum(), 800)
            for f, pay in ((a, 0.7 * x), (b, 0.8 * x)):
                f.settle(t, self.line * (pay.sum() + 200) / WORK, 200, pay, self.bill())
        self.assertAlmostEqual(a.budget(370)[-1], 0.0)
        self.assertNotEqual(a.treasury, 0.0)

    def test_vales_cancelados_e_sem_renda_privada(self):
        f = Accounts(self.p["cibcom"], 200)
        buy = f.budget(0) * 0.9
        y = f.settle(0, self.line * (buy.sum() + 200) / WORK, 200, buy, self.bill())
        self.assertEqual(y.property, 0.0)
        self.assertAlmostEqual(f.wallet.sum(), 80)
        self.assertAlmostEqual(f.cancelled, 720)
        self.assertEqual(f.cash.sum(), 0)

    def test_royalty_nao_cria_renda_duas_vezes(self):
        f = Accounts(self.p["leilao"], 200)
        transfer = np.zeros_like(self.line)
        transfer[1] = self.line[1] * 0.02
        transfer[0] = -transfer[1]
        old = f.total()
        x = f.budget(0) * 0.8
        r = f.settle(0, self.line * (x.sum() + 200) / WORK, 200, x, self.bill(royalty=transfer))
        self.assertAlmostEqual(old, f.total(), places=6)
        self.assertAlmostEqual(r.property, r.dividends + 160)
        other = Accounts(self.p["leilao"], 200)
        with self.assertRaises(ValueError):
            other.settle(0, self.line * (x.sum() + 200) / WORK, 200, x, self.bill(royalty=self.line))

    def test_distribuir_ou_reter_tem_contrapartida(self):
        a = Accounts(replace(self.p["leilao"], payout=0.0), 200)
        b = Accounts(replace(self.p["leilao"], payout=1.0), 200)
        for f in (a, b):
            x = f.budget(0)
            f.settle(0, self.line * (200 + x.sum()) / WORK, 200, x, self.bill())
        self.assertGreater(a.cash.sum(), b.cash.sum())
        self.assertLess(a.wallet.sum(), b.wallet.sum())
        self.assertAlmostEqual(a.total(), b.total(), places=6)

    def test_recuperacao_exige_recursos(self):
        f = Accounts(self.p["leilao"], 200)
        f.cash[0, 0] = -3 * f.opening[0, 0]
        old = f.total()
        x = f.budget(0)
        y = f.settle(0, self.line * (200 + x.sum()) / WORK, 200, x, self.bill())
        self.assertGreater(y.recap, 0)
        self.assertEqual(y.failures, 1)
        self.assertGreaterEqual(f.wallet.min(), 0)
        self.assertAlmostEqual(old, f.total(), places=6)

    def test_o_tesouro_nao_repõe_capital_privado(self):
        f = Accounts(self.p["leilao"], 200)
        f.wallet.fill(0)
        f.cash[:] = -3 * f.opening
        prior = f.total()
        bill = Bill(*(np.zeros_like(self.line) for i in range(4)), 0.0)
        flow = f.settle(0, 0 * self.line, 0.0, np.zeros(6), bill)
        self.assertEqual(flow.backstop, 0.0)
        self.assertEqual(flow.recap, 0.0)
        self.assertAlmostEqual(f.total(), prior)
        self.assertEqual(f.capacity_funds(10).sum(), 0)
        self.assertEqual(f.settle(1, 0 * self.line, 0.0, np.zeros(6), bill).failures, 0)

    def test_sem_dividendos_antes_de_recompor_prejuizo(self):
        f = Accounts(self.p["leilao"], 200)
        f.cash *= 0.6
        amount = f.budget(0)
        flow = f.settle(0, self.line * (amount.sum() + 200.0) / WORK, 200.0, amount, self.bill())
        self.assertEqual(flow.dividends, 0.0)

    def test_compra_de_participacao_tem_vendedor(self):
        for buy in (0.0, 1.0):
            a = Accounts(replace(self.p["leilao"], passive=0.25, buy=buy), 200)
            a.wallet[1] = 0.0
            a.wallet[-1] += 1000.0
            old = a.wallet.copy()
            shares = a.owners.copy()
            net = a.total()
            self.assertEqual(a.exchange(1, 100000.0), 0.0)
            paid = a.exchange(29, 100000.0)
            self.assertAlmostEqual(a.wallet.sum(), old.sum())
            self.assertAlmostEqual(a.owners.sum(), 1.0)
            self.assertAlmostEqual(a.total(), net)
            self.assertAlmostEqual(a.owners[-1], shares[-1] + paid / 100000.0)
            self.assertAlmostEqual(a.wallet[-1], old[-1] - paid)
            self.assertAlmostEqual(a.wallet[1], paid)
            self.assertEqual(paid > 0, buy > 0)
            self.assertGreaterEqual(a.owners.min(), 0.0)
