"""Ensaio com três empresas por produto, preços próprios e pedidos recusáveis."""

from dataclasses import dataclass
import numpy as np

import ambiente  # noqa: F401
from duelo.design import base, MONTH, N_FIRMS, Policy, pair_stamp
from duelo.market import CREDIT_RATE
from duelo.engine import Run
from duelo.metrics import summary, START, END
from convbr.brazil import WORK, FLOW
from convbr.scenarios import Reserve
from lojas import Sellers
from produtor import Bid, price_menu, negotiate, intention
from empresas import Books, expand

LEARNING = np.array([0.35, 0.5, 0.65])[:, None]
SCALE = np.array([1.0, WORK / FLOW, WORK / FLOW])


@dataclass(frozen=True)
class Spec:
    buyer: bool = False
    refund: bool = False
    incomes: str = "matched"
    eta: float = 8.0
    rounds: int = 6
    velocity: float = 0.18
    price_days: int = 30
    cash_days: float = 45.0
    start_wage: float = 0.84
    credit_rate: float = CREDIT_RATE
    flexibility: float = 1.0

    def __post_init__(self):
        if (self.refund and not self.buyer) or self.incomes not in ("cash", "matched", "equal"):
            raise ValueError("Condição de pagamento inválida")
        if (
            not isinstance(self.rounds, int)
            or not 1 <= self.rounds <= 60
            or not 1 <= self.eta <= 40
            or self.price_days not in (5, 10, 15, 30)
        ):
            raise ValueError("Rodadas, competição ou prazo inválido")
        if (
            not 0 < self.velocity <= 1.0
            or not 0.01 <= self.flexibility <= 1.0
            or not 0.75 <= self.start_wage <= 2
        ):
            raise ValueError("Ajuste de preço inválido")
        if not 0 < self.cash_days < 365 or not 0 <= self.credit_rate <= 0.10:
            raise ValueError("Condição de financiamento inválida")


class Beliefs:
    def __init__(self, w, spec, bid):
        b = base()
        self.spec = spec
        self.bid = bid
        self.quotes = np.broadcast_to(b.work, (N_FIRMS, b.n)).copy()
        self.intent = np.ones_like(self.quotes) - bid.units * N_FIRMS
        self.rate = np.ones_like(self.quotes)
        self.eps = b.epsilon[None, :] * np.array([0.90, 1.0, 1.10])[:, None]
        self.limit = w.cfg.bid_limit

    def learn(self, trace, t, period, error):
        if t == 0:
            return
        d = trace.data
        b = base()
        stop = slice(t - period, t)
        seen = d["seen"][stop].sum(0)
        requests = np.divide(d["requested"][stop].sum(0), seen, out=np.zeros_like(seen), where=seen > 0)
        # A cotação é constante até a próxima decisão de preço.
        conversion = intention(d["posted"][t - 1] / b.work, self.eps * error, self.limit)
        inferred = np.divide(
            requests, conversion, out=self.intent.copy(), where=(seen > 0) & (conversion > 1.0e-6)
        )
        # Os vendedores aprendem com registros passados. Sem exposição, persistem as crenças anteriores.
        alpha = 1.0 - (1.0 - LEARNING) ** (period / MONTH)
        self.intent += alpha * (inferred - self.intent)
        dispatched = d["due"][stop].sum(0)
        delivery = np.divide(
            d["arrivals"][stop].sum(0), dispatched, out=np.ones(b.n), where=dispatched > 1.0e-10
        )
        self.rate += np.where(dispatched > 1e-10, alpha * (delivery - self.rate), 0.0)

    def menu(self, error):
        return price_menu(
            self.quotes,
            base().work,
            self.intent,
            self.eps * error,
            self.spec.eta,
            self.bid,
            self.limit,
            self.spec.flexibility,
        )

    def remaining(self, menu, pending, stock, lag):
        # Estoque provável no início do mês de venda. O lote a decidir não está na fila.
        b = base()
        take = menu.demand[0] + self.bid.units
        leftover = np.maximum(0.0, stock + pending * self.rate - lag * take)
        # Lotes perecíveis antigos não sobrevivem indefinidamente ao prazo de entrega.
        carry_limit = np.where(b.shelf > 0, b.shelf / N_FIRMS * 1.5, np.inf)
        return np.minimum(leftover, carry_limit) / MONTH


@dataclass
class Outcome:
    run: Run
    firms: list
    spec: Spec


