"""Contas mensais de empresas, famílias e instalações. Nada é investido fora dos limites."""

from dataclasses import dataclass
import numpy as np

from convbr.brazil import WORK, FLOW
from .design import base, N_FIRMS, MONTH
from .market import CREDIT_RATE

OWNERS = np.array([0.025, 0.05, 0.10, 0.225, 0.60])
CAP_DAYS = 30.0  # custo real para ampliar em uma unidade/dia
ENTRY_DAYS = 1.0
OPENING_DAYS = 45.0


@dataclass(frozen=True)
class Investment:
    add: np.ndarray
    work: float
    material: np.ndarray
    bills: np.ndarray
    count: int
    transition: float


class Plants:
    def __init__(self, w, p):
        b = base()
        self.p = p
        self.w = w
        self.capacity = np.full((N_FIRMS, b.n), w.cfg.installed / N_FIRMS)
        self.opening = np.tile(b.work * OPENING_DAYS / N_FIRMS, (N_FIRMS, 1))
        self.cash = self.opening.copy()
        self.bank_start = 365 * WORK
        self.households = self.bank_start * w.shares
        self.initial = self.households.sum() + self.cash.sum()
        self.transition = np.zeros_like(self.cash)
        self.rate = w.shares.copy()
        self.sales_share = np.full_like(self.capacity, 1.0 / N_FIRMS)
        self.margin = np.zeros_like(self.capacity)
        self.last_output = np.ones_like(self.cash) / N_FIRMS
        self.replacements = 0
        self.fin_error = 0.0

    def available(self, physical):
        total = self.capacity.sum(0)
        return self.capacity * np.minimum(1.0, physical / total)

    def projects(self, signals, physical):
        b = base()
        if signals is None:
            return Investment(
                np.zeros_like(self.capacity), 0.0, np.zeros(2), np.zeros_like(self.capacity), 0, 0.0
            )
        # O fechamento de uma empresa custa trabalho de transição do operador seguinte.
        setup = self.transition * ENTRY_DAYS / N_FIRMS
        open_cost = float((setup * b.work).sum())
        gap = np.maximum(0, 1.5 / N_FIRMS - self.capacity)
        tight = (self.last_output >= 0.94 * self.capacity) & (physical >= self.capacity.sum(0) - 1e-8)
        if self.p.market:
            # A disposição de ampliar capacidade vem das margens de vendas já liquidadas.
            # Aprovar se 360 dias de margem esperada pagam a ampliação em trabalho.
            rate = self.margin
            factor = np.maximum(0.0, rate - CAP_DAYS / 360)
            proposed = np.minimum(gap, 0.08 * factor)
            proposed = np.minimum(proposed, np.maximum(0, self.cash * 0.25) / (CAP_DAYS * b.work))
        else:
            # Prioridade ao excesso de procura observado nas instalações que já operam no limite.
            pressure = np.maximum(signals.price / b.work - 1.0, signals.requests / self.capacity.sum(0) - 1.0)
            proposed = np.minimum(gap, 0.08 * np.maximum(0.0, pressure - CAP_DAYS / 360))
        proposed = np.where(tight & (self.transition == 0), proposed, 0.0)
        # Limite comum para investimento físico, separado da troca de operador.
        resources = np.r_[b.work @ proposed.sum(0), b.inputs @ proposed.sum(0)] * (CAP_DAYS / MONTH)
        budget = self.w.cfg.investment * np.array([WORK, FLOW, FLOW])
        scale = min(1.0, np.min(budget / np.maximum(resources, 1e-14)))
        add = scale * proposed
        cost = (add * CAP_DAYS + setup) * b.work
        labour = float(cost.sum() / MONTH)
        return Investment(
            add, labour, resources[1:] * scale, cost, int((add > 1e-10).sum()), open_cost / MONTH
        )

    def settle(self, plan, investment, mature, mature_cost, sales, public, spent, local_cost=0.0):
        """Os compradores adiantam o custo da fabricação e recebem a amortização no vencimento.

        O estoque comercial é compartilhado por produto. O contrato das lojas distribui
        vendas pela participação das remessas vencidas, com risco compartilhado no setor.
        """
        b = base()
        self.last_output = plan.quantities.copy()
        self.capacity += investment.add
        self.transition.fill(0.0)
        if not self.p.market:
            return dict(
                wages=0.0,
                rents=0.0,
                sales=0.0,
                dividends=0.0,
                interest=0.0,
                recap=0.0,
                profit=0.0,
                failure=0,
                loss_making=0,
                loans=0.0,
                cash_error=0.0,
                transfer=0.0,
                finance_net=0.0,
                household_draw=0.0,
                firm_min=0.0,
            )
        # Uma loja ainda pode vender estoque sem receber um lote novo.
        # Preservar nesse caso a última divisão contratada das vendas do setor.
        incoming = mature.sum(0)
        np.divide(mature, incoming, out=self.sales_share, where=incoming > 0)
        revenue = self.sales_share * sales
        cost = mature_cost * MONTH
        wages = plan.wage * plan.labour * MONTH
        rents = plan.rents @ plan.material * MONTH
        issued = wages + rents
        financing = cost * CREDIT_RATE * (self.w.lag / MONTH)
        surplus = revenue - cost - financing
        self.margin = 0.6 * self.margin + 0.4 * surplus / np.maximum(cost, 1e-12)
        self.cash += surplus - investment.bills
        div = np.maximum(0.0, self.cash - self.opening)
        self.cash -= div
        # Liquidação de uma operadora insolvente. Um entrante assume a instalação,
        # as encomendas em trânsito e as dívidas. Só a propriedade muda.
        failure = self.cash < -1e-8
        recap = np.where(failure, self.opening - self.cash, 0.0)
        self.cash += recap
        self.margin[failure] = 0.0
        self.transition[failure] = 1.0
        self.replacements += int(failure.sum())
        shares = self.w.shares
        property_income = rents + financing.sum() + div.sum()
        payroll = local_cost * MONTH * plan.wage
        income = (wages + investment.bills.sum() + payroll) * shares + property_income * OWNERS
        # Superávits, depósitos e adiantamentos têm contraparte explícita.
        netloans = issued - cost.sum()
        before = income - (recap.sum() + netloans) * OWNERS - (public + payroll) * shares
        if self.p.incomes == "cash":
            next_share = income / max(income.sum(), 1e-10)
            distributed = before
        else:
            next_share = shares if self.p.incomes == "matched" else np.full(5, 0.2)
            distributed = before.sum() * next_share
        self.households += distributed - spent
        err = max(
            abs((self.cash.sum() + self.households.sum()) - self.initial),
            abs(issued - MONTH * (plan.output @ plan.unit_cost)),
            abs(public + spent.sum() - revenue.sum()),
            abs(distributed.sum() - before.sum()),
        )
        self.fin_error = max(self.fin_error, err)
        if err > 1e-4 or not np.isfinite(err) or self.households.min() < -1e-6:
            raise ArithmeticError(f"Balanço financeiro inconsistente: {err}, caixa {self.households.min()}")
        self.rate = next_share.copy()
        return dict(
            wages=wages + payroll,
            rents=rents,
            sales=revenue.sum(),
            dividends=div.sum(),
            interest=financing.sum(),
            recap=recap.sum(),
            profit=surplus.sum(),
            failure=int(failure.sum()),
            loss_making=int((surplus < -1e-8).sum()),
            loans=issued,
            cash_error=err,
            transfer=0.5 * np.abs(distributed - before).sum(),
            finance_net=netloans,
            household_draw=float(np.max((self.bank_start * shares - self.households) / (WORK * shares))),
            firm_min=float((self.cash / (b.work[None, :] / N_FIRMS)).min()),
        )
