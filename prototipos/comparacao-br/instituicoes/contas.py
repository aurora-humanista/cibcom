"""Fluxos em moeda ou VT. O balanço de caixa não é uma conta de produto físico."""

from dataclasses import dataclass
import numpy as np
from convbr.brazil import WORK
from duelo.design import base
from .config import POP, WAGE, CAPITAL, rate


@dataclass(frozen=True)
class Bill:
    payroll: np.ndarray
    rents: np.ndarray
    interest: np.ndarray
    royalties: np.ndarray  # líquido a pagar, soma zero entre as plantas
    public_pay: float


@dataclass
class Flow:
    wages: float = 0.0
    wage_passive: float = 0.0
    rents: float = 0.0
    interest: float = 0.0
    dividends: float = 0.0
    property: float = 0.0
    passive_gross: float = 0.0
    passive_net: float = 0.0
    received: float = 0.0
    saving: float = 0.0
    firm_balance: float = 0.0
    fiscal: float = 0.0
    recap: float = 0.0
    backstop: float = 0.0
    calls: float = 0.0
    personal: float = 0.0
    frozen: int = 0
    failures: int = 0
    error: float = 0.0


def endowment(t, p):
    a = rate(t, p)
    return (1 - a) * WAGE + a * POP


class Accounts:
    def __init__(self, p, commitment):
        self.p = p
        self.market = p.coordination != "plano"
        self.free = WORK - commitment
        self.owners = (1 - p.passive) * CAPITAL.copy()
        self.owners[-1] = p.passive
        self.normal = self.free * endowment(0, p)
        self.income = self.normal.copy()
        self.opening = 45.0 * np.tile(base().work / 3, (3, 1))
        self.cash = self.opening.copy() if self.market else np.zeros_like(self.opening)
        self.wallet = 15 * self.normal if self.market else np.zeros(6)
        self.initial = self.wallet.copy()
        self.cancelled = self.expired = self.issued = self.treasury = 0.0
        self.balance = self.total()
        self.err = 0.0
        self.previous = np.zeros_like(self.opening)
        self.failed = np.zeros_like(self.opening, dtype=bool)
        self.date = 0

    def total(self):
        return self.cash.sum() + self.wallet.sum() + self.treasury

    def budget(self, t):
        if t != self.date:
            raise ValueError("Uma dotação por dia, sem antecipação.")
        p = self.p
        if p.share == "comum":
            return self.free * endowment(t, p)
        if not self.market:
            return self.free * endowment(t, p) + self.wallet / 30.0
        # O gasto reage à renda recebida e aos depósitos já existentes.
        demand = 0.99 * self.income
        demand[-1] = (1 - p.save) * self.income[-1]
        # Amortecer a queda da renda com a reserva de quinze dias.
        demand += (self.wallet - 15.0 * self.income) / 24.0
        return np.minimum(np.maximum(self.wallet, 0.0), np.maximum(demand, 0.0))

    def capacity_funds(self, period):
        if self.market:
            return np.maximum(0.0, self.cash + self.opening) / period
        return np.full_like(self.cash, np.inf)

    def exchange(self, t, value):
        """Mercado secundário opcional. Qualquer grupo pode ser vendedor ou comprador."""
        if not self.market or not self.p.buy or (t + 1) % 30 or value <= 0.0:
            return 0.0
        extra = self.wallet - 15 * self.income
        buy = self.p.buy * np.maximum(0.0, extra)
        sell = np.minimum(self.owners * value, np.maximum(0.0, -extra))
        volume = min(buy.sum(), sell.sum())
        if volume < 1e-9:
            return 0.0
        net = volume * (buy / buy.sum() - sell / sell.sum())
        self.owners += net / value
        self.wallet -= net
        if min(self.wallet.min(), self.owners.min()) < -1.0e-7 or abs(self.owners.sum() - 1.0) > 1.0e-8:
            raise ArithmeticError("Troca de participação sem contrapartida.")
        return net[-1]

    def settle(self, t, sales, public, paid, cost):
        budget = self.budget(t)
        if (
            not np.all(np.isfinite(paid))
            or paid.min() < -1e-8
            or np.max(paid - budget) > 1e-6
            or abs(sales.sum() - public - paid.sum()) > 1.0e-6
            or public < -1e-8
        ):
            raise ValueError("Receita sem pagamento ou orçamento ultrapassado.")
        self.date += 1
        if self.market:
            return self.money(t, sales, public, paid, cost)
        # Os VT não se convertem em faturamento de uma firma. Há um limite experimental de saldo.
        issued = self.free * endowment(t, self.p)
        self.wallet += issued - paid
        expired = np.maximum(self.wallet - 180.0 * self.normal, 0.0)
        self.wallet -= expired
        self.issued += self.free
        self.expired += expired.sum()
        self.cancelled += paid.sum()
        err = abs(self.issued - self.wallet.sum() - self.cancelled - self.expired)
        self.check(err)
        return Flow(
            passive_net=issued[-1],
            personal=issued[-1] - paid[-1] - expired[-1],
            received=issued.sum(),
            saving=issued.sum() - paid.sum() - expired.sum(),
            error=err,
        )

    def check(self, err):
        if not np.isfinite(err) or err > 1e-5 or self.wallet.min() < -1.0e-6:
            raise ArithmeticError("A conta das famílias não fecha.")
        self.err = max(self.err, err)

    def money(self, t, sales, public, paid, cost):
        if abs(cost.royalties.sum()) > 1.0e-7:
            raise ValueError("Os royalties devidos precisam de uma contraparte.")
        start = self.total()
        p = self.p
        # As contas reconhecem fluxos de caixa realizados, não a valorização contábil dos estoques.
        net = sales - cost.payroll - cost.rents - cost.interest - cost.royalties
        self.previous = net
        self.cash += net
        # Resultado em caixa pode ficar na firma, financiar novos projetos ou virar dividendo.
        div = p.payout * np.maximum(self.cash - self.opening, 0.0)
        self.cash -= div
        default = self.cash < -self.opening
        enters = default & ~self.failed
        recap = np.where(enters, self.opening - self.cash, 0.0)
        wages = cost.payroll.sum() + cost.public_pay
        rents = cost.rents.sum()
        interest = cost.interest.sum()
        capital = rents + interest + div.sum()
        gross = wages * WAGE + capital * self.owners
        # Piso efetivamente entregue e administração saem da renda. Nada é cobrado por uma entrega recusada.
        available = gross.sum() - public - cost.public_pay
        prop = gross / max(gross.sum(), 1.0e-12)
        a = rate(t, p)
        if p.share == "comum":
            # Controle de renda, com numerário e transferências anunciadas antes de qualquer venda.
            # Registrar o saldo do garantidor, inclusive se for devedor.
            take = self.free * endowment(t, p)
        else:
            take = max(0.0, available) * ((1 - a) * prop + a * POP)
        fiscal = available - take.sum()
        self.treasury += fiscal
        self.wallet += take - paid
        # No primeiro estouro de crédito de cada episódio, os proprietários
        # podem aportar até o saldo de suas contas. Não existe resgate fiscal.
        need = recap.sum()
        charge = np.minimum(np.maximum(0.0, self.wallet), need * self.owners)
        raised = charge.sum()
        if raised > 0:
            self.wallet -= charge
            self.cash += recap * (raised / need)
        self.failed = self.cash < -self.opening
        self.income += 0.12 * (take - self.income)
        err = abs(self.total() - start)
        self.check(err)
        return Flow(
            wages=wages,
            rents=rents,
            interest=interest,
            dividends=div.sum(),
            property=capital,
            passive_gross=gross[-1],
            passive_net=take[-1],
            received=take.sum(),
            saving=take.sum() - paid.sum() - raised,
            firm_balance=net.sum() - div.sum() + raised,
            fiscal=fiscal,
            recap=raised,
            calls=charge[-1],
            personal=take[-1] - paid[-1] - charge[-1],
            frozen=int(self.failed.sum()),
            failures=int(enters.sum()),
            error=err,
        )
