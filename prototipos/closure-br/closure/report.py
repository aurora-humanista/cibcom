"""Runs the whole computation and writes results/structure.md, results/closure.md and
results/closure.csv."""
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from closure.categories import CATEGORIES, Split, load_rules, split
from closure.closure import (
    READINGS,
    adjust_individual_share,
    average_burden,
    deduction,
    net_burden_median,
    rescale_common_share,
)
from closure.ibge import FINAL_USES, Mip, load_employed, load_mip, load_population, load_tru_va
from closure.model import (
    FinalUseCosts,
    embodied_by_product,
    final_use_costs,
    imports_per_unit,
    labour_coefficients,
    leontief_inverse,
)
from closure.sources import DATA_FILES

RULES = Path(__file__).resolve().parents[1] / "categories.csv"
VARIANTS = ("base", "private_in_minimos")
BASELINE = {"variant": "base", "phi": 0.0, "mode": "spread", "reserve": 0.04, "mu": 1.0,
            "ne_basis": "persons", "sigma": 0.0, "supplements": 0.0, "employment_ne": None}
B_VALUES = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6)
CSV_COLUMNS = ("scenario", "variant", "phi", "mode", "reserve", "mu", "ne_basis", "sigma", "supplements",
               "employment_ne", "b", "reading", "c", "f", "d", "net_burden_median", "average_burden", "valid")
USE_NAMES = {"exports": "Exports", "government": "Government consumption", "npish": "NPISH consumption",
             "households": "Household consumption", "gfcf": "Gross fixed capital formation",
             "inventories": "Changes in inventories"}
CATEGORY_NAMES = {"individual": "Individual consumption (paid in VT)", "minimos": "Mínimos (proxy)",
                  "administration": "Administration and collective services", "investment": "Investment",
                  "external_balance": "External balance"}


def scenarios() -> list[tuple[str, dict]]:
    out = [("baseline", dict(BASELINE))]

    def add(name: str, **change):
        out.append((name, {**BASELINE, **change}))

    add("median income 0.9 of mean", mu=0.9)
    add("median income 1.1 of mean", mu=1.1)
    add("N/E with occupations as E", ne_basis="occupations")
    for phi in (0.3, 0.5, 0.7):
        add(f"replacement {phi} spread", phi=phi)
    for phi in (0.3, 0.5, 0.7):
        add(f"replacement {phi} limit", phi=phi, mode="limit")
    add("private health and education in Mínimos", variant="private_in_minimos")
    add("reserve 3%", reserve=0.03)
    add("reserve 5%", reserve=0.05)
    for sigma in (0.05, 0.10, 0.15):
        add(f"paid non-production labour {sigma:.0%} of L", sigma=sigma)
    for s in (0.10, 0.20):
        add(f"B supplements +{s:.0%} of B·N", supplements=s)
    favourable = {"phi": 0.7, "mode": "limit", "reserve": 0.03, "mu": 0.9}
    add("all favourable combined", **favourable, ne_basis="occupations")
    for ne in (2.0, 1.8, 1.6):
        add(f"employment N/E {ne}", employment_ne=ne)
    for ne in (1.8, 1.6):
        add(f"all favourable, employment N/E {ne}", **favourable, employment_ne=ne)
    return out


@dataclass(frozen=True)
class Inputs:
    mip: Mip
    occupations: np.ndarray
    population: float
    employed: float
    h_activity: np.ndarray  # occupation-years embodied per R$ million of each activity's output
    costs: FinalUseCosts
    splits: dict[str, Split]


def load_inputs(data_dir: Path) -> Inputs:
    paths = {key: data_dir / name for key, name in DATA_FILES.items()}
    missing = [str(p) for p in paths.values() if not p.exists()]
    if missing:
        raise FileNotFoundError(f"missing {', '.join(missing)}: run scripts/fetch.py")
    mip = load_mip(paths["mip"])
    codes = [code for code, _ in mip.activities]
    output, occupations = load_tru_va(paths["tru"], codes)
    linv = leontief_inverse(mip.A)
    l = labour_coefficients(output, occupations, codes)
    costs = final_use_costs(mip, embodied_by_product(l, linv, mip.D), imports_per_unit(mip.Bm, linv, mip.D))
    products = [code for code, _ in mip.products]
    splits = {v: split(costs, load_rules(RULES, v), products) for v in VARIANTS}
    return Inputs(mip, occupations, load_population(paths["population"]), load_employed(paths["employed"]),
                  l @ linv, costs, splits)


