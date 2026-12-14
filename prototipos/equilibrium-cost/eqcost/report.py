"""Runs the scenario grids in chunks and writes results/runs.csv, results/proposed_sensitivity.csv,
results/classes.csv and results/summary.md."""
import csv
import itertools
import math
from dataclasses import asdict, fields
from pathlib import Path

import numpy as np

from eqcost.analysis import fast_loop_factor, slow_loop_factor
from eqcost.metrics import (
    CONVERGED,
    days_to_clear,
    detection,
    equilibrium_cost,
    late_max_error,
    overshoot,
    replans_to_settle,
    settle_day,
    sign_reversals,
)
from eqcost.model import GRID_SCENARIOS, SCENARIOS, SHOCK_DAY, VARIANTS, Config, simulate

BASELINE = dict(variant="timed", epsilon=0.5, g=0.2, lag=30, replan=365, reset=False,
                stock_days=3.0)
EPSILONS = (0.2, 0.5, 1.0, 2.0)
GAINS = (0.1, 0.2, 0.3)
NOISY, CLEAN = 0.05, 0.0
CONFIG_FIELDS = [f.name for f in fields(Config)]
# the columns of runs.csv and proposed_sensitivity.csv, fixed so that new Config fields leave them unchanged
RUN_FIELDS = ("variant", "epsilon", "g", "lag", "replan", "reset", "scenario", "stock_days", "noise",
                 "delta_max", "kappa", "stock_target_days", "level_cap", "seed", "horizon", "queue_capture",
                 "elasticity_error", "replan_step", "safety_days", "smooth_days")
METRICS = ("cost_end", "settle_days", "overshoot", "reversals_per_year", "q_settle_replans", "q_late_max",
           "q_sign_changes", "q_error_last", "unmet_share", "stockout_days", "rise_share", "detect_rate", "false_rate",
           "detect_level", "false_level", "detect_persist", "false_persist", "served_at_pstar", "stock_days_mean",
           "cost_min", "cost_max",
           "signal_right", "collapsed")
DEAD_BAND = 0.02  # |log| below this counts as "on target" when judging the replanning signal
ABLATIONS = (("no stock term", 0.0, 7.0), ("3-day safety stock", 0.1, 3.0))
STEPS, WINDOWS = (0.25, 0.5, 1.0), (7, 30, 90)
FULL = {"kappa": 0.1, "safety_days": 7.0, "elasticity_error": 1.0, "replan": 365,
        "replan_step": 0.5, "smooth_days": 30}

# product classes: illustrative values, not data
CLASSES = {
    "perishable": {"shelf_days": 7, "safety_days": 3.0, "limit_days": 5.0, "lag": 30},
    "perishable_slow": {"shelf_days": 7, "safety_days": 3.0, "limit_days": 5.0, "lag": 120},
    "semidurable": {"shelf_days": 0, "safety_days": 7.0, "limit_days": 90.0, "lag": 30},
    "durable": {"shelf_days": 0, "safety_days": 7.0, "limit_days": 365.0, "lag": 90},
}
CLASS_RULES = (("timed", {"variant": "timed"}),
               ("proposed", {"variant": "proposed"}),
               ("proposed with band", {"variant": "proposed", "stock_band": True}),
               ("proposed with buffer", {"variant": "proposed", "stock_band": True, "clear_by": "plan"}))
STARTS = ("safety", "band", "inherited")  # initial stock: the safety stock, inside the band, twice the limit
CLASS_SCENARIOS = GRID_SCENARIOS + ("demand_down", "plan_long")
SEMESTER = 182
ELASTICITY_ERRORS = (0.5, 1.0, 2.0, 3.0)
KS_DOCUMENT = 3.0  # the documents' k_s (Parametros.md:64)
CLASS_METRICS = METRICS + ("spoiled_share", "stock_days_max", "stock_days_end", "detect_over_ks", "false_over_ks",
                           "detect_over_limit", "false_over_limit", "clear_days", "produced_share", "plan_min",
                           "stock_days_min")
# the columns of classes.csv, fixed so that later Config fields leave them unchanged
CLASS_COLUMNS = ("group", "product_class", "rule") + RUN_FIELDS + (
    "shelf_days", "limit_days", "stock_band", "clear_share", "clear_by", "max_cut")


