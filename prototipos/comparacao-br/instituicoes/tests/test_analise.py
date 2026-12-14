import unittest
import numpy as np
from itertools import product
from instituicoes.analise import Data, factors, samples, intervals, interpolate, frontier, common_band


class Analysis(unittest.TestCase):
    def micro(self):
        return [
            dict(
                block="teste",
                case=c,
                limit=90,
                seed=i,
                key=k,
                world=str(i) + c,
                days=900,
                service=shift + i * (1 if k == "a" else 2),
                effort=89.0,
                search=0.4,
                net_hours=90.0,
                capacity=1.1,
            )
            for (c, shift), i, k in product((("x", 100.0), ("y", 0.0)), range(1, 4), "ab")
        ]

    def test_unidade_de_inferencia_e_pares(self):
        data = Data(self.micro())
        a = data.table["teste", "media", 90]
        self.assertEqual(a["a"].shape[0], 3)
        z = data.pair(a, {"a": 1, "b": -1}, ["service"])
        np.testing.assert_array_equal(z[:, 0], (-1, -2, -3))
        self.assertEqual(data.row("teste", "media", 90, "a")["service"], 52.0)
        self.assertAlmostEqual(data.row("teste", "x", 90, "b")["hours_search"], 89.4)
        self.assertAlmostEqual(data.row("teste", "x", 90, "b")["net_search"], 90.4)
        rows = self.micro()
        with self.assertRaises(ValueError):
            Data(rows + rows[:1])
        with self.assertRaises(ValueError):
            Data(rows[:-1])
        rows[0]["world"] = "diferente"
        with self.assertRaises(ValueError):
            Data(rows)

    def test_amostras_reamostram_colunas_em_conjunto(self):
        x = np.array([[1, 3, 4], [1, 4, 3], [1, 5, 2], [1, 6, 1]])
        a = samples(4)
        self.assertEqual(a.shape, (4000, 4))
        np.testing.assert_allclose(a.sum(1), 1.0)
        np.testing.assert_allclose((a @ x)[:, 1] + (a @ x)[:, 2], 7.0)
        lo, mid, hi = intervals(x)
        self.assertEqual(lo[0], hi[0])
        self.assertEqual(mid[1], 4.5)
        self.assertLess(lo[1], mid[1])
        self.assertGreater(hi[1], mid[1])
        lo, mid, hi = common_band(x)
        np.testing.assert_allclose(lo + hi, 2 * mid)
        self.assertEqual(lo[0], hi[0])

    def test_efeito_e_interacao(self):
        from instituicoes.ensaios import dimensions

        f = factors()
        self.assertEqual(len(f), 6)
        y = {
            k: 8 * (scope == "rede") + 3 * (delay == 0) + 4 * (scope == "rede") * (delay == 0)
            for k, (scope, delay, access) in dimensions().items()
        }

        def effect(k):
            self.assertAlmostEqual(sum(f[k].values()), 0.0)
            return sum(y[arm] * weight for arm, weight in f[k].items())

        self.assertAlmostEqual(effect("rede"), 10.0)
        self.assertAlmostEqual(effect("imediato"), 5.0)
        self.assertAlmostEqual(effect("rede_imediato"), 4.0)
        self.assertAlmostEqual(effect("aberto"), 0.0)

    def test_esforco_no_mesmo_intervalo(self):
        series = [
            dict(
                limit=h,
                hours_search=h - 2,
                service=h - 1,
                capacity=1.12,
                d20_60=2,
                net_search=h - 2,
                service20=70,
            )
            for h in [85, 90, 95]
        ]
        self.assertIsNone(interpolate(series, 82))
        self.assertIsNone(interpolate(series, 94))
        self.assertAlmostEqual(interpolate(series, 86)["service"], 87)
        self.assertAlmostEqual(interpolate(series, 93)["service"], 94)
        self.assertEqual(frontier(series, 86, 3, 1.05)["limit"], 90)
        self.assertIsNone(frontier(series, 86, 1, 1.05))
        self.assertIsNone(frontier(series, 86, 3, 1.15))
        self.assertIsNone(frontier(series, 95, 5, 0.0))
