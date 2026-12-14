import unittest
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from instituicoes import motor
from instituicoes.tecnicas import Capacity
from instituicoes.reposicao import Renew, FirmPolicy, init_renew, extra_tasks
from instituicoes.execucao import execute
from instituicoes.ensaios import Arm
from instituicoes.config import policies
from duelo.design import base


class Replacement(unittest.TestCase):
    def test_custo_reposicao_sem_expansao(self):
        for choice in ("fixa", "piso"):
            capital = Renew(FirmPolicy(replacement=choice))
            a = np.zeros_like(capital.installed)
            for t in range(0, 901, 10):
                bill = capital.review(t, a, a, a, a)
                self.assertAlmostEqual(bill.sum(), 2.3)
                np.testing.assert_allclose(capital.installed, 1.15 / 3)
            self.assertAlmostEqual((capital.installed.sum(0) @ base().work) / 1000, 1.15)

    def test_piso_respeita_teto_e_deixa_expandir(self):
        capital = Renew(FirmPolicy(replacement="piso"))
        a = np.ones_like(capital.installed) * 2
        current = capital.installed.copy()
        for t in range(0, 661, 10):
            bill = capital.review(t, a, a, a, 10000 * a)
            self.assertLessEqual(bill.sum(), 25.000001)
            self.assertGreaterEqual(bill.sum(), 2.2999999)
            self.assertLessEqual(capital.installed.max(), 0.5 + 1e-9)
            self.assertGreaterEqual((capital.installed - current).min(), -1e-9)
        self.assertGreater(capital.installed.mean(), current.mean())

    def test_mesmo_motor_ao_desligar_e_sem_alteracao_global(self):
        picked = {k: "p000" for k in ("cibcom", "leilao", "firmas")}
        tasks = list(extra_tasks(picked))
        self.assertEqual(len(tasks), 1224)
        reference = next(t for t in tasks if t.key == "leilao-livre")
        t = replace(reference, days=300, seed=89103, cases=("supply_cut",))
        actual = execute(replace(t, arm=Arm(policies()["leilao"])))[0]
        with ProcessPoolExecutor(1, initializer=init_renew) as pool:
            check = pool.submit(execute, t).result()[0]
            fixed = pool.submit(
                execute, replace(t, arm=Arm(replace(t.arm.policy, replacement="fixa")))
            ).result()[0][0]
        self.assertEqual(check, actual)
        self.assertAlmostEqual(fixed["capacity"], 1.15)
        self.assertAlmostEqual(fixed["projects"], 0.23)
        self.assertIs(motor.Capacity, Capacity)