def grid() -> list[Config]:
    # Without a review the order never changes. A lag or reset would
    # produce a duplicate run in that case.
    choices = [(0, 0, False), *itertools.product((0, 30), (365, 30), (False, True))]
    axes = itertools.product(VARIANTS, EPSILONS, GAINS, choices, GRID_SCENARIOS, (3.0, 7.0), (NOISY, CLEAN))
    return [Config(variant=v, epsilon=e, g=g, lag=lag, replan=r, reset=reset, scenario=s,
                   stock_days=k, noise=noise)
            for v, e, g, (lag, r, reset), s, k, noise in axes]


def sensitivity_grid() -> list[Config]:
    """The proposed rule around the baseline: waiting-list capture × elasticity-estimate error × replanning
    interval, then the ablation (yearly replanning)."""
    axes = itertools.product((0.0, 0.25, 0.5, 1.0), (0.5, 1.0, 2.0, 3.0), (365, 30), EPSILONS, GRID_SCENARIOS,
                             (NOISY, CLEAN))
    base = {k: v for k, v in BASELINE.items() if k not in ("variant", "epsilon", "replan")}
    configs = [Config(**base, variant="proposed", epsilon=e, replan=r, scenario=s, noise=noise, queue_capture=q,
                      elasticity_error=m)
               for q, m, r, e, s, noise in axes]
    # ablation: without the stock term, or with a 3-day safety stock (the overproduction threshold)
    ablation = itertools.product(ABLATIONS, (0.0, 0.5, 1.0), EPSILONS, GRID_SCENARIOS, (NOISY, CLEAN))
    configs += [Config(**base, variant="proposed", epsilon=e, replan=365, scenario=s, noise=noise, queue_capture=q,
                       kappa=kappa, safety_days=safety)
                for (_name, kappa, safety), q, e, s, noise in ablation]
    # the replanning step λ and the averaging window, for a right and a doubled elasticity estimate; the
    # window is at most the replanning interval (no 90-day window with monthly replanning)
    steps = itertools.product(STEPS, WINDOWS, (1.0, 2.0), (365, 30), EPSILONS, GRID_SCENARIOS, (NOISY, CLEAN))
    configs += [Config(**base, variant="proposed", epsilon=e, replan=r, scenario=s, noise=noise, replan_step=lam,
                       smooth_days=w, elasticity_error=m)
                for lam, w, m, r, e, s, noise in steps if w <= r]
    # λ 0.5 with a 30-day window are the defaults: those runs are already in q × m (q 0.5), once is enough
    return list(dict.fromkeys(configs))


def _start_stock(cls: dict, start: str) -> float:
    return {"safety": cls["safety_days"], "band": (cls["safety_days"] + cls["limit_days"]) / 2,
            "inherited": 2 * cls["limit_days"]}[start]


def class_grid() -> list[tuple[str, str, str, Config]]:
    """(group, product class, rule, config). "classes": the four rules on the four product classes, with
    the class's shelf life, safety stock, limit and lag, starting at the safety stock, inside the band
    (half-way to the limit) or with an inherited stock of twice the limit; "semester": the proposed rule at
    the baseline, yearly against semi-annual replanning, for four elasticity-estimate errors."""
    entries = []
    axes = itertools.product(CLASS_RULES, CLASSES.items(), EPSILONS, (365, SEMESTER), CLASS_SCENARIOS,
                             STARTS, (NOISY, CLEAN))
    for (label, rule), (name, cls), e, r, s, start, noise in axes:
        stock = _start_stock(cls, start)
        kw = {"g": 0.2, "reset": False, **rule}
        entries.append(("classes", name, label,
                        Config(**kw, epsilon=e, lag=cls["lag"], replan=r, scenario=s, stock_days=stock, noise=noise,
                               shelf_days=cls["shelf_days"], safety_days=cls["safety_days"],
                               limit_days=cls["limit_days"])))
    base = {k: v for k, v in BASELINE.items() if k not in ("variant", "epsilon", "replan")}
    semester = itertools.product(ELASTICITY_ERRORS, (365, SEMESTER), EPSILONS, GRID_SCENARIOS, (NOISY, CLEAN))
    entries += [("semester", "", "", Config(**base, variant="proposed", epsilon=e, replan=r, scenario=s, noise=noise,
                                            elasticity_error=m))
                for m, r, e, s, noise in semester]
    return entries


