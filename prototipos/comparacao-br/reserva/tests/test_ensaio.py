"""Proteção e avaliação em períodos iguais, sem informação futura."""

import unittest
from reserva import ensaio

from duelo.design import Config, world, base
from duelo.metrics import summary
from duelo.response import Episode
import numpy as np


class Ensaio(unittest.TestCase):
    def test_sem_antecipacao_e_alerta_so_na_revisao(self):
        # O dia 179 antecede a revisão. Um corte no próprio dia 180 ainda não é conhecido.
        e = ensaio
        w = world(Config(case="steady", seed=81080, horizon=300))
        early = e.execute(w, "proposta", 95, episode=Episode("cedo", before=1))
        late = e.execute(w, "proposta", 95, episode=Episode("tarde", before=0))
        calm = e.execute(w, "proposta", 95)
        j = base().codes.index("10911")
        for label in ("served", "arrivals", "stock", "held", "choice", "posted"):
            np.testing.assert_allclose(early.store.data[label][:179], late.store.data[label][:179])
        self.assertAlmostEqual(late.store.data["output"][180, j], calm.store.data["output"][180, j])
        self.assertGreaterEqual(early.store.data["output"][180, j], 0.8 / 0.70 - 1e-7)
        np.testing.assert_allclose(early.store.data["due"][:210], late.store.data["due"][:210], atol=1e-7)
        self.assertGreaterEqual(late.store.data["output"][210, j], 0.8 / 0.70 - 1e-7)

    def test_custo_dentro_do_teto_e_no_numerador(self):
        e = ensaio
        w = world(Config(case="combined", seed=81081))
        for label in ("proposta", "leilao_reserva"):
            with_fee = e.execute(w, label, 95, fee=5)
            raw = e.execute(w, label, 94.5)
            a = e.metrics(with_fee, 180)
            b = e.metrics(raw, 180)
            self.assertAlmostEqual(a["effort"] - b["effort"], 0.5)
            self.assertAlmostEqual(a["service"], b["service"])
            self.assertAlmostEqual(a["labor_per_service"] - b["labor_per_service"], 0.5 / b["service"])
            self.assertLessEqual(a["effort"], 95.00001)
            self.assertTrue(all(abs(m["admin"] - 0.005) < 1e-9 for m in with_fee.months))

    def test_reconstrucao_de_grupos_e_periodos(self):
        e = ensaio
        w = world(Config(case="supply_cut", seed=81080))
        for key in ("atual", "saldo", "proposta", "leilao_reserva", "voluntario"):
            r = e.execute(w, key, 95)
            s = r.store
            a = e.metrics(r, 180)
            m = summary(r)
            self.assertAlmostEqual(a["service"], m["service_full"])
            self.assertAlmostEqual(a["labor_per_service"], m["labor_per_service"])
            self.assertAlmostEqual(a["d20_60"], m["d20_60"])
            self.assertAlmostEqual(a["service20"], 100 * s.scored["service20"].mean())
            self.assertAlmostEqual(a["service20_60"], 100 * s.scored["service20"][180:240].mean())
            self.assertAlmostEqual(a["service"], np.mean([a[f"group{i}"] for i in range(1, 6)]))
            self.assertGreaterEqual(a["first_deficit"], 0)
            self.assertLessEqual(a["first_deficit"], 60)
            self.assertLess(a["error"], 1e-5)

    def test_invalido_nao_vira_um_caso_normal(self):
        e = ensaio
        w = world(Config(case="steady", seed=81080))
        for kw in (dict(fee=-1), dict(fee=950), dict(fee=np.nan)):
            with self.assertRaises(ValueError):
                e.execute(w, "proposta", 95, **kw)
        with self.assertRaises(ValueError):
            e.execute(w, "voluntario", 95, episode=Episode("outro", before=1))

    def test_mais_que_um_choque_nao_muda_estado_antes_da_noticia(self):
        e = ensaio
        w = world(Config(case="steady", seed=81080, horizon=300))
        for rule in ("proposta", "leilao_reserva"):
            a, b = [e.execute(w, rule, 95, episode=Episode("prazo", before=9, duration=x)) for x in (4, 90)]
            for f in ("stock", "held", "output", "posted", "arrivals", "income"):
                np.testing.assert_allclose(a.store.data[f][:175], b.store.data[f][:175])
