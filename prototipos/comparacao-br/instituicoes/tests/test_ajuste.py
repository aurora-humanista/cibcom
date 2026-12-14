import unittest
from dataclasses import asdict
from instituicoes.ajuste import design, choices, pick, systems, plans, rank


class Search(unittest.TestCase):
    def test_orcamento_e_sementes(self):
        spec = design()
        self.assertFalse(set(spec["train"]) & set(spec["test"]))
        self.assertEqual(set(systems()), {"cibcom", "leilao", "firmas"})
        self.assertEqual(len(list(plans())), 1152)
        self.assertEqual(len(list(plans({k: "p000" for k in systems()}))), 768)
        for _, p in systems().items():
            trial = choices(p)
            self.assertEqual(len(set(trial.values())), 12)
            self.assertIn(p, trial.values())
            self.assertEqual(asdict(trial["p000"]), asdict(p))

    def test_concorrente_nao_define_escolha(self):
        def row(key, score, loss):
            return dict(
                system="x",
                code=key,
                service=score,
                d20_60=loss,
                capacity=1.07,
                treasury_days=0.0,
                service20=score,
                full_cost=1.01,
            )

        top = row("a", 96.0, 20.0)
        ok = row("b", 92.0, 1.0)
        low = row("c", 88.0, 1.0)
        self.assertEqual(pick([top, ok, low])["code"], "b")
        self.assertEqual(pick([top])["code"], "a")
        self.assertFalse(rank(top)[0])
        self.assertTrue(rank(ok)[0])
        self.assertFalse(rank(dict(ok, treasury_days=-0.1))[0])
        self.assertEqual(pick([ok, dict(ok, code="a")])["code"], "a")
        with self.assertRaises(ValueError):
            pick([ok, dict(top, system="rival")])
