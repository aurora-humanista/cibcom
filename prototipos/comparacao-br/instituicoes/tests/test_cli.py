import unittest
import json
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from io import StringIO
from instituicoes.__main__ import main
from instituicoes.execucao import ROOT


class Cli(unittest.TestCase):
    def test_uma_trajetoria_explicita_sem_arquivos(self):
        out = StringIO()
        with redirect_stdout(out):
            main(
                [
                    "--etapa",
                    "exemplo",
                    "--sistema",
                    "precos_piso",
                    "--dias",
                    "300",
                    "--semente",
                    "89103",
                    "--cenario",
                    "supply_cut",
                    "--atraso",
                    "7",
                    "--quota",
                    "0.3",
                    "--acesso",
                    "licenca",
                ]
            )
        obj = json.loads(out.getvalue())
        self.assertEqual(obj["regra"]["channel"], "preco")
        self.assertEqual(obj["regra"]["delay"], 7)
        self.assertEqual(obj["resultado"]["first_message"], 187)
        self.assertAlmostEqual(obj["resultado"]["property_share"] * 0.3, obj["resultado"]["gross_passive"])

    def test_saida_separada_e_protocolo_inalterado(self):
        with self.assertRaises(ValueError):
            main(["--etapa", "medir", "--out", str(ROOT / "dados")])
        with self.assertRaises(ValueError):
            main(["--etapa", "analisar"])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "protocolo.json"
            p.write_text("outro", "utf8")
            with self.assertRaises(ValueError):
                main(["--etapa", "medir", "--out", d])
            self.assertEqual(p.read_text("utf8"), "outro")