def simulate(w, spec=Spec(), detail=False, *, hours=WORK, shop=None):
    # O teto físico é dado antes do primeiro pedido. A verba nominal fica constante.
    if not 0 < hours <= WORK:
        raise ValueError("Teto de trabalho inválido.")
    b = base()
    cfg = w.cfg
    if not np.all((w.lag >= MONTH) & (w.lag % MONTH == 0)):
        raise ValueError("O ensaio requer pelo menos um mês de prazo")
    p = Policy("contract" if spec.buyer else "private", incomes=spec.incomes)
    if shop is not None and (not spec.buyer or spec.refund or spec.incomes != "matched"):
        raise ValueError("As contas por grupo exigem compra pública e renda equiparada sem devolução.")
    trace = Sellers(w, p, spec.refund) if shop is None else shop.sellers(w, p)
    d = trace.data
    cash = Books(w, spec.incomes, spec.cash_days)
    opening = np.full((N_FIRMS, b.n), 1.0 / N_FIRMS)
    bid = Bid(b.work[None, :], opening * trace.floor)
    sellers = Beliefs(w, spec, bid)
    reserve = Reserve(cfg.reserve)
    installed = opening * cfg.installed
    factors = np.array([spec.start_wage, 0.0, 0.0])
    terms = w.lag // MONTH
    finance = 1.0 + spec.credit_rate * terms
    queue = opening * w.lag
    start_cost = opening * b.work * spec.start_wage * finance
    history = []
    months = []
    records = []
    techs = [b.technology(False), b.technology(True)]
    indices = np.arange(b.n)
    zero = np.zeros_like(opening)
    accounting = 0.0
    dispatched = np.zeros_like(opening)
    delivered = np.zeros_like(opening)
    freight_loss = np.zeros_like(opening)
    spoiled = np.zeros_like(opening)
    for i, e in enumerate(w.months):
        t = i * MONTH
        sellers.learn(trace, t, spec.price_days, e.error)
        tech = techs[int(e.alt)]
        cap = np.minimum(installed, e.caps / N_FIRMS)
        opening_reserve = reserve.balance
        slot = reserve.offer(e.ore, MONTH, shortage_left=e.release_left, refill_left=e.refill_left)
        resources = np.array([hours, slot.limit, e.water])
        menu = sellers.menu(e.error)
        expected_yield = sellers.rate.copy()
        carried = sellers.remaining(menu, queue, trace.on_hand, w.lag)
        projects = expand(
            menu, tech, factors, installed, e.caps, cash.cash, sellers.rate, carried, finance, cfg.investment
        )
        funding = (cash.cash - projects.cost) / MONTH
        order = negotiate(
            menu,
            tech,
            factors,
            cap,
            sellers.rate,
            carried,
            funding,
            finance,
            resources - projects.use,
            spec.rounds,
            spec.velocity,
            SCALE,
        )
        made = order.plan.quantity
        used = order.use + projects.use
        if np.any(made > cap + 1e-8) or np.any(used > resources + 1e-6):
            raise ArithmeticError("Excesso de capacidade")
        move = reserve.commit(slot, used[1])
        accounting = max(accounting, abs(opening_reserve + move.refill - move.draw - move.balance))
        history.append((made, made * order.cost_financed))
        due = opening.copy()
        costs = start_cost.copy()
        for span in np.unique(terms):
            if i >= span:
                mask = terms == span
                due[:, mask] = history[i - span][0][:, mask]
                costs[:, mask] = history[i - span][1][:, mask]
        queue += MONTH * (made - due)
        if np.min(queue) < -1.0e-7:
            raise ArithmeticError("Fila de remessas negativa")
        arrivals = due * e.yield_
        dispatched += MONTH * made
        freight_loss += MONTH * (due - arrivals)
        d["output"][t : t + MONTH] = made.sum(0)
        d["industry_cost"][t : t + MONTH] = order.costs.unit
        revenue = np.zeros_like(opening)
        paid = public = offered = incapable = redirected = 0.0
        missing_units = diverted_units = 0.0
        if detail:
            offers = np.zeros_like(opening)
            refused = np.zeros_like(opening)
            unavailable = np.zeros_like(opening)
            public_sold = np.zeros_like(opening)
            stock_at_open = trace.on_hand.copy()
        cash_start = cash.cash.copy()
        ratio_prices = []
        for day in range(t, t + MONTH):
            if day % spec.price_days == 0:
                if day != t:
                    sellers.learn(trace, day, spec.price_days, e.error)
                    menu = sellers.menu(e.error)
                # A remessa atual já chegou. Seu custo de fabricação está afundado.
                lots = arrivals + trace.on_hand / spec.price_days
                quote = menu.choose(zero, zero, np.ones_like(opening), lots)
                sellers.quotes = quote.price
                trace.quote(quote.price, spec.eta)
                accepted = quote.public
                could_sell = np.minimum(bid.units, lots)
                lack = bid.units - could_sell
                diverted = np.maximum(0.0, could_sell - accepted)
                # No empate vale a encomenda certa. Só há desvio para oferta mais alta.
                if np.any(accepted > could_sell + 1.0e-8) or np.any(
                    (diverted > 1.0e-8) & (quote.price <= bid.price)
                ):
                    raise ArithmeticError("Recusa incompatível com os preços disponíveis")
                offered += spec.price_days * (accepted * b.work).sum()
                incapable += spec.price_days * (lack * b.work).sum()
                redirected += spec.price_days * (diverted * b.work).sum()
                missing_units += spec.price_days * lack.sum()
                diverted_units += spec.price_days * diverted.sum()
                if detail:
                    offers += spec.price_days * accepted
                    refused += spec.price_days * diverted
                    unavailable += spec.price_days * lack
                ratio_prices.append(trace.post.sum() / WORK)
            sales = trace.day(day, due, arrivals, accepted)
            revenue += sales.receipts
            paid += sales.paid
            public += sales.public
            if detail:
                public_sold += sales.public_units
            delivered += sales.purchased
            spoiled += sales.waste
        q1 = trace.shares[0]
        paid_shares = trace.shares
        if shop is not None:
            period = slice(t, t + MONTH)
            transfer = trace.transfers(period)
            cash.households += transfer
            # A fração efetivamente gasta pode diferir da dotação em razão das faltas.
            paid_shares = trace.payments(period) / paid if paid > 0 else w.shares
        trace.shares, ledger = cash.settle(
            revenue, order, projects, factors, paid, public, paid_shares, costs
        )
        if shop is not None:
            trace.account_balance(cash.households)
            ledger["redistribution"] = 0.5 * np.abs(transfer).sum()
        factors = order.next_factors
        installed += projects.amount
        expected = order.plan.extra_profit
        demand_for_bid = trace.commitment * MONTH
        undelivered = offered - public
        if abs(demand_for_bid - incapable - redirected - undelivered - public) > 1e-6 or undelivered < -1e-6:
            raise ArithmeticError("Encomenda pública inconsistente")
        if np.min(expected) < -1.0e-8 or np.min(installed) < 0 or np.max(installed.sum(0)) > 1.5 + 1.0e-7:
            raise ArithmeticError("Despacho inválido")
        count_zero = int((made < 1e-9).sum())
        sector_zero = int((made.sum(0) < 1e-9).sum())
        below_cost = order.cost_financed > expected_yield * order.plan.price + 1e-8
        months.append(
            dict(
                day=t,
                work=used[0] / WORK,
                ore=used[1] / FLOW,
                water=used[2] / FLOW,
                investment=projects.use[0] / WORK,
                admin=0.0,
                freight=0.0,
                entry_work=0.0,
                projects=int((projects.amount > 1.0e-9).sum()),
                alternative=(made.sum(0) * order.costs.work) @ order.costs.alternative / WORK,
                reserve=move.balance / FLOW,
                order_gap=0.0,
                failure=0,
                recap=0.0,
                household_draw=float(np.max((365 * WORK * w.shares - cash.households) / (WORK * w.shares))),
                stop=count_zero,
                sector_stop=sector_zero,
                capacity=installed.sum(0) @ b.work / WORK,
                quote=np.mean(ratio_prices),
                public_bid=demand_for_bid,
                redirected=redirected,
                incapable=incapable,
                undelivered=max(0.0, undelivered),
                missing_units=missing_units,
                diverted_units=diverted_units,
                given=offered,
                zero_profit=int((expected <= 1.0e-10).sum()),
                expected=float(expected.sum()) * MONTH,
                wage=order.factors[0],
                ore_price=order.factors[1],
                water_price=order.factors[2],
                ration=order.ratio,
                q1=q1,
                finance_constrained=int((funding / order.cost_financed < cap - 1e-8).sum()),
                below_market=int(below_cost.sum()),
                **ledger,
            )
        )
        if detail:
            for j in indices:
                for k in range(N_FIRMS):
                    records.append(
                        dict(
                            day=t,
                            code=b.codes[j],
                            firm=k + 1,
                            stock=trace.on_hand[k, j],
                            stock_before=stock_at_open[k, j],
                            estimated_carry=carried[k, j],
                            output=made[k, j],
                            limit=cap[k, j],
                            arrivals=arrivals[k, j],
                            cost=order.cost_financed[j],
                            expected_price=order.plan.price[k, j],
                            posted=sellers.quotes[k, j],
                            expected_yield=expected_yield[k, j],
                            public_bid=bid.units[k, j],
                            public_plan=order.plan.public[k, j],
                            public_offer=offers[k, j] / MONTH,
                            public_refused=refused[k, j] / MONTH,
                            public_short=unavailable[k, j] / MONTH,
                            public_sale=public_sold[k, j] / MONTH,
                            incremental=expected[k, j],
                            profit_with_order=order.plan.gross_profit[k, j],
                            profit_without_order=order.plan.best_zero[k, j],
                            order_free=order.plan.expected_free[k, j],
                            arrival_cost=costs[k, j] * MONTH,
                            sales=revenue[k, j],
                            profit=revenue[k, j] - costs[k, j] * MONTH,
                            cash_before=cash_start[k, j],
                            cash=cash.cash[k, j],
                            investment=projects.amount[k, j],
                        )
                    )
    trace.score()
    balance = (
        opening * (b.safety + w.lag) + dispatched - queue - trace.on_hand - freight_loss - spoiled - delivered
    )
    original = np.arange(cfg.horizon)[:, None] - w.lag
    due_total = np.where(original < 0, 1.0, np.take_along_axis(d["output"], np.maximum(0, original), axis=0))
    # Reconstruir a fila por empresa a partir das últimas decisões e do estoque inicial em trânsito.
    outstanding = opening * np.maximum(0.0, w.lag - cfg.horizon)
    for age, (made, _) in enumerate(reversed(history), 1):
        outstanding += MONTH * made * (terms >= age)
    error = max(
        accounting,
        trace.max_error,
        float(np.max(abs(balance))),
        float(np.max(abs(outstanding - queue))),
        float(np.max(abs(delivered.sum(0) - trace.received.sum(0)))),
        float(np.max(abs(due_total - d["due"]))),
    )
    if error > 1.0e-5 or cash.max_error > 1.0e-5 or not np.isfinite(error):
        raise ArithmeticError(f"Falha de balanço físico ou monetário {error} / {cash.max_error}")
    return Outcome(Run(trace, months, history, [], queue.sum(0), pair_stamp(w), error), records, spec)


