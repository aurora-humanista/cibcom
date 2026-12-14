"""Contratos públicos e informações visíveis em cada encomenda."""

import unittest
import sys
from pathlib import Path

from duelo.design import Config, base, world
from duelo.engine import run
from duelo.metrics import summary
from duelo.retail import Signals
from duelo.study import PLANS
from reserva.regras import balance
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lucro"))
import simular  # noqa: E402

EXPECTED = (("cibcom30", 87.93921426, 7.275020865), ("contract", 87.93329156, 6.731708356))


class Motor(unittest.TestCase):
    def setUp(self):
        self.w = world(Config(case="supply_cut", seed=97001, horizon=300))
        self.b = base()

    def test_encomendas_em_transito_reduzem_pedido(self):
        f = balance
        w, b = self.w, self.b
        one = np.ones(b.n)
        signals = Signals(b.work, one, one, b.work, b.safety, one)
        np.testing.assert_allclose(f(signals, one, w.lag, w.minimum, w.lag, 1.0, 0.5), 1.0)
        request = f(signals, one, w.lag + 3, w.minimum, w.lag, 1.0, 0.5)
        self.assertAlmostEqual(request[b.codes.index("10911")], 0.975)
        self.assertAlmostEqual(request[b.codes.index("01922")], 0.99)
        np.testing.assert_array_less(request, one)

    def test_piso_sem_exposicao_nao_inventa_procura(self):
        f = balance
        w, b = self.w, self.b
        blank = np.zeros(b.n)
        prev = np.full(b.n, 0.91)
        np.testing.assert_allclose(
            f(
                Signals(blank, blank, blank, blank, b.safety, blank),
                prev,
                30 * prev,
                w.minimum,
                w.lag,
                1.0,
                0.5,
            ),
            prev,
            rtol=0.0,
            atol=1.0e-9,
        )

    def test_saldo_reproduz_previsao_anterior(self):
        f = balance
        # Quadros do estudo anterior, sequência 95007, 900 dias e teto de 95%.
        w = world(Config(case="supply_cut", seed=95007))
        for key, service, loss in EXPECTED:
            r = run(w, PLANS[key], monthly_work=np.full(30, 950.0), forecast=f)
            self.assertAlmostEqual(summary(r)["service_full"], service, places=6)
            self.assertAlmostEqual(summary(r)["d20_60"], loss, places=6)

    def test_loja_separa_lotes_nos_dois_sistemas(self):
        for key in ("contract", "cibcom30"):
            r = run(self.w, PLANS[key], risk=0.1)
            d = r.store.data
            i = self.b.codes.index("01922")
            # Abrimos com 3 e recebemos 1. A retirada obrigatória é 0,8.
            self.assertAlmostEqual(d["held"][0, i], 3.2)
            self.assertAlmostEqual(d["choice"][0, i], 0.0)
            self.assertAlmostEqual(d["served"][0, i], 0.8)
            self.assertEqual(np.max(d["held"][:, self.w.minimum == 0]), 0.0)
            self.assertTrue(np.all(d["held"] <= d["stock"] + 1e-8))
            self.assertLess(r.error, 1.0e-5)
            self.assertLess(max(x["cash_error"] for x in r.months), 1.0e-5)

    def test_sem_noticia_o_corte_nao_muda_a_encomenda(self):
        f = balance
        alt = world(Config(case="steady", seed=97001, horizon=300))
        for key in ("cibcom30", "contract"):
            a, b = [run(w, PLANS[key], risk=0.10, forecast=f).store.data for w in (self.w, alt)]
            for k in ("stock", "held", "choice", "posted", "served"):
                np.testing.assert_allclose(a[k][:180], b[k][:180], atol=1.0e-8)
            np.testing.assert_allclose(a["output"][:210], b["output"][:210], atol=1.0e-8)

    def test_mercado_voluntario_respeita_teto(self):
        spec = simular.Spec(buyer=True)
        r = simular.simulate(self.w, spec, hours=900).run
        self.assertLessEqual(max(m["work"] for m in r.months), 0.9000001)
        for bad in (-10, 0, np.inf, np.nan, 1050):
            with self.assertRaises(ValueError):
                simular.simulate(self.w, spec, hours=bad)

    def test_combinacoes_ambiguas_recusadas(self):
        f = balance
        for kw in [dict(forecast=f), dict(risk=0.1)]:
            with self.assertRaises(ValueError):
                run(self.w, PLANS["guard"], **kw)
        with self.assertRaises(ValueError):
            run(self.w, PLANS["cibcom"], forecast=f)
        with self.assertRaises(ValueError):
            run(self.w, PLANS["private"], risk=0.1)
        with self.assertRaises(ValueError):
            run(self.w, PLANS["cibcom30"], risk=-0.1)


