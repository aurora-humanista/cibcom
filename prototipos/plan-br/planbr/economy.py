"""Economies of 69 goods: simulator configs, batches, and the metrics of the plan and its closure.

An economy is one group of 69 runs of equilibrium-cost's simulator, one per good, linked by the voucher
budget. A scenario of the economy assigns one of the simulator's scenarios to each good. After the
simulation, the plan of the goods at day 0 and after each replanning goes through the plan's closure
(planbr.closure): the occupations it needs and d.
"""
from dataclasses import asdict, dataclass

import numpy as np

import planbr  # noqa: F401
from eqcost.metrics import late_max_error, replans_to_settle
from eqcost.model import SCENARIOS, SHOCK_DAY, Config, simulate
from eqcost.report import CLASSES
from planbr.closure import plan_closure
from planbr.data import DAYS, Economy

RULES = ("band", "per_class")
BUDGET_MODES = ("plan", "fixed", "none")
ECON_SCENARIOS = ("noise", "demand_shift", "supply_cut", "plan_mix")
PERISHABLE = ("perishable", "perishable_slow")
SUPPLY_CUT_CODES = ("01922",)  # raw milk, plus every product whose code starts with 1091 (meat and dairy)
G = 0.2


def good_scenario(econ_scenario: str, product_class: str, code: str, index: int) -> str:
    """The simulator scenario of one good in a scenario of the economy."""
    if econ_scenario == "demand_shift":
        return "demand_down" if product_class in PERISHABLE else "demand_up" if product_class == "durable" else "noise"
    if econ_scenario == "supply_cut":
        return "supply_shock" if code.startswith("1091") or code in SUPPLY_CUT_CODES else "noise"
    if econ_scenario == "plan_mix":
        return "plan_short" if index % 2 == 0 else "plan_long"
    if econ_scenario == "noise":
        return "noise"
    raise ValueError(f"unknown scenario of the economy '{econ_scenario}'")


@dataclass(frozen=True)
class EconomySpec:
    rule: str
    budget_mode: str
    scenario: str
    replan: int
    elasticity_scale: float
    noise: float


def _rule(rule: str, product_class: str) -> dict:
    if rule == "band":
        return {"variant": "proposed", "stock_band": True}
    if rule == "per_class":
        return {"variant": "proposed", "stock_band": True,
                "clear_by": "cost" if product_class in PERISHABLE else "plan"}
    raise ValueError(f"unknown rule '{rule}'")


def economy_configs(econ: Economy, table: list[dict], spec: EconomySpec, group: int) -> list[Config]:
    if [r["code"] for r in table] != econ.codes:
        raise ValueError("the goods table is not in the economy's order: pass it through planbr.data.align_table")
    grouped = spec.budget_mode != "none"
    configs = []
    for j, row in enumerate(table):
        cls = CLASSES[row["product_class"]]
        kw = _rule(spec.rule, row["product_class"])
        configs.append(Config(
            **kw, epsilon=row["elasticity"] * spec.elasticity_scale, g=G, lag=cls["lag"], replan=spec.replan,
            reset=False, scenario=good_scenario(spec.scenario, row["product_class"], row["code"], j),
            stock_days=cls["safety_days"], noise=spec.noise, shelf_days=cls["shelf_days"],
            safety_days=cls["safety_days"], limit_days=cls["limit_days"], noise_stream=j + 1,
            budget_group=group if grouped else -1, budget_weight=float(econ.pstar[j]) if grouped else 0.0,
            budget_mode=spec.budget_mode))
    return configs


def _plan_days(replan: int, horizon: int) -> list[int]:
    """Day 0 and the first day of every new plan."""
    return [0] + list(range(replan, horizon, replan))


