"""Proteger o consumo atua sobre a emissão livre, antes das escolhas individuais."""

import unittest
import numpy as np
from transicao.regra import Rule, split, index_gap


class Direitos(unittest.TestCase):
    def test_orcamento_neutro_deducao_proporcional_e_parte_igual(self):
        s = np.array([0.12, 0.16, 0.20, 0.24, 0.28])
        np.testing.assert_allclose(split(s, 0.15), [0.132, 0.166, 0.2, 0.234, 0.268], atol=1e-12)
        np.testing.assert_allclose(split(s, 0.0), s)
        np.testing.assert_allclose(split(s, 1.0), np.full(5, 0.2))
        np.testing.assert_allclose(split(np.full(5, 0.2), 0.2), np.full(5, 0.2))
        self.assertAlmostEqual((split(s, 0.15) - s).sum(), 0.0)
        self.assertAlmostEqual(np.abs(split(s, 0.15) - s).sum() / 2.0, 0.018)
        arr = split(s, np.array([0.1, 0.2, 0.25]))
        self.assertEqual(arr.shape, (3, 5))
        np.testing.assert_allclose(arr.sum(1), np.ones(3))
        np.testing.assert_allclose(arr[:, 0], [0.128, 0.136, 0.14])

    def test_sem_divida_ou_direito_negativo(self):
        for v in (-0.1, 1.1, np.inf, np.nan):
            with self.assertRaises(ValueError):
                split([0.3, 0.7], v)
        for s in ([-0.1, 1.1], [0.0, 0.0], [0.5, 0.6], [np.nan, 0.5]):
            with self.assertRaises(ValueError):
                split(s, 0.1)

    def test_indice_de_oferta_limita_excedentes_antes_do_primeiro_pedido(self):
        # Os pesos são tempo de trabalho. Dez unidades do bem abundante não cobrem outro em falta.
        self.assertAlmostEqual(index_gap([10.0, 0.75, 0.0], [200.0, 400.0, 400.0]), 0.5)
        np.testing.assert_allclose(index_gap([[1.0, 1.0], [1.0, 0.0]], [4.0, 6.0]), [0.0, 0.6])
        for arr in ([-0.1, 1.0], [1.0, float("nan")]):
            with self.assertRaises(ValueError):
                index_gap(arr, [4.0, 6.0])

    def test_nao_ha_efeito_antes_da_mudanca_ou_depois_do_prazo(self):
        rule = Rule(initial=0.02, slope=2.0, cap=0.2, hold=240, fade=120)
        self.assertEqual(rule.weight(-1, 0.1), 0.0)
        self.assertAlmostEqual(rule.weight(0, 0.05), 0.12)
        self.assertAlmostEqual(rule.weight(239, 0.8), 0.20)
        self.assertAlmostEqual(rule.weight(300, 0.8), 0.10)
        self.assertEqual(rule.weight(360, 1.0), 0.0)
        self.assertEqual(rule.weight(720, 0.1), 0.0)
        np.testing.assert_allclose(
            rule.weight([-1, 0, 359, 360], [0.1, 0.05, 0.1, 0.05]), [0.0, 0.12, 0.2 / 120, 0.0]
        )
        for arg in [dict(cap=1.1), dict(hold=-1), dict(fade=-1), dict(slope=-1), dict(initial=0.4, cap=0.2)]:
            with self.assertRaises(ValueError):
                Rule(**arg)
