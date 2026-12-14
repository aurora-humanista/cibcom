import unittest
from reserva import blocos


class Blocos(unittest.TestCase):
    def test_mesmo_evento(self):
        b = blocos
        # Teste de desenvolvimento fora das sequências de avaliação.
        r = b.job(("principal", "supply_cut", 95, 81131), sample=True)
        self.assertEqual(len({row["stamp"] for row in r.scores}), 1)
        self.assertEqual(len({row["rule"] for row in r.scores}), len(r.scores))
        self.assertTrue(
            {"proposta", "atual", "leilao_reserva", "voluntario"} <= set(x["rule"] for x in r.scores)
        )
        self.assertTrue(all(x["effort"] <= 95.000001 for x in r.scores))
        self.assertTrue(all(x["seed"] == 81131 for x in r.scores))
        for x in r.scores:
            if x["rule"] not in ("atual", "proposta", "leilao_reserva"):
                continue
            foods = [z for z in r.food if z["rule"] == x["rule"]]
            self.assertEqual(len(foods), 11)
            self.assertAlmostEqual(sum(row["d20_60"] for row in foods) / 11, x["d20_60"])
        self.assertTrue(r.days)
        self.assertTrue(all(x["stock"] + 1.0e-7 >= x["held"] for x in r.days))

    def test_fases_nao_se_misturam(self):
        b = blocos
        self.assertFalse(set(b.SEEDS) & set(b.CLOCK))
        self.assertFalse((set(b.SEEDS) | set(b.CLOCK)) & set(range(81001, 81004)))
        for block in b.BLOCKS:
            self.assertEqual(len(b.tasks(block)), len(set(b.tasks(block))))
        self.assertEqual(len(b.tasks("calendario")), 900)
        self.assertEqual(len(b.tasks("principal")), 720)

    def test_corte_apos_a_revisao_nao_muda_a_remessa_ja_pedida(self):
        b = blocos
        # Mesmo histórico até a véspera. A compensação isolada no dia 210 só chega após o dia 239.
        table = b.job(("calendario", 180, 95, 81191))
        y = {x["rule"]: x for x in table.scores}
        self.assertAlmostEqual(y["loja"]["d20_60"], y["proposta"]["d20_60"])
        self.assertEqual(y["loja"]["start"], 180)
        self.assertFalse(table.food)
        self.assertFalse(table.days)