def _check_scenario(name: str, p: dict) -> None:
    if not 0 <= p["reserve"] < 1:
        raise ValueError(f"scenario '{name}': reserve must be in [0, 1), got {p['reserve']}")
    if not p["mu"] > 0:
        raise ValueError(f"scenario '{name}': mu must be positive, got {p['mu']}")
    if p["employment_ne"] is not None and not p["employment_ne"] > 0:
        raise ValueError(f"scenario '{name}': employment_ne must be positive, got {p['employment_ne']}")


def evaluate(inputs: Inputs, name: str, p: dict) -> list[dict]:
    _check_scenario(name, p)
    sp = inputs.splits[p["variant"]]
    f_common = 1.0 - adjust_individual_share(sp.c, sp.i_fixed, p["phi"], p["mode"], 0.0)
    e_count = inputs.employed if p["ne_basis"] == "persons" else inputs.occupations.sum()
    n_over_e = inputs.population / e_count
    if p["employment_ne"] is not None:
        # more people at work than in 2015; the common uses keep their size, the reserve its share
        f_common = rescale_common_share(f_common, (inputs.population / inputs.employed) / p["employment_ne"])
        n_over_e = p["employment_ne"]
    f = f_common + p["reserve"]
    if f >= 1:
        raise ValueError(f"scenario '{name}': the reserve leaves nothing for individual consumption (f = {f:.4f})")
    c = 1.0 - f
    rows = []
    for b in B_VALUES:
        for reading in READINGS:
            d = deduction(f, b, p["mu"], n_over_e, reading, p["sigma"], p["supplements"])
            rows.append({"scenario": name, **p, "b": b, "reading": reading, "c": c, "f": f, "d": d,
                         "net_burden_median": net_burden_median(d, b, reading),
                         "average_burden": average_burden(f, p["sigma"]), "valid": 0 <= d < 1})
    return rows


def _fmt(x) -> str:
    if x is None:
        return ""  # employment_ne: 2015 employment
    return f"{x:.6f}" if isinstance(x, float) else str(x)


def _write_csv(rows: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CSV_COLUMNS)
        for r in rows:
            w.writerow([_fmt(r[k]) for k in CSV_COLUMNS])


def _d_cell(d: float) -> str:
    return f"{d:.3f}" if 0 <= d < 1 else f"{d:.3f} (invalid: d ≥ 1)"


def lower_bound(n_over_e: float) -> str:
    """The caption of the closure tables; n_over_e = residents per employed person in 2015."""
    return ("On the costs it leaves out, d is a lower bound: care by entitlement, the age and disability "
            "supplements of B and paid study hours are paid by d but have no line in the 2015 final "
            "demand (the \"paid non-production labour\" and \"B supplements\" rows show their effect). On "
            "replacement the baseline is an upper estimate: it counts all of gross fixed capital "
            "formation as common-fund investment (φ = 0), while Algoritmos §2 puts replacement inside the "
            "cost of goods; the \"replacement\" rows, a lower μ and occupations as E lower d, and "
            "\"all favourable combined\" applies them all at once. Employment is 2015's "
            f"({n_over_e:.3f} residents per employed person) except in the \"employment\" rows, where more "
            "people work, the common uses keep their 2015 size and the extra labour goes to individual "
            "consumption.")


def _closure_md(rows: list[dict], n_over_e: float) -> str:
    """n_over_e: residents per employed person in 2015, for the caption."""
    by = {(r["scenario"], r["b"], r["reading"]): r for r in rows}
    names = list(dict.fromkeys(r["scenario"] for r in rows))
    out = [
        "# Closure with Brazil's 2015 data",
        "",
        "Baseline: the IBGE 2015 structure as it is (no replacement moved into the cost of goods, φ = 0), "
        "reserve fund 4% of labour, median income equal to the mean (μ = 1), N/E = population / employed "
        "persons, Mínimos = public health, education and social assistance plus NPISH consumption, ΔS = 0. "
        "B = b × median income, read gross or net of d. The median income μ and the N/E basis enter the "
        "formulas only as μ·N/E, so their sensitivity rows move the same lever.",
        "",
        lower_bound(n_over_e),
        "",
        "## Baseline",
        "",
        "| b | d (gross reading) | net burden, median worker | d (net reading) | net burden, median worker "
        "| average burden |",
        "|---|---|---|---|---|---|",
    ]
    for b in B_VALUES:
        g, n = by[("baseline", b, "gross")], by[("baseline", b, "net")]
        out.append(f"| {b:.1f} | {_d_cell(g['d'])} | {g['net_burden_median']:.3f} | {_d_cell(n['d'])} "
                   f"| {n['net_burden_median']:.3f} | {g['average_burden']:.3f} |")
    for b in (0.3, 0.5):
        out += ["", f"## Sensitivity at b = {b}", "", lower_bound(n_over_e), "",
                "| scenario | f | d (gross) | net burden, median worker (gross) | d (net) "
                "| net burden, median worker (net) | average burden |",
                "|---|---|---|---|---|---|---|"]
        for name in names:
            g, n = by[(name, b, "gross")], by[(name, b, "net")]
            out.append(f"| {name} | {g['f']:.3f} | {_d_cell(g['d'])} | {g['net_burden_median']:.3f} "
                       f"| {_d_cell(n['d'])} | {n['net_burden_median']:.3f} | {g['average_burden']:.3f} |")
    return "\n".join(out) + "\n"


