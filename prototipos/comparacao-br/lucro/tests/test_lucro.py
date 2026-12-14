"""Validação por contas independentes e intervenções nas entradas do modelo."""

import subprocess
import sys
import unittest
from dataclasses import replace
import numpy as np

import ambiente
from duelo.design import Config, world, base, MONTH, N_FIRMS, FOOD
from duelo.study import PLANS
from duelo.engine import run
from convbr.brazil import WORK, FLOW
from auditoria import Voluntary, diagnose
from empresas import expand
from lojas import Sellers, distribute
from produtor import Bid, Menu, price_menu, technology, negotiate, shares
from simular import Spec, metrics, simulate


def unit(value):
    return np.array([[float(value)]])


def offer(price, quantity, bid_price=1.0, bid_amount=0.0):
    return Menu(unit(price)[None], unit(quantity)[None], Bid(unit(bid_price), unit(bid_amount)))


class Firma(unittest.TestCase):
    def test_parar_mesmo_com_comprador_publico_e_procura(self):
        for cost in (10.0, 11.0, 50.0):
            decision = offer(9.0, 50.0, 10.0, 10.0).choose(unit(cost), unit(2), unit(1), unit(0))
            self.assertEqual(decision.quantity.item(), 0.0)
            self.assertEqual(decision.extra_profit.item(), 0.0)
            self.assertEqual(decision.public.item(), 0.0)

    def test_perda_no_transporte_pode_mudar_a_decisao(self):
        menu = offer(10.0, 2.0)
        args = (unit(8), unit(3))
        self.assertEqual(menu.choose(*args, unit(1), unit(0)).quantity.item(), 2.0)
        self.assertEqual(menu.choose(*args, unit(0.75), unit(0)).quantity.item(), 0.0)

    def test_estoque_disputa_vendas_com_o_novo_lote(self):
        menu = offer(5.0, 2.0)
        out = menu.choose(unit(4), unit(3), unit(1), unit(1.5))
        self.assertEqual(out.quantity.item(), 0.5)
        self.assertEqual(out.extra_profit.item(), 0.5)
        self.assertEqual(out.best_zero.item(), 7.5)
        below = menu.choose(unit(7), unit(3), unit(1), unit(1.5))
        self.assertEqual(below.quantity.item(), 0.0)
        self.assertEqual(below.expected_free.item(), 1.5)

    def test_compra_publica_disputa_preco_e_pode_ser_parcial(self):
        # O varejo paga 14 por uma unidade. O comprador público paga 10 por até duas.
        menu = offer(14.0, 1.0, 10.0, 2.0)
        a = menu.choose(unit(8), unit(2), unit(1), unit(0))
        b = menu.choose(unit(11), unit(2), unit(1), unit(0))
        self.assertEqual((a.quantity.item(), a.public.item(), a.extra_profit.item()), (2.0, 1.0, 8.0))
        self.assertEqual((b.quantity.item(), b.public.item(), b.extra_profit.item()), (1.0, 0.0, 3.0))
        c = offer(11.0, 3.0, 15.0, 1.0).choose(unit(12), unit(2), unit(1), unit(0))
        self.assertEqual((c.quantity.item(), c.public.item()), (1.0, 1.0))

    def test_maximo_independente_inclui_todas_as_quebras(self):
        # Enumera os vértices e 51 pontos internos sem usar o algoritmo de escolha.
        rand = np.random.default_rng(883)
        for _ in range(80):
            carry, cost, cap, arrive = rand.uniform([0.0, 0.5, 0.5, 0.15], [2.0, 7.0, 3.0, 1.0])
            price = rand.uniform(1.0, 16.0, 7)
            demand = rand.uniform(0.05, 3.0, 7)
            bid = rand.uniform(0.5, 10.0)
            wanted = rand.uniform(0.0, 2.0)
            menu = Menu(price[:, None, None], demand[:, None, None], Bid(unit(bid), unit(wanted)))
            dec = menu.choose(unit(cost), unit(cap), unit(arrive), unit(carry))
            best = -1
            stop = -1
            for p, d in zip(price, demand):
                points = np.clip((np.array([0, d, wanted, d + wanted]) - carry) / arrive, 0.0, cap)
                x = np.r_[np.linspace(0.0, cap, 53), points]
                available = carry + arrive * x
                # Testar as duas distribuições extremas das vendas.
                pub = np.minimum(wanted, available)
                retail = np.minimum(d, available)
                one = bid * pub + p * np.minimum(d, available - pub)
                two = p * retail + bid * np.minimum(wanted, available - retail)
                values = np.maximum(one, two) - cost * x
                best = max(best, values.max())
                stop = max(stop, values[0])
            self.assertAlmostEqual(dec.gross_profit.item(), best)
            self.assertAlmostEqual(dec.extra_profit.item(), best - stop)
            self.assertAlmostEqual(dec.best_zero.item(), stop)
            self.assertAlmostEqual(
                (dec.price * dec.expected_free + bid * dec.public - cost * dec.quantity).item(), best
            )

    def test_resposta_a_concorrentes_e_escolha_unilateral(self):
        current = np.array([[1.0, 0.02], [1.1, 4.0], [1.3, 7.5]])
        bid = Bid(np.ones((1, 2)), np.zeros_like(current))
        menu = price_menu(current, np.ones(2), np.ones_like(current), np.ones_like(current), 16, bid, 8.0)
        for j in (0, 4, 8, 13, 17, 20):
            for i in range(3):
                trial = current.copy()
                trial[i] = menu.price[j, i]
                weight = shares(trial, 16)
                index = (trial * weight).sum(0)
                np.testing.assert_allclose(menu.demand[j, i], weight[i] / index, atol=1e-12)
        self.assertTrue(np.isfinite(menu.demand).all())
        self.assertGreater(menu.demand[5, 0, 0], menu.demand[6, 0, 0])

    def test_capital_e_escassez_limitam_pedidos(self):
        b = base()
        shape = (N_FIRMS, b.n)
        ones = np.ones(shape)
        zeros = np.zeros(shape)
        menu = Menu(10 * b.work * ones[None], ones[None], Bid(b.work, zeros))
        tech = b.technology(False)
        factors = np.array([1.0, 0.0, 0.0])
        opts = (1, 0.18, np.array([1.0, 10.0, 10.0]))
        available = np.array([WORK, FLOW, FLOW])
        small = negotiate(menu, tech, factors, ones, ones, zeros, 0.1 * b.work * ones, 1.0, available, *opts)
        np.testing.assert_allclose(small.plan.quantity, 0.1)
        scarce = negotiate(
            menu, tech, factors, ones, ones, zeros, 100 * b.work * ones, 1.0, available * 0.3, *opts
        )
        self.assertTrue(np.all(scarce.use <= available * 0.3 + 1e-7))
        self.assertLess(scarce.ratio, 1.0)
        none = negotiate(menu, tech, factors, ones, ones, zeros, zeros, 1.0, available, *opts)
        self.assertEqual(none.use.sum(), 0.0)

    def test_somente_investimento_de_retorno_positivo(self):
        b = base()
        z = np.zeros((N_FIRMS, b.n))
        ones = np.ones_like(z)
        tech = b.technology(False)
        factors = np.array([1.0, 0.0, 0.0])
        np.testing.assert_allclose(technology(tech, factors).unit, b.work)
        args = (tech, factors, ones / 3.0, np.full(b.n, 1.5), ones * 120 * b.work, ones, z, 1.0, 0.025)

        def result(markup):
            return expand(Menu(markup * ones[None] * b.work, ones[None], Bid(b.work, z)), *args)

        self.assertEqual(result(1.01).amount.sum(), 0.0)
        yes = result(1.50)
        self.assertGreater(yes.amount.sum(), 0.0)
        self.assertTrue((yes.gain[yes.amount > 0] > 0).all())
        self.assertTrue((yes.use <= 0.025 * np.array([WORK, FLOW, FLOW]) + 1e-7).all())


