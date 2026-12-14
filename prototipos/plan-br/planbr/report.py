"""The grid of economies and its outputs: results/economies.csv, goods_detail.csv, summary.md and the chart."""
import csv
import itertools
import math
from dataclasses import fields
from pathlib import Path

import numpy as np

import planbr  # noqa: F401
from planbr.charts import draw_all
from planbr.closure import plan_closure
from planbr.data import DATA_DIR, Economy, align_table, load_economy, load_goods_table
from planbr.economy import BUDGET_MODES, ECON_SCENARIOS, RULES, EconomySpec, goods_rows, run_economies

REPLANS = (365, 182)
SCALES = (1.0, 0.5, 2.0)
NOISES = (0.05, 0.0)
NOISY, CLEAN = NOISES
SPEC_FIELDS = [f.name for f in fields(EconomySpec)]
METRICS = ("drift_final", "drift_max", "d03_min", "d03_max", "d03_final", "d05_final", "ratio_max", "ratio_over_1pct",
           "unmet_share", "stockout_days", "worst_good_stockout_days", "spoiled_share", "served_at_pstar",
           "shortfall_at_pstar",
           "consumed_vs_2015", "reserve_year_max", "unspent_share", "settled_share", "worst_late_error")
GOODS_FIELDS = ("code", "name", "product_class", "scenario", "unmet_share", "stockout_days", "spoiled_share",
                "cost_min", "cost_max", "settles_at", "late_error")
RULE_NAMES = {"band": "stock band", "per_class": "by product class"}
DETAIL = dict(rule="per_class", budget_mode="plan", replan=365, elasticity_scale=1.0, noise=NOISY)


def grid() -> list[EconomySpec]:
    return [EconomySpec(*axes) for axes in itertools.product(RULES, BUDGET_MODES, ECON_SCENARIOS, REPLANS, SCALES,
                                                             NOISES)]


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
    out += ["| " + " | ".join(c if isinstance(c, str) else _fmt(c) for c in r) + " |" for r in rows]
    return out


def _shares(econ: Economy) -> list[list]:
    """Shares of the labour in household consumption: domestic only, and with imports at e."""
    dom, imp = econ.mip.final_dom["households"], econ.mip.final_imp["households"]
    domestic = econ.h_prod * dom
    full = domestic + (imp + econ.m * dom) / econ.e
    division = np.array([int(c[:2]) for c in econ.product_codes])
    groups = {"goods (69 products, divisions 01-33)": np.isin(np.arange(dom.size), econ.goods),
              "trade margin (45801)": np.arange(dom.size) == econ.margin_index,
              "energy, water, sewage (35-39)": (division >= 35) & (division <= 39)}
    groups["services (the rest)"] = ~np.any(list(groups.values()), axis=0)
    return [[name, float(domestic[m].sum() / domestic.sum()), float(full[m].sum() / full.sum())]
            for name, m in groups.items()]


