"""O painel offline precisa usar as mesmas médias e realmente expor os limites."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import json
import re
from transicao import painel, conferir


class Painel(unittest.TestCase):
    def test_escapar_html_e_decimais_sem_esconder_sinal(self):
        src = painel.script_data({"nome": "</script><script>", "x": -0.0003})
        self.assertNotIn("</script>", src)
        self.assertEqual(json.loads(src)["nome"], "</script><script>")
        self.assertEqual(json.loads(src)["x"], -0.0003)

    @unittest.skipUnless(
        (conferir.HERE / "SHA256SUMS").exists(), "Gere os dados antes de validar o painel final."
    )
    def test_cada_selecao_tem_dados_e_a_mesma_pagina_reproduz(self):
        model = painel.model(conferir.HERE)
        self.assertEqual(len(model["main"]), 48)
        for key, item in model["main"].items():
            self.assertEqual(len(item["daily"]["atual"]), 900)
            self.assertEqual(set(item["daily"]), set(painel.SERIES))
            self.assertEqual(item["checks"]["n"], 30)
            self.assertEqual(item["stats"]["atual"]["n"], 30)
            self.assertEqual(len(item["ci"]["service20_60"]), 2)
            for a in ("atual", "reserva", "protegida", "continua"):
                points = item["daily"][a]
                self.assertAlmostEqual(
                    sum(points) / len(points) / 1000.0, item["stats"][a]["service20"], delta=0.00051
                )
        self.assertEqual(len(model["cases"]), 8)
        self.assertEqual(set(model["contest"]), set(model["cases"]))
        for c in model["contest"].values():
            self.assertEqual(len(c), 11)
            for a in ("plano35", "leilao35", "voluntario35"):
                self.assertAlmostEqual(c[a]["moved60"], 4.2)
                self.assertEqual(c[a]["n"], 30)
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "painel.html"
            painel.build(conferir.HERE, target)
            source = target.read_text("utf8")
            self.assertEqual(target.read_bytes(), (conferir.HERE / "painel.html").read_bytes())
            self.assertIn(conferir.identifier(conferir.HERE), source)
            self.assertNotRegex(source, r"(?:href|src)=['\"](?:https?:|//|[A-Za-z]:)")
            self.assertNotRegex(source, r"\{\{[A-Z]+\}\}")
            self.assertEqual(
                json.loads(
                    re.search(r'<script type="application/json" id="dados">(.+?)</script>', source)[1]
                ),
                model,
            )