class Recursos(unittest.TestCase):
    def test_realocacao_respeita_horas_limites_e_piso(self):
        w = world(Config(case="innovation", seed=81001, horizon=540))
        kwargs = dict(forecast=balance, risk=0.15, monthly_work=np.full(18, 950.0))
        original = run(w, PLANS["cibcom30"], **kwargs)
        moved = run(w, PLANS["cibcom30"], reallocate=True, **kwargs)
        self.assertLessEqual(max(m["work"] for m in moved.months), 0.9500001)
        self.assertGreater(sum(m["work"] for m in moved.months), sum(m["work"] for m in original.months))
        self.assertGreaterEqual((moved.store.data["output"] - w.minimum).min(), -1.0e-7)
        self.assertLess(moved.error, 1.0e-5)
        for key, extra in (("contract", kwargs), ("cibcom30", {})):
            with self.assertRaises(ValueError):
                run(w, PLANS[key], reallocate=True, **extra)


class Margem(unittest.TestCase):
    def solver(self, budget):
        from convbr.planner import Limits, Technology

        tech = Technology([0, 1], [1.0, 1.0], [[0.0, 0.0]])
        limits = Limits(budget, np.ones(1), np.full(2, 2.0))
        return tech, limits

    def test_divide_restricao_no_consumo_livre(self):
        tech, limits = self.solver(1.4)
        # Piso .8, sobram .6 horas para dividir os pedidos livres .2 e 1 na mesma proporção.
        out = tech.rebalance(
            [1.0, 1.0], [1.0, 1.0], [0.5, 0.5], limits, [0.8, 0.2], protected=[0.8, 0.0], hour_value=0.75
        )
        np.testing.assert_allclose(out, [0.9, 0.5], atol=1.0e-7)

    def test_horas_poupadas_sem_pedido(self):
        tech, limits = self.solver(4.0)
        out = tech.rebalance(
            [0.8, 1.0], [1.0, 1.0], [0.5, 0.5], limits, [0.8, 0.2], protected=[0.8, 0.0], hour_value=1.0
        )
        np.testing.assert_allclose(out, [0.8, 1.0], atol=1.0e-7)

    def test_nao_trata_piso_tecnico_como_demanda_social(self):
        tech, limits = self.solver(4.0)
        for bad in (-1.0, np.inf, np.nan):
            with self.assertRaises(ValueError):
                tech.rebalance([1.0, 1.0], [1.0, 1.0], [0.5, 0.5], limits, [0.8, 0.2], hour_value=bad)
        with self.assertRaises(ValueError):
            tech.rebalance([1.0, 1.0], [1.0, 1.0], [0.5, 0.5], limits, [0.8, 0.2], protected=[0.8, 0.3])


class CustoMarginal(unittest.TestCase):
    def test_mesmo_valor_da_hora_afeta_o_plano_e_o_leilao(self):
        w = world(Config(case="innovation", seed=81002, horizon=540))
        for key in ("cibcom30", "contract"):
            results = []
            for value in (0.40, 0.75):
                result = run(
                    w, PLANS[key], risk=0.15, forecast=balance, hour_value=value, reallocate=key == "cibcom30"
                )
                self.assertLess(result.error, 1e-5)
                self.assertLess(max(m["cash_error"] for m in result.months), 1e-5)
                results.append(sum(m["work"] for m in result.months))
            self.assertGreater(results[0], results[1])
        for bad in (-1.0, np.nan, np.inf):
            with self.assertRaises(ValueError):
                run(w, PLANS["contract"], forecast=balance, hour_value=bad)
