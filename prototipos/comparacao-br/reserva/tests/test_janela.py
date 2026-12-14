"""A contabilidade posterior deve fechar sem alterar nenhuma encomenda."""

import unittest

import numpy as np

from duelo.design import Config, world
from reserva import janela
from reserva.ensaio import execute


class Janela(unittest.TestCase):
    def test_espera_pela_recuperacao_inclui_recaida(self):
        self.assertEqual(janela.recovery([1, 0, 0]), 0)
        self.assertEqual(janela.recovery([-1, 1, 3, -4, 2]), 5)
        self.assertIsNone(janela.recovery([-1, 1, 3, -4, 0]))
        self.assertEqual(janela.recovery([-1, 1, 0]), 2)

    def test_balanco_fecha_por_grupo_mesmo_apos_perda(self):
        w = world(Config(case="combined", seed=81132))
        a, b = [execute(w, k, 90) for k in ("proposta", "atual")]
        out = janela.breakdown(a, b)
        raw = 100 * (a.store.scored["service20"] - b.store.scored["service20"])
        self.assertAlmostEqual(sum(out[f] for f in janela.TERMS), raw[180:240].mean())
        self.assertAlmostEqual(out["food"] + out["other"], out["short"])
        self.assertAlmostEqual(out["after"], raw[240:300].mean())
        self.assertAlmostEqual(out["all"], raw.mean())
        series = [raw[t : t + 60].mean() for t in range(180, 841)]
        self.assertAlmostEqual(out["minimum"], min(series))
        self.assertEqual(out["below"], sum(x < -1.0e-7 for x in series))
        tiny = janela.breakdown(a, a)
        np.testing.assert_allclose([tiny[k] for k in janela.TERMS], 0.0)
        a.store.scalars["shares_1"][196] = 0.2
        with self.assertRaises(ValueError):
            janela.breakdown(a, b)
