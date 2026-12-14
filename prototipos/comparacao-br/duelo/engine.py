"""Simulação pareada com produção endógena e restrições físicas compartilhadas."""

from dataclasses import dataclass
import numpy as np

from convbr.brazil import WORK, FLOW
from convbr.planner import Limits
from convbr.scenarios import Reserve
from convbr.simulation import update_basket

from .design import base, MONTH, N_FIRMS, pair_stamp
from .market import Dispatch, auction, firm_forecasts, RESERVATION_WAGE
from .firms import Plants
from .retail import Trace


@dataclass
class Run:
    store: Trace
    months: list
    cohorts: list
    decisions: list
    pipeline: np.ndarray
    stamp: str
    error: float

    @property
    def policy(self):
        return self.store.policy

    @property
    def world(self):
        return self.store.world


def physical(tech, limits, caps, floor, amount, market):
    """Mesma encomenda inicial. Para o plano, seleciona a técnica de menor trabalho."""
    b = base()
    plan = tech.schedule(amount, limits, floor)
    split = caps / caps.sum(0)
    costs = np.bincount(tech.goods, weights=plan.activities * tech.work, minlength=b.n) / plan.output
    return Dispatch(
        split * plan.output, plan.activities, plan.used, plan.work, costs, 1.0 if market else 0.0, np.zeros(2)
    )