def _structure_md(inputs: Inputs, hours_per_year: float | None = None) -> str:
    occ = inputs.occupations.sum()
    costs = inputs.costs
    out = [
        "# Structure of labour in Brazil, 2015",
        "",
        "Labour in occupation-years (IBGE \"Fator trabalho (ocupações)\"); money in R$ of 2015 at basic prices.",
        "",
        "| quantity | value |",
        "|---|---|",
        f"| occupations (TRU 2015) | {occ:,.0f} |",
        f"| employed persons (PNAD Contínua 2015, mean of 4 quarters) | {inputs.employed:,.0f} |",
        f"| population (2015 estimate) | {inputs.population:,.0f} |",
        f"| N/E with employed persons | {inputs.population / inputs.employed:.3f} |",
        f"| N/E with occupations | {inputs.population / occ:.3f} |",
        f"| e: net export earnings per occupation-year of export labour | R$ {costs.e * 1e6:,.0f} |",
        *([f"| labour in hours, at {hours_per_year:,.0f} hours per occupation-year (display only) "
           f"| {occ * hours_per_year / 1e6:,.0f} million hours |"] if hours_per_year else []),
        "",
        "## Labour by final use",
        "",
        "Domestic labour embodied in each final use, the imports it pulls (final and intermediate) "
        "converted at e, and its share of all domestic labour. The exports' own imports are netted in e.",
        "",
        "| final use | domestic (million occupation-years) | imports at e (million) | share of domestic labour |",
        "|---|---|---|---|",
    ]
    for k in FINAL_USES:
        dom = costs.domestic[k].sum()
        out.append(f"| {USE_NAMES[k]} | {dom / 1e6:.3f} | {costs.imported[k].sum() / costs.e / 1e6:.3f} "
                   f"| {dom / occ:.3f} |")
    for v in VARIANTS:
        sp = inputs.splits[v]
        out += ["", f"## Cibcom categories, variant \"{v}\"", "",
                "| category | million occupation-years | share |", "|---|---|---|"]
        for cat in (*CATEGORIES, "external_balance"):
            val = sp.occupation_years[cat]
            out.append(f"| {CATEGORY_NAMES[cat]} | {val / 1e6:.3f} | {val / sp.total:.3f} |")
        out += ["", f"c = {sp.c:.3f}, f = {sp.f:.3f}, i = {sp.i:.3f} (gross fixed capital formation "
                f"{sp.i_fixed:.3f}, the replacement base, plus changes in inventories {sp.i - sp.i_fixed:.3f}); "
                f"individual consumption per person: "
                f"{sp.occupation_years['individual'] / inputs.population:.4f} occupation-years."]
    order = np.argsort(inputs.h_activity)[::-1]
    out += ["", "## Embodied labour per R$ million of output", "",
            "| activity | occupation-years per R$ million |", "|---|---|"]
    acts = inputs.mip.activities
    for j in [*order[:10], *order[-5:]]:
        code, name = acts[j]
        out.append(f"| {code} {name} | {inputs.h_activity[j]:.2f} |")
    out.append("")
    out.append("(The 10 highest, then the 5 lowest.)")
    return "\n".join(out) + "\n"


def run(data_dir: Path, out_dir: Path, hours_per_year: float | None = None) -> None:
    """hours_per_year: optional, to show total labour in hours as well; it changes no result (d and
    every share are ratios of labour, the same in occupation-years or in uniform hours)."""
    inputs = load_inputs(Path(data_dir))
    rows = [row for name, p in scenarios() for row in evaluate(inputs, name, p)]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(rows, out_dir / "closure.csv")
    (out_dir / "closure.md").write_text(_closure_md(rows, inputs.population / inputs.employed), encoding="utf-8",
                                        newline="\n")
    (out_dir / "structure.md").write_text(_structure_md(inputs, hours_per_year), encoding="utf-8", newline="\n")
