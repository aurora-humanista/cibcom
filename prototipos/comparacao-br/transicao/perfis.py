"""Teste de sensibilidade com cinco orçamentos e perfis de procura diferentes."""

from dataclasses import dataclass
import numpy as np

from duelo.design import base, N_GROUPS, FOOD
from duelo.retail import Trace, orders
from convbr.brazil import WORK
from convbr.shop import clear
from .medida import Access, check_window
from .regra import Rule, split, index_gap


def profiles(kind, seed):
    """Cada produto recebe, em média simples entre grupos, o multiplicador um."""
    b = base()
    if kind in ("comum", "iguais"):
        return np.ones((N_GROUPS, b.n))
    tilt = np.linspace(1.0, -1.0, N_GROUPS)[:, None]
    if kind in ("alimentos", "inverso"):
        sign = 1 if kind == "alimentos" else -1
        return 1.0 + sign * 0.4 * tilt * np.where(np.isin(b.codes, FOOD), 1.0, -1.0)
    if kind == "variados":
        rng = np.random.default_rng(np.random.SeedSequence([seed, 69, 5]))
        return 1.0 + 0.4 * rng.permuted(np.tile(tilt, (1, b.n)), axis=0)
    raise ValueError("Perfil de procura desconhecido.")


def divide(requests, total):
    return np.divide(requests, total, out=np.zeros_like(requests), where=total > 0)


def distribute(wants, offers, price, groups, *, total=None):
    """Rateio de cada item pela procura e das alternativas pelo saldo em seu grupo."""
    if total is None:
        total = wants.sum(0)
    sale = clear(total, offers, price, groups, 0.5)
    fill = np.minimum(offers, total)
    first = divide(wants, total) * fill
    missed = wants - first
    extra = sale.withdrawn - fill
    amounts = first.copy()
    if sale.switched:
        for idx in groups:
            freed = np.maximum(0.0, missed[:, idx] @ price[idx])
            amounts[:, idx] += divide(freed, freed.sum())[:, None] * extra[idx]
    return sale, amounts


def release(floor, held, offers, elapsed):
    """Somente excedentes acima de três pisos, antes dos pedidos adicionais."""
    if elapsed < 0 or elapsed >= 360:
        return np.zeros_like(floor)
    scale = min(1.0, (360 - elapsed) / 120.0)
    target = np.where(floor > 0.0, 0.5 * (1.0 - floor) * scale, 0.0)
    return np.minimum(np.maximum(0.0, held - 3.0 * floor), np.maximum(0.0, target - offers))


@dataclass(frozen=True)
class Households:
    kind: str
    start: int
    rule: Rule
    release_food: bool = False

    def __call__(self, w, p, risk):
        return Separate(w, p, risk, self)

    def sellers(self, w, p):
        from .firmas import Brands

        if self.release_food:
            raise ValueError("Não há reserva protegida na compra pública voluntária.")
        return Brands(w, p, self)


class Accounts:
    separate = True

    def setup(self, w, households):
        self.minimum_balance = None
        size = w.cfg.horizon
        check_window(size, households.start)
        self.design = households
        self.factors = profiles(households.kind, w.cfg.seed)
        self.fraction = np.zeros(size)
        self.bought = np.zeros((size, N_GROUPS, base().n))
        self.paid = np.zeros((size, N_GROUPS))
        self.coverage = np.zeros_like(self.paid)
        self.volume = np.zeros_like(self.paid)
        self.max_error = 0.0

    def requests(self, t, level, basic, offers, price):
        # O rateio antecede os pedidos e desconhece a meta de avaliação.
        b = base()
        if self.design.release_food:
            held = self.data["held"][t]
            freed = release(self.floor, held, offers, t - self.design.start)
            held -= freed
            offers += freed
        f = self.design.rule.weight(t - self.design.start, index_gap(basic + offers, b.work))
        self.fraction[t] = f
        self.shares = split(self.world.shares, f)
        budgets = self.shares * self.vouchers
        common = orders(level, price / b.work, b.work, b.epsilon, self.vouchers, self.world.cfg.bid_limit)
        if self.design.kind in ("comum", "iguais"):
            # Manter o total evita mudar a hora de esgotamento por arredondamento.
            wants = self.shares[:, None] * common
            total = common
        else:
            scaled = common * self.factors
            wants = scaled * (budgets / (scaled @ price))[:, None]
            total = wants.sum(0)
        return budgets, wants, total

    def payments(self, period):
        return self.paid[period].sum(0)

    def transfers(self, period):
        """Contrapartida dos direitos diários no acerto de caixa das famílias."""
        parts = np.column_stack([self.scalars[f"shares_{i}"][period] for i in range(1, N_GROUPS + 1)])
        transfer = (parts - self.world.shares).sum(0) * self.vouchers
        if abs(transfer.sum()) > 1.0e-7:
            raise ArithmeticError("Transferência sem contraparte.")
        return transfer

    def account_balance(self, balances):
        if not np.isfinite(balances).all() or balances.min() < -1.0e-7:
            raise ArithmeticError("O caixa das famílias não cobre as despesas.")
        floor = float(balances.min())
        self.minimum_balance = floor if self.minimum_balance is None else min(floor, self.minimum_balance)

    def consumption(self, i, target, general):
        # A meta de cada grupo recebe o mesmo valor em trabalho da cesta comum.
        b = base()
        m = self.world.minimum
        tastes = self.world.tastes * self.factors[i - 1]
        flex = (1 - m) * tastes
        goal = m + flex * ((WORK - b.work @ m) / (flex @ b.work))[:, None]
        raw = tastes * (WORK / (tastes @ b.work))[:, None]
        actual = self.data["served"] + N_GROUPS * self.bought[:, i - 1]
        self.coverage[:, i - 1] = np.minimum(actual, goal) @ b.work * (100.0 / WORK)
        self.volume[:, i - 1] = actual @ b.work * (100.0 / WORK)
        return actual, goal, raw

    def access(self):
        parts = np.column_stack([self.scalars[f"shares_{i}"] for i in range(1, N_GROUPS + 1)])
        moved = 0.5 * np.abs(parts - self.world.shares).sum(1)
        return Access(
            self.fraction,
            parts,
            moved,
            self.coverage,
            self.volume,
            self.scored["d20"] * 100,
            self.max_error,
            self.minimum_balance if self.minimum_balance is not None else 0.0,
        )


class Separate(Accounts, Trace):
    def __init__(self, w, p, risk, households):
        if households.release_food and not risk:
            raise ValueError("A liberação no balcão exige uma reserva de alimentos.")
        super().__init__(w, p, risk=risk)
        self.setup(w, households)

    def purchases(self, t, level, basic, offers, price):
        budgets, wants, total = self.requests(t, level, basic, offers, price)
        sale, amounts = distribute(wants, offers, price, self.groups, total=total)
        self.bought[t] = amounts
        self.paid[t] = amounts @ price
        self.max_error = max(
            self.max_error,
            np.max(abs(amounts.sum(0) - sale.withdrawn)),
            np.max(abs(wants @ price - budgets)),
            np.max(self.paid[t] - budgets),
            -amounts.min(),
            abs((budgets - self.paid[t]).sum() - sale.unspent),
        )
        if self.max_error > 1.0e-7:
            raise ArithmeticError("Compras de um grupo excedem sua verba ou as entregas.")
        return total, sale
