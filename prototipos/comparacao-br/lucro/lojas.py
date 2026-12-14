"""Estoques e recebimentos individuais. O comprador público pode voltar de mãos vazias."""

from dataclasses import dataclass
import numpy as np

import ambiente  # noqa: F401
from duelo.design import N_FIRMS, base
from duelo.retail import Trace, orders
from convbr.brazil import WORK
from convbr.shop import Inventory
from produtor import shares


def distribute(budget, weights, capacity):
    """A próxima escolha do cliente após uma ruptura é outra marca do mesmo produto."""
    balance = budget.copy()
    cap = np.maximum(capacity, 0.0)
    used = np.zeros_like(cap)
    for _ in range(len(cap)):
        active = np.where(cap > 1e-12, weights, 0.0)
        part = balance / np.maximum(active.sum(0), 1e-30)
        now = np.minimum(cap, active * part)
        used += now
        cap -= now
        balance = np.maximum(0.0, balance - now.sum(0))
        if not np.any((balance > 1.0e-10) & (cap.sum(0) > 1.0e-10)):
            break
    return used


def paid_orders(first, prices, weights, index, available, groups):
    """O orçamento limita todas as tentativas de troca, inclusive entre substitutos."""
    budget = first * index
    capacity = available * prices
    initial = distribute(budget, weights, capacity)
    missing = np.maximum(0, budget - initial.sum(0))
    remaining = np.maximum(0, capacity - initial)
    switched = np.zeros_like(initial)
    for group in groups:
        released = missing[group].sum()
        if released <= 1e-10:
            continue
        value = remaining[:, group].sum()
        if value > 0:
            switched[:, group] = remaining[:, group] * min(1.0, 0.5 * released / value)
    return initial, switched


@dataclass
class Sales:
    receipts: np.ndarray
    purchased: np.ndarray
    paid: float
    public: float
    public_units: np.ndarray
    waste: np.ndarray


class Sellers(Trace):
    def __init__(self, w, p, refund=False):
        super().__init__(w, p)
        self.refund = refund
        self.budgets = np.zeros(w.cfg.horizon)
        b = base()
        self.stocks = Inventory(np.tile(b.safety / N_FIRMS, N_FIRMS), np.tile(b.shelf, N_FIRMS))
        self.max_error = 0.0

    @property
    def on_hand(self):
        return self.stocks.stock.reshape(N_FIRMS, -1)

    def quote(self, prices, eta):
        self.prices = prices
        self.fractions = shares(prices, eta)
        self.post = (prices * self.fractions).sum(0)
        self.weight = self.fractions * prices / self.post

    def checkout(self, t, level, budget, available, procurement):
        b = base()
        wanted = orders(level, self.post / b.work, b.work, b.epsilon, budget, self.world.cfg.bid_limit)
        first, additional = paid_orders(wanted, self.prices, self.weight, self.post, available, self.groups)
        return wanted, first, additional

    def day(self, t, dispatch, arrivals, accepted):
        """A venda pública não excede a oferta voluntária. Apenas mercadoria presente é paga."""
        b = base()
        d = self.data
        q = self.scalars
        price = self.prices
        stock = self.on_hand
        held = stock + arrivals
        procurement = np.minimum(held, accepted)
        available = np.maximum(0.0, held - procurement)
        public_value = procurement * b.work
        # Na variante de devolução, o saldo não entregue fica disponível
        # para as famílias. A parcela ainda procurada também volta à loja.
        reserved = procurement.sum(0) if self.refund else self.floor
        budget = WORK - public_value.sum() if self.refund else self.vouchers
        self.budgets[t] = budget
        level = (1 - reserved) * self.world.tastes[t]
        wanted, first, additional = self.checkout(t, level, budget, available, procurement)
        chosen = first + additional
        free = chosen / price
        delivered = free + procurement
        waste = self.stocks.close(arrivals.ravel(), delivered.ravel()).reshape(N_FIRMS, -1)
        income = chosen + public_value
        self.inv.stock = self.on_hand.sum(0)
        d["served"][t] = procurement.sum(0)
        d["choice"][t] = free.sum(0)
        d["posted"][t] = self.post
        d["first"][t] = wanted
        d["income"][t] = income.sum(0)
        d["arrivals"][t] = arrivals.sum(0)
        d["due"][t] = dispatch.sum(0)
        d["lost"][t] = d["due"][t] - d["arrivals"][t]
        d["spoiled"][t] = waste.sum(0)
        d["stock"][t] = self.inv.stock
        # Os comerciantes veem as vendas e o tempo em exposição, não os gostos ocultos.
        # Converter o valor das primeiras compras para unidades ao preço médio anunciado.
        exposed_units = first.sum(0) / self.post
        portion = np.divide(exposed_units, wanted, out=np.zeros_like(wanted), where=wanted > 1.0e-10)
        time_open = np.minimum(1.0, np.ceil(np.maximum(0.0, portion) * 24.0) / 24.0)
        d["seen"][t] = time_open > 0.0
        d["requested"][t] = np.divide(
            exposed_units, time_open, out=np.zeros_like(wanted), where=time_open > 0
        )
        q["food_bill"][t] = public_value.sum()
        q["unused_contract"][t] = self.commitment - public_value.sum()
        q["unspent"][t] = max(0.0, budget - chosen.sum())
        q["switched"][t] = additional.sum()
        q["first_gap"][t] = np.maximum(0, wanted - exposed_units) @ b.work
        q["budget_error"][t] = abs(
            WORK - income.sum() - (0.0 if self.refund else q["unused_contract"][t]) - q["unspent"][t]
        )
        q["inventory_error"][t] = np.max(abs(held - delivered - waste - self.on_hand))
        for i, share in enumerate(self.shares, 1):
            q[f"shares_{i}"][t] = share
        self.max_error = max(
            self.max_error,
            float(q["inventory_error"][t]),
            float(q["budget_error"][t]),
            float(-q["unused_contract"][t]),
            float((delivered - held).max()),
        )
        return Sales(income, delivered, chosen.sum(), public_value.sum(), procurement, waste)
