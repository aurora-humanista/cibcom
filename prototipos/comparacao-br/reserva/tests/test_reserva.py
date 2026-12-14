"""Ensaios de balanço, exposição e validade. Executar a partir de comparacao-br."""

import unittest
import numpy as np
from duelo import retail
from convbr.shop import Inventory


class Lotes(unittest.TestCase):
    def objetivo(self, *args):
        return retail.reserve_target(*(np.asarray(x, dtype=float) for x in args[:-1]), args[-1])

    def oferta(self, inv, arrival, minimum, goal):
        return retail.free_offer(
            inv,
            np.asarray(arrival, dtype=float),
            np.asarray(minimum, dtype=float),
            np.asarray(goal, dtype=float),
        )

    def test_cobertura_limitada_por_validade_e_prazo(self):
        # Perda de 10% do piso por dia de reposição, no máximo seis dias de piso fresco.
        np.testing.assert_allclose(
            self.objetivo([0.8, 0.8, 0, 0.8, 0.8], [30, 120, 30, 120, 0], [7, 7, 7, 0, 7], 0.1),
            [2.4, 4.8, 0, 9.6, 0],
        )

    def test_estocar_nao_toma_o_piso_de_hoje(self):
        inv = Inventory([0.1, 1.0, 0.2], [7, 0, 7])
        np.testing.assert_allclose(
            self.oferta(inv, [0.4, 0.5, 1.0], [0.8, 0.8, 0], [2.0, 0.2, 0]), [0.0, 0.5, 1.2]
        )

    def test_lote_que_vence_hoje_fica_disponivel(self):
        inv = Inventory([5.0, 0.0, 5.0], [3, 1, 0])
        inv.close(np.zeros(3), np.zeros(3))
        # No dia 1 a sobra do dia -1 vence hoje. O produto sem vencimento pode ficar.
        np.testing.assert_allclose(
            self.oferta(inv, [0.9, 2.0, 0.5], [0.8, 0.8, 0.8], [1.6, 0.0, 3.0]), [4.2, 1.2, 1.7]
        )

    def test_vencimento_amanha_so_pode_cobrir_um_dia(self):
        inv = Inventory([5.0], [3])
        # Amanhã expira o saldo inicial. Desse lote só há uso para 0,8.
        np.testing.assert_allclose(self.oferta(inv, [0.4], [0.8], [1.6]), [3.4])

    def test_fila_de_quatro_lotes(self):
        # A validade permite amanhã 1 do lote inicial e mais 1 do lote do dia 0.
        inv = Inventory([4.0], [5])
        inv.close(np.array([2.0]), np.array([0.0]))
        inv.close(np.array([0.25]), np.array([0.0]))
        np.testing.assert_allclose(self.oferta(inv, [0.25], [1.0], [4.0]), [3.0])

    def test_excedente_sem_reserva_nao_muda(self):
        inv = Inventory([2.0, 2.0], [7, 7])
        np.testing.assert_allclose(self.oferta(inv, [0.4, 0.8], [0.8, 0.0], [0.0, 0.0]), [1.6, 2.8])

    def test_fator_invalido(self):
        for x in (-0.2, 1.2, float("nan")):
            with self.assertRaises(ValueError):
                self.objetivo([0.8], [30], [7], x)


class MaximoUtilizavel(unittest.TestCase):
    def test_estoque_protegido_confere_com_otimizacao_independente(self):
        """Um lote só pode ser reservado para dias em que ainda será válido."""
        from scipy.optimize import linprog

        rng = np.random.default_rng(178)
        for life in (2, 3, 7, 12):
            for step in range(8):
                stock = rng.uniform(0.1, 3.0)
                inv = Inventory([stock], [life])
                lots = [[-1, stock]]
                # Rotaciona a fila circular mais de uma vez e produz baixas parciais.
                t = life * 2 + step
                for day in range(t):
                    inflow = rng.uniform(0.0, 2.5)
                    lots.append([day, inflow])
                    wanted = min(sum(q for _, q in lots), rng.uniform(0, 2.2))
                    inv.close(np.array([inflow]), np.array([wanted]))
                    for lot in lots:
                        sold = min(wanted, lot[1])
                        lot[1] -= sold
                        wanted -= sold
                    lots = [lot for lot in lots if lot[0] + life - 1 > day and lot[1] > 1e-10]
                    self.assertAlmostEqual(inv.stock[0], sum(lot[1] for lot in lots))
                today = rng.uniform(0.1, 1.8)
                lots.append([t, today])
                now = 0.8
                for lot in lots:
                    q = min(lot[1], now)
                    now -= q
                    lot[1] -= q
                pairs = [
                    (j, k) for j, (day, q) in enumerate(lots) for k in range(1, life) if t + k < day + life
                ]
                A = np.zeros((len(lots) + life - 1, len(pairs)))
                for i, (j, k) in enumerate(pairs):
                    A[j, i] = A[len(lots) + k - 1, i] = 1.0
                solv = linprog(
                    -np.ones(len(pairs)),
                    A_ub=A,
                    b_ub=[q for _, q in lots] + [0.8] * (life - 1),
                    method="highs",
                )
                self.assertTrue(solv.success)
                offers = retail.free_offer(inv, np.array([today]), np.array([0.8]), np.array([99.0]))
                self.assertAlmostEqual(sum(q for _, q in lots) - offers[0], -solv.fun, places=7)
