"""Testes de mecanismo. Não dependem dos resultados tabulados."""

from dataclasses import replace
import unittest

from duelo.design import base, Config, Policy, FOOD, world, pair_stamp
from duelo.engine import run
from duelo.retail import spot_prices
from duelo.metrics import summary, wait
from duelo.study import PLANS, select, TRAIN, SEEDS
from duelo.response import Episode, Trial, NEW_SEEDS, DATE_SEEDS
from duelo.frontier import benchmark
from duelo.local import divert, GEOGRAPHIES, local_results
from duelo.evidence import blocks, paired
from duelo.decompose import component_world, DIAG_SEEDS
from duelo.adjust import Adjustment, ADJUST_SEEDS
import numpy as np
from convbr.brazil import WORK
from convbr.scenarios import Spec
from convbr.simulation import simulate


class Regressao(unittest.TestCase):
    def test_paridade_com_cibcom_do_projeto(self):
        b = base()
        for case in ("steady", "supply_cut", "demand_shift", "combined"):
            with self.subTest(case=case):
                cfg = Config(
                    case=case, noise=0.05, seed=8, meal=0.0, investment=0.0, installed=1.5, bid_limit=0.0
                )
                r = run(world(cfg), PLANS["cibcom"])
                z = simulate(
                    b,
                    Spec(scenario=case, horizon=cfg.horizon, noise=cfg.noise, seed=cfg.seed, budget="fixed"),
                )
                for actual, expected in (
                    (r.store.received, z.day.withdrawn),
                    (r.store.data["output"], z.day.orders),
                    (r.store.data["posted"], z.day.posted),
                ):
                    np.testing.assert_allclose(actual, expected, atol=1e-9, rtol=0.0)

    def test_equilibrio_construido_e_empate(self):
        w = world(Config(case="steady", noise=0.0, horizon=300))
        ref = None
        for name in (
            "cibcom30",
            "contract",
            "spot",
            "guard",
            "guard_contract",
            "spot_plan",
            "cibcom",
            "contract180",
        ):
            with self.subTest(name=name):
                r = run(w, PLANS[name])
                np.testing.assert_allclose(r.store.data["output"], 1.0, atol=1e-9)
                np.testing.assert_allclose(r.store.received, 1.0, atol=1e-9)
                self.assertLess(r.error, 1e-7)
                self.assertAlmostEqual(summary(r)["d20"], 0)
                service = summary(r)["service"]
                if ref is None:
                    ref = service
                self.assertAlmostEqual(service, ref)

    def test_ambiente_nao_antecipa_choque(self):
        origin = Config(case="steady", horizon=300, seed=7)
        a = world(origin)
        z = world(replace(origin, case="combined"))
        self.assertEqual(pair_stamp(a), pair_stamp(world(origin)))
        self.assertNotEqual(pair_stamp(a), pair_stamp(z))
        with self.assertRaises(ValueError):
            a.tastes[0, 0] = 4
        for name in ("cibcom30", "contract", "hybrid", "spot"):
            ra, rz = run(a, PLANS[name]), run(z, PLANS[name])
            for key in ("output", "choice", "posted", "lost", "arrivals"):
                np.testing.assert_array_equal(ra.store.data[key][:180], rz.store.data[key][:180])

    def test_piso_nao_cria_moeda_ou_consumo(self):
        r = run(world(Config(case="supply_cut", delivery=0.3, horizon=300)), PLANS["contract"])
        s = r.store
        np.testing.assert_allclose(
            s.data["income"].sum(1) + s.scalars["unspent"] + s.scalars["unused_contract"], WORK
        )
        self.assertGreater(s.scalars["unused_contract"].max(), 0)
        self.assertGreater(s.scored["d20"].max(), 0)
        for g in s.short:
            np.testing.assert_allclose(g, s.scored["all_food"], atol=1e-9)
        self.assertLess(summary(r)["cash_error"], 1e-6)
        self.assertTrue(any(m["transfer"] > 0 for m in r.months))
        np.testing.assert_allclose(s.data["served"] + s.data["choice"], s.received)

    def test_prazos_e_estoques(self):
        for scale in (0.0, 1.0, 2.0):
            w = world(Config(case="combined", horizon=540, lag_scale=scale))
            r = run(w, PLANS["contract"])
            d = r.store.data
            for j, t in enumerate(w.lag):
                np.testing.assert_allclose(d["due"][:t, j], 1.0)
                np.testing.assert_allclose(d["due"][t:, j], d["output"][: len(d["due"]) - t, j])
            self.assertLess(r.error, 1e-5)
            m = summary(r)
            self.assertAlmostEqual(m["reserve_end"], w.cfg.reserve, places=5)
            self.assertGreaterEqual(m["reserve_min"], 0.2 * w.cfg.reserve - 1e-7)
            self.assertLessEqual(m["effort"], 100 + 1e-7)

    def test_o_avaliador_nao_altera_o_comportamento(self):
        cfg = Config(case="supply_cut", horizon=270)
        r = run(world(cfg), PLANS["cibcom30"])
        z = run(world(replace(cfg, need=0.65)), PLANS["cibcom30"])
        np.testing.assert_array_equal(r.store.received, z.store.received)
        np.testing.assert_array_equal(r.store.data["output"], z.store.data["output"])
        self.assertGreater(summary(r)["d20_60"], summary(z)["d20_60"])

    def test_financiamento_capacidade_e_entrada(self):
        r = run(world(Config(case="combined", seed=2001)), PLANS["contract"])
        m = summary(r)
        self.assertGreater(m["firms_replaced"], 0)
        self.assertGreater(m["recap"], 0)
        self.assertGreater(m["transition"], 0)
        self.assertGreater(m["expansion"], 0)
        self.assertGreater(m["interest"], 0)
        self.assertGreater(m["dividends"], 0)
        self.assertGreater(m["wages"], 0)
        self.assertLess(m["cash_error"], 1e-5)
        self.assertTrue(all(x["firm_min"] >= -1e-7 for x in r.months))
        for i, d in enumerate(r.decisions):
            self.assertEqual(d.quantities.shape, (3, 69))
            self.assertLess(d.auction_error, 1e-5)
            self.assertGreaterEqual(d.wage, 0.75 - 1e-8)
            self.assertAlmostEqual(d.unit_cost @ d.output, d.labour * d.wage + d.rents @ d.material, places=5)
            self.assertLessEqual(r.months[i]["work"], 1.0000001)
        self.assertTrue(any(np.ptp(d.quantities, axis=0).max() > 1e-6 for d in r.decisions))
        none = summary(run(world(Config(case="combined", seed=2001, investment=0.0)), PLANS["contract"]))
        self.assertEqual(none["expansion"], 0)

    def test_liquidacao_com_quantidade_pequena(self):
        b = base()
        offers = np.ones(b.n)
        offers[0] = 1e-6
        offers[1] = 0.0
        for cap in (4.0, 8.0, 16.0, 0.0):
            price, actual = spot_prices(np.ones(b.n), offers, b.work, b.epsilon, WORK, b.work, cap)
            self.assertAlmostEqual(actual @ price, WORK, places=5)
            np.testing.assert_allclose(actual, offers, atol=1e-7)
            if cap:
                self.assertLessEqual((price / b.work).max(), cap + 1e-8)

    def test_fronteira_nao_muda_o_passado(self):
        w = world(Config(case="supply_cut", seed=2001, horizon=300))
        for rule in ("cibcom30", "contract", "spot", "guard"):
            r = run(w, PLANS[rule])
            raw = r.store.received.copy()
            v = benchmark(r)
            np.testing.assert_array_equal(r.store.received, raw)
            self.assertEqual(v["fast_disrupted"], 6)
            self.assertLess(v["minimum"], v["stock_only"])
            self.assertLess(v["stock_only"], v["actual"])
            self.assertLess(v["work"], 100.0)
        with self.assertRaises(ValueError):
            benchmark(run(w, PLANS["private"]))

    def test_recuperacao_exige_uma_semana(self):
        self.assertEqual(wait(np.array([1.0, 0.04, 0.04, 0.1] + [0.05] * 7), 1), 3)
        self.assertIsNone(wait(np.ones(12), 3))
        self.assertIsNone(wait(np.zeros(6), 0))

    def test_aleatoriedade_e_grade(self):
        seeds = TRAIN + SEEDS + NEW_SEEDS + DATE_SEEDS + DIAG_SEEDS + ADJUST_SEEDS
        self.assertEqual(len(set(seeds)), len(seeds))
        with self.assertRaises(ValueError):
            select([])
        with self.assertRaises(ValueError):
            Config(case="novo")
        with self.assertRaises(ValueError):
            Policy("cibcom", incomes="cash")

    def test_controle_cruzado_dos_choques(self):
        simple, preferences, physical, all_cases = (
            component_world(k, 6001) for k in ("cut", "demand", "inputs", "joint")
        )
        np.testing.assert_array_equal(simple.tastes, physical.tastes)
        np.testing.assert_array_equal(preferences.tastes, all_cases.tastes)
        np.testing.assert_array_equal(simple.tastes[:180], all_cases.tastes[:180])
        self.assertGreater(simple.months[6].ore, physical.months[6].ore)
        self.assertTrue(np.any(simple.tastes[180:] != preferences.tastes[180:]))
        for w in (simple, preferences, physical, all_cases):
            np.testing.assert_array_equal(w.months[6].yield_, simple.months[6].yield_)

    def test_sobra_sem_retirar_as_encomendas_anteriores(self):
        change = Adjustment(True, False)
        w = world(Config(case="combined", seed=7001, horizon=270))
        run(w, PLANS["cibcom30"], adjustment=change)
        self.assertGreater(max(change.extras), 0)
        self.assertGreaterEqual(min(change.extras), -1e-7)
        np.testing.assert_allclose(
            Adjustment(False, True).speed(np.array([0.0, 30.0, 90.0, 120.0])), (1.0, 1.0, 1 / 3, 1 / 4)
        )
        # Se nenhum prazo excede trinta dias, a variante de velocidade é inócua.
        short = world(replace(w.cfg, lag_scale=0.0))
        for name in ("cibcom30", "contract"):
            initial = run(short, PLANS[name])
            revised = run(short, PLANS[name], adjustment=Adjustment(False, True))
            np.testing.assert_allclose(initial.store.data["output"], revised.store.data["output"], atol=1e-7)

    def test_pares_e_sentido_do_ganho(self):
        def point(v):
            return {"stamp": "same", "service": v, "d20": v}

        a = {1: point(5.0), 2: point(7.0), 3: point(4.0)}
        b = {1: point(3.0), 2: point(7.0), 3: point(5.0)}
        a1, a2 = paired(a, b, ["service", "d20"])
        self.assertAlmostEqual(a1["gain"], 1 / 3)
        self.assertAlmostEqual(a2["gain"], -1 / 3)
        self.assertEqual((a1["better"], a1["tie"], a1["worse"]), (1, 1, 1))
        b[2]["stamp"] = "new"
        with self.assertRaises(ValueError):
            list(paired(a, b, ["d20"]))
        row = dict(seed=1, stamp="same", group="x", rule="a")
        with self.assertRaises(ValueError):
            blocks([row, row], "group", {"x": ([1], ("a",))})
        with self.assertRaises(ValueError):
            blocks([row], "group", {"x": ([1, 2], ("a",))})


