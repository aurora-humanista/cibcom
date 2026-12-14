import unittest
import tempfile
from pathlib import Path
from instituicoes.ensaios import Task, Arm
from instituicoes.execucao import execute
from instituicoes.config import policies
from instituicoes.conferir import validate_row, check_trace, check_numbers, digest, require_complete


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = policies()["leilao"]
        cls.task = Task("principal", "leilao", Arm(cls.p), 89102, 90, ("steady", "supply_cut"), 300, True)
        cls.rows, cls.clock, cls.daily = execute(cls.task)

    def test_fraude_na_conta_financeira_ou_fisica(self):
        x = self.rows[1]
        validate_row(x, self.p)
        for field in (
            "gross_passive",
            "volume",
            "service",
            "personal_saving",
            "tech",
            "interest",
            "effort",
            "treasury_days",
            "property",
            "group3",
            "physical20",
        ):
            value = 102.0 if field == "physical20" else x[field] + 0.1
            with self.assertRaises(ValueError, msg=field):
                validate_row(dict(x, **{field: value}), self.p)
        with self.assertRaises(ValueError):
            validate_row(dict(x, service=float("nan")), self.p)

    def test_relogio_diario(self):
        check_trace(self.rows[1], self.clock[0], self.daily, self.p)
        spoiled = self.daily[:]
        spoiled[200] = dict(spoiled[200], known=201)
        with self.assertRaises(ValueError):
            check_trace(self.rows[1], self.clock[0], spoiled, self.p)
        with self.assertRaises(ValueError):
            check_trace(self.rows[1], dict(self.clock[0], arrival=180), self.daily, self.p)

    def test_numero_chaves_cobertura_e_arquivos(self):
        check_numbers(self.rows, self.rows, "controle")
        with self.assertRaises(ValueError):
            check_numbers(self.rows, self.rows[:1], "controle")
        with self.assertRaises(ValueError):
            check_numbers(self.rows, [self.rows[0], dict(self.rows[1], service=1.0)], "controle")
        with self.assertRaises(ValueError):
            require_complete(self.rows)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.txt"
            p.write_bytes(b"a\r\n")
            old = digest(p)
            p.write_bytes(b"b\r\n")
            self.assertNotEqual(old, digest(p))
