"""The 69 storable consumer goods of the 2015 input-output matrix: units, trade margin, imports, plan cost.

A good is a product of the MIP with IBGE division up to 33 (agriculture, mining, manufacturing) and
household consumption. Its unit is one day of 2015 household consumption of that product, domestic and
imported, at basic prices, so latent demand at the plan cost is 1 a day. The trade margin (product 45801,
the distribution that delivers the goods) is spread over the goods by the value of their consumption and
moves with them. Imports cost the export labour that pays for them (e, as in closure-br). The plan cost
P* of a good is the occupation-years in one unit: domestic labour, imports at e and its share of the
margin, with FAA = 1. Money is in R$ million of 2015, labour in occupation-years.
"""
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import planbr  # noqa: F401  (puts closure-br and equilibrium-cost on sys.path)
from closure.categories import load_rules
from closure.ibge import Mip
from closure.model import imports_per_unit, leontief_inverse
from closure.report import load_inputs

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT.parent / "closure-br" / "data"
RULES = ROOT.parent / "closure-br" / "categories.csv"
GOODS_TABLE = ROOT / "goods.csv"
MARGIN = "45801"
DAYS = 365
LAST_GOODS_DIVISION = 33


@dataclass(frozen=True)
class Economy:
    mip: Mip
    product_codes: list[str]
    goods: np.ndarray            # product indices of the 69 goods
    codes: list[str]
    names: list[str]
    cons_dom: np.ndarray         # R$ million a day of 2015 household consumption, domestic, per good
    cons_imp: np.ndarray         # the same, imported
    margin_index: int
    margin_dom_total: float      # R$ million a day of the household trade margin (it has no imports)
    margin_imp_total: float
    margin_share: np.ndarray     # each good's share of the margin, by the value of its consumption
    pstar: np.ndarray            # occupation-years in one unit (one day of 2015 consumption), per good
    other_household_labour: float  # occupation-years a year of the other household products (services...)
    h_prod: np.ndarray           # occupation-years embodied per R$ million of domestic final demand, per product
    m: np.ndarray                # R$ million of imported inputs per R$ million of domestic final demand
    e: float                     # R$ million of net export earnings per occupation-year of export labour
    occupations_2015: float
    external_balance_2015: float   # occupation-years: 2015's export labour minus the imports it pays for
    population: float
    employed: float
    rules: dict


def load_economy(data_dir: Path = DATA_DIR) -> Economy:
    inputs = load_inputs(Path(data_dir))
    mip = inputs.mip
    codes = [code for code, _ in mip.products]
    linv = leontief_inverse(mip.A)
    h_prod = inputs.h_activity @ mip.D  # l·(I − A)⁻¹·D, closure-br's embodied_by_product
    m = imports_per_unit(mip.Bm, linv, mip.D)
    e = inputs.costs.e
    dom, imp = mip.final_dom["households"], mip.final_imp["households"]
    goods = np.array([i for i, c in enumerate(codes) if int(c[:2]) <= LAST_GOODS_DIVISION and dom[i] + imp[i] > 0])
    margin = codes.index(MARGIN)

    def labour(d: np.ndarray, i: np.ndarray, idx) -> np.ndarray:
        """Occupation-years of domestic purchases d and imported purchases i of products idx."""
        return h_prod[idx] * d + (i + m[idx] * d) / e

    cons_dom, cons_imp = dom[goods] / DAYS, imp[goods] / DAYS
    value = cons_dom + cons_imp
    share = value / value.sum()
    margin_day = float(labour(np.array([dom[margin] / DAYS]), np.array([imp[margin] / DAYS]), [margin])[0])
    pstar = labour(cons_dom, cons_imp, goods) + margin_day * share
    others = np.setdiff1d(np.arange(len(codes)), np.append(goods, margin))
    return Economy(mip=mip, product_codes=codes, goods=goods, codes=[codes[i] for i in goods],
                   names=[mip.products[i][1] for i in goods], cons_dom=cons_dom, cons_imp=cons_imp,
                   margin_index=margin, margin_dom_total=dom[margin] / DAYS, margin_imp_total=imp[margin] / DAYS,
                   margin_share=share, pstar=pstar,
                   other_household_labour=float(labour(dom[others], imp[others], others).sum()),
                   h_prod=h_prod, m=m, e=e, occupations_2015=float(inputs.occupations.sum()),
                   external_balance_2015=float(inputs.splits["base"].occupation_years["external_balance"]),
                   population=inputs.population, employed=inputs.employed, rules=load_rules(RULES, "base"))


def load_goods_table(path: Path = GOODS_TABLE) -> list[dict]:
    """The illustrative table of product classes and elasticities (lines starting with # are comments)."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    return [{"code": r["code"], "name": r["name"], "product_class": r["product_class"],
             "elasticity": float(r["elasticity"])} for r in rows]


def align_table(econ: Economy, table: list[dict]) -> list[dict]:
    """The goods table in the economy's order, matched by product code (its rows may be in any order)."""
    by_code = {r["code"]: r for r in table}
    if sorted(by_code) != sorted(econ.codes) or len(by_code) != len(table):
        missing = sorted(set(econ.codes) - set(by_code))
        extra = sorted(set(by_code) - set(econ.codes))
        raise ValueError(f"goods table does not list the {len(econ.codes)} goods once each "
                         f"(missing: {', '.join(missing) or 'none'}; unknown: {', '.join(extra) or 'none'})")
    return [by_code[code] for code in econ.codes]
