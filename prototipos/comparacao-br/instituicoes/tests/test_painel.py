import unittest
import json
from instituicoes.painel import serialize, document, index_means


class HTML(unittest.TestCase):
    def test_documento_independente_e_escape(self):
        obj = {"value": "</script><p>saída</p>"}
        safe = serialize(obj)
        self.assertFalse("<" in safe)
        self.assertEqual(json.loads(safe), obj)
        self.assertNotIn("{{DATA}}", document(obj, True))
        self.assertNotIn("fetch(", document(obj, False))
        self.assertIn('href="dados/medias.csv"', document(obj, True))
        self.assertIn('href="medias.csv"', document(obj, False))
        with self.assertRaises(ValueError):
            serialize({"number": float("nan")})

    def test_medias_selecionadas(self):
        rows = [
            {
                "block": "principal",
                "key": "leilao",
                "case": "media",
                "limit": "90",
                "n": "24",
                "service": "78.95612",
            },
            {
                "block": "custos",
                "key": "l_base",
                "case": "combined",
                "limit": "90",
                "n": "10",
                "service": "72.35",
            },
        ]
        p = index_means(rows)
        self.assertIn("principal/90/media/leilao", p)
        self.assertAlmostEqual(p["principal/90/media/leilao"]["service"], 78.95612)
        with self.assertRaises(ValueError):
            index_means(rows + rows)

    def test_curva_usa_saldos_de_fechamento_e_retiradas_acumuladas(self):
        from instituicoes.painel import history

        rows = [
            dict(
                key="leilao",
                day=t,
                volume=60.0 if t < 30 else 90.0,
                physical_passive=6.0 if t < 30 else 18.0,
                wallet_passive=t + 1,
                wallet_total=100.0,
                partial=55.0 + t / 100.0,
                equity=60.0,
            )
            for t in range(60)
        ]
        series = history(rows)["leilao"]
        self.assertEqual(len(series), 2)
        self.assertEqual(series[0]["stock"], 55.29)
        self.assertEqual(series[1]["deposit"], 60.0)
        self.assertAlmostEqual(series[1]["goods"], 16.0)
        self.assertEqual(series[0]["goods"], 10.0)

    def test_intervalos_de_reposicao_separam_periodos_e_regras(self):
        from instituicoes.painel import renewal_bands

        row = dict(
            case="media",
            block="curto",
            comparison="cibcom vs leilao-fixa",
            metric="service",
            difference="0.07",
            low="-0.03",
            high="0.18",
        )
        result = renewal_bands(
            [
                row,
                dict(row, case="combined"),
                dict(row, metric="end_service"),
                dict(row, comparison="cibcom vs firmas-fixa"),
                dict(row, block="longo_aj", low="0.17", difference="0.32", high="0.46"),
            ]
        )
        self.assertEqual(set(result), {"curto/leilao-fixa", "curto/firmas-fixa", "longo_aj/leilao-fixa"})
        self.assertLess(result["curto/leilao-fixa"]["low"], 0)
        self.assertGreater(result["longo_aj/leilao-fixa"]["low"], 0)
        with self.assertRaises(ValueError):
            renewal_bands([row, row])
