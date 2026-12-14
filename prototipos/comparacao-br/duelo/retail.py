"""Loja, orçamento protegido e avaliação separada das decisões."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq
from convbr.brazil import WORK
from convbr.scenarios import groups
from convbr.shop import Inventory, clear, demand, feedback, relative_gap

from .design import N_GROUPS, base, FOOD


@dataclass(frozen=True)
class Signals:
    """Somente estatísticas que o distribuidor pode registrar."""

    paid: np.ndarray
    units: np.ndarray
    requests: np.ndarray
    price: np.ndarray
    stock: np.ndarray
    exposed: np.ndarray


KNEE = 3.0


def orders(level, relative, work, eps, budget, limit):
    """Mesma procura em todos os braços. Com limite zero, reproduz a lei original."""
    if limit and relative.max() > KNEE:
        # Fora do intervalo usual, o pedido adicional cai até zero no preço de reserva.
        curve = (KNEE ** (-eps)) * np.maximum(0.0, limit - relative) / (limit - KNEE)
        scale = np.where(relative > KNEE, curve * relative**eps, 1.0)
        level = level * scale
    return demand(level, relative, work, eps, budget)


def spot_prices(level, offers, work, eps, budget, fallback, limit=8.0):
    """Liquidação de uma rodada simultânea de lances isoelásticos.

    Com Q disponível e v a quantidade desejada ao preço relativo 1, a condição
    Q = k v (p / w)^(-eps) deixa apenas uma raiz positiva comum para a verba.
    Bens sem oferta saem da rodada. Não há informação sobre o dia seguinte.
    """
    mask = offers > 1e-9
    if not np.any(mask):
        raise ArithmeticError("Nenhuma oferta para a rodada de preços")
    power = 1.0 / eps
    ratio = level / np.where(mask, offers, 1.0)
    unit = work * ratio**power
    values = np.where(mask, offers * unit, 0.0)
    log_scale = 0.0
    for _ in range(18):
        value = values * np.exp(log_scale * power)
        total = value.sum()
        if abs(total - budget) < 1e-9:
            break
        log_scale += np.log(budget / total) * total / (value @ power)
    price = np.where(mask, unit * np.exp(log_scale * power), fallback)
    if limit and np.any((price > KNEE * work) & mask):
        boundary = KNEE ** (-eps)

        def inverse(log_k):
            relative = np.exp(log_k) * ratio
            implied = np.where(
                relative * boundary >= 1.0, limit - (limit - KNEE) / (relative * boundary), relative**power
            )
            return np.where(mask, work * implied, fallback)

        if np.dot(offers, work) * limit <= budget:
            raise ArithmeticError("A verba ultrapassa o valor máximo de todas as ofertas")
        log_scale = brentq(lambda x: float(inverse(x) @ offers - budget), -40.0, 40.0, xtol=1e-13)
        price = inverse(log_scale)
    wanted = orders(level * mask, price / work, work, eps, budget, limit)
    if np.max(abs(wanted - np.where(mask, offers, 0))) > 1e-7:
        raise ArithmeticError("A rodada diária não liquidou as ofertas")
    return price, wanted


def reserve_target(floor, lag, shelf, risk):
    """Cobrir uma fração do mínimo por dia de reposição, se couber até o vencimento."""
    if not 0 <= risk <= 1:
        raise ValueError("A fração do piso em risco deve estar entre zero e um.")
    remaining = np.where(shelf > 0, shelf - 1, np.inf)
    return floor * np.minimum(lag * risk, remaining)


def free_offer(inventory, arrivals, floor, target):
    """Atende hoje, guarda só o que poderá cobrir o piso a tempo e oferece o resto.

    Para cada k, apenas k pisos podem sair nos próximos k dias. Toda a reserva
    que exceder essa quantidade deve vir de lotes que ainda prestem no dia k+1.
    O histórico contém entradas brutas. Como a baixa é FIFO, os lotes mais
    recentes continuam disponíveis até o limite do saldo físico.
    """
    free = np.maximum(inventory.stock + arrivals - floor, 0.0)
    life = inventory.shelf
    longest = len(inventory.history) - 2
    usable = target
    if longest > 0:
        # Linha j soma as j entradas mais recentes, incluindo a de hoje.
        prior = (inventory.day - np.arange(1, longest)) % len(inventory.history)
        recent = np.vstack((np.zeros_like(arrivals), arrivals, inventory.history[prior])).cumsum(axis=0)
        days = life[None, :] - 1 - np.arange(longest + 1)[:, None]
        possible = np.where(days >= 0, days * floor + recent, np.inf)
        usable = np.minimum(target, possible.min(axis=0))
    usable = np.where(life == 1, 0.0, usable)
    return np.maximum(free - usable, 0.0)


class Trace:
    def __init__(self, w, p, *, risk=0.0):
        self.world = w
        self.policy = p
        self.hold = None
        b = base()
        self.floor = np.isin(b.codes, FOOD) * w.cfg.meal if p.has_floor else np.zeros(b.n)
        self.commitment = b.work @ self.floor
        self.vouchers = WORK - self.commitment
        self.groups = groups(b.codes)
        self.inv = Inventory(b.safety, b.shelf)
        self.post = b.work.copy()
        self.ratios = np.ones(b.n)
        shape = (w.cfg.horizon, b.n)
        self.data = {
            name: np.zeros(shape)
            for name in (
                "posted",
                "first",
                "choice",
                "served",
                "requested",
                "seen",
                "arrivals",
                "lost",
                "spoiled",
                "stock",
                "due",
                "income",
                "output",
                "industry_cost",
            )
        }
        self.reserve = reserve_target(self.floor, w.lag, b.shelf, risk) if risk else None
        if self.reserve is not None:
            self.data["held"] = np.zeros(shape)
        self.scalars = {
            name: np.zeros(w.cfg.horizon)
            for name in (
                "unspent",
                "food_bill",
                "unused_contract",
                "first_gap",
                "switched",
                "budget_error",
                "inventory_error",
                "shares_1",
                "shares_2",
                "shares_3",
                "shares_4",
                "shares_5",
            )
        }
        self.shares = w.shares.copy() if p.incomes != "equal" else np.full(N_GROUPS, 1 / N_GROUPS)

    def signals(self, t, days):
        s = slice(max(0, t - days), t)
        d = self.data
        units = d["choice"][s].sum(0)
        paid = (d["choice"][s] * d["posted"][s]).sum(0)
        price = np.divide(paid, units, out=self.post.copy(), where=units > 0)
        # Sem exposição da mercadoria, usar a última encomenda para preencher a lacuna.
        seen = d["seen"][s].sum(0)
        extra = np.divide(
            d["requested"][s].sum(0), seen, out=np.maximum(d["output"][t - 1] - self.floor, 0), where=seen > 0
        )
        return Signals(
            paid, units, self.floor + extra, price, self.inv.stock.copy(), seen / (s.stop - s.start)
        )

    def purchases(self, t, level, basic, offers, price):
        b = base()
        first = orders(level, price / b.work, b.work, b.epsilon, self.vouchers, self.world.cfg.bid_limit)
        return first, clear(first, offers, price, self.groups, 0.5)

    def consumption(self, i, target, general):
        # Perfis com a mesma composição marginal permitem desagregar inclusive substituições.
        share = self.scalars[f"shares_{i}"][:, None]
        actual = self.data["served"] + N_GROUPS * share * self.data["choice"]
        return actual, target, general

    def sell(self, t, due, delivery):
        d, q = self.data, self.scalars
        b = base()
        arrived = due * delivery
        opening = self.inv.stock
        available = opening + arrived
        basic = np.minimum(self.floor, available)
        free = np.maximum(available - basic, 0.0)
        price = self.post
        level = (1 - self.floor) * self.world.tastes[t]
        offers = free
        if self.policy.spot or self.policy.protect_stock:
            surplus = np.maximum(arrived - basic, 0.0)
            desired = b.safety * np.minimum(1.0, arrived)
            offers = np.clip(surplus + 0.25 * (free - surplus - desired), 0.5 * surplus, free)
            # Mercadoria retida para o dia seguinte não é uma oferta.
            offers = np.where(offers > 1e-7, offers, 0.0)
        if self.reserve is not None:
            offers = free_offer(self.inv, arrived, self.floor, self.reserve)
            d["held"][t] = free - offers
        if self.hold is not None:
            offers = np.where(self.hold, 0.0, offers)
        if self.policy.spot:
            price, first = spot_prices(
                level, offers, b.work, b.epsilon, self.vouchers, price, self.world.cfg.bid_limit
            )
            sale = clear(first, offers, price, self.groups, 0.0)
        else:
            first, sale = self.purchases(t, level, basic, offers, price)
        sold = basic + sale.withdrawn
        spoiled = self.inv.close(arrived, sold)
        bill = basic * b.work
        d["posted"][t] = price
        d["first"][t] = first
        d["choice"][t] = sale.withdrawn
        d["served"][t] = basic
        d["requested"][t] = sale.estimated
        d["seen"][t] = offers > 0
        d["arrivals"][t] = arrived
        d["lost"][t] = due - arrived
        d["due"][t] = due
        d["stock"][t] = self.inv.stock
        d["spoiled"][t] = spoiled
        d["income"][t] = bill + sale.paid
        q["food_bill"][t] = bill.sum()
        q["unused_contract"][t] = self.commitment - bill.sum()
        q["unspent"][t] = sale.unspent
        q["first_gap"][t] = sale.first_unmet @ b.work
        q["switched"][t] = sale.switched
        for i, share in enumerate(self.shares, 1):
            q[f"shares_{i}"][t] = share
        q["budget_error"][t] = abs(
            self.vouchers + self.commitment - d["income"][t].sum() - sale.unspent - q["unused_contract"][t]
        )
        q["inventory_error"][t] = np.max(np.abs(opening + arrived - sold - spoiled - self.inv.stock))
        # Mesma regra de balcão no confronto controlado, usando registros de exposição.
        # O piso efetivamente entregue é retirado do fluxo que concorre por compras.
        signal = relative_gap(sale.estimated + basic, arrived)
        signal = np.where(offers > 0, signal, 0.0)
        if self.policy.inventory:
            signal += self.policy.inventory * np.clip((b.safety - self.inv.stock) / b.safety, -1.0, 1.0)
        self.post = price if self.policy.spot else feedback(price, signal, gain=self.policy.price_gain)
        if not np.all(np.isfinite(self.post)) or self.post.min() <= 0:
            raise FloatingPointError("Preço inválido")

    def score(self):
        """Só o avaliador tem os alvos, no fim da trajetória. Não usa renda ou preço do braço como meta."""
        b = base()
        d = self.data
        m = self.world.minimum
        eligible = m > 0
        # Uma cesta neutra de mesmo valor-base, ajustada pelos gostos do dia.
        flexible = (1 - m) * self.world.tastes
        target = m + flexible * ((WORK - b.work @ m) / (flexible @ b.work))[:, None]
        bygroup = []
        general = self.world.tastes * (WORK / (self.world.tastes @ b.work))[:, None]
        neutral = np.zeros(len(target))
        totals = np.zeros_like(target)
        missing = np.zeros_like(target)
        weighted = np.zeros(len(target))
        service = np.zeros(len(target))
        first = np.zeros(len(target))
        for i in range(1, N_GROUPS + 1):
            actual, goal, tastes = self.consumption(i, target, general)
            gap = np.maximum(0, m - actual)
            deficit = (gap[:, eligible] / m[eligible]).mean(1) if eligible.any() else np.zeros(len(target))
            bygroup.append(deficit)
            totals += actual / N_GROUPS
            missing += gap / N_GROUPS
            weighted += np.maximum(goal - actual, 0) @ b.work / (WORK * N_GROUPS)
            service += np.minimum(actual, goal) @ b.work / (WORK * N_GROUPS)
            neutral += np.minimum(actual, tastes) @ b.work / (WORK * N_GROUPS)
            if i == 1:
                bottom_gap = gap.copy()
                substitutable = gap.copy()
                for idx in self.groups:
                    if eligible[idx].all():
                        shortage = np.maximum(0, (m[idx] - actual[:, idx]).sum(1))
                        substitutable[:, idx] = shortage[:, None] / len(idx)
                first = np.minimum(actual, goal) @ b.work / WORK
        self.bottom_gap = bottom_gap
        self.target = target
        self.received = totals
        self.food_missing = missing
        self.short = np.stack(bygroup)
        if (
            np.max(abs(totals - d["choice"] - d["served"])) > 1e-8
            or np.max(abs(service + weighted - 1)) > 1e-8
        ):
            raise ValueError("Consumo dos grupos não fecha")
        self.scored = dict(
            d20=bygroup[0],
            all_food=self.short.mean(0),
            d20_sub=(substitutable[:, eligible] / m[eligible]).mean(1),
            d20_weight=bottom_gap @ b.work / (m @ b.work),
            service_taste=neutral,
            incidence=(bottom_gap[:, eligible] > 1e-8).mean(1) if eligible.any() else np.zeros(len(target)),
            service=service,
            service20=first,
            volume=totals @ b.work / WORK,
            spoiled=d["spoiled"] @ b.work / WORK,
            shipment_loss=d["lost"] @ b.work / WORK,
            posted_food=(
                d["posted"][:, eligible].sum(1) / b.work[eligible].sum()
                if eligible.any()
                else np.ones(len(target))
            ),
            extra=np.maximum(totals - target, 0) @ b.work / WORK,
        )
        return self.scored