def _level(config: Config, horizon: int) -> np.ndarray:
    """Latent demand at P* without noise, per day."""
    step = SCENARIOS[config.scenario]["demand_step"]
    return np.where(np.arange(horizon) >= SHOCK_DAY, step, 1.0)


def _replan_days(config: Config) -> np.ndarray:
    if config.replan == 0:
        return np.array([], dtype=int)
    return np.arange(config.replan - 1, config.horizon - 1, config.replan)


def run_metrics(config: Config, traj, k: int) -> dict:
    """One CSV row: the configuration plus the metrics of run k of `traj`."""
    cost, delta = traj.cost[k], traj.delta[k]
    level = _level(config, cost.size)
    row: dict = {**asdict(config)}

    # fast loop: the first plan interval after the disturbance (day 0 for an initial plan error)
    start = 0 if config.scenario in ("plan_short", "plan_long") else SHOCK_DAY
    decisions = _replan_days(config)
    later = decisions[decisions >= start]
    end = int(later[0]) + 1 if later.size else cost.size
    o_used = traj.deliveries[k]
    target = equilibrium_cost(level[end - 1], o_used[end - 1], config.epsilon)
    ratio = cost[start:end] / target
    if config.noise == 0:
        settled = settle_day(ratio)
        row["settle_days"] = settled
        row["overshoot"] = overshoot(ratio, from_below=target > cost[start])
        row["reversals_per_year"] = sign_reversals(delta[start:end]) / ((end - start) / 365)
    else:
        row["settle_days"] = row["overshoot"] = row["reversals_per_year"] = None

    errors = traj.q_errors[k][~np.isnan(traj.q_errors[k])]
    row["q_settle_replans"] = replans_to_settle(errors) if errors.size else None
    row["q_late_max"] = late_max_error(errors)
    row["q_sign_changes"] = sign_reversals(errors, dead=CONVERGED) if errors.size else None
    row["q_error_last"] = float(errors[-1]) if errors.size else None

    stockout = traj.stockout[k]
    row["cost_end"] = float(cost[-1])
    row["unmet_share"] = float(traj.unmet[k].sum() / traj.latent[k].sum())
    row["stockout_days"] = int(stockout.sum())
    row["rise_share"] = float((delta[stockout] > 0).mean()) if stockout.any() else None
    row["detect_rate"], row["false_rate"] = detection(traj.fired_rate[k], traj.underplanned[k])
    row["detect_level"], row["false_level"] = detection(traj.fired_level[k], traj.underplanned[k])
    row["detect_persist"], row["false_persist"] = detection(traj.fired_persist[k], traj.underplanned[k])

    if decisions.size:
        def signed(x):
            return np.where(np.abs(x) > DEAD_BAND, np.sign(x), 0.0)
        new_cost = cost[decisions] * (1 + delta[decisions])
        signal = signed(np.log(new_cost))
        need = signed(np.log(level[decisions] / traj.o_planned[k, decisions]))
        row["signal_right"] = float((signal == need).mean())
    else:
        row["signal_right"] = None
    row["served_at_pstar"] = float(traj.withdrawn[k].sum() / level.sum())
    row["stock_days_mean"] = float(np.mean(traj.stock[k] / traj.o_planned[k]))
    row["cost_min"], row["cost_max"] = float(cost.min()), float(cost.max())  # is the trajectory bounded?
    row["collapsed"] = bool(traj.collapsed[k])
    return row


def class_metrics(config: Config, traj, k: int) -> dict:
    """run_metrics plus spoilage, stock in days of planned supply, the overproduction alarm with the
    documents' k_s and with the class limit, and the days to clear an inherited stock."""
    row = run_metrics(config, traj, k)
    days = traj.stock[k] / traj.o_base[k]  # the planned supply, before the buffer's deliberate cut
    supplied = config.stock_days * SCENARIOS[config.scenario]["plan_error"] + traj.deliveries[k].sum()
    row["spoiled_share"] = float(traj.spoiled[k].sum() / supplied)
    row["stock_days_max"], row["stock_days_end"] = float(days.max()), float(days[-1])
    row["detect_over_ks"], row["false_over_ks"] = detection(days > KS_DOCUMENT, traj.overplanned[k])
    row["detect_over_limit"], row["false_over_limit"] = detection(days > config.limit_days, traj.overplanned[k])
    row["clear_days"] = days_to_clear(days, config.limit_days) if config.stock_days > config.limit_days else None
    level = _level(config, days.size)
    row["produced_share"] = float(traj.deliveries[k].sum() / level.sum())  # production over demand at P*
    row["plan_min"] = float((traj.o_planned[k] / level).min())
    row["stock_days_min"] = float(days.min())
    return row


