import unittest
from dataclasses import replace
import numpy as np
from duelo.design import world, Config
from instituicoes.config import policies
from instituicoes.motor import run


class Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = world(Config(case="supply_cut", seed=89103, horizon=300))
        cls.p = policies()

    def test_choque_desconhecido_ate_a_troca(self):
        normal = world(replace(self.w.cfg, case="steady"))
        for name in ("cibcom", "firmas", "leilao", "precos"):
            rule = self.p[name]
            a = run(normal, rule, 90, "alimentos", True)
            b = run(self.w, rule, 90, "alimentos", True)
            for k in ("orders", "due", "price", "coverage", "income", "tech", "balance", "delivery", "want"):
                np.testing.assert_array_equal(a.daily[k][:180], b.daily[k][:180], err_msg=k)
            np.testing.assert_array_equal(a.daily["due"][:210], b.daily["due"][:210])
            if name == "cibcom":
                self.assertGreater(abs(b.daily["want"][180] - a.daily["want"][180]).max(), 0)
                self.assertEqual(b.daily["known"][180], 180)
            else:
                np.testing.assert_array_equal(a.daily["orders"][180], b.daily["orders"][180])
                self.assertEqual(b.daily["known"][180], 180 - rule.delay)
                self.assertEqual(b.daily["wage_passive"].sum(), 0.0)

    def test_o_produto_chega_no_prazo_e_receita_nao_e_consumo(self):
        for name, rule in self.p.items():
            r = run(self.w, rule, 85, "pof", True)
            self.assertLess(r.stats["error"], 1e-5)
            self.assertLessEqual(r.daily["hours"].max(), 85.0 + 1.0e-6)
            for j in [2, 17, 51]:
                lag = self.w.lag[j]
                np.testing.assert_allclose(r.daily["due"][lag:, j], r.daily["orders"][:-lag, j])
            z = r.stats
            self.assertAlmostEqual(z["service"], sum(z["group" + str(j)] for j in range(1, 6)) / 5)
            self.assertGreater(z["physical_passive"], 0)
            self.assertLess(z["physical_passive"], 100.0)
            if name == "cibcom":
                self.assertEqual(z["property_share"], 0)
                self.assertEqual(z["gross_passive"], 0)
            else:
                self.assertGreater(z["property_share"], 0)
                self.assertAlmostEqual(z["gross_passive"], rule.passive * z["property_share"])
                self.assertLess(abs(r.daily["balance"][-1] - r.daily["balance"][0]), 1e-5)

    def test_as_decisoes_so_dependem_do_proprio_calendario(self):
        f = run(self.w, self.p["cibcom"], 95, "comum")
        run(self.w, self.p["precos"], 85, "alimentos")
        e = run(self.w, self.p["cibcom"], 95, "comum")
        self.assertEqual(f.stats, e.stats)
        self.assertIsNone(f.daily)

    def test_anoes_hora_e_calendario(self):
        for h in (0, -1, 101, 45, False, float("nan")):
            with self.assertRaises(ValueError):
                run(self.w, self.p["cibcom"], h, "comum")

    def test_patrimonio_transferencias_e_poupanca(self):
        for key in ("cibcom", "leilao", "firmas"):
            p = replace(self.p[key], passive=0.25, buy=0.8)
            out = run(self.w, p, 90, detail=True)
            s = out.stats
            self.assertAlmostEqual(s["physical_passive"] + s["physical_workers"], 100.0)
            self.assertAlmostEqual(s["wallet_days"], s["personal_saving"])
            if key == "cibcom":
                self.assertEqual(s["partial_wealth"], 0.0)
                self.assertEqual(s["equity_end"], 0.0)
            else:
                self.assertAlmostEqual(s["equity_begin"], 25.0)
                self.assertGreaterEqual(s["equity_end"], 0.0)
                self.assertEqual(s["backstop_days"], 0.0)
                self.assertGreaterEqual(s["partial_wealth"], 0.0)
                self.assertLessEqual(s["partial_wealth"], 100.0)
                self.assertTrue(np.all(out.daily["equity"] <= 100.000001))