def run(
    w,
    p,
    network=None,
    trial=None,
    adjustment=None,
    *,
    monthly_work=None,
    forecast=None,
    risk=0.0,
    reallocate=False,
    hour_value=RESERVATION_WAGE,
    activate=0,
    phase=None,
    shop=None,
):
    # Diagnóstico opcional. O teto do mês restringe a produção, sem mudar
    # a unidade de conta, a dotação de vales ou o denominador dos indicadores.
    if monthly_work is not None:
        monthly_work = np.asarray(monthly_work, dtype=float)
        valid = (monthly_work > 0) & (monthly_work <= WORK + 1e-6)
        if monthly_work.shape != (len(w.months),) or not np.all(valid):
            raise ValueError("Limites mensais de trabalho inválidos")
    b = base()
    if not np.isfinite(hour_value) or hour_value < 0:
        raise ValueError("Valor de uma hora fora da faixa.")
    if hour_value != RESERVATION_WAGE and (forecast is None or not (p.market or reallocate)):
        raise ValueError("O valor da hora exige decisão marginal com previsão comum.")
    if reallocate and (p.market or forecast is None):
        raise ValueError("A realocação do plano exige uma previsão de quantidades.")
    if not (
        isinstance(activate, (int, np.integer))
        and not isinstance(activate, bool)
        and 0 <= activate < w.cfg.horizon
        and activate % MONTH == 0
    ):
        raise ValueError("A mudança deve ocorrer no começo de um mês da simulação.")
    if phase is not None and (not risk or forecast is None or not (p.market or reallocate)):
        raise ValueError("Implantação gradual exige previsão, reserva e realocação ou leilão.")
    if activate and forecast is None and not risk:
        raise ValueError("A data de mudança exige previsão por saldo ou reserva.")
    if forecast is not None or risk:
        if network is not None or adjustment is not None or p.protect_stock or p.spot or not p.has_floor:
            raise ValueError("O ensaio de saldo e reserva usa a loja comum com piso alimentar.")
        if p.review != MONTH or (trial is not None and trial.hold):
            raise ValueError("O ensaio exige revisão mensal e uma única regra de reserva.")
    if trial and network:
        raise ValueError("Os dois exercícios adicionais são separados")
    if shop is not None and (network is not None or p.spot or p.incomes != "matched"):
        raise ValueError("A loja com contas separadas exige parcelas de partida fixas.")
    if network is None:
        store = (Trace if shop is None else shop)(w, p, risk=risk)
        if phase is not None:
            final_target = store.reserve
        if activate:
            # A loja segue o regime anterior até a revisão indicada, sem repor estoque de partida.
            new_reserve, store.reserve = store.reserve, None
    else:
        from .local import LocalTrace

        store = LocalTrace(w, p, network)
    d = store.data
    plants = Plants(w, p)
    techs = {x: b.technology(x) for x in [False, True]}
    reserve = Reserve(w.cfg.reserve)
    cohorts, decisions, months = [], [], []
    desired = np.ones(b.n)
    previous = desired.copy()
    opening = np.ones((N_FIRMS, b.n)) / N_FIRMS
    pending = w.lag.astype(float).copy()
    lag = w.lag // MONTH
    if not np.array_equal(lag * MONTH, w.lag):
        raise ValueError("Os prazos devem ser múltiplos de trinta dias.")
    max_error = 0.0
    for i, e in enumerate(w.months):
        t = i * MONTH
        if activate and t == activate:
            store.reserve = new_reserve
        period = slice(t, t + MONTH)
        signal = store.signals(t, p.window) if t else None
        admin, freight = store.costs(t) if network is not None else (0.0, 0.0)
        local_cost = admin + freight
        projects = plants.projects(signal, e.caps)
        tech = techs[e.alt]
        caps = plants.available(e.caps)
        capacity = caps.sum(0)
        slot = reserve.offer(e.ore, MONTH, shortage_left=e.release_left, refill_left=e.refill_left)
        hours = WORK if monthly_work is None else min(WORK, monthly_work[i])
        limits = Limits(
            hours - projects.work - local_cost, np.array([slot.limit, e.water]) - projects.material, capacity
        )
        # Contratos técnicos comuns, idênticos em todos os braços. A parcela
        # sem capacidade é registrada e não diminui o direito do consumidor.
        obligations = np.maximum(0.20, store.floor)
        if trial is not None and t >= activate:
            obligations = trial.contract(t, d, obligations, store.floor)
        floor = np.minimum(obligations, capacity)
        review = t > 0 and t % p.review == 0

        if t < p.review and (t < activate or phase is None or not phase.rate):
            out = physical(tech, limits, caps, floor, desired, p.market)
        elif forecast is not None and t >= activate:
            # A projeção só recebe informações encerradas e prazos conhecidos.
            target = (
                forecast(signal, previous, pending, store.floor, w.lag, e.error, p.gain) if t else previous
            )
            if phase is not None:
                target = phase.amend(t - activate, target, store.floor, w.lag)
            if p.market:
                bids = firm_forecasts(
                    signal, caps, previous, w.lag, p.gain, e.error, False, pending, store.floor, common=target
                )
                out = auction(tech, limits, caps, floor, *bids, hour_value=hour_value)
            else:
                if reallocate:
                    # Avaliar blocos adicionais, em vez de tomar a previsão como teto
                    # de cada pedido. A utilidade marginal estimada decresce com o volume.
                    target = tech.rebalance(
                        np.maximum(target, 1.0e-6),
                        b.work,
                        b.epsilon * e.error,
                        limits,
                        floor,
                        protected=np.minimum(floor, store.floor),
                        hour_value=hour_value,
                    )
                out = physical(tech, limits, caps, floor, target, False)
        elif p.market:
            if review:
                forecasts = firm_forecasts(
                    signal,
                    caps,
                    previous,
                    w.lag,
                    p.gain,
                    e.error,
                    p.kind == "hybrid",
                    pending,
                    store.floor,
                    adjustment.speed(w.lag) if adjustment is not None else None,
                )
            out = auction(tech, limits, caps, floor, *forecasts)
        else:
            if review:
                desired = update_basket(
                    tech, limits, floor, previous, signal.paid, signal.units, b.epsilon * e.error, gain=p.gain
                )
                if adjustment is not None:
                    desired = adjustment.amend(
                        tech, limits, floor, previous, desired, signal, store.floor, w.lag, e.error
                    )
            out = physical(tech, limits, caps, floor, desired, False)
        previous = out.output
        decisions.append(out)
        used = out.material + projects.material
        move = reserve.commit(slot, used[0])
        load = out.labour + projects.work + local_cost
        start_balance = reserve.target if not i else months[-1]["reserve"] * FLOW
        error = max(
            out.auction_error,
            load - hours,
            used[0] - slot.limit,
            used[1] - e.water,
            abs(start_balance + move.refill - move.draw - move.balance),
            np.max(abs(tech.make @ out.activities - previous)),
            np.max(abs(tech.inputs @ out.activities - out.material)),
            abs(tech.work @ out.activities - out.labour),
            np.max(floor - previous),
            np.max(out.quantities - caps),
            -np.min(out.quantities),
            -np.min(out.activities),
        )
        if error > 1e-5 or not np.isfinite(error):
            raise ArithmeticError(f"Recurso ou contrato inválido no dia {t}: {error}")
        max_error = max(max_error, error)

        # Cada lote conserva o custo e a divisão por empresas vigentes na encomenda.
        cohorts.append((out.quantities, out.quantities * out.unit_cost))
        mature = np.empty_like(opening)
        mature_cost = np.empty_like(opening)
        for span in np.unique(lag):
            mask = lag == span
            q, cost = (opening, opening * b.work) if i < span else cohorts[i - span]
            mature[:, mask] = q[:, mask]
            mature_cost[:, mask] = cost[:, mask]
        due = mature.sum(0)
        pending += MONTH * (previous - due)
        d["output"][period] = previous
        d["industry_cost"][period] = out.unit_cost
        for day in range(t, t + MONTH):
            if phase is not None and day >= activate:
                store.reserve = final_target * phase.fraction(day - activate)
            if trial is not None:
                store.hold = trial.protect(day, d, store.floor)
                store.sell(day, due, trial.calendar[day])
            else:
                store.sell(day, due, e.yield_)

        revenue = d["income"][period].sum(0)
        public = store.scalars["food_bill"][period].sum()
        if network is None and shop is None:
            spent = store.shares * (revenue.sum() - public)
        else:
            spent = store.payments(period)
        if shop is not None and p.market:
            transfer = store.transfers(period)
            plants.households += transfer
        finance = plants.settle(out, projects, mature, mature_cost, revenue, public, spent, local_cost)
        if shop is not None and p.market:
            store.account_balance(plants.households)
            finance["redistribution"] = 0.5 * np.abs(transfer).sum()
        if p.market:
            store.shares = plants.rate.copy()
        months.append(
            dict(
                day=t,
                review=int(review),
                work=load / WORK,
                manufacture=out.labour / WORK,
                ore=used[0] / FLOW,
                water=used[1] / FLOW,
                reserve=move.balance / FLOW,
                draw=move.draw / FLOW,
                refill=move.refill / FLOW,
                ore_limit=slot.limit / FLOW,
                water_limit=e.water / FLOW,
                investment=projects.work / WORK,
                admin=admin / WORK,
                freight=freight / WORK,
                entry_work=projects.transition / WORK,
                projects=projects.count,
                installed=b.work @ plants.capacity.sum(0) / WORK,
                order_gap=b.work @ np.maximum(0.0, obligations - previous) / WORK,
                alternative=out.activities[b.n :] @ tech.work[b.n :] / WORK,
                inventory=b.work @ store.inv.stock / WORK,
                pipeline=b.work @ pending / WORK,
                wage=out.wage,
                ore_price=out.rents[0],
                water_price=out.rents[1],
                public=public,
                spent=spent.sum(),
                issuer=WORK * MONTH,
                voucher_cancelled=0.0 if p.market else spent.sum(),
                **finance,
            )
        )
    store.score()
    # Auditoria independente pelo calendário inteiro, inclusive estoques e mercadoria em trânsito.
    source = np.arange(w.cfg.horizon)[:, None] - w.lag
    due = np.where(source < 0, 1.0, np.take_along_axis(d["output"], np.maximum(source, 0), axis=0))
    end_pipe = (d["output"] * (np.arange(w.cfg.horizon)[:, None] + w.lag >= w.cfg.horizon)).sum(0)
    balance = (
        b.safety
        + w.lag
        + d["output"].sum(0)
        - pending
        - store.inv.stock
        - store.received.sum(0)
        - d["spoiled"].sum(0)
        - d["lost"].sum(0)
    )
    max_error = max(
        max_error,
        float(np.max(np.abs(balance))),
        np.max(np.abs(end_pipe - pending)),
        np.max(abs(due - d["arrivals"] - d["lost"])),
        np.max(-d["stock"]),
        np.max(-d["spoiled"]),
        np.max(-store.scalars["unspent"]),
        np.max(store.scalars["budget_error"]),
        np.max(store.scalars["inventory_error"]),
    )
    if max_error > 1e-5 or not math_finite(store, months):
        raise ArithmeticError(f"Balanço físico ou de consumo inconsistente: {max_error}")
    return Run(store, months, cohorts, decisions, pending, pair_stamp(w), float(max_error))


def math_finite(store, monthly):
    return all(
        np.all(np.isfinite(x)) for group in (store.data, store.scalars, store.scored) for x in group.values()
    ) and all(np.isfinite(list(r.values())).all() for r in monthly)
