"""Não contar dias como amostras, nem esconder um dia ruim entre médias."""

import unittest
from transicao.resultados import decision, contrasts, match, audit
from transicao.blocos import job


def mock(i, bad=0):
    return dict(
        stamp=str(i),
        day1=65.0,
        service20_60=61.0,
        service20=63.0,
        service=88.0,
        labor_per_service=1.1,
        shock20=60.0,
        food_open=4.0,
        d20_60=5.0,
        after=61.0,
        after60=61.0,
        bad60=bad,
        bad240=bad,
        bad_all=7,
        bad_late=6,
        min60=-0.3 if bad else 0.01,
        min240=-0.4 if bad else 0.01,
        minimum_sum=-0.1 if bad else 0.2,
        worst60=-2.0,
        minimum=-3.0,
    )


class Pareamento(unittest.TestCase):
    def setUp(self):
        self.left = {i: mock(i) for i in range(3)}
        self.right = {
            i: dict(
                mock(i),
                day1=63.0,
                service20_60=60.0,
                service20=62.0,
                service=87.0,
                labor_per_service=1.11,
                shock20=59.0,
            )
            for i in self.left
        }

    def test_basta_um_dia_em_uma_sequencia(self):
        x = decision(self.left, self.right)
        self.assertEqual(x["transition"], 1)
        self.assertEqual(x["window"], 1)
        self.assertEqual(x["long_run"], 1)
        self.assertEqual(x["all_daily"], 0)
        self.left[2] = mock(2, 1)
        y = decision(self.left, self.right)
        self.assertEqual(y["transition"], 0)
        self.assertEqual(y["daily60"], 2)
        self.assertEqual(y["daily240"], 2)
        self.assertAlmostEqual(y["worst_day60"], -0.3)
        self.assertEqual(y["safe_sum"], 2)

    def test_alimento_e_producao_tem_vetos_separados(self):
        self.left[2]["food_open"] = 5.0
        x = decision(self.left, self.right)
        self.assertEqual(x["transition"], 0)
        self.assertEqual(x["window"], 1)
        self.left[2]["d20_60"] = 6.0
        self.assertEqual(decision(self.left, self.right)["window"], 0)
        self.assertEqual(decision(self.left, self.right)["long_run"], 0)

    def test_reamostragem_por_sequencia_com_sinais_explicitos(self):
        r = list(contrasts(self.left, self.right, ("day1", "d20_60", "labor_per_service")))
        self.assertEqual(r[0]["n"], 3)
        self.assertAlmostEqual(r[0]["low"], 2.0)
        self.assertAlmostEqual(r[1]["gain"], 0.0)
        self.assertAlmostEqual(r[2]["gain"], 0.01)
        self.left[1]["stamp"] = "diferente"
        with self.assertRaises(ValueError):
            list(contrasts(self.left, self.right, ("day1",)))

    def test_grade_exata_e_ausencia_de_mudanca_fisica(self):
        rows = job(("resistencia", "grave", 90, "comum", 87201)).rows
        k = ("resistencia", "grave", 90, "comum", 0)
        one = [r for r in rows if r["start"] == 0]
        arms = match(k, (87201,), one)
        audit(k, arms)
        for copy in (one[:-1], one + [one[0]]):
            with self.assertRaises(ValueError):
                match(k, (87201,), copy)
        forged = [dict(row, stamp="a") for row in one]
        with self.assertRaises(ValueError):
            match(k, (87201,), forged)
        arms["protegida"][87201]["volume"] += 0.01
        with self.assertRaises(ValueError):
            audit(k, arms)
