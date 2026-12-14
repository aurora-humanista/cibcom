"""Reproducible paired experiments and compact machine-readable results."""

import csv
import itertools
import math
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

from .brazil import Base, FLOW, WORK
from .metrics import summarize
from .pilot import reference, simulate as pilot
from .scenarios import PAIRED_RULES, RULES, SCENARIOS, SHOPS, Spec
from .simulation import simulate

SEEDS = (1, 7, 19, 43, 89)
GAINS = (0.25, 0.5, 1.0)
LAGS = (0.0, 1.0, 2.0)
ERRORS = (0.5, 1.0, 2.0)


def design():
    cases = []
    for rule in RULES:
        base = Spec(rule=rule, window=30)
        for scenario in SCENARIOS:
            cases.append(("reference", replace(base, scenario=scenario)))
        for seed, gain, lag, error in itertools.product(SEEDS, GAINS, LAGS, ERRORS):
            cases.append(
                (
                    "stress",
                    replace(base, noise=0.05, seed=seed, gain=gain, lag_scale=lag, elasticity_error=error),
                )
            )
        for change in (
            dict(reserve_days=0.0),
            dict(reserve_days=5.0),
            dict(reserve_days=15.0),
            dict(substitution=0.0),
            dict(substitution=1.0),
            dict(floor=0.01),
            dict(budget="fixed"),
            dict(replan=60),
            dict(replan=365, horizon=3650),
        ):
            cases.append(("sensitivity", replace(base, **change)))
        for scenario in ("demand_shift", "supply_cut"):
            cases.append(("annual", replace(base, scenario=scenario, horizon=3650, replan=365, noise=0.05)))
        cases.append(("long", replace(base, horizon=18000)))
    # Follow-up: identical shocks and seeds, varying only the observation window.
    stress = [s for section, s in cases if section == "stress" and s.rule in PAIRED_RULES]
    cases.extend(("window", replace(s, window=w)) for w in (90, 180) for s in stress)
    # Cross the daily measurement with the plan update. The automatic pairs
    # already occur in reference and stress. Keep each trajectory only once.
    crossed = [
        ("cross_" + group, replace(s, shop=shop))
        for group, s in cases
        if group in ("reference", "stress") and s.rule in PAIRED_RULES
        for shop in SHOPS
        if shop != s.shop_rule
    ]
    # Evaluate the reference settings on new streams, crossing the same
    # shops and production methods at the 90-day window.
    project = [("project", Spec(scenario=c)) for c in SCENARIOS]
    holdout = [
        ("holdout", Spec(rule=rule, shop=shop, noise=0.05, seed=seed))
        for seed in range(101, 121)
        for shop, rule in itertools.product(SHOPS, PAIRED_RULES)
    ]
    shortage = [
        ("shortage", Spec(scenario="supply_cut", shop=shop, noise=0.05, seed=seed, delivery_share=0.3))
        for seed in range(101, 106)
        for shop in SHOPS
    ]
    return cases + crossed + project + holdout + shortage


def pilot_rows():
    rows, paths = [], []
    target = reference()
    for kind, step in [("proportional", g) for g in (1, 2, 4, 6, 8, 9, 10, 11, 12)] + [("fixed", 4)]:
        result = pilot(step, fixed=kind == "fixed")
        key = dict(method=kind, gain=step)
        rows.append(
            {
                **key,
                "status": result.status,
                "settled_at": result.settled_at,
                "observations": len(result.states),
                "reference_p": target,
                "last_p": result.states[-1].p,
                "last_gap": result.states[-1].gap,
            }
        )
        for i, state in enumerate(result.states):
            paths.append(
                {**key, "period": i, **asdict(state), "ore_value": state.ore_value, "gap": state.gap}
            )
    return rows, paths


@dataclass(frozen=True)
class Result:
    summary: dict
    periods: list[dict]
    goods: list[dict]


@lru_cache(maxsize=1)
def _base():
    return Base.load()


def _periods(r, key):
    d, w = r.day, r.base.work
    for i, p in enumerate(r.periods):
        section = slice(p.start, p.stop)
        x, limits, v = p.plan, p.limits, p.values
        ratio = None if v.full_cost is None else p.evaluation.paid.sum() / (p.evaluation.units @ v.full_cost)
        yield {
            **key,
            "day": p.start,
            "days": p.stop - p.start,
            "review": int(p.review),
            "work": x.work / WORK,
            "occupations": p.closure.occupations,
            "d03": p.closure.d03,
            "consumed": d.withdrawn[section].mean(0) @ w / WORK,
            "unspent": d.unspent[section].sum() / d.budget[section].sum(),
            "stock_days": d.stock[p.stop - 1] @ w / WORK,
            "ore": x.used[0],
            "ore_limit": limits.materials[0],
            "water": x.used[1],
            "water_limit": limits.materials[1],
            "capacity_peak": (x.output / limits.capacity).max(),
            "alternative": p.alternative_work / WORK,
            "draw_days": p.reserve.draw / FLOW,
            "refill_days": p.reserve.refill / FLOW,
            "reserve_days": p.reserve.balance / FLOW,
            "work_price": v.work_price,
            "ore_price": v.material_price[0],
            "water_price": v.material_price[1],
            "capacity_rents": int((v.capacity_price > 1e-9).sum()),
            "ratio": ratio,
            "gap": max(0.0, p.gain_available),
            "log_step": np.abs(np.log(x.output / r.periods[i - 1].plan.output)).max() if i else 0.0,
        }


def _goods(r, key):
    b, d, p = r.base, r.day, r.periods[-1]
    for j, code in enumerate(b.codes):
        yield {
            **key,
            "code": code,
            "name": b.names[j],
            "weight": b.work[j] / WORK,
            "order_end": p.plan.output[j],
            "withdrawn": d.withdrawn[:, j].mean(),
            "stockout_days": int((d.wanted[:, j] > d.withdrawn[:, j] + 1e-9).sum()),
            "stock_end": d.stock[-1, j],
            "spoiled": d.spoiled[:, j].sum(),
            "bid_end": p.evaluation.bid[j],
            "unit_work": p.unit_work[j],
            "full_cost": None if p.values.full_cost is None else p.values.full_cost[j],
            "capacity": p.limits.capacity[j],
            "capacity_price": p.values.capacity_price[j],
        }


def evaluate(case):
    section, spec = case
    r = simulate(_base(), spec)
    summary = {"section": section, "shop_used": spec.shop_rule, **summarize(r)}
    detail = section in ("reference", "custom", "long", "project")
    key = dict(section=section, scenario=spec.scenario, rule=spec.rule)
    return Result(summary, list(_periods(r, key)) if detail else [], list(_goods(r, key)) if detail else [])


def _cell(value):
    if isinstance(value, (float, np.floating)):
        if not math.isfinite(value):
            raise ValueError("Refusing to write a non-finite result")
        return format(value, ".10g") if value else "0"
    return value


def _write(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _cell(v) for k, v in row.items()})


def export(directory, results):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rows, paths = pilot_rows()
    _write(directory / "pilot.csv", rows)
    _write(directory / "pilot_paths.csv", paths)
    _write(directory / "economies.csv", [r.summary for r in results])
    _write(directory / "periods.csv", [p for r in results for p in r.periods])
    _write(directory / "goods.csv", [p for r in results for p in r.goods])
