"""End-of-run tests. A quiet plan can still admit a profitable reallocation."""

from dataclasses import asdict, dataclass

import numpy as np

from .brazil import DAYS, FLOW, WORK
from .scenarios import CHANGE, END_LOSS, REFILLED, SHOCK_DAY

REQUIRED = 4
STEP = 0.05
SHOP = 0.05
INVENTORY = 0.01
GAP = 0.01
LAST_EVENT = {
    "steady": 0,
    "supply_cut": END_LOSS,
    "demand_shift": SHOCK_DAY,
    "scarcity": SHOCK_DAY,
    "innovation": CHANGE,
    "combined": REFILLED,
}


@dataclass(frozen=True)
class Diagnostic:
    day: int
    step: float
    shop: float
    inventory: float
    gap: float
    observed: bool


def _check(d):
    if not d.observed:
        return "unobserved"
    if d.step > STEP:
        return "moving"
    if d.shop > SHOP:
        return "shop"
    if d.inventory > INVENTORY:
        return "inventory"
    if d.gap > GAP:
        return "quiet_gap"
    return "settled"


def verdict(rows):
    """Require a suffix of four or more complete post-shock review periods."""
    if len(rows) < REQUIRED:
        return "short", None
    late = {_check(d) for d in rows[-REQUIRED:]}
    for failure in ("unobserved", "moving", "shop", "inventory", "quiet_gap"):
        if failure in late:
            return failure, None
    start = len(rows) - REQUIRED
    while start and _check(rows[start - 1]) == "settled":
        start -= 1
    return "settled", rows[start].day


def diagnose(r):
    b, s, d = r.base, r.spec, r.day
    eligible = LAST_EVENT[s.scenario] + round(b.lag.max() * s.lag_scale)
    result = []
    for prev, p in zip(r.periods, r.periods[1:]):
        if not p.review or p.start < eligible or p.stop - p.start != s.replan:
            continue
        step = np.abs(np.log(p.plan.output / prev.plan.output)).max()
        shop = np.sqrt(b.work @ np.log(p.evaluation.bid / prev.evaluation.bid) ** 2 / WORK)
        inventory = b.work @ np.abs(d.stock[p.stop - 1] - d.stock[p.start - 1]) / (WORK * s.replan)
        observed = (p.evaluation.units > 0).all() and (prev.evaluation.units > 0).all()
        if s.rule == "limits" and p.values.full_cost is None:
            observed = False
        result.append(Diagnostic(p.start, step, shop, inventory, max(0.0, p.gain_available), bool(observed)))
    return result


def annual_gap(b, daily):
    """Maximum absolute net gap per full 365 days, in 2015 occupation-years."""
    years = len(daily) // DAYS
    if not years:
        return None
    net = daily[: years * DAYS].reshape(years, DAYS).sum(1)
    return np.abs(net).max() * b.pstar.sum() / (WORK * b.occupations)


def summarize(r):
    error = r.audit()
    if not np.isfinite(error) or error > 1e-6:
        raise ValueError(f"Physical or accounting constraint violation: {error}")
    b, s, d, ps = r.base, r.spec, r.day, r.periods
    diagnostics = diagnose(r)
    status, settled = verdict(diagnostics)
    late = diagnostics[-REQUIRED:]
    stock_days = d.stock / d.orders
    work = b.work
    budget = d.budget.sum()
    first_unmet = np.maximum(d.wanted - d.withdrawn, 0)
    tail = slice(max(0, s.horizon - s.replan), s.horizon)
    loss = slice(SHOCK_DAY, min(END_LOSS, s.horizon))
    complete_cut = s.scenario in ("supply_cut", "combined") and s.horizon >= END_LOSS
    return {
        **asdict(s),
        "cut_unspent": d.unspent[loss].sum() / d.budget[loss].sum() if complete_cut else None,
        "cut_consumed": d.withdrawn[loss].mean(0) @ work / WORK if complete_cut else None,
        "status": status,
        "settled_day": settled,
        "reviews_checked": len(diagnostics),
        "end_gap": max(0.0, ps[-1].gain_available),
        "late_gap": max((v.gap for v in late), default=None),
        "late_step": max((v.step for v in late), default=None),
        "late_shop": max((v.shop for v in late), default=None),
        "late_inventory": max((v.inventory for v in late), default=None),
        "consumed": d.withdrawn.mean(0) @ work / WORK,
        "consumed_end": d.withdrawn[tail].mean(0) @ work / WORK,
        "first_unmet": first_unmet.sum(0) @ work / (d.wanted.sum(0) @ work),
        "unspent": d.unspent.sum() / budget,
        "switched": d.switched.sum() / budget,
        "spoiled": d.spoiled.sum(0) @ work / ((b.safety + d.arrivals.sum(0)) @ work),
        "stockout_good_days": int((first_unmet > 1e-9).sum()),
        "max_stock_days": stock_days.max(),
        "certificate_gap_year": annual_gap(b, d.gap),
        "draw_days": sum(p.reserve.draw for p in ps) / FLOW,
        "refill_days": sum(p.reserve.refill for p in ps) / FLOW,
        "min_reserve_days": min(p.reserve.balance for p in ps) / FLOW,
        "work_end": ps[-1].plan.work / WORK,
        "work_peak": max(p.plan.work for p in ps) / WORK,
        "occupations_peak": max(p.closure.occupations for p in ps),
        "occupations_end": ps[-1].closure.occupations,
        "d03_end": ps[-1].closure.d03,
        "ore_peak": max(p.plan.used[0] / p.limits.materials[0] for p in ps),
        "water_peak": max(p.plan.used[1] / p.limits.materials[1] for p in ps),
        "capacity_peak": max(np.max(p.plan.output / p.limits.capacity) for p in ps),
        "at_floor_peak": max(int((p.plan.output <= s.floor + 1e-7).sum()) for p in ps),
        "alternative_peak": max(p.alternative_work / WORK for p in ps),
        "unpriced_windows": sum(p.values.full_cost is None for p in ps),
        "max_violation": error,
    }
