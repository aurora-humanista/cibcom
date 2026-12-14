"""Prints every number the documents quote, with where it comes from: (label, file, row, value).

The documents are written from this output, not from reading the tables. Usage: python scripts/claims.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

CLAIMS = [  # (label, filter on economies.csv, field)
    ("band, plan, demand_shift, yearly: drift", dict(rule="band", budget_mode="plan", scenario="demand_shift", replan="365"), "drift_final"),
    ("band, plan, demand_shift, yearly: consumed vs 2015", dict(rule="band", budget_mode="plan", scenario="demand_shift", replan="365"), "consumed_vs_2015"),
    ("band, plan, demand_shift, yearly: occupations ratio", dict(rule="band", budget_mode="plan", scenario="demand_shift", replan="365"), "ratio_max"),
    ("band, plan, demand_shift, yearly: final d 0.3", dict(rule="band", budget_mode="plan", scenario="demand_shift", replan="365"), "d03_final"),
    ("band, plan, demand_shift, yearly: final d 0.5", dict(rule="band", budget_mode="plan", scenario="demand_shift", replan="365"), "d05_final"),
    ("band, fixed, demand_shift, yearly: occupations ratio", dict(rule="band", budget_mode="fixed", scenario="demand_shift", replan="365"), "ratio_max"),
    ("band, plan, supply_cut, yearly: reserve", dict(rule="band", budget_mode="plan", scenario="supply_cut", replan="365"), "reserve_year_max"),
    ("per_class, plan, plan_mix, yearly: reserve", dict(rule="per_class", budget_mode="plan", scenario="plan_mix", replan="365"), "reserve_year_max"),
    ("band, plan, plan_mix, yearly: reserve", dict(rule="band", budget_mode="plan", scenario="plan_mix", replan="365"), "reserve_year_max"),
    ("per_class, plan, plan_mix, yearly: shortfall", dict(rule="per_class", budget_mode="plan", scenario="plan_mix", replan="365"), "shortfall_at_pstar"),
    ("band, plan, plan_mix, yearly: shortfall", dict(rule="band", budget_mode="plan", scenario="plan_mix", replan="365"), "shortfall_at_pstar"),
    ("band, plan, supply_cut, yearly: shortfall", dict(rule="band", budget_mode="plan", scenario="supply_cut", replan="365"), "shortfall_at_pstar"),
]


def main() -> int:
    with open(RESULTS / "economies.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    base = dict(elasticity_scale="1.0000", noise="0.0500")
    for label, want, field in CLAIMS:
        want = {**base, **want}
        found = [(i + 2, r) for i, r in enumerate(rows) if all(r[k] == v for k, v in want.items())]
        if len(found) != 1:
            print(f"{label}: {len(found)} rows match {want}", file=sys.stderr)
            return 1
        line, r = found[0]
        print(f"{label} | economies.csv:{line} | {field} = {r[field]}")
    # the largest and smallest over groups of rows
    def over(field, fn, **want):
        pick = [r for r in rows if all(r[k] == v for k, v in want.items())]
        return fn(float(r[field]) for r in pick), len(pick)
    for label, field, fn, want in [
        ("band, all specs: worst unmet share", "unmet_share", max, dict(rule="band")),
        ("per_class, all specs: worst unmet share", "unmet_share", max, dict(rule="per_class")),
        ("band, all specs: lowest settled share", "settled_share", min, dict(rule="band")),
        ("per_class, all specs: lowest settled share", "settled_share", min, dict(rule="per_class")),
        ("band, plan: largest absolute yearly gap", "reserve_year_max", max, dict(rule="band", budget_mode="plan")),
        ("band, fixed: largest absolute yearly gap", "reserve_year_max", max, dict(rule="band", budget_mode="fixed")),
        ("band, none: largest absolute yearly gap", "reserve_year_max", max, dict(rule="band", budget_mode="none")),
        ("per_class, plan: largest absolute yearly gap", "reserve_year_max", max, dict(rule="per_class", budget_mode="plan")),
        ("per_class, fixed: largest absolute yearly gap", "reserve_year_max", max, dict(rule="per_class", budget_mode="fixed")),
        ("per_class, none: largest absolute yearly gap", "reserve_year_max", max, dict(rule="per_class", budget_mode="none")),
        ("band, plan, all specs: largest drift", "drift_max", max, dict(rule="band", budget_mode="plan")),
        ("per_class, plan, all specs: largest drift", "drift_max", max, dict(rule="per_class", budget_mode="plan")),
        ("band, plan, all specs: lowest d 0.3", "d03_min", min, dict(rule="band", budget_mode="plan")),
        ("band, plan, all specs: highest d 0.3", "d03_max", max, dict(rule="band", budget_mode="plan")),
        ("per_class, plan, all specs: lowest d 0.3", "d03_min", min, dict(rule="per_class", budget_mode="plan")),
        ("per_class, plan, all specs: highest d 0.3", "d03_max", max, dict(rule="per_class", budget_mode="plan")),
        ("band, all specs: largest shortfall", "shortfall_at_pstar", max, dict(rule="band")),
        ("per_class, all specs: largest shortfall", "shortfall_at_pstar", max, dict(rule="per_class")),
    ]:
        value, n = over(field, fn, **want)
        print(f"{label} | economies.csv ({n} rows) | {field} = {value:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
