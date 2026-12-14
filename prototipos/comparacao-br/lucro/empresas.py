"""Caixa por firma e retorno monetário da capacidade. Sem recapitalização automática."""

from dataclasses import dataclass
import numpy as np

import ambiente  # noqa: F401
from duelo.design import N_FIRMS, MONTH, base
from duelo.firms import OWNERS, CAP_DAYS
from convbr.brazil import WORK, FLOW
from produtor import technology


@dataclass
class Expansion:
    amount: np.ndarray
    cost: np.ndarray
    use: np.ndarray
    gain: np.ndarray


def expand(menu, tech, factors, capacity, physical, cash, arrival, carry, finance, limit):
    """Uma fábrica só amplia se o lucro incremental em 360 dias pagar a obra."""
    b = base()
    room = np.maximum(0, 1.5 / N_FIRMS - capacity)
    current = np.minimum(physical[None, :] / N_FIRMS, capacity)
    costs = technology(tech, factors)
    build = factors[0] * b.work + factors[1:] @ b.inputs
    unit = costs.unit * finance
    old = menu.choose(unit, np.minimum(current, cash / (MONTH * unit)), arrival, carry)
    # Projetos de no máximo 0,025 unidade diária por fornecedor, por revisão.
    delta = np.minimum(room, np.minimum(0.025, 0.25 * cash / (CAP_DAYS * build)))

    def value(increase):
        project_cost = increase * build * CAP_DAYS
        upper = np.minimum(physical[None, :] / N_FIRMS, capacity + increase)
        financed = np.minimum(upper, (cash - project_cost) / (MONTH * unit))
        new = menu.choose(unit, financed, arrival, carry)
        return 360 * (new.gross_profit - old.gross_profit) - project_cost

    delta = np.where(value(delta) > 1.0e-9, delta, 0.0)
    needs = np.r_[b.work @ delta.sum(0), b.inputs @ delta.sum(0)] * CAP_DAYS / MONTH
    budget = limit * np.array([WORK, FLOW, FLOW])
    delta *= min(1.0, float(np.min(budget / np.maximum(needs, 1e-12))))
    gains = value(delta)
    add = np.where(gains > 1e-9, delta, 0.0)
    use = np.r_[b.work @ add.sum(0), b.inputs @ add.sum(0)] * CAP_DAYS / MONTH
    return Expansion(add, add * build * CAP_DAYS, use, np.where(add > 0, gains, 0.0))


class Books:
    """Pagamentos de trabalho, insumos, custo financeiro e dividendos têm contraparte."""

    def __init__(self, w, incomes, cash_days):
        b = base()
        self.opening = (cash_days + w.lag) * b.work[None, :] * np.ones((N_FIRMS, 1)) / N_FIRMS
        self.cash = self.opening.copy()
        self.shares = w.shares.copy()
        self.incomes = incomes
        self.households = 365.0 * WORK * w.shares.copy()
        self.initial = self.households.sum() + self.cash.sum()
        self.max_error = 0.0

    def settle(self, sale, financed, investment, built_at, paid, public, shares, maturing_cost):
        p = financed
        flow = p.plan.quantity
        principal = flow * p.costs.unit * MONTH
        charge = flow * (p.cost_financed - p.costs.unit) * MONTH
        payments = principal + charge + investment.cost
        opening = self.cash.copy()
        if np.any(payments > opening + 1e-6):
            raise ArithmeticError("Produção sem financiamento disponível")
        self.cash += sale - payments
        dividends = np.maximum(0.0, self.cash - self.opening)
        self.cash -= dividends
        wages = MONTH * (p.factors[0] * p.use[0] + built_at[0] * investment.use[0])
        rents = MONTH * (p.factors[1:] @ p.use[1:] + built_at[1:] @ investment.use[1:])
        income = wages * self.shares + (rents + charge.sum() + dividends.sum()) * OWNERS
        before = income - public * self.shares
        if self.incomes == "cash":
            balance = before
            next_shares = income / income.sum() if income.sum() > 1.0e-9 else shares.copy()
        else:
            next_shares = self.shares if self.incomes == "matched" else np.full(5, 0.2)
            balance = before.sum() * next_shares
        transfer = 0.5 * np.abs(balance - before).sum()
        self.households += balance - shares * paid
        error = max(
            abs(sale.sum() - paid - public),
            abs(payments.sum() - wages - rents - charge.sum()),
            abs(self.households.sum() + self.cash.sum() - self.initial),
            float(-self.cash.min()),
            float(-self.households.min()),
            np.max(abs(self.cash - opening - sale + payments + dividends)),
        )
        self.max_error = max(error, self.max_error)
        if error > 1.0e-5 or not np.isfinite(error):
            raise ArithmeticError(f"Caixa inconsistente {error}")
        realized = sale - maturing_cost * MONTH
        return next_shares, dict(
            wages=wages,
            rents=rents,
            interest=charge.sum(),
            dividends=dividends.sum(),
            cash=self.cash.sum(),
            min_balance=self.cash.min(),
            flow=(sale - payments).sum(),
            sales=sale.sum(),
            paid=paid,
            public=public,
            transfer=transfer,
            profit=realized.sum(),
            losses=int((realized < -1e-8).sum()),
            cash_error=error,
        )
