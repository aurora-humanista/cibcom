import unittest
from dataclasses import replace
import numpy as np

from instituicoes.config import Policy, policies, POP, WAGE, rate, targets, weights, combine
from duelo.design import base, world, Config
from convbr.brazil import WORK


class Direitos(unittest.TestCase):
    def test_ha_seis_contas_e_cinco_quintos(self):
        self.assertEqual(POP[-1], 0.01)
        self.assertEqual(WAGE[-1], 0)
        self.assertAlmostEqual(WAGE.sum(), 1)
        np.testing.assert_allclose(combine(np.ones(6)), np.ones(5))
        self.assertAlmostEqual(combine(np.arange(6.0))[4], 4.05)
        np.testing.assert_allclose(combine(np.eye(6)) @ np.ones(6), np.ones(5))

    def test_metas_independem_da_propriedade_e_do_regime(self):
        w = world(Config(case="combined", seed=89101, horizon=240))
        for profile in ("comum", "alimentos", "pof"):
            x = weights(profile)
            self.assertEqual(x.shape, (6, 69))
            g = targets(w.tastes[0], w.minimum, x)
            np.testing.assert_allclose(g @ base().work, WORK)
            self.assertGreaterEqual((g - w.minimum).min(), 0.0)
        self.assertGreater(weights("alimentos")[0, base().codes.index("10911")], 1)
        self.assertNotEqual(
            weights("pof")[0, base().codes.index("10911")], weights("pof")[-1, base().codes.index("10911")]
        )

    def test_regras_e_rotulos(self):
        p = policies()
        self.assertEqual(p["cibcom"].delay, 0)
        self.assertNotEqual(p["leilao"].channel, "rede")
        self.assertEqual(p["precos"].channel, "preco")
        self.assertEqual(p["firmas"].procurement, "voluntaria")
        for kw in [
            dict(delay=-1),
            dict(delay=0.5),
            dict(review=4),
            dict(passive=1.2),
            dict(share="espelho"),
            dict(public=-0.1),
            dict(fee=float("nan")),
            dict(adoption=0),
            dict(speed=0.0),
            dict(speed=float("nan")),
        ]:
            with self.assertRaises(ValueError):
                replace(Policy(), **kw)
        self.assertAlmostEqual(rate(300, Policy(public=0.35, fade=True)), 0.175)
        self.assertAlmostEqual(rate(400, Policy(public=0.35, fade=True)), 0.0)
        self.assertAlmostEqual(rate(400, Policy(public=0.35)), 0.35)
