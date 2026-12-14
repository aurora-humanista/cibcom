"""Maps final uses to Cibcom's categories (rules in categories.csv) and splits labour among them."""
import csv
import os
import re
from dataclasses import dataclass

from closure.ibge import FINAL_USES
from closure.model import FinalUseCosts

CATEGORIES = ("individual", "minimos", "administration", "investment")
MAPPED_USES = tuple(u for u in FINAL_USES if u != "exports")  # exports pay for imports instead
_PRODUCT = re.compile(r"^\d{5}$")


def _check_row(row: dict, path) -> None:
    text = ",".join(row[k] for k in ("variant", "final_use", "product", "category"))
    problems = []
    if row["final_use"] not in MAPPED_USES:
        problems.append(f"final_use must be one of {', '.join(MAPPED_USES)}")
    if row["product"] != "*" and not _PRODUCT.match(row["product"]):
        problems.append("product must be a 5-digit MIP code or *")
    if row["category"] not in CATEGORIES:
        problems.append(f"category must be one of {', '.join(CATEGORIES)}")
    if problems:
        raise ValueError(f"{path}: bad row '{text}': {'; '.join(problems)}")


def load_rules(path: str | os.PathLike, variant: str) -> dict[tuple[str, str], str]:
    """(final_use, product code or "*") -> category. A variant other than "base" starts from
    the base rules and overrides them with its own rows. Every row of the file is checked, and
    every mapped final use must have a "*" rule."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        _check_row(row, path)
    variants = {row["variant"] for row in rows}
    if variant not in variants:
        raise ValueError(f"unknown variant '{variant}' (known: {', '.join(sorted(variants))})")
    rules: dict[tuple[str, str], str] = {}
    for wanted in ("base", variant) if variant != "base" else ("base",):
        for row in rows:
            if row["variant"] == wanted:
                rules[(row["final_use"], row["product"])] = row["category"]
    missing = [use for use in MAPPED_USES if (use, "*") not in rules]
    if missing:
        raise ValueError(f"{path}: no '*' rule for {', '.join(missing)} (variant '{variant}')")
    return rules


@dataclass(frozen=True)
class Split:
    occupation_years: dict[str, float]  # the four categories plus "external_balance"
    total: float
    c: float  # individual consumption share
    i: float  # investment share (gross fixed capital formation and changes in inventories)
    f: float  # 1 - c: everything paid by the deduction d (before B)
    i_fixed: float  # gross fixed capital formation alone: the base of the replacement adjustment


def split(costs: FinalUseCosts, rules: dict[tuple[str, str], str], product_codes: list[str]) -> Split:
    """Every use other than exports costs its domestic labour plus its imports at e; the export
    labour left after paying those imports is the external balance."""
    unknown = sorted({p for (_use, p) in rules if p != "*" and p not in set(product_codes)})
    if unknown:
        raise ValueError(f"rules name products that are not in the MIP: {', '.join(unknown)}")
    totals = {c: 0.0 for c in CATEGORIES}
    paid_imports = 0.0
    for use, domestic in costs.domestic.items():
        if use == "exports":
            continue
        for p, code in enumerate(product_codes):
            category = rules.get((use, code)) or rules[(use, "*")]
            imports = costs.imported[use][p] / costs.e
            totals[category] += domestic[p] + imports
            paid_imports += imports
    totals["external_balance"] = costs.domestic["exports"].sum() - paid_imports
    total = sum(totals.values())
    c = totals["individual"] / total
    fixed = costs.domestic["gfcf"].sum() + costs.imported["gfcf"].sum() / costs.e
    return Split(occupation_years=totals, total=total, c=c, i=totals["investment"] / total, f=1.0 - c,
                 i_fixed=fixed / total)
