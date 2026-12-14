"""A unidade de reamostragem é a sequência, mantendo juntas suas datas."""

import unittest
from reserva import resultados


class Pareamento(unittest.TestCase):
    def test_duas_datas_nao_viram_duas_amostras(self):
        rows = [
            dict(seed=seed, start=t, stamp=f"a{seed}/{t}", service=v)
            for seed, t, v in [(91, 155, 80), (92, 155, 71), (92, 180, 89), (91, 180, 90)]
        ]
        out = resultados.collapse(rows, ("service",))
        self.assertEqual(set(out), {91, 92})
        self.assertEqual(out[91]["service"], 85.0)
        self.assertEqual(out[92]["service"], 80.0)
        self.assertEqual(out[92]["dates"], 2)
        for broken in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                resultados.collapse(broken, ("service",))

    def test_melhor_e_maior_cobertura_menor_falta_e_menor_indice(self):
        a = {
            i: dict(stamp=str(i), service=86.0, service20_60=70.0, d20_60=3.0, labor_per_service=1.11)
            for i in range(6)
        }
        b = {
            i: dict(stamp=str(i), service=83.0, service20_60=72.0, d20_60=4.0, labor_per_service=1.16)
            for i in range(6)
        }
        measures = ("service", "service20_60", "d20_60", "labor_per_service")
        outcomes = {r["metric"]: r for r in resultados.compare(a, b, measures)}
        for label, diff in zip(measures, (3.0, -2.0, 1.0, 0.05)):
            row = outcomes[label]
            for f in ("low", "gain", "high", "worst10"):
                self.assertAlmostEqual(row[f], diff)
            self.assertEqual(int(row["better"]), int(diff > 0) * 6)
        b[0]["stamp"] = "outro"
        with self.assertRaises(ValueError):
            list(resultados.compare(a, b, measures))

    def test_decisao_nunca_compensa_a_piora_dos_basicos(self):
        high = dict(service=2.0, service20=3.0, labor_per_service=0.2, d20_60=0.0)
        self.assertTrue(resultados.passes(high))
        for key in ("service", "service20", "labor_per_service", "d20_60"):
            self.assertFalse(resultados.passes(dict(high, **{key: -1.0e-4})))
        self.assertFalse(resultados.passes(dict(high, service=0.0)))
        self.assertFalse(resultados.passes(dict(high, labor_per_service=0.0)))
