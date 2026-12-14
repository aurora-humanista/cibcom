"""Casos extremos na entrada e no tempo de implantação."""

import unittest
import numpy as np
from duelo.design import Config, world
from reserva.ensaio import execute
from transicao.regra import Rule
from transicao.fase import Phase


class Guardas(unittest.TestCase):
    def test_datas_fracionarias_e_sinais_impossiveis_nao_devem_ser_truncados(self):
        for t in (1.5, True, -0.2, [0.0, 1.5]):
            with self.assertRaises(ValueError):
                Rule(0.1).weight(t, 0.1)
        for x in (-0.01, 1.5, np.nan, np.inf):
            with self.assertRaises(ValueError):
                Rule(0.1, 2.0).weight(0, x)
        w = world(Config(case="steady", seed=87110, horizon=240))
        with self.assertRaises(ValueError):
            execute(w, "proposta", 95, activate=False)
        with self.assertRaises(ValueError):
            Phase(ramp=True)
        with self.assertRaises(ValueError):
            Phase(rate=0.10, span=0)

    def test_leilao_com_fase_pode_comecar_sem_previsao_de_futuro(self):
        w = world(Config(case="supply_cut", seed=87111, horizon=300))
        r = execute(w, "leilao_reserva", 95, phase=Phase(ramp=45, rate=0.08, span=30))
        self.assertLess(r.error, 1.0e-5)
        self.assertLess(max(m["cash_error"] for m in r.months), 1.0e-5)
        self.assertGreater(r.store.data["held"][0].sum(), 0.0)

    def test_liberacao_nao_calcula_parcela_fora_dos_prazos(self):
        rule = Rule(initial=0.1, slope=2.0, hold=240, fade=0)
        np.testing.assert_allclose(rule.weight(np.array([-1, 0, 239, 240, 899]), 0.05), [0, 0.2, 0.2, 0, 0])