class RotasEResposta(unittest.TestCase):
    def test_um_bem_reproduz_o_empate_do_piloto(self):
        q = np.array([[0.4], [1.0]])
        f = np.ones_like(q)
        cover, movement = divert(q, q, f, "cover", 0.30, 0.0, np.ones(1))
        np.testing.assert_allclose(cover, [[0.70], [0.70]])
        self.assertAlmostEqual(movement.sum(), 0.30)
        unit, movement = divert(q, q, f, "unit", 0.30, 0.0, np.ones(1))
        np.testing.assert_allclose(unit, q)
        self.assertAlmostEqual(movement.sum(), 0.0)
        np.testing.assert_allclose(divert(q, q, f, "cover", 0.0, 0.0, np.ones(1))[0], q)

    def test_carga_nao_viaja_duas_vezes(self):
        rng = np.random.default_rng(17)
        for _ in range(200):
            q = rng.uniform(0.01, 1.5, size=(2, 5))
            f = rng.uniform(0.5, 1.0, size=(2, 5))
            cap = rng.uniform(0.01, 0.5)
            loss = rng.uniform(0.01, 0.4)
            w = rng.uniform(0.05, 0.2, 5)
            for mode in ("unit", "cover"):
                net, flow = divert(q, q, f, mode, cap, loss, w)
                self.assertTrue((flow >= 0.0).all() and (flow <= q + 1e-10).all())
                self.assertTrue((flow[0] * flow[1] < 1e-12).all())
                self.assertLessEqual(flow.sum(0) @ w, cap + 1e-8)
                np.testing.assert_allclose(q.sum(0), net.sum(0) + loss * flow.sum(0), atol=1e-9)

    def test_estoque_local_custos_e_exposicao(self):
        w = world(Config(case="supply_cut", horizon=300, seed=2001))
        for mode in ("off", "unit", "cover"):
            r = run(w, PLANS["contract"], (GEOGRAPHIES["loss"], mode))
            out = local_results(r)
            self.assertAlmostEqual(out["d20_60"], 0.75 * out["area_a"] + 0.25 * out["area_b"], places=7)
            self.assertLess(out["cash_error"], 1e-5)
            self.assertLess(out["error"], 1e-5)
            if mode == "off":
                self.assertEqual(out["b_to_a"], 0.0)
                self.assertEqual(out["operation"], 0.0)
            else:
                self.assertGreater(out["b_to_a"], 0.0)
                self.assertGreater(out["travel_loss"], 0.0)
                self.assertAlmostEqual(out["operation"], 0.25)
                self.assertLessEqual((r.store.route.sum(1)).max(), 0.3 + 1e-8)

    def test_so_muda_a_decisao_quando_ha_registro(self):
        w = world(Config(case="supply_cut", horizon=300, seed=4001))
        p = PLANS["cibcom30"]
        today = Episode("a", 0).calendar(w)
        yday = Episode("b", 1).calendar(w)
        baseline = run(w, p)
        neutral = run(w, p, trial=Trial(today, False, False))
        np.testing.assert_array_equal(neutral.store.received, baseline.store.received)
        late = run(w, p, trial=Trial(today, True, True))
        fast = run(w, p, trial=Trial(yday, True, True))
        cautious = run(w, p, trial=Trial(yday, True, True, True))
        np.testing.assert_array_equal(late.store.data["output"][:210], baseline.store.data["output"][:210])
        np.testing.assert_array_equal(late.store.data["choice"][:181], baseline.store.data["choice"][:181])
        mask = np.isin(base().codes, FOOD[:7])
        self.assertGreaterEqual(fast.store.data["output"][180, mask].min(), 0.8 / 0.70 - 1e-7)
        self.assertLess(cautious.store.data["output"][180, mask].mean(), 0.8 / 0.70)
        self.assertEqual(cautious.store.data["choice"][180, mask].sum(), 0.0)
        short = run(w, p, trial=Trial(Episode("c", 1, 1).calendar(w), True, True))
        np.testing.assert_array_equal(fast.store.data["output"][:210], short.store.data["output"][:210])


if __name__ == "__main__":
    unittest.main()
