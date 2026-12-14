"""A mudança herda as filas, prateleiras, preços e ofertas em curso."""

import unittest
import numpy as np

from duelo.design import Config, world
from reserva.ensaio import execute


class Troca(unittest.TestCase):
    def test_herda_todos_os_dias_anteriores_e_as_remessas_ja_feitas(self):
        w = world(Config(case="combined", horizon=450, seed=87101))
        for old, new in (("atual", "proposta"), ("leilao", "leilao_reserva")):
            baseline = execute(w, old, 90)
            switched = execute(w, new, 90, activate=210)
            data = switched.store.data
            for key in baseline.store.data:
                np.testing.assert_allclose(
                    data[key][:210], baseline.store.data[key][:210], rtol=0, atol=1.0e-9, err_msg=key
                )
            for key in baseline.store.scalars:
                np.testing.assert_allclose(
                    switched.store.scalars[key][:210],
                    baseline.store.scalars[key][:210],
                    rtol=0,
                    atol=1.0e-9,
                    err_msg=key,
                )
            self.assertEqual(switched.months[:7], baseline.months[:7])
            self.assertEqual(data["held"][:210].max(), 0.0)
            self.assertGreater(data["held"][210:].max(), 1.0)
            for lag in np.unique(w.lag):
                window = (slice(None, int(210 + lag)), w.lag == lag)
                np.testing.assert_allclose(data["due"][window], baseline.store.data["due"][window])
            self.assertGreater(np.max(abs(data["output"][210] - baseline.store.data["output"][210])), 0.001)
            self.assertLess(switched.error, 1e-5)

    def test_dia_zero_reproduz_e_data_invalida_para(self):
        w = world(Config(case="steady", horizon=300, seed=87102))
        for k in ("proposta", "leilao_reserva"):
            a = execute(w, k, 95)
            b = execute(w, k, 95, activate=0)
            np.testing.assert_array_equal(a.store.data["stock"], b.store.data["stock"])
        for t in (-30, 11, 300, 900, 30.4):
            with self.assertRaises(ValueError):
                execute(w, "proposta", 95, activate=t)
        for k in ("voluntario", "atual"):
            with self.assertRaises(ValueError):
                execute(w, k, 95, activate=120)

    def test_sem_aviso_a_encomenda_no_dia_do_corte_e_a_mesma(self):
        for k in ("proposta", "leilao_reserva"):
            a, b = [
                execute(world(Config(case=c, seed=87103, horizon=300)), k, 90, activate=180)
                for c in ("steady", "supply_cut")
            ]
            np.testing.assert_allclose(a.store.data["output"][:210], b.store.data["output"][:210])
            np.testing.assert_allclose(a.store.data["choice"][:180], b.store.data["choice"][:180])
