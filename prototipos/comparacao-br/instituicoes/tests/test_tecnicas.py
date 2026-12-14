import unittest
from dataclasses import replace
import numpy as np
from instituicoes.config import policies
from instituicoes.tecnicas import Lab, Capacity
from duelo.design import base
from convbr.brazil import WORK


class Tecnicas(unittest.TestCase):
    def test_transmissao_aprendizado_e_licenca(self):
        default = policies()
        versions = {}
        for key in ("cibcom", "leilao", "precos"):
            lab = Lab(default[key], 89101)
            y = np.ones((3, 69)) / 3
            for t in range(0, 321, 10):
                bill = lab.review(t, y, False)
                if t < 90:
                    self.assertGreater(bill.research.sum(), 0)
                if t == 90:
                    self.assertGreater(lab.discoveries, 0)
                    self.assertGreater(bill.training.sum(), 0)
                    self.assertEqual(lab.trained.sum(), 0)
                    first = lab.born == 90
                    self.assertEqual(lab.known[:, first].sum(), first.sum() * (3 if key == "cibcom" else 1))
                if t == 120:
                    self.assertEqual(lab.trained[:, first].sum(), first.sum() * (3 if key == "cibcom" else 1))
                    self.assertTrue((lab.costs()[0] < base().work).any())
                if t == 300:
                    payment = lab.pay(y)
                    self.assertAlmostEqual(payment.sum(), 0.0)
                    self.assertEqual((payment > 1.0e-8).sum() > 0, key == "leilao")
                    if key == "leilao":
                        self.assertTrue(lab.trained[:, first].all())
            versions[key] = lab.born.copy()
        np.testing.assert_array_equal(versions["cibcom"], versions["precos"])

    def test_sem_dinheiro_para_adaptar_ou_sem_pesquisa(self):
        p = replace(policies()["cibcom"], research=False)
        lab = Lab(p, 89103)
        for t in range(0, 901, 10):
            bill = lab.review(t, np.ones((3, 69)) / 3, True)
            self.assertEqual(bill.training.sum() + bill.research.sum(), 0)
        self.assertEqual(lab.discoveries, 0)
        lab = Lab(policies()["leilao"], 89104)
        for t in range(0, 121, 10):
            bill = lab.review(t, np.ones((3, 69)) / 3, False, liquid=np.zeros((3, 69)))
        self.assertEqual(lab.trained.sum(), 0)

    def test_investimento_e_fisico_e_tem_prazo(self):
        p = policies()["cibcom"]
        plant = Capacity(p)
        start = plant.installed.copy()
        for day in range(0, 41, 10):
            add = plant.review(day, 2.0 * start, start, np.ones_like(start), np.full_like(start, np.inf))
            self.assertLessEqual(add.sum(), 0.025 * WORK + 1.0e-8)
            if day == 0:
                self.assertTrue((add > 0).any())
                np.testing.assert_allclose(start, plant.installed)
        self.assertGreater(plant.installed.mean(), start.mean())

    def test_toda_descoberta_conta_inclusive_ainda_sem_uso(self):
        p = policies()
        for k in ("cibcom", "leilao", "precos"):
            lab = Lab(p[k], 89102)
            y = np.full((3, 69), 1.0 / 3.0)
            for t in range(0, 461, 10):
                lab.review(t, y, False)
            self.assertGreater(lab.eligible360, 0)
            self.assertEqual(lab.eligible180, 3 * lab.discoveries - 3 * int((lab.born == 450).sum()))
            self.assertLessEqual(lab.used360, lab.eligible360)
            self.assertEqual(lab.used180 == lab.eligible180, k == "cibcom")
            self.assertEqual(lab.used360 == lab.eligible360, k != "precos")
        lab = Lab(p["cibcom"], 89102)
        for t in range(0, 461, 10):
            lab.review(t, 0 * y, False)
        self.assertGreater(lab.eligible360, 0)
        self.assertEqual(lab.used360, 0)
