import unittest
from instituicoes.ensaios import blocks
from instituicoes.analise import Data, PRIMARY, OTHER
from instituicoes.resultados import contrasts, compare, baskets, greater_half, factor_rows


def table():
    rows = []
    for b in blocks()[:2]:
        for case in b.cases:
            for level in b.limits:
                for seed in b.seeds[:3]:
                    for key, arm in b.arms.items():
                        lead = key in ("base_c", "cibcom")
                        x = dict(
                            block=b.code,
                            case=case,
                            limit=level,
                            seed=seed,
                            key=key,
                            world=case + str(seed),
                            days=900,
                        )
                        x.update(dict.fromkeys(set(PRIMARY + OTHER) - {"hours_search", "net_search"}, 0.0))
                        x.update(
                            service=level - 4 + lead,
                            effort=level,
                            net_hours=level,
                            capacity=1.12,
                            physical_passive=20,
                            partial_wealth=52,
                            wealth_begin=51,
                            equity_begin=25,
                            equity_end=51,
                            group5=88,
                            physical_top=40,
                            tech=1.0,
                        )
                        rows.append(x)
    return Data(rows)


class Summary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = table()

    def test_contrastes_contem_dois_lados(self):
        for b in blocks():
            names = contrasts(b.code)
            self.assertGreater(len(names), 0)
            for name, pair in names.items():
                self.assertTrue(set(pair) <= set(b.arms), name)
                self.assertAlmostEqual(sum(pair.values()), 0.0)

    def test_faixa_conjunta_so_nas_medidas_predefinidas(self):
        r = list(compare(self.data))
        band = [x for x in r if x["joint_low"] != ""]
        self.assertEqual(len(band), 120)
        self.assertTrue(all(x["case"] == "media" for x in band))
        self.assertTrue(all(x["difference"] == 1 for x in band if x["metric"] == "service"))
        self.assertEqual(
            len([x for x in factor_rows(self.data) if x["case"] == "media" and x["metric"] == "service"]), 6
        )

    def test_fronteira_sem_imputar_perdas_e_maioria_na_partida(self):
        f, m = baskets(self.data)
        self.assertEqual(len(f), 6 * 3 * 3 * 10)
        self.assertTrue(all(x["hours_search"] == "" for x in f if x["min_capacity"] == 1.15))
        self.assertTrue(any(x["hours_search"] != "" for x in f if x["min_capacity"] == 1.05))
        self.assertTrue(len(m) > 0)
        self.assertTrue(all(x["gap_service"] == 1 for x in m))
        g = greater_half(self.data)
        a = next(x for x in g if x["key"] == "leilao" and x["metric"] == "partial_wealth")
        self.assertEqual(a["over"], a["n"])
        self.assertEqual(a["crossed"], 0)
        a = next(x for x in g if x["key"] == "leilao" and x["metric"] == "equity_end")
        self.assertEqual(a["crossed"], a["n"])