def economy_metrics(econ: Economy, table: list[dict], spec: EconomySpec, traj, rows: slice) -> dict:
    w = econ.pstar[:, None]
    total_w = float(econ.pstar.sum())
    o_base, cost = traj.o_base[rows], traj.cost[rows]
    latent, withdrawn, unmet = traj.latent[rows], traj.withdrawn[rows], traj.unmet[rows]
    horizon = cost.shape[1]
    configs = economy_configs(econ, table, spec, group=0)

    value = (w * o_base).sum(0) / total_w  # the plan's value at plan cost, relative to 2015
    closures = [plan_closure(econ, o_base[:, day]) for day in _plan_days(spec.replan, horizon)]
    d03 = [c.d[0.3] for c in closures]
    ratios = [c.ratio for c in closures]

    # demand of reference at the plan cost, with each good's noise of the day: level·noise, recovered from
    # latent = λ·level·noise·P^(−ε), scaled so that under a budget it spends the budget at plan costs
    level = np.array([np.where(np.arange(horizon) >= SHOCK_DAY, SCENARIOS[c.scenario]["demand_step"], 1.0)
                      for c in configs])
    eps = np.array([c.epsilon for c in configs])[:, None]
    lam = traj.lam[rows]
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        noisy = np.where(lam > 0, latent * cost ** eps / np.where(lam > 0, lam, 1.0), level)
    noisy = np.nan_to_num(noisy, nan=0.0, posinf=0.0)
    if spec.budget_mode == "none":
        reference = noisy
    else:
        budget = (w * o_base).sum(0) if spec.budget_mode == "plan" else np.full(horizon, total_w)
        reference = noisy * budget / (w * noisy).sum(0)
    initial = np.array([c.stock_days * SCENARIOS[c.scenario]["plan_error"] for c in configs])
    gap = (w * (cost - 1.0) * withdrawn).sum(0)  # vouchers spent over the plan value of what was taken
    years = [abs(gap[y * DAYS:(y + 1) * DAYS].sum()) for y in range(horizon // DAYS)]
    # plan errors: a good whose demand of reference vanished has none (its error is infinite), so only
    # finite errors count
    errors = [e[np.isfinite(e)] for e in traj.q_errors[rows]]
    stockouts = traj.stockout[rows].sum(1)
    with np.errstate(invalid="ignore", over="ignore"):
        spent = (w * cost * latent).sum()
        unspent = (w * cost * unmet).sum()
    return {
        "drift_final": float(value[-1] - 1.0),
        "drift_max": float(np.abs(value - 1.0).max()),
        "d03_min": float(min(d03)), "d03_max": float(max(d03)), "d03_final": float(d03[-1]),
        "d05_final": float(closures[-1].d[0.5]),
        "ratio_max": float(max(ratios)), "ratio_over_1pct": int(sum(r > 1.01 for r in ratios)),
        "unmet_share": float((w * unmet).sum() / (w * latent).sum()),
        "stockout_days": int(stockouts.sum()), "worst_good_stockout_days": int(stockouts.max()),
        "spoiled_share": float((w[:, 0] * traj.spoiled[rows].sum(1)).sum()
                               / (w[:, 0] * (initial + traj.deliveries[rows].sum(1))).sum()),
        "served_at_pstar": float((w * withdrawn).sum() / (w * reference).sum()),
        # demand at the plan cost that was not withdrawn (by stockouts or by a higher cost), good by good and day
        # by day; unlike unmet_share it is not inflated where a cost falls near zero and latent demand explodes
        "shortfall_at_pstar": float((w * np.maximum(reference - withdrawn, 0.0)).sum() / (w * reference).sum()),
        # in "plan" mode the budget, and so the demand of reference, follows the plan: consumption against
        # 2015's is what shows a plan that shrinks
        "consumed_vs_2015": float((w * withdrawn).sum() / (total_w * horizon)),  # 2015: 1 a day of each good
        "reserve_year_max": float(max(years) / econ.occupations_2015),
        "unspent_share": float(np.nan_to_num(unspent / spent)) if spent > 0 else 0.0,
        "settled_share": float(np.mean([replans_to_settle(e) is not None if e.size else False for e in errors])),
        "worst_late_error": float(max((late_max_error(e) or 0.0) for e in errors)),
    }


def run_economies(econ: Economy, table: list[dict], specs: list[EconomySpec], per_batch: int = 7) -> list[dict]:
    """One row per spec: the spec's fields and its metrics. A batch holds whole economies."""
    n = len(table)
    out = []
    for start in range(0, len(specs), per_batch):
        batch = specs[start:start + per_batch]
        configs = [c for i, spec in enumerate(batch) for c in economy_configs(econ, table, spec, group=i)]
        traj = simulate(configs)
        for i, spec in enumerate(batch):
            out.append({**asdict(spec), **economy_metrics(econ, table, spec, traj, slice(i * n, (i + 1) * n))})
    return out


def plan_path(econ: Economy, table: list[dict], spec: EconomySpec) -> dict:
    """One economy's plan, plan by plan: the days, d at b 0.3 and 0.5, the occupations ratio and the
    plan's value at plan cost relative to 2015."""
    traj = simulate(economy_configs(econ, table, spec, group=0))
    days = _plan_days(spec.replan, traj.cost.shape[1])
    closures = [plan_closure(econ, traj.o_base[:, day]) for day in days]
    value = (econ.pstar[:, None] * traj.o_base[:, days]).sum(0) / econ.pstar.sum()
    return {"days": days, "d03": [c.d[0.3] for c in closures], "d05": [c.d[0.5] for c in closures],
            "ratio": [c.ratio for c in closures], "value": [float(v) for v in value]}


def goods_rows(econ: Economy, table: list[dict], spec: EconomySpec) -> list[dict]:
    """Per good, for one economy: class, unmet share, stockout days, spoiled share, lowest and highest cost,
    the replanning at which its plan settles and its largest late plan error."""
    configs = economy_configs(econ, table, spec, group=0)
    t = simulate(configs)
    rows = []
    for j, (row, c) in enumerate(zip(table, configs)):
        errors = t.q_errors[j][np.isfinite(t.q_errors[j])]
        supplied = c.stock_days * SCENARIOS[c.scenario]["plan_error"] + t.deliveries[j].sum()
        rows.append({"code": row["code"], "name": row["name"], "product_class": row["product_class"],
                     "scenario": c.scenario, "unmet_share": float(t.unmet[j].sum() / t.latent[j].sum()),
                     "stockout_days": int(t.stockout[j].sum()), "spoiled_share": float(t.spoiled[j].sum() / supplied),
                     "cost_min": float(t.cost[j].min()), "cost_max": float(t.cost[j].max()),
                     "settles_at": replans_to_settle(errors) if errors.size else None,
                     "late_error": late_max_error(errors) if errors.size else None})
    return rows
