import unittest
from dataclasses import replace
import numpy as np
from duelo.design import base
from instituicoes.config import policies
from instituicoes.sinais import Channel, Evidence, Quote


class Sinais(unittest.TestCase):
    def setUp(self):
        self.n = base().n
        self.basic = np.zeros(self.n)
        self.p = policies()

    def evidence(self, pulse=0.0, q=1.0):
        m = np.ones((3, self.n)) / 3
        a = m.copy()
        a[0, 0] += pulse
        return Evidence(base().work * q, a, a * 0.9, base().safety * m, m, m, np.maximum(a - m, 0).sum(0))

    def test_recibo_sem_atraso_e_copia_na_emissao(self):
        c = Channel(self.p["cibcom"], self.basic)
        src = self.evidence(1.0)
        c.send(0, src)
        self.assertEqual(c.last, 0)
        self.assertGreater(c.want[0, 0], 1 / 3)
        np.testing.assert_allclose(c.want[0], c.want[1])
        c = Channel(replace(self.p["leilao"], delay=2), self.basic)
        c.send(0, src)
        src.registered[0, 0] = 20.0
        c.send(1, self.evidence())
        self.assertEqual(c.last, -1)
        c.send(2, self.evidence())
        self.assertEqual(c.last, 0)
        self.assertGreater(c.want[0, 0], 1 / 3)
        self.assertLess(c.want[0, 0], 1.0)
        self.assertAlmostEqual(c.want[1, 0], 1 / 3)

    def test_so_preco_nao_recebe_estoque_vendas_ou_fila_dos_outros(self):
        c, d = [Channel(replace(self.p["precos"], delay=2), self.basic) for _ in range(2)]
        for t in range(3):
            c.send(t, self.evidence(10.0, 1.5))
            d.send(t, self.evidence(0.0, 1.5))
        self.assertTrue(all(type(v) is Quote for v in c.pending.values()))
        self.assertGreater(c.want.mean(), 1 / 3)
        np.testing.assert_allclose(c.want, d.want)
        self.assertEqual(c.last, 0)

    def test_conhecimento_nao_muda_a_entrega_retroativamente(self):
        slow = Channel(replace(self.p["cibcom"], delay=7), self.basic)
        for t in range(7):
            slow.send(t, self.evidence(1))
        self.assertEqual(slow.last, -1)
        with self.assertRaises(ValueError):
            slow.send(9, self.evidence())
        slow.send(7, self.evidence())
        self.assertEqual(slow.last, 0)
        prev = np.ones((3, self.n)) / 3
        signal = slow.forecast(prev, prev * base().lag, base().lag, 1.0)
        self.assertGreater(signal.target[0, 0], prev[0, 0])
        self.assertEqual(signal.known_through, 0)
