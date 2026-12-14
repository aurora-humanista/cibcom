"""Validação independente sem depender de NumPy para ler os resultados."""

from pathlib import Path
import tempfile
import unittest
from transicao import conferir as check
from transicao.__main__ import arguments
from transicao.blocos import groups, labels
from transicao.resultados import METRICS, PAIRS


class Integridade(unittest.TestCase):
    def test_comando_padrao_nao_refaz_o_estudo(self):
        a = arguments([])
        self.assertEqual(a.etapa, "conferir")
        self.assertEqual(a.out, check.HERE)
        self.assertEqual(arguments(["--etapa", "principal", "--jobs", "3"]).jobs, 3)

    def test_tamanho_esperado_das_tabelas(self):
        totals = {b: 0 for b in check.BLOCKS}
        cells = means = pairs = 0
        for (block, _, cap, _, start), seeds in groups():
            keys = labels(block, cap, start)
            totals[block] += len(keys) * len(seeds)
            means += len(keys)
            cells += 1
            pairs += sum(a in keys and b in keys for a, b in PAIRS) * len(METRICS)
        self.assertEqual(check.BLOCKS, totals)
        self.assertEqual(check.SUMMARY, dict(dias=48 * 900, medias=means, pares=pairs, decisao=means - cells))

    def test_uma_mudanca_em_qualquer_entrega_quebra_a_assinatura(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in check.FILES:
                f = root / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b"ok")
            check.sign(root)
            check.verify(root)
            for name in check.FILES:
                f = root / name
                f.write_bytes(b"ok?")
                with self.assertRaises(ValueError):
                    check.verify(root)
                f.write_bytes(b"ok")

    def test_dias_fora_de_ordem_e_verba_fora_do_prazo(self):
        day = dict(
            day=0,
            case="steady",
            cap=90,
            start=180,
            atual=64,
            reserva=64,
            protegida=64,
            continua=64,
            food_atual=0,
            food_protegida=0,
            share1=12,
            moved=0,
            fraction=0,
        )
        check.check_day(day, 0)
        for change in [dict(day=1), dict(moved=1.2, fraction=10.0, share1=12.8), dict(protegida=67.0)]:
            with self.assertRaises(ValueError):
                check.check_day({**day, **change}, 0)
        day.update(day=200, moved=1.8, fraction=15.0, share1=13.2)
        check.check_day(day, 200)
        day.update(day=540)
        with self.assertRaises(ValueError):
            check.check_day(day, 540)