class Mercado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = Config(case="combined", seed=2001, horizon=360)
        cls.w = world(cls.config)
        cls.protected = simulate(cls.w, Spec(buyer=True), detail=True)
        cls.free = simulate(cls.w, Spec(), detail=True)

    def test_cada_venda_vai_a_quem_entregou(self):
        weights = np.full((3, 2), 1 / 3)
        cap = np.array([[10.0, 0.0], [30.0, 0.0], [0.0, 6.0]])
        revenue = distribute(np.array([23.0, 12.0]), weights, cap)
        np.testing.assert_allclose(revenue, [[10.0, 0.0], [13.0, 0.0], [0.0, 6.0]])
        shop = Sellers(self.w, PLANS["private"])
        b = base()
        zero = np.zeros((3, b.n))
        shop.quote(b.work * (zero + 1), 8.0)
        first = shop.day(0, zero, zero, zero)
        self.assertEqual(first.public, 0.0)
        np.testing.assert_allclose(first.receipts, first.purchased * b.work)

    def test_sobras_de_hoje_podem_ser_vendidas_sem_nova_producao(self):
        shop = Sellers(self.w, PLANS["contract"])
        b = base()
        zero = np.zeros((3, b.n))
        shop.quote(b.work * (zero + 1), 8.0)
        rejected = shop.day(0, zero, zero, zero)
        self.assertEqual(rejected.public, 0.0)
        self.assertGreater(rejected.paid, 0.0)
        self.assertAlmostEqual(shop.scalars["unused_contract"][0], shop.commitment)

    def test_avaliador_nao_chega_ao_produtor(self):
        other = simulate(world(replace(self.config, need=0.55)), Spec(buyer=True))
        a = self.protected.run.store
        b = other.run.store
        for key in ("posted", "output", "served", "income", "stock", "choice"):
            np.testing.assert_array_equal(a.data[key], b.data[key])
        self.assertGreater(np.max(abs(a.scored["d20"] - b.scored["d20"])), 0.001)

    def test_choque_inesperado_nao_altera_passado(self):
        other = simulate(world(replace(self.config, case="steady")))
        for key in ("output", "posted", "stock", "income"):
            a = self.free.run.store.data[key]
            b = other.run.store.data[key]
            np.testing.assert_array_equal(a[:180], b[:180])
        # A decisão contemporânea pode usar a cotação dos insumos do mês.
        self.assertGreater(np.max(abs(a[180:] - b[180:])), 0.01)

    def test_transferencia_pura_nao_muda_oferta(self):
        equal = simulate(self.w, Spec(incomes="equal"))
        original = simulate(self.w, Spec(incomes="cash"))
        for x in (equal, original):
            for key in ("output", "income", "posted", "choice"):
                np.testing.assert_array_equal(x.run.store.data[key], self.free.run.store.data[key])
        self.assertEqual(metrics(original)["transfer"], 0.0)
        self.assertGreater(metrics(original)["d20_60"], metrics(equal)["d20_60"])
        self.assertLess(metrics(original)["service"], metrics(equal)["service"])

    def test_parada_receita_e_contas_por_empresa(self):
        for out in (self.protected, self.free):
            m = metrics(out)
            self.assertGreater(m["stops"], 0)
            self.assertGreater(m["losses"], 0)
            self.assertLess(m["cash_error"], 1.0e-6)
            self.assertLess(m["error"], 1.0e-6)
            self.assertEqual(m["recap"], 0.0)
            self.assertEqual(m["firms_replaced"], 0)
            self.assertAlmostEqual(m["profit"], sum(row["profit"] for row in out.firms))
            self.assertAlmostEqual(m["sales"], sum(row["sales"] for row in out.firms))
            for r in out.firms:
                self.assertAlmostEqual(r["incremental"], r["profit_with_order"] - r["profit_without_order"])
                self.assertGreaterEqual(r["cash"], -1e-7)
                self.assertLessEqual(r["output"], r["limit"] + 1e-7)
                if r["output"] > 1e-8:
                    self.assertGreater(r["incremental"], 0)
                self.assertLessEqual(r["output"] * r["cost"] * MONTH, r["cash_before"] + 1.0e-7)
                self.assertAlmostEqual(r["profit"], r["sales"] - r["arrival_cost"])

    def test_so_ha_pagamento_contra_entrega(self):
        out = self.protected
        m = metrics(out)
        self.assertAlmostEqual(m["paid_share"] + m["incapable"] + m["undelivered"] + m["redirected"], 100.0)
        self.assertGreater(m["incapable"], 0.0)
        self.assertGreater(m["redirected"], 0.0)
        self.assertIsNone(metrics(self.free)["paid_share"])
        b = base()
        price = dict(zip(b.codes, b.work))
        sums = 0.0
        for r in out.firms:
            self.assertAlmostEqual(
                r["public_bid"], r["public_offer"] + r["public_refused"] + r["public_short"]
            )
            if r["public_refused"] > 1.0e-8:
                self.assertGreater(r["posted"], price[r["code"]])
            if r["code"] not in FOOD:
                self.assertEqual(r["public_bid"], 0)
            self.assertLessEqual(r["public_sale"], r["public_offer"] + 1.0e-8)
            sums += price[r["code"]] * r["public_sale"] * MONTH
        self.assertAlmostEqual(sums, sum(x["public"] for x in out.run.months))
        self.assertAlmostEqual(sums / m["bid_value"] * 100, m["paid_share"])

    def test_mercado_antigo_sem_minimo_continua_fechando_caixa(self):
        old = run(self.w, PLANS["private"])
        free = run(self.w, PLANS["private"], trial=Voluntary(self.w))
        self.assertEqual(diagnose(old)["zero"], 0)
        self.assertGreater(diagnose(free, True)["zero"], 0)
        self.assertEqual(diagnose(free, True)["locked"], 0)
        self.assertLess(max(m["cash_error"] for m in free.months), 1.0e-6)
        self.assertTrue(all(np.isfinite(m["profit"]) for m in free.months))

    def test_preco_frequente_lotes_longos_sem_caixa_extra(self):
        w = world(replace(self.config, lag_scale=2.0, horizon=300))
        out = simulate(w, Spec(buyer=True, price_days=5, cash_days=5.0, eta=16.0, rounds=1))
        m = metrics(out)
        self.assertLess(m["error"], 1.0e-6)
        self.assertLess(m["cash_error"], 1.0e-6)
        self.assertTrue(np.isfinite(m["labor_per_service"]))
        self.assertAlmostEqual(m["paid_share"] + m["incapable"] + m["undelivered"] + m["redirected"], 100.0)

    def test_orcamento_devolvido_conserva_caixa_e_pedido_fisico(self):
        variant = simulate(self.w, Spec(buyer=True, refund=True))
        a = variant.run.store
        m = metrics(variant)
        self.assertGreater(np.max(a.budgets - a.vouchers), 0.0)
        np.testing.assert_allclose(a.budgets + a.scalars["food_bill"], WORK)
        self.assertAlmostEqual(m["delivered60"] + m["short60"] + m["private60"] + m["missed60"], 100.0)
        self.assertAlmostEqual(m["delivered60"] + m["offset60"] + m["d20_60"], 100.0)
        self.assertLess(m["cash_error"], 1.0e-6)
        self.assertLess(m["error"], 1.0e-6)
        self.assertEqual(metrics(self.free)["delivered60"], None)
        np.testing.assert_allclose(self.protected.run.store.budgets, self.protected.run.store.vouchers)

    def test_exemplo_do_painel(self):
        from painel import shop

        grid = shop()
        self.assertEqual(grid[12][8], [14.0, 4.0, 0.0, 12.0])
        self.assertEqual(grid[36][8][1:], [0.0, 0.0, 0.0])
        self.assertEqual(grid[12][24][2], 6.0)
        for i, line in enumerate(grid):
            for j, (p, retail, public, gain) in enumerate(line):
                cost, bid = 8 + i / 4.0, 8 + j / 4.0
                self.assertLessEqual(public + retail, 10.0)
                self.assertLessEqual(public, 6.0)
                self.assertAlmostEqual(gain, (p - cost) * retail + (bid - cost) * public)
                self.assertGreaterEqual(gain, 0.0)

    def test_teto_mensal_preserva_unidade_e_limita_o_trabalho(self):
        cfg = self.w
        caps = np.array([x["work"] * WORK for x in self.protected.run.months])
        limit = run(cfg, PLANS["cibcom30"], monthly_work=caps)
        self.assertTrue(np.all(np.array([x["work"] * WORK for x in limit.months]) <= caps + 1e-6))
        self.assertTrue(all(x["issuer"] == WORK * MONTH for x in limit.months))
        old = run(cfg, PLANS["cibcom30"])
        explicit = run(cfg, PLANS["cibcom30"], monthly_work=np.full(len(caps), WORK))
        np.testing.assert_array_equal(old.store.data["output"], explicit.store.data["output"])
        np.testing.assert_array_equal(old.store.scored["d20"], explicit.store.scored["d20"])
        for bad in (caps[:-1], caps * 0, np.full(len(caps), WORK + 1), np.full(len(caps), np.nan)):
            with self.assertRaises(ValueError):
                run(cfg, PLANS["cibcom30"], monthly_work=bad)

    def test_rodar_em_processo_limpo(self):
        result = subprocess.run(
            [sys.executable, "-E", "-B", "-X", "utf8", "rodar.py", "--help"],
            cwd=ambiente.HERE,
            text=True,
            encoding="utf8",
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--suite", result.stdout)

    def test_configuracao_invalida(self):
        for kw in (
            dict(price_days=16),
            dict(eta=0),
            dict(credit_rate=-0.01),
            dict(cash_days=0),
            dict(rounds=0),
            dict(start_wage=0.2),
            dict(velocity=0),
            dict(incomes="other"),
            dict(refund=True),
            dict(rounds=1.5),
        ):
            with self.assertRaises(ValueError):
                Spec(**kw)
        with self.assertRaises(ValueError):
            simulate(world(replace(self.config, lag_scale=0)))


if __name__ == "__main__":
    unittest.main()
