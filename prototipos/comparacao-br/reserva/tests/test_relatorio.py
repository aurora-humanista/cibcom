"""Conferir a publicação local, mantendo os recortes e os sinais legíveis."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from reserva import conferir, painel
from reserva.__main__ import arguments


class Relatorio(unittest.TestCase):
    def test_rodar_sem_opcoes_nao_substitui_resultados(self):
        a = arguments([])
        self.assertEqual(a.etapa, "conferir")
        self.assertEqual(a.out, conferir.HERE)
        b = arguments(["--etapa", "tudo", "--jobs", "3", "--out", "nova"])
        self.assertEqual(b.jobs, 3)
        self.assertEqual(b.out, Path("nova"))

    def test_painel_offline_tem_resumo_de_todos_os_blocos(self):
        root = conferir.HERE
        if not all((root / name).is_file() for name in conferir.CSV):
            self.skipTest("Gere os blocos para conferir o relatório completo.")
        data = painel.payload(root)
        self.assertEqual(len(data["cases"]), 8)
        self.assertEqual(len(data["timing"]), 30)
        self.assertEqual(len(data["windows"]), 24)
        self.assertEqual(len(data["hours"]), 24)
        self.assertEqual(len(data["watch"]), 2)
        self.assertEqual(len(data["scores"]), 24)
        self.assertEqual(len(data["rows"]), 236)
        self.assertEqual(len(data["goods"]), 11)
        self.assertEqual({x["cap"] for x in data["scores"]}, {90, 95, 100})
        self.assertTrue(all(x["n"] == 30 for x in data["rows"]))
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "painel.html"
            painel.build(root, file)
            html = file.read_text("utf-8")
            self.assertIn(conferir.identifier(root), html)
            for item in ("{{", "<script src", "https://", "http://", "NaN", "Infinity"):
                self.assertNotIn(item, html)
            self.assertIn("Cibcom", html)
            self.assertIn("primeiro quinto", html)

    def test_pasta_alternativa_pode_abrir_links_e_nao_sobrescreve_notas(self):
        from reserva.__main__ import include_notes

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("Anotação local", encoding="utf-8")
            include_notes(root)
            self.assertEqual((root / "README.md").read_text("utf-8"), "Anotação local")
            for f in ("PROTOCOLO.md", "conferir.py"):
                self.assertEqual((conferir.HERE / f).read_bytes(), (root / f).read_bytes())
