"""Métricas calculadas depois de cada trajetória. Percentuais, salvo indicação contrária."""

import numpy as np
from convbr.brazil import WORK
from convbr.scenarios import SHOCK_DAY
from .design import MONTH, base

STOP = {"supply_cut": 240, "harvest": 360, "combined": 480, "forecast": 480, "repeated": 600}
START = SHOCK_DAY
END = START + 360


def average(a, s):
    return float(100 * np.mean(a[s]))


def wait(gap, stop, tolerance=0.05):
    if stop is None or stop + 7 > len(gap):
        return None
    ok = gap[stop:] <= tolerance + 1e-10
    days = np.flatnonzero(np.convolve(ok, np.ones(7, dtype=int), mode="valid") == 7)
    return int(days[0]) if len(days) else None


def summary(run):
    b = base()
    w = run.world
    q = run.store
    d = q.data
    a = q.scored
    m = run.months
    first = slice(START, START + 60)
    focus = slice(START, END)
    late = slice(-90, None)
    # Ajustar as retiradas de estoque e da fila de entregas ao trabalho da base.
    work = MONTH * sum(x["work"] for x in m)
    delta = float(b.work @ (q.inv.stock + run.pipeline - b.safety - w.lag) / WORK)
    service = float(a["service"].sum())
    net_effort = work - delta
    if net_effort <= 0 or service <= 0:
        raise ArithmeticError("Valor inválido na conta do trabalho")
    goods_cost = (q.received.sum(0) + d["lost"].sum(0) + d["spoiled"].sum(0)) @ b.work / WORK
    embodied = MONTH * sum(
        x["investment"] + x["admin"] + x["freight"] + x["alternative"] * (0.06 / 1.06) for x in m
    )
    if abs(net_effort - goods_cost - embodied) > 1e-5:
        raise ArithmeticError("Estoque e trabalho foram contados duas vezes")
    return dict(
        stamp=run.stamp,
        d20_60=average(a["d20"], first),
        d20=average(a["d20"], focus),
        d20_sub=average(a["d20_sub"], first),
        d20_weight=average(a["d20_weight"], first),
        service_taste=average(a["service_taste"], focus),
        incidence_60=average(a["incidence"], first),
        gap_all_60=average(a["all_food"], first),
        d20_long=average(a["d20"], slice(START, None)),
        gap_all=average(a["all_food"], focus),
        incidence=average(a["incidence"], focus),
        service=average(a["service"], focus),
        service20=average(a["service20"], focus),
        service_60=average(a["service"], first),
        service_end=average(a["service"], late),
        service_full=average(a["service"], slice(None)),
        gross=average(a["volume"], focus),
        effort=100 * work / w.cfg.horizon,
        investment=100 * np.mean([x["investment"] for x in m]),
        expansion=int(sum(x["projects"] for x in m)),
        transition=100 * np.mean([x["entry_work"] for x in m]),
        spoil=average(a["spoiled"], slice(None)),
        lost=average(a["shipment_loss"], slice(None)),
        labor_per_service=net_effort / service,
        labor_raw=work / service,
        delta_stock=delta,
        reserve_end=m[-1]["reserve"],
        reserve_min=min(x["reserve"] for x in m),
        ore=100 * np.mean([x["ore"] for x in m]),
        water=100 * np.mean([x["water"] for x in m]),
        alternative=100 * np.mean([x["alternative"] for x in m]),
        unspent=average(q.scalars["unspent"] / q.vouchers, focus),
        signal_peak=float((d["posted"] / b.work).max()),
        public_bill=100 * q.scalars["food_bill"].mean() / WORK,
        technical_unmet=100 * np.mean([x["order_gap"] for x in m]),
        recover=wait(a["d20"], STOP.get(w.cfg.case)),
        back90=wait(a["d20"], STOP.get(w.cfg.case), 0.10),
        back99=wait(a["d20"], STOP.get(w.cfg.case), 0.01),
        firms_replaced=sum(x["failure"] for x in m),
        sales=sum(x["sales"] for x in m),
        transfer=sum(x["transfer"] for x in m),
        interest=sum(x["interest"] for x in m),
        dividends=sum(x["dividends"] for x in m),
        rents=sum(x["rents"] for x in m),
        wages=sum(x["wages"] for x in m),
        profit=sum(x["profit"] for x in m),
        recap=sum(x["recap"] for x in m),
        cash_draw=max(0.0, max(x["household_draw"] for x in m)),
        error=run.error,
        cash_error=max(x["cash_error"] for x in m),
    )


def monthly(run):
    q = run.store
    d = q.data
    b = base()
    for m in run.months:
        t = m["day"]
        s = slice(t, t + MONTH)
        yield {
            **m,
            **{
                k: average(q.scored[k], s)
                for k in (
                    "d20",
                    "all_food",
                    "incidence",
                    "service",
                    "service20",
                    "volume",
                    "spoiled",
                    "shipment_loss",
                )
            },
            "food_signal": q.scored["posted_food"][s].mean(),
            "output": 100 * d["output"][t] @ b.work / WORK,
            "arrivals": 100 * d["arrivals"][s].mean(0) @ b.work / WORK,
            "unspent": q.scalars["unspent"][s].sum(),
            "unused_contract": q.scalars["unused_contract"][s].sum(),
            "q1_share": q.scalars["shares_1"][t],
        }


def daily(run):
    d = run.store.data
    b = base()
    for t in range(run.world.cfg.horizon):
        yield dict(
            day=t,
            d20=100 * run.store.scored["d20"][t],
            service=100 * run.store.scored["service"][t],
            posted_food=run.store.scored["posted_food"][t],
            output=100 * d["output"][t] @ b.work / WORK,
            stock=d["stock"][t] @ b.work / WORK,
            spoiled=100 * run.store.scored["spoiled"][t],
        )


def by_good(run):
    b = base()
    q = run.store
    s = slice(START, END)
    for j, code in enumerate(b.codes):
        m = run.world.minimum[j]
        yield dict(
            code=code,
            name=b.names[j],
            lag=run.world.lag[j],
            shelf=b.shelf[j],
            d20=float(100 * q.bottom_gap[s, j].mean() / m) if m else None,
            d20_60=float(100 * q.bottom_gap[START : START + 60, j].mean() / m) if m else None,
            delivered=q.received[s, j].mean(),
            target=q.target[s, j].mean(),
            first60=q.received[START : START + 60, j].mean(),
            produced=q.data["output"][s, j].mean(),
            spoiled=q.data["spoiled"][s, j].mean(),
            lost=q.data["lost"][s, j].mean(),
            max_price=(q.data["posted"][:, j] / b.work[j]).max(),
            in_transit_end=run.pipeline[j],
            inventory_end=q.inv.stock[j],
        )
