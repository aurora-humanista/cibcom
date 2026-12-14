"""Conferir transferências e a repartição de compras em três fornecedores por produto."""

import subprocess
import sys
import unittest
from pathlib import Path
import numpy as np
from duelo.design import Config, world, base
from reserva.ensaio import execute
from transicao.perfis import Households
from transicao.regra import Rule, PROTECTION
from transicao.medida import assess


class Empresas(unittest.TestCase):
    def test_lojas_podem_ser_importadas_antes_de_rodar_o_mercado(self):
        result = subprocess.run(
            [sys.executable, "-B", "-c", "from transicao.firmas import Brands"],
            cwd=Path(__file__).resolve().parents[2],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_caixa_e_compras_iguais_ao_calculo_em_bloco(self):
        w = world(Config(case="combined", seed=87203, horizon=480))
        for key in ("leilao_reserva", "voluntario"):
            a = execute(w, key, 90)
            b = execute(w, key, 90, shop=Households("comum", 0, PROTECTION))
            expected = assess(a, 0, PROTECTION)
            got = b.store.access()
            for col in ("posted", "choice", "stock", "output", "income", "requested"):
                np.testing.assert_allclose(a.store.data[col], b.store.data[col], rtol=1.0e-8, atol=1.0e-8)
            for col in ("parts", "coverage", "volume", "deficit", "moved"):
                np.testing.assert_allclose(getattr(expected, col), getattr(got, col), atol=1.0e-8)
            self.assertAlmostEqual(got.balance, expected.balance, places=6)
            self.assertGreater(got.balance, 0.0)
            self.assertLess(got.error, 1.0e-7)
            np.testing.assert_allclose(
                b.store.paid.sum(1), b.store.vouchers - b.store.scalars["unspent"], atol=1.0e-7
            )
            np.testing.assert_allclose(
                [m["profit"] for m in a.months], [m["profit"] for m in b.months], atol=1.0e-6
            )

    def test_preferencias_afetam_vendas_e_nunca_a_mesada_ja_entregue(self):
        w = world(Config(case="supply_cut", seed=87201, horizon=480))
        for key in ("leilao_reserva", "voluntario"):
            a, b = [
                execute(w, key, 90, shop=Households("alimentos", 0, o))
                for o in (PROTECTION, Rule(0.1, 5.0, 0.35))
            ]
            x = b.store.access()
            self.assertLess(x.error, 1.0e-7)
            self.assertGreater(x.balance, 0.0)
            self.assertGreater(abs(a.store.data["first"] - b.store.data["first"]).max(), 0.0001)
            self.assertLessEqual((b.store.paid - x.parts * b.store.vouchers).max(), 1.0e-7)
            np.testing.assert_allclose(x.parts[360:], np.broadcast_to(w.shares, (120, 5)))
            np.testing.assert_allclose(x.volume.mean(1), b.store.received @ base().work / 10.0)
            for m in b.months:
                self.assertLess(m["cash_error"], 1.0e-5)
                self.assertGreaterEqual(m["redistribution"], 0.0)
            self.assertGreater(b.months[0]["redistribution"], 0.0)
            self.assertAlmostEqual(b.months[-1]["redistribution"], 0.0)
            self.assertAlmostEqual(
                sum(m["redistribution"] for m in b.months), x.moved.sum() * b.store.vouchers, places=6
            )

    def test_contraprova_mesmo_mundo_e_mesma_parcela_fixa(self):
        from transicao.blocos import tasks, job
        from transicao.resultados import match, audit

        self.assertEqual(len(tasks("mercados")), 240)
        k = ("mercados", "combined", 90, "alimentos")
        rows = job((*k, 87201)).rows
        self.assertEqual(len(rows), 11)
        arms = match((*k, 0), (87201,), rows)
        audit((*k, 0), arms)
        self.assertTrue(all(r["start"] == 0 for r in rows))
        for r in rows:
            if r["arm"].endswith("35"):
                self.assertAlmostEqual(r["moved60"], 4.2)
            if r["arm"].startswith(("leilao", "voluntario")):
                self.assertGreater(r["balance"], 0.0)
