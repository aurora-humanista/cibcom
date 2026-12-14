"""A transição física respeita os prazos e independe de eventos futuros."""

import unittest
import numpy as np
from transicao.fase import Phase
from duelo.design import Config, world
from reserva.ensaio import execute


class Fase(unittest.TestCase):
    def test_rampa_nao_conta_dias_antes_da_troca(self):
        p = Phase(ramp=30, delay=30)
        self.assertEqual(p.fraction(0), 0.0)
        self.assertEqual(p.fraction(29), 0.0)
        self.assertAlmostEqual(p.fraction(44), 0.5)
        self.assertEqual(p.fraction(59), 1.0)
        self.assertEqual(p.fraction(600), 1.0)
        self.assertEqual(Phase().fraction(0), 1.0)
        for kw in (dict(ramp=-1), dict(delay=-1), dict(rate=-0.01), dict(rate=float("inf"))):
            with self.assertRaises(ValueError):
                Phase(**kw)

    def test_preferencia_so_em_pedidos_adicionais(self):
        lag = np.array([30, 90, 120])
        floor = np.array([0.8, 0.8, 0])
        q = np.ones(3)
        p = Phase(rate=0.04, span=60)
        new = p.amend(0, q, floor, lag)
        self.assertAlmostEqual(new[0], 1.0)
        self.assertLess(new[1], 1.0)
        self.assertGreater(new[1], 0.8)
        self.assertLess(new[2], new[1])
        np.testing.assert_allclose(p.amend(60, q, floor, lag), q)
        np.testing.assert_allclose(q, np.ones(3))

    def test_implantacao_lenta_altera_so_as_entregas_ainda_livres(self):
        w = world(Config(case="steady", seed=87104, horizon=300))
        a = execute(w, "proposta", 90, activate=120, phase=Phase(delay=30, ramp=30, rate=0.03))
        b = execute(w, "atual", 90)
        np.testing.assert_allclose(a.store.data["choice"][:150], b.store.data["choice"][:150])
        self.assertEqual(a.store.data["held"][:150].max(), 0.0)
        self.assertGreater(a.store.data["held"][180:].max(), 1.0)
        self.assertGreater(np.max(abs(a.store.data["output"][120] - b.store.data["output"][120])), 0.01)
        self.assertLessEqual(max(m["work"] for m in a.months), 0.9000001)
