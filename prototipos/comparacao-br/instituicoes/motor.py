"""Relógio físico comum. Uma chamada simula uma economia, sem dados de qualquer outra."""

from dataclasses import dataclass, fields
import numpy as np
from convbr.brazil import WORK
from duelo.design import base
from .config import POP, weights, combine
from .contas import Accounts, Bill, Flow
from .loja import Shop
from .sinais import Channel
from .tecnicas import Lab, Capacity
from .producao import dispatch


@dataclass
class Run:
    stats: dict
    daily: dict | None


def ratio(a, b):
    return float(a / b) if b > 1e-10 else 0.0


def run(w, p, limit, profile="alimentos", detail=False):
    if not 60 <= limit <= 100:
        raise ValueError("Use um teto de horas entre 60 e 100% da base.")
    b = base()
    n = b.n
    days = w.cfg.horizon
    lag = w.lag
    if lag.min() < 1 or days < 240:
        raise ValueError("É preciso pelo menos um dia de prazo e a janela dos 240 dias.")
    floor = w.minimum
    shop = Shop(floor, p, weights(profile))
    accounts = Accounts(p, floor @ b.work)
    channel = Channel(p, floor)
    capital = Capacity(p)
    lab = Lab(p, w.cfg.seed)
    previous = np.full((3, n), 1 / 3)
    margin = np.zeros_like(previous)
    prices = np.zeros(3)
    # Os lotes encontrados na abertura já haviam sido encomendados por uma economia anterior.
    queue = np.full((lag.max() + 1, 3, n), 1 / 3)
    goods = np.arange(n)
    pipeline = lag * previous
    opening = shop.stock + pipeline
    manufactured = np.zeros_like(previous)
    resolved = np.zeros_like(previous)
    trace = {}

    def scalar(fields_):
        for key in fields_.split():
            trace[key] = np.empty(days)

    scalar("hours governance projects research training knowledge active royalty output index floor_gap")
    scalar("search missing spoil lost active_hours adopted updates known sales_total")
    scalar("distribution held refusal public paid_passive physical_passive balance income tech paid_total")
    scalar("ore water funded wallet_passive wallet_total firm_cash")
    scalar("equity bought personal_net wealth partial book work_pending")
    # Valor de reposição do equipamento e dos lotes. Unidade de conta da cesta inicial.
    equity_start = 100 * accounts.owners[-1] if accounts.market else 0.0
    stock_start = (opening.sum(0) + 30 * capital.installed.sum(0)) @ b.work
    book_start = stock_start + accounts.cash.sum()
    wealth_start = (
        100 * ratio(accounts.wallet[-1] + book_start * equity_start / 100, accounts.wallet.sum() + book_start)
        if accounts.market
        else 0.0
    )
    prices_start = float(accounts.wallet[-1] + book_start * equity_start / 100)
    progress = 0.0
    scalar(" ".join(x.name for x in fields(Flow)))
    for key in ("coverage", "volume", "food"):
        trace[key] = np.empty((days, 6))
    if detail:
        for key in ("orders", "due", "price", "delivery", "want", "stock", "arrived", "unfilled"):
            trace[key] = np.empty((days, n))
    error = 0.0
    first_loss = -1
    first_message = -1
    first_update = -1
    empirical_admin = WORK * p.fee
    for t in range(days):
        e = w.months[t // 30]
        due = queue[(t - lag) % len(queue), :, goods].T
        pipeline -= due
        incoming = due * e.yield_
        paid = accounts.budget(t)
        # Mercado e plano recebem somente o aviso que seu próprio balcão acabou de emitir.
        trade = shop.trade(w.tastes[t], due, incoming, paid, channel)
        channel.send(t, trade.notice)
        if first_loss < 0 and (due - incoming).max() > 1e-8:
            first_loss = t
        if first_loss >= 0 and first_message < 0 and channel.last >= first_loss:
            first_message = t
        if t % p.review == 0:
            if first_message >= 0 and first_update < 0:
                first_update = t
            fc = channel.forecast(previous, pipeline + previous, lag, e.error)
            if fc.known_through > t - p.delay and fc.known_through != -1:
                raise ArithmeticError("Uma notícia chegou cedo demais.")
            liquid = accounts.capacity_funds(1)
            costs = lab.review(t, previous, e.alt, liquid)
            project = capital.review(t, fc.target, previous, margin, liquid)
            other = project + costs.research + costs.training
            # Os projetos usam trabalho e a mesma composição de insumos de sua linha em tecnologia inicial.
            indirect = b.inputs @ (other.sum(0) / b.work)
            room = np.array(
                [
                    WORK * limit / 100 - empirical_admin - other.sum(),
                    e.ore - indirect[0],
                    e.water - indirect[1],
                ]
            )
            work, material = lab.costs()
            cap = np.minimum(capital.installed, e.caps / 3)
            if accounts.market:
                # Fundo de giro e linha de crédito da própria planta. Orçamento prudencial antes do leilão.
                cash = np.maximum(0.0, accounts.capacity_funds(p.review) - other * p.wage)
                cap = np.minimum(cap, cash / np.maximum(p.wage * work + p.lease * b.work + lab.price, 1.0e-9))
            out = dispatch(p, fc, work, material, lab.price, cap, floor, room, e.error, prices)
            previous = out.quantity
            margin = 0.5 * margin + 0.5 * out.margin
            prices = out.premium
            royalties = lab.pay(previous)
            bill = Bill(
                out.sweat + p.wage * other, out.rent, out.interest, royalties, empirical_admin * p.wage
            )
            used = out.use[0] + empirical_admin + other.sum()
            resources = out.use[1:] + indirect
            error = max(
                error,
                out.error,
                float(used - limit * WORK / 100),
                float(resources[0] - e.ore),
                float(resources[1] - e.water),
            )
            output = previous.sum(0) @ b.work
            royalty = np.maximum(royalties, 0.0).sum()
            known = int(lab.known.sum())
            trained = int(lab.trained.sum())
            gain = (previous * (b.work - work)).sum()
            assisted = output - out.use[0]
            error = max(error, abs(assisted - gain))
        queue[t % len(queue)] = previous
        pipeline += previous
        manufactured += previous
        resolved += due - incoming + trade.release + trade.spoiled
        flow = accounts.settle(t, trade.sales, trade.public, trade.paid, bill)
        if t % 30 == 0:
            progress = 0.0
        progress += project.sum()
        trace["work_pending"][t] = progress
        if accounts.market:
            # Os estoques e o capital em instalação só entram uma vez. Deflacionar com a mesma cesta.
            price_index = shop.post.sum() / WORK
            productive = (
                shop.stock.sum(0) + pipeline.sum(0) + 30 * capital.installed.sum(0)
            ) @ b.work + progress
            book = max(0.0, productive * price_index + accounts.cash.sum())
            bought = accounts.exchange(t, book)
            holder = accounts.wallet[-1] + accounts.owners[-1] * book
            trace["book"][t] = book
            trace["wealth"][t] = holder / price_index
            trace["partial"][t] = 100 * ratio(holder, book + accounts.wallet.sum())
            trace["equity"][t] = 100 * accounts.owners[-1]
        else:
            bought = 0.0
            for key in ("equity", "book", "wealth", "partial"):
                trace[key][t] = 0.0
        trace["bought"][t] = bought
        trace["personal_net"][t] = flow.personal - bought
        error = max(error, flow.error, trade.error, float(-pipeline.min()))
        if error > 1.0e-5 or not np.isfinite(error):
            raise ArithmeticError(f"Balanço incorreto no dia {t}, erro {error}")
        trace["hours"][t] = 100 * used / WORK
        trace["governance"][t] = 100 * empirical_admin / WORK
        trace["projects"][t] = 100 * project.sum() / WORK
        trace["training"][t] = 100 * costs.training.sum() / WORK
        trace["research"][t] = 100 * costs.research.sum() / WORK
        trace["royalty"][t] = royalty
        trace["coverage"][t] = trade.coverage
        trace["food"][t] = trade.food
        trace["volume"][t] = trade.volume
        trace["floor_gap"][t] = trade.deficit
        trace["knowledge"][t] = known
        trace["active"][t] = trained
        trace["adopted"][t] = lab.adoptions
        trace["updates"][t] = lab.discoveries
        trace["tech"][t] = 100 * gain / WORK
        trace["output"][t] = 100 * output / WORK
        trace["active_hours"][t] = 100 * out.use[0] / WORK
        trace["search"][t] = 100 * trade.search / WORK
        trace["missing"][t] = 100 * trade.missed / WORK
        trace["spoil"][t] = 100 * (trade.spoiled.sum(0) @ b.work) / WORK
        trace["lost"][t] = 100 * ((due - incoming).sum(0) @ b.work) / WORK
        trace["ore"][t] = resources[0]
        trace["water"][t] = resources[1]
        trace["index"][t] = 100 * shop.post.sum() / WORK
        trace["income"][t] = flow.wages + flow.property
        trace["paid_passive"][t] = trade.paid[-1]
        trace["paid_total"][t] = trade.paid.sum()
        trace["physical_passive"][t] = trade.volume[-1] * POP[-1]
        trace["wallet_passive"][t] = accounts.wallet[-1]
        trace["wallet_total"][t] = accounts.wallet.sum()
        trace["firm_cash"][t] = accounts.cash.sum()
        trace["public"][t] = trade.public
        trace["held"][t] = trade.held
        trace["refusal"][t] = trade.refusal
        trace["known"][t] = channel.last
        trace["balance"][t] = accounts.total()
        trace["sales_total"][t] = trade.sales.sum()
        trace["distribution"][t] = float(paid[-1])
        trace["funded"][t] = paid.sum()
        for key, value in vars(flow).items():
            trace[key][t] = value
        if detail:
            trace["orders"][t] = previous.sum(0)
            trace["due"][t] = due.sum(0)
            trace["price"][t] = shop.post
            trace["stock"][t] = shop.stock.sum(0)
            trace["delivery"][t] = channel.delivery.mean(0)
            trace["want"][t] = channel.want.sum(0)
            trace["arrived"][t] = incoming.sum(0)
            trace["unfilled"][t] = trade.notice.gap
    end = shop.stock + pipeline
    expected = np.vstack([queue[(days - 1 - i) % len(queue)] * (lag > i) for i in range(int(lag.max()))])
    queued = expected.reshape(-1, 3, n).sum(axis=0)
    error = max(
        error,
        float(np.abs(opening + manufactured - resolved - end).max()),
        float(np.abs(queued - pipeline).max()),
    )
    delta = (end - opening).sum(0) @ b.work / WORK
    gap = trace["hours"].sum() - 100 * delta
    components = sum(
        trace[k].sum() for k in ("governance", "projects", "research", "training", "spoil", "lost")
    )
    components += (trace["volume"] @ POP - trace["tech"]).sum()
    error = max(error, abs(gap - components))
    error = max(error, abs(trace["personal_net"].sum() - accounts.wallet[-1] + accounts.initial[-1]))
    if accounts.market:
        error = max(
            error,
            abs(accounts.balance - accounts.total()),
            abs(trace["saving"].sum() - (accounts.wallet - accounts.initial).sum()),
        )
    if not np.isfinite(error) or error > 1.0e-5:
        raise ArithmeticError(f"Falha de conservação ao encerrar a execução {error}")
    z = stats(trace, accounts, lab, capital, delta, error)
    z.update(
        equity_begin=equity_start,
        wealth_begin=wealth_start,
        wealth_growth=(trace["wealth"][-1] - prices_start) / WORK if accounts.market else 0.0,
    )
    z.update(first_loss=first_loss, first_message=first_message, first_update=first_update)
    return Run(z, trace if detail else None)


def stats(tr, a, lab, plant, delta, error):
    def avg(k):
        return float(tr[k].mean())

    def part(k, den):
        return 100 * ratio(tr[k].sum(), tr[den].sum())

    days = len(tr["hours"])
    q = tr["coverage"]
    overall = q @ POP
    food = tr["food"]
    vol = tr["volume"] @ POP
    cost = avg("hours") - 100 * delta / days
    mean = float(overall.mean())
    if cost <= 0 or mean <= 0:
        raise ArithmeticError("Custo ou cesta sem denominador válido.")
    q1 = q[:, 0]
    start = slice(0, 60)
    shock = slice(180, 240)
    tail = slice(-min(180, days), None)
    crop = tr["floor_gap"]
    result = dict(
        service=mean,
        service20=q1.mean(),
        service20_60=q1[start].mean(),
        shock20=q1[shock].mean(),
        d20_60=crop[shock].mean(),
        d20_full=crop.mean(),
        food20=food[:, 0].mean(),
        nonfood20=(q1 - food[:, 0]).mean(),
        food20_60=food[start, 0].mean(),
        nonfood20_60=(q1[start] - food[start, 0]).mean(),
        worst60=np.convolve(q1, np.ones(60) / 60, mode="valid").min(),
        lack_days=(crop > 1.0e-7).sum(),
        end20=q1[tail].mean(),
        end_service=overall[tail].mean(),
        volume=vol.mean(),
        effort=avg("hours"),
        inventory_days=delta,
        net_hours=cost,
        labor_per_service=cost / mean,
        labor_raw=avg("hours") / mean,
        full_cost=(cost + avg("search")) / mean,
        property_share=part("property", "income"),
        rent_share=part("rents", "income"),
        dividend_share=part("dividends", "income"),
        interest_share=part("interest", "income"),
        gross_passive=part("passive_gross", "income"),
        net_passive=part("passive_net", "received"),
        spending_passive=part("paid_passive", "paid_total"),
        physical_passive=100 * ratio(tr["physical_passive"].sum(), vol.sum()),
        physical_top=100 * ratio(tr["volume"][:, -2:] @ POP[-2:] @ np.ones(days), vol.sum()),
        physical_workers=100 * ratio(tr["volume"][:, :5] @ POP[:5] @ np.ones(days), vol.sum()),
        gross_output_passive=100 * ratio(tr["physical_passive"].sum(), tr["output"].sum()),
        physical20=100 * ratio(tr["volume"][:, 0].sum() * POP[0], vol.sum()),
        cash_passive=100 * ratio(a.wallet[-1], a.wallet.sum()),
        wallet_days=(a.wallet[-1] - a.initial[-1]) / WORK,
        personal_saving=tr["personal_net"].sum() / WORK,
        private_calls=tr["calls"].sum() / WORK,
        partial_wealth=tr["partial"][-1],
        equity_end=tr["equity"][-1],
        equity_bought=tr["bought"].sum() / WORK,
        frozen_days=tr["frozen"].mean(),
        price_end=tr["index"][-1],
        supply_tail=tr["output"][tail].mean(),
        min_production_hours=tr["active_hours"].min(),
        total_wallet_days=(a.wallet.sum() - a.initial.sum()) / WORK,
        passive_coverage=q[:, -1].mean(),
        working_coverage=(q[:, :5] @ POP[:5]).mean() / POP[:5].sum(),
        treasury_days=a.treasury / WORK,
        expired_days=a.expired / WORK,
        failures=tr["failures"].sum(),
        rescues=tr["recap"].sum() / WORK,
        backstop_days=tr["backstop"].sum() / WORK,
        discoveries=lab.discoveries,
        attempts=lab.attempts,
        adoptions=lab.adoptions,
        eligible180=lab.eligible180,
        eligible360=lab.eligible360,
        used180=lab.used180,
        used360=lab.used360,
        diffusion180=100 * ratio(lab.used180, lab.eligible180),
        diffusion360=100 * ratio(lab.used360, lab.eligible360),
        days_to_use=ratio(lab.lag_sum, lab.adoptions),
        capacity=plant.installed.sum(0) @ base().work / WORK,
        frontier_gain=100.0 * ((1 - lab.units) * plant.installed * base().work).sum() / WORK,
        error=error,
    )
    for k in (
        "governance",
        "search",
        "projects",
        "research",
        "training",
        "tech",
        "output",
        "royalty",
        "lost",
        "spoil",
        "missing",
        "held",
        "refusal",
        "wages",
        "rents",
        "dividends",
        "interest",
        "property",
        "passive_gross",
        "passive_net",
        "sales_total",
        "firm_balance",
        "funded",
        "paid_total",
        "public",
        "ore",
        "water",
        "active_hours",
    ):
        result[k] = avg(k)
    for j, v in enumerate(combine(q.mean(axis=0)), 1):
        result[f"group{j}"] = v
    for j, v in enumerate(combine(q[:60].mean(axis=0)), 1):
        result[f"early{j}"] = v
    return {k: float(v) for k, v in result.items()}