def _fmt(x) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    if isinstance(x, (bool, np.bool_)):
        return str(bool(x))
    if isinstance(x, (float, np.floating)):
        text = f"{float(x):.4f}"
        return "0.0000" if text == "-0.0000" else text
    return str(x)


def _table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(_fmt(c) if not isinstance(c, str) else c for c in r) + " |" for r in rows]
    return out


def _find(rows: list[dict], **want) -> dict:
    for r in rows:
        if all(r[k] == v for k, v in want.items()):
            return r
    raise KeyError(want)


def _summary(rows: list[dict], sens: list[dict]) -> str:
    base = dict(BASELINE)
    lines = ["# equilibrium-cost: summary", "",
             "We isolate the shop signal for one good. The baseline uses time in stock and deliveries, "
             "ε 0.5, g 0.2, Δ_max 0.10, a 30-day lag, annual reviews, no reset and three days of stock. "
             "Noisy runs have 5% demand noise and share a random sequence. The forecasts below estimate one "
             "good at a time. The [joint production model](../../convergence-br/README.md) handles shared constraints.",
             ""]

    lines += ["## Does the cost rise during a shortage?", "",
              "Share of stockout days on which the cost rose, unmet share of latent demand, stockout days and "
              "the final cost (noisy runs).", ""]
    for eps in (0.5, 0.2):
        lines += [f"ε = {eps}:", ""]
        body = []
        for s in ("plan_short", "supply_shock", "demand_up"):
            for v in VARIANTS:
                r = _find(rows, **{**base, "epsilon": eps, "variant": v, "scenario": s, "noise": NOISY})
                body.append([s, v, r["rise_share"], r["unmet_share"], r["stockout_days"], r["cost_end"]])
        lines += _table(["scenario", "variant", "rose on stockout days", "unmet share", "stockout days",
                         "final cost"], body) + [""]

    lines += ["## Informal-market diagnostic", "",
              "Share of under-planned days on which it fired, and days it fired without under-planning "
              "(false alarms), for the two readings of \"at the cap\" (noisy runs).", ""]
    for eps in (0.5, 0.2):
        lines += [f"ε = {eps}:", ""]
        body = []
        for s in ("plan_short", "supply_shock", "demand_up", "noise"):
            for v in VARIANTS:
                r = _find(rows, **{**base, "epsilon": eps, "variant": v, "scenario": s, "noise": NOISY})
                body.append([s, v, r["detect_rate"], r["false_rate"], r["detect_level"], r["false_level"],
                             r["detect_persist"], r["false_persist"]])
        lines += _table(["scenario", "variant", "detected (rate cap)", "false alarms (rate cap)",
                         "detected (level cap)", "false alarms (level cap)", "detected (persistent stockouts)",
                         "false alarms (persistent stockouts)"], body) + [""]

    lines += ["## Fast loop", "",
              "The cost after the +20% demand step, no replanning, no lag (noise-free): days to settle within "
              "5% of the equilibrium (blank = outside the test horizon), overshoot, and the linear factor 1 − g·ε.", ""]
    for v in ("timed", "oracle", "proposed"):
        lines += [f"Variant {v}:", ""]
        body = []
        for g in GAINS:
            for eps in EPSILONS:
                r = _find(rows, **{**base, "variant": v, "g": g, "epsilon": eps, "replan": 0, "lag": 0,
                                   "scenario": "demand_up", "noise": CLEAN})
                body.append([str(g), str(eps), r["settle_days"], r["overshoot"], r["reversals_per_year"],
                             r["cost_min"], r["cost_max"], fast_loop_factor(g, eps)])
        lines += _table(["g", "ε", "settle days", "overshoot", "reversals per year", "lowest cost", "highest cost",
                         "1 − g·ε"], body) + [""]

    lines += ["## Slow loop", "",
              "The plan error ln(planned supply / latent demand at P*) at each replanning, after an initial plan "
              "20% short (noise-free, baseline otherwise): the replanning from which it stays within 5% (blank = "
              "outside the test horizon), the largest |error| over the second half of the replannings, the last error and its sign "
              "changes. The factor 1 − λ·m assumes the cost settles before each review with full observations. "
              "λ is the smoothing step and m is estimated over actual elasticity.", ""]
    rules = [(variant, {"variant": variant}) for variant in VARIANTS]
    body = []
    for eps in EPSILONS:
        for r_days in (365, 30):
            for label, rule in rules:
                r = _find(rows, **{**base, **rule, "epsilon": eps, "replan": r_days,
                                   "scenario": "plan_short", "noise": CLEAN})
                body.append([str(eps), str(r_days), label, r["q_settle_replans"], r["q_late_max"],
                             r["q_error_last"], r["q_sign_changes"], slow_loop_factor(r["replan_step"], r["elasticity_error"]), r["collapsed"]])
    lines += _table(["ε", "replanning (days)", "rule", "settles at replanning", "largest late |error|",
                     "last error", "sign changes", "1 − λ·m", "collapsed"], body) + [""]

    lines += ["## Sensitivities", "",
              "Around the baseline, one change at a time (noisy runs): unmet share and the share of stockout "
              "days on which the cost rose.", ""]
    changes = [("baseline", {}), ("no lag", {"lag": 0}),
               ("stock 7 days", {"stock_days": 7.0}), ("ε 0.2", {"epsilon": 0.2})]
    body = []
    for name, change in changes:
        for v in ("timed", "stock_target"):
            cells = [name, v]
            for s in ("plan_short", "supply_shock"):
                r = _find(rows, **{**base, **change, "variant": v, "scenario": s, "noise": NOISY})
                cells += [r["unmet_share"], r["rise_share"]]
            body.append(cells)
    lines += _table(["change", "variant", "unmet (plan short)", "rose (plan short)", "unmet (supply shock)",
                     "rose (supply shock)"], body) + [""]

    lines += ["## Waiting list and inventory", "",
              "The proposed variant (demand measured with a waiting list that records half of the unmet demand, "
              "compared with what arrived, plus a 7-day safety-stock term; replanning half-way to the estimated "
              "demand at P*), next to the oracle and the timing estimate, at the baseline for every ε and scenario "
              "(noisy runs): unmet share, stockout days, the share of latent demand at the plan cost actually "
              "withdrawn over the 10 years (lower means rationing by a higher cost), and the mean stock in days of "
              "planned supply.", ""]
    body = []
    for eps in EPSILONS:
        for s in ("noise", "demand_up", "plan_short", "supply_shock"):
            p = _find(rows, **{**base, "variant": "proposed", "epsilon": eps, "scenario": s, "noise": NOISY})
            o = _find(rows, **{**base, "variant": "oracle", "epsilon": eps, "scenario": s, "noise": NOISY})
            w = _find(rows, **{**base, "variant": "timed", "epsilon": eps, "scenario": s, "noise": NOISY})
            body.append([str(eps), s, p["unmet_share"], p["stockout_days"], p["served_at_pstar"], o["served_at_pstar"],
                         p["stock_days_mean"], o["stock_days_mean"], w["unmet_share"]])
    lines += _table(["ε", "scenario", "unmet (proposed)", "stockout days (proposed)", "served at P* (proposed)",
                     "served at P* (oracle)", "stock days (proposed)", "stock days (oracle)", "unmet (timed)"],
                    body) + [""]

    def sel(**want):
        return [r for r in sens if all(r[k] == v for k, v in want.items())]

    lines += ["Sensitivity to the elasticity-estimate error m (estimated ε / true ε) and the replanning interval: "
              "worst unmet share over the four waiting-list captures q and the four scenarios (noisy), and the "
              "replanning at which the plan settles after a plan 20% short (q 0.5, noise-free; blank = outside the test horizon).", ""]
    body = []
    for m in (0.5, 1.0, 2.0, 3.0):
        for r_days in (365, 30):
            cells = [str(m), str(r_days)]
            for eps in (0.2, 0.5, 1.0):
                pick = sel(**{**FULL, "elasticity_error": m, "replan": r_days, "epsilon": eps})
                cells.append(max(r["unmet_share"] for r in pick if r["noise"] == NOISY))
                cells.append(next(r["q_settle_replans"] for r in pick if r["noise"] == CLEAN
                                  and r["scenario"] == "plan_short" and r["queue_capture"] == 0.5))
            body.append(cells)
    lines += _table(["m", "replanning (days)", "worst unmet ε 0.2", "settles ε 0.2", "worst unmet ε 0.5",
                     "settles ε 0.5", "worst unmet ε 1", "settles ε 1"], body) + [""]

    lines += ["Ablation (yearly replanning, m 1): the full proposal, without its stock term, with a 3-day safety "
              "stock, each for three waiting-list captures q. "
              "Worst unmet share and total stockout days over the four scenarios (noisy), and the replanning at "
              "which the plan settles after a plan 20% short (noise-free).", ""]
    variants = [(name, {"kappa": kappa, "safety_days": safety}, (0.0, 0.5, 1.0))
                for name, kappa, safety in (("full proposal", 0.1, 7.0), *ABLATIONS)]
    body = []
    for name, change, qs in variants:
        for q in qs:
            cells = [name, str(q)]
            for eps in (0.2, 0.5):
                pick = sel(**{**FULL, **change, "queue_capture": q, "epsilon": eps})
                noisy = [r for r in pick if r["noise"] == NOISY]
                cells += [max(r["unmet_share"] for r in noisy), sum(r["stockout_days"] for r in noisy),
                          next(r["q_settle_replans"] for r in pick if r["noise"] == CLEAN and r["scenario"] == "plan_short")]
            body.append(cells)
    lines += _table(["variant of the proposal", "q", "worst unmet ε 0.2", "stockout days ε 0.2", "settles ε 0.2",
                     "worst unmet ε 0.5", "stockout days ε 0.5", "settles ε 0.5"], body) + [""]

    lines += ["Replanning step λ and averaging window (days), for a right (m 1) and a doubled (m 2) elasticity "
              "estimate, yearly and monthly replanning: worst unmet share over the four scenarios (noisy, ε 0.2 to "
              "2), and the replanning at which the plan settles after a plan 20% short at ε 0.2 and ε 1 "
              "(noise-free; blank = outside the test horizon). With yearly replanning the plan error is multiplied by 1 − λ·m.", ""]
    body = []
    for m in (1.0, 2.0):
        for r_days in (365, 30):
            for lam in STEPS:
                for w in (w for w in WINDOWS if w <= r_days):
                    pick = sel(**{**FULL, "queue_capture": 0.5, "elasticity_error": m, "replan": r_days,
                                  "replan_step": lam, "smooth_days": w})
                    noisy = [r for r in pick if r["noise"] == NOISY]
                    settle = {e: next(r["q_settle_replans"] for r in pick if r["noise"] == CLEAN
                                      and r["scenario"] == "plan_short" and r["epsilon"] == e) for e in (0.2, 1.0)}
                    body.append([str(m), str(r_days), str(lam), str(w), max(r["unmet_share"] for r in noisy),
                                 settle[0.2], settle[1.0], 1 - lam * m])
    lines += _table(["m", "replanning (days)", "step λ", "window (days)", "worst unmet", "settles ε 0.2",
                     "settles ε 1", "1 − λ·m"], body)
    return "\n".join(lines) + "\n"


