"""Diagnóstico com o uso efetivo de trabalho da referência como máximo mensal."""

import unittest
from duelo.design import Config, world
from reserva.ensaio import execute
from reserva import trabalho
import numpy as np


class Horas(unittest.TestCase):
    def test_nenhum_mes_pode_compensar_outro(self):
        scores, periods = trabalho.observe(("supply_cut", 81210))
        self.assertEqual({r["source"] for r in scores}, {"atual", "voluntario", "leilao_reserva"})
        self.assertEqual(len(periods), 90)
        self.assertTrue(all(0 < p["used"] <= p["limit"] + 1.0e-6 for p in periods))
        for row in scores:
            profile = [p for p in periods if p["source"] == row["source"]]
            self.assertEqual(len(profile), 30)
            self.assertAlmostEqual(sum(x["used"] for x in profile) / 300, row["effort"])
            self.assertAlmostEqual(sum(x["limit"] for x in profile) / 300, row["reference"])
            self.assertGreaterEqual(row["reference"] + 1.0e-7, row["effort"])

    def test_trabalho_futuro_nao_altera_pedido_atual(self):
        w = world(Config(case="supply_cut", seed=81211, horizon=300))
        a = np.full(10, 925.0)
        b = a.copy()
        b[7:] = 890.0
        for rule in ("proposta", "leilao_reserva"):
            x, y = [execute(w, rule, 95, ceilings=p) for p in (a, b)]
            np.testing.assert_allclose(x.store.data["output"][:210], y.store.data["output"][:210])
            self.assertGreater(
                np.max(abs(x.store.data["output"][210:] - y.store.data["output"][210:])), 1.0e-4
            )
        for bad in (np.ones(9), np.full(10, 960.0), np.full(10, np.nan)):
            with self.assertRaises(ValueError):
                execute(w, "proposta", 95, ceilings=bad)
        with self.assertRaises(ValueError):
            execute(w, "proposta", 95, ceilings=b, fee=1)
        with self.assertRaises(ValueError):
            execute(w, "voluntario", 95, ceilings=b)