def _summary(econ: Economy, table: list[dict], rows: list[dict], d2015: float) -> str:
    def sel(**want):
        return [r for r in rows if all(r[k] == v for k, v in want.items())]

    def one(**want):
        found = sel(**want)
        return found[0] if found else None

    counts = {c: sum(r["product_class"] == c for r in table) for c in ("perishable_slow", "perishable", "semidurable",
                                                                         "durable")}
    lines = ["# plan-br: summary", "",
             "69 storable consumer goods of the 2015 input-output matrix, simulated day by day for 10 years and linked "
             "by a voucher budget; the activity plan, the occupations it needs and d recomputed at every replanning. "
             f"With the 2015 plan, d (net, b 0.3) is {d2015:.4f}. We isolate the effect of a shared budget "
             "under two experimental inventory policies. One clears excess stock through the posted cost "
             "for every good. The other cuts production of nonperishables. For the joint production decision "
             "with resource constraints see [convergence-br](../../convergence-br/README.md). Budget modes: plan (d "
             "computed: the budget is the plan's value at plan cost), fixed (d fixed: the budget is 2015's and the plan "
             "is scaled to it), none (no budget, each good on its own: the control). Noisy runs have 5% demand noise, "
             "a path of its own for each good.", "", "## Setup", "",
             "Shares of the labour contained in household consumption, domestic labour only and with imports at the "
             "export labour that pays for them (e).", ""]
    lines += _table(["part", "domestic", "with imports"], _shares(econ)) + [""]
    lines += ["Product classes of the illustrative table (goods.csv): " + ", ".join(f"{c} {n}" for c, n in counts.items())
              + ".", ""]

    lines += ["## Does the aggregate plan drift?", "",
              "The plan's value at plan cost relative to 2015 (Σ P*·plan over Σ P*): final and largest deviation, and "
              "consumption against 2015's (d computed, elasticities as in goods.csv, noisy runs).", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            for rp in REPLANS:
                r = one(rule=rule, budget_mode="plan", scenario=s, replan=rp, elasticity_scale=1.0, noise=NOISY)
                if r:
                    body.append([RULE_NAMES[rule], s, str(rp), r["drift_final"], r["drift_max"], r["consumed_vs_2015"]])
    lines += _table(["rule", "scenario", "replanning (days)", "drift (final)", "largest drift", "consumed vs 2015"],
                    body) + [""]

    lines += ["## The deduction d plan by plan", "",
              "d (net) of the plan at day 0 and of every new plan, and the domestic occupations the plans need over "
              "2015's: the largest ratio and the number of plans needing more than 1% above them (d computed, yearly "
              "replanning, noisy runs). "
              "With d fixed, d stays at the 2015 value by construction; the last columns give its occupations.", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            r = one(rule=rule, budget_mode="plan", scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
            f = one(rule=rule, budget_mode="fixed", scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
            if r:
                body.append([RULE_NAMES[rule], s, r["d03_min"], r["d03_max"], r["d03_final"], r["d05_final"],
                             r["ratio_max"], str(r["ratio_over_1pct"]), f["ratio_max"] if f else None])
    lines += _table(["rule", "scenario", "lowest d (b 0.3)", "highest d (b 0.3)", "final d (b 0.3)", "final d (b 0.5)",
                     "largest occupations ratio", "plans over 1% above 2015's", "largest ratio, d fixed"],
                    body) + [""]

    lines += ["## Shortages and rationing", "",
              "Unmet share of latent demand (weighted by plan cost), stockout days (all goods, and the worst good), the "
              "share of the supply that spoiled, the demand at the plan cost, with the day's noise, not withdrawn (good "
              "by good, day by day: stockouts and rationing by a higher cost; unlike the unmet share it is not "
              "inflated where a cost falls near zero), the latent demand at the plan cost withdrawn, and consumption against 2015's (yearly "
              "replanning, noisy runs).", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            for mode in BUDGET_MODES:
                r = one(rule=rule, budget_mode=mode, scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
                if r:
                    body.append([RULE_NAMES[rule], s, mode, r["unmet_share"], str(r["stockout_days"]),
                                 str(r["worst_good_stockout_days"]), r["spoiled_share"], r["shortfall_at_pstar"],
                                 r["served_at_pstar"], r["consumed_vs_2015"]])
    lines += _table(["rule", "scenario", "budget", "unmet share", "stockout days", "worst good", "spoiled share",
                     "shortfall at P*", "served at P*", "consumed vs 2015"], body) + [""]

    lines += ["## The reserve fund and unspent vouchers", "",
              "The largest absolute annual difference between vouchers spent and the plan value of withdrawals, "
              "divided by 2015's total occupations, and the share "
              "of the vouchers meant for goods that stockouts left unspent (yearly replanning, noisy runs).", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            for mode in ("plan", "fixed"):
                r = one(rule=rule, budget_mode=mode, scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
                if r:
                    body.append([RULE_NAMES[rule], s, mode, r["reserve_year_max"], r["unspent_share"]])
    lines += _table(["rule", "scenario", "budget", "largest yearly gap / 2015 occupations", "unspent share"], body) + [""]

    lines += ["## Do the goods' plans settle?", "",
              "The share of goods whose plan error stays within 5% for at least the last two replannings, and the "
              "largest late plan error of any good (d computed, noise-free).", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            for rp in REPLANS:
                r = one(rule=rule, budget_mode="plan", scenario=s, replan=rp, elasticity_scale=1.0, noise=CLEAN)
                if r:
                    body.append([RULE_NAMES[rule], s, str(rp), r["settled_share"], r["worst_late_error"]])
    lines += _table(["rule", "scenario", "replanning (days)", "goods settled", "largest late error"], body) + [""]

    lines += ["## Sensitivity to the elasticities", "",
              "Every elasticity of goods.csv times 0.5 and times 2: the worst unmet share and the lowest consumption "
              "against 2015's over the four scenarios, the largest drift and the lowest share of goods settled (d "
              "computed, yearly replanning, noisy runs).", ""]
    body = []
    for rule in RULES:
        for scale in SCALES:
            pick = sel(rule=rule, budget_mode="plan", replan=365, elasticity_scale=scale, noise=NOISY)
            if pick:
                body.append([RULE_NAMES[rule], f"{scale:g}", max(r["unmet_share"] for r in pick),
                             min(r["consumed_vs_2015"] for r in pick), max(r["drift_max"] for r in pick),
                             min(r["settled_share"] for r in pick)])
    lines += _table(["rule", "elasticity × ", "worst unmet", "lowest consumed vs 2015", "largest drift",
                     "fewest goods settled"], body) + [""]

    lines += ["## Without the budget", "",
              "Each good on its own (no budget) against the budget with d computed: unmet share, stockout days and the "
              "share of goods settled (yearly replanning, noisy runs). The difference is what the budget's cross "
              "effects add.", ""]
    body = []
    for rule in RULES:
        for s in ECON_SCENARIOS:
            a = one(rule=rule, budget_mode="none", scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
            b = one(rule=rule, budget_mode="plan", scenario=s, replan=365, elasticity_scale=1.0, noise=NOISY)
            if a and b:
                body.append([RULE_NAMES[rule], s, a["unmet_share"], b["unmet_share"], str(a["stockout_days"]),
                             str(b["stockout_days"]), a["settled_share"], b["settled_share"]])
    lines += _table(["rule", "scenario", "unmet, no budget", "unmet, budget", "stockout days, no budget",
                     "stockout days, budget", "settled, no budget", "settled, budget"], body)
    return "\n".join(lines) + "\n"


def _write_csv(rows: list[dict], path: Path, columns) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns)
        for r in rows:
            w.writerow([_fmt(r[k]) if not isinstance(r[k], str) else r[k] for k in columns])


def run(out_dir: Path, data_dir: Path = DATA_DIR) -> None:
    econ = load_economy(data_dir)
    table = align_table(econ, load_goods_table())
    d2015 = plan_closure(econ, np.ones(len(table))).d[0.3]
    rows = run_economies(econ, table, grid())
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(rows, out_dir / "economies.csv", SPEC_FIELDS + list(METRICS))
    detail = [r for s in ECON_SCENARIOS for r in goods_rows(econ, table, EconomySpec(scenario=s, **DETAIL))]
    for s_rows, s in zip([detail[i:i + len(table)] for i in range(0, len(detail), len(table))], ECON_SCENARIOS):
        for r in s_rows:
            r["economy_scenario"] = s
    _write_csv(detail, out_dir / "goods_detail.csv", ("economy_scenario",) + GOODS_FIELDS)
    (out_dir / "summary.md").write_text(_summary(econ, table, rows, d2015), encoding="utf-8", newline="\n")
    draw_all(out_dir / "charts", econ, table, d2015)