def _mean(values) -> float | None:
    kept = [v for v in values if v is not None]
    return sum(kept) / len(kept) if kept else None


def _class_summary(rows: list[dict]) -> str:
    """The sections on product classes and semi-annual replanning, appended after _summary."""
    def sel(**want):
        return [r for r in rows if all(r[k] == v for k, v in want.items())]

    def safety(name):
        return {"group": "classes", "product_class": name, "stock_days": CLASSES[name]["safety_days"]}

    rules = [label for label, _ in CLASS_RULES]
    lines = ["", "## Overproduction alarm by product class", "",
             "Product classes (illustrative values): perishable, shelf life 7 days, safety stock 3, limit 5, lag 30; "
             "perishable_slow, the same with a 120-day lag; semidurable, no shelf life, safety stock 7, limit 90, lag "
             "30; durable, no shelf life, safety stock 7, limit 365, lag 90. Stock in days of planned supply. The alarm "
             "fires when the closing stock exceeds the documents' k_s of 3 days or the class limit. Days it fired "
             "without over-planning (false alarms), summed over the six scenarios, and the share of over-planned days "
             "on which it fired, averaged over demand_down and plan_long (ε 0.5, yearly replanning, initial stock = "
             "the safety stock, noisy runs). The buffer is left out: once its plan is corrected, stock above the "
             "limit is what the alarm should report, and the over-planning truth would count those days as false.",
             ""]
    body = []
    for name in CLASSES:
        for rule in rules:
            if rule == "proposed with buffer":
                continue
            pick = sel(**safety(name), rule=rule, epsilon=0.5, replan=365, noise=NOISY)
            glut = [r for r in pick if r["scenario"] in ("demand_down", "plan_long")]
            body.append([name, rule, sum(r["false_over_ks"] for r in pick), sum(r["false_over_limit"] for r in pick),
                         _mean(r["detect_over_ks"] for r in glut), _mean(r["detect_over_limit"] for r in glut)])
    lines += _table(["class", "rule", "false alarms (k_s 3)", "false alarms (class limit)", "detected (k_s 3)",
                     "detected (class limit)"], body) + [""]

    lines += ["## Shortages by product class", "",
              "Unmet share of latent demand, stockout days, the share of the supply that spoiled, the share of "
              "latent demand at the plan cost withdrawn (below 1 means rationing by a higher cost) and the highest "
              "cost (yearly replanning, initial stock = the safety stock, noisy runs).", ""]
    for eps in (0.5, 0.2):
        lines += [f"ε = {eps}:", ""]
        body = []
        for name in CLASSES:
            for s in ("plan_short", "supply_shock", "demand_up"):
                for rule in rules:
                    r = _find(rows, **safety(name), rule=rule, epsilon=eps, replan=365, scenario=s, noise=NOISY)
                    body.append([name, s, rule, r["unmet_share"], r["stockout_days"], r["spoiled_share"],
                                 r["served_at_pstar"], r["cost_max"]])
        lines += _table(["class", "scenario", "rule", "unmet share", "stockout days", "spoiled share", "served at P*",
                         "highest cost"], body) + [""]

    lines += ["## Clearing excess stock: through the cost or by producing less", "",
              "The proposed rule without the band, with the band (excess above the limit cleared through the cost) "
              "and with the buffer (the cost goes back to P* inside the band, excess above the limit cleared by "
              "cutting the plan), after a glut (demand_down, plan_long, starting at the safety stock) and with an "
              "inherited stock of twice the class limit (no shock): the highest, final and lowest stock in days of "
              "planned supply, the lowest cost, the lowest planned supply and the total production, both over latent "
              "demand at P*, the day the stock came within 5% of the limit (inherited stock only; blank = outside the test horizon or "
              "not applicable), the share of the supply that spoiled, and the share of latent demand at the plan "
              "cost withdrawn (above 1 means a glut drawn down). Yearly replanning, noise-free.", ""]
    for eps in (0.5, 0.2):
        lines += [f"ε = {eps}:", ""]
        body = []
        for name in CLASSES:
            cases = (("demand_down", CLASSES[name]["safety_days"]), ("plan_long", CLASSES[name]["safety_days"]),
                     ("noise", 2 * CLASSES[name]["limit_days"]))
            for s, stock in cases:
                for rule in ("proposed", "proposed with band", "proposed with buffer"):
                    r = _find(rows, group="classes", product_class=name, rule=rule, epsilon=eps, replan=365,
                              scenario=s, stock_days=stock, noise=CLEAN)
                    case = s if s != "noise" else "inherited stock"
                    body.append([name, case, rule, r["stock_days_max"], r["stock_days_end"], r["stock_days_min"],
                                 r["cost_min"], r["plan_min"], r["produced_share"], r["clear_days"],
                                 r["spoiled_share"], r["served_at_pstar"]])
        lines += _table(["class", "case", "rule", "highest stock days", "final stock days", "lowest stock days",
                         "lowest cost", "lowest plan", "produced", "days to clear", "spoiled share", "served at P*"],
                        body) + [""]

    lines += ["## A supply cut absorbed by the stock", "",
              "Starting with a stock inside the band, half-way between the safety stock and the limit: the band rule "
              "against the buffer after the supply cut and the demand rise (yearly replanning, noisy runs): unmet "
              "share, stockout days, the highest cost and the final stock in days of planned supply.", ""]
    for eps in (0.5, 0.2):
        lines += [f"ε = {eps}:", ""]
        body = []
        for name, cls in CLASSES.items():
            for s in ("supply_shock", "demand_up"):
                for rule in ("proposed with band", "proposed with buffer"):
                    r = _find(rows, group="classes", product_class=name, rule=rule, epsilon=eps, replan=365,
                              scenario=s, stock_days=_start_stock(cls, "band"), noise=NOISY)
                    body.append([name, s, rule, r["unmet_share"], r["stockout_days"], r["cost_max"],
                                 r["stock_days_end"]])
        lines += _table(["class", "scenario", "rule", "unmet share", "stockout days", "highest cost",
                         "final stock days"], body) + [""]

    lines += ["## Semi-annual replanning", "",
              "The proposed rule at the baseline (lag 30, no shelf life, 7-day safety stock), yearly against "
              "semi-annual replanning, by the elasticity-estimate error m: worst unmet share over the four scenarios "
              "(noisy) and the replanning at which a plan 20% short settles (noise-free; blank = outside the test horizon).", ""]
    body = []
    for m in ELASTICITY_ERRORS:
        for r_days in (365, SEMESTER):
            cells = [str(m), str(r_days)]
            for eps in (0.2, 0.5, 1.0):
                pick = sel(group="semester", elasticity_error=m, replan=r_days, epsilon=eps)
                cells.append(max(r["unmet_share"] for r in pick if r["noise"] == NOISY))
                cells.append(next(r["q_settle_replans"] for r in pick
                                  if r["noise"] == CLEAN and r["scenario"] == "plan_short"))
            body.append(cells)
    lines += _table(["m", "replanning (days)", "worst unmet ε 0.2", "settles ε 0.2", "worst unmet ε 0.5",
                     "settles ε 0.5", "worst unmet ε 1", "settles ε 1"], body) + [""]
    lines += ["By product class: worst unmet share over the six scenarios (initial stock = the safety stock, "
              "noisy runs).", ""]
    body = []
    for name in CLASSES:
        for rule in rules:
            for r_days in (365, SEMESTER):
                cells = [name, rule, str(r_days)]
                for eps in (0.2, 0.5):
                    pick = sel(**safety(name), rule=rule, epsilon=eps, replan=r_days, noise=NOISY)
                    cells.append(max(r["unmet_share"] for r in pick))
                body.append(cells)
    lines += _table(["class", "rule", "replanning (days)", "worst unmet ε 0.2", "worst unmet ε 0.5"], body)
    return "\n".join(lines) + "\n"


