import unittest
from dataclasses import asdict
from itertools import product
from duelo.design import CASES
from instituicoes.ensaios import blocks, protocol, experiments, dimensions, CUTOFF


class Protocol(unittest.TestCase):
    def setUp(self):
        self.blocks = blocks()

    def test_fora_do_piloto_e_mesmos_insumos_para_cada_par(self):
        expected = 0
        for block in self.blocks:
            self.assertGreaterEqual(min(block.seeds), 89201)
            self.assertEqual(len(block.arms), len(set(block.arms)))
            self.assertEqual(len(block.seeds), len(set(block.seeds)))
            expected += len(block.arms) * len(block.cases) * len(block.seeds) * len(block.limits)
        main = self.blocks[0]
        self.assertEqual(main.code, "principal")
        self.assertEqual(set(main.cases), set(CASES))
        self.assertEqual(main.limits, (85, 90, 95, 100))
        self.assertGreaterEqual(len(main.seeds), 20)
        self.assertEqual(protocol()["trajectories"], expected)
        self.assertEqual(sum(len(t.cases) for t in experiments()), expected)
        ids = {(t.code, t.key, case, t.seed, t.limit) for t in experiments() for case in t.cases}
        self.assertEqual(len(ids), expected)
        self.assertIn((main.code, "cibcom", "supply_cut", main.seeds[0], CUTOFF), ids)

    def test_mercados_fortes_e_hipotese_de_preco(self):
        arms = self.blocks[0].arms
        self.assertEqual(
            set(arms),
            {
                "cibcom",
                "leilao",
                "firmas",
                "precos",
                "precos_piso",
                "hibrido",
                "base_c",
                "base_l",
                "base_h",
                "base_f",
            },
        )
        self.assertEqual(arms["hibrido"].policy.channel, "rede")
        self.assertEqual(arms["hibrido"].policy.access, "aberto")
        for key in ("precos", "precos_piso"):
            self.assertEqual(arms[key].policy.channel, "preco")
            self.assertGreater(arms[key].policy.delay, 0)
        self.assertEqual(arms["precos_piso"].policy.procurement, "contrato")
        self.assertEqual(arms["precos"].policy.procurement, "voluntaria")
        for key in ("base_c", "base_l", "base_h", "base_f"):
            self.assertEqual(arms[key].policy.share, "comum")
            self.assertEqual(arms[key].policy.public, 0.35)
        h = asdict(arms["base_h"].policy)
        c = asdict(arms["base_c"].policy)
        self.assertEqual([k for k in c if c[k] != h[k]], ["coordination"])

    def test_fatorial_variou_so_tres_componentes(self):
        arms = next(x.arms for x in self.blocks if x.code == "mecanismos")
        self.assertEqual(len(dimensions()), 8)
        config = []
        for key, (scope, lag, open_) in dimensions().items():
            rule = asdict(arms[key].policy)
            self.assertEqual(rule.pop("channel"), scope)
            self.assertEqual(rule.pop("delay"), lag)
            self.assertEqual(rule.pop("access"), open_)
            config.append(rule)
        self.assertTrue(all(s == config[0] for s in config))
        self.assertEqual(
            set(dimensions().values()),
            set(product(("local", "rede"), (5, 0), ("licenca", "aberto"))),
        )