def metrics(outcome):
    r = outcome.run
    m = summary(r)
    a = r.months
    total_bid = sum(x["public_bid"] for x in a)
    focus = slice(START, END)
    m["unspent"] = 100 * np.mean(r.store.scalars["unspent"][focus] / r.store.budgets[focus])
    components = breakdown(r, m["d20_60"])
    return {
        **m,
        **components,
        "stops": sum(x["stop"] for x in a),
        "interruptions": sum(x["sector_stop"] for x in a),
        "losses": sum(x["losses"] for x in a),
        "forecast": sum(x["expected"] for x in a),
        "credit_ration": sum(x["finance_constrained"] for x in a),
        "ration": min(x["ration"] for x in a),
        "cash": a[-1]["cash"],
        "mean_price": np.mean([x["quote"] for x in a]),
        **{
            key: 100 * sum(x[key] for x in a) / total_bid if total_bid else None
            for key in ("redirected", "incapable", "undelivered")
        },
        "bid_value": total_bid,
        "flow": sum(x["flow"] for x in a),
        "paid_share": m["public_bill"] * WORK / r.store.commitment if r.store.commitment else None,
    }


def breakdown(r, gap):
    """Partes físicas da encomenda nos 60 dias. Usa o mesmo peso de cada alimento do D20."""
    store = r.store
    keys = ("delivered60", "short60", "private60", "missed60", "offset60")
    if store.commitment == 0:
        return dict.fromkeys(keys)
    s = slice(START, START + 60)
    request = store.floor.sum() * 60
    time = [x for x in r.months if START <= x["day"] < START + 60]
    missing = 100 * sum(x["missing_units"] for x in time) / request
    diverted = 100 * sum(x["diverted_units"] for x in time) / request
    obtained = store.data["served"][s]
    fulfilled = 100 * obtained.sum() / request
    failed = 100 - missing - diverted - fulfilled
    extra = 5 * store.scalars["shares_1"][s, None] * store.data["choice"][s]
    offset = 100 * np.minimum(np.maximum(0.0, store.floor - obtained), extra).sum() / request
    if failed < -1e-6 or (
        np.array_equal(store.floor, r.world.minimum) and abs(100 - fulfilled - offset - gap) > 1.0e-6
    ):
        raise ArithmeticError("Decomposição do pedido incompatível com a entrega")
    return dict(zip(keys, (fulfilled, missing, diverted, max(0.0, failed), offset)))