def _simulate_all(configs: list[Config], chunk: int) -> list[dict]:
    rows: list[dict] = []
    for i in range(0, len(configs), chunk):
        batch = configs[i:i + chunk]
        traj = simulate(batch)
        rows += [run_metrics(c, traj, k) for k, c in enumerate(batch)]
    return rows


def _simulate_classes(entries: list[tuple[str, str, str, Config]], chunk: int) -> list[dict]:
    rows: list[dict] = []
    for i in range(0, len(entries), chunk):
        batch = entries[i:i + chunk]
        traj = simulate([c for *_, c in batch])
        rows += [{"group": g, "product_class": name, "rule": rule, **class_metrics(c, traj, k)}
                 for k, (g, name, rule, c) in enumerate(batch)]
    return rows


def _write_csv(rows: list[dict], path: Path, config_fields=RUN_FIELDS, metrics=METRICS) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(list(config_fields) + list(metrics))
        for r in rows:
            w.writerow([str(r[k]) for k in config_fields] + [_fmt(r[k]) for k in metrics])


def run(out_dir: Path, chunk: int = 512) -> None:
    rows = _simulate_all(grid(), chunk)
    sens = _simulate_all(sensitivity_grid(), chunk)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(rows, out_dir / "runs.csv")
    _write_csv(sens, out_dir / "proposed_sensitivity.csv")
    classes = _simulate_classes(class_grid(), chunk)
    _write_csv(classes, out_dir / "classes.csv", CLASS_COLUMNS, CLASS_METRICS)
    (out_dir / "summary.md").write_text(_summary(rows, sens) + _class_summary(classes), encoding="utf-8",
                                        newline="\n")
