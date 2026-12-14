import unittest
from dataclasses import replace
from pathlib import Path
import tempfile

from instituicoes.ensaios import Arm, Task
from instituicoes.config import policies
from instituicoes.execucao import execute, encode, read_rows, write_rows, simulator_stamp


def trial(key="leilao"):
    return Task("ensaio", key, Arm(policies()[key]), 89106, 90, ("steady", "supply_cut"), 300, True)


class Execution(unittest.TestCase):
    def test_relogios_e_pareamento(self):
        for k in ("cibcom", "leilao", "precos_piso"):
            rows, events, daily = execute(trial(k))
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(events), 1)
            self.assertEqual(len(daily), 300)
            self.assertEqual(rows[0]["seed"], rows[1]["seed"])
            self.assertNotEqual(rows[0]["world"], rows[1]["world"])
            e = events[0]
            self.assertEqual(e["shock"], 180)
            self.assertEqual(e["message"], 180 + policies()[k].delay)
            self.assertGreaterEqual(e["review"], e["message"])
            self.assertGreaterEqual(e["changed"], e["review"])
            self.assertGreaterEqual(e["arrival"], e["changed"] + 30)
            self.assertAlmostEqual(sum(r["service"] for r in daily) / 300, rows[1]["service"])
            self.assertEqual(sum(r["failures"] for r in daily), rows[1]["failures"])

    def test_ordem_independente_e_formato(self):
        a = trial("cibcom")
        rows, _, _ = execute(a)
        b = replace(a, cases=("supply_cut",), audit=False)
        single, events, daily = execute(b)
        self.assertEqual(rows[1], single[0])
        self.assertFalse(events)
        self.assertFalse(daily)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "linhas.csv.gz"
            write_rows(path, rows)
            self.assertEqual(encode(rows), encode(read_rows(path)))
            raw = path.read_bytes()
            write_rows(path, rows)
            self.assertEqual(raw, path.read_bytes())
        self.assertEqual(len(simulator_stamp()), 64)
