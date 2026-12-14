"""The plan's closure: the labour a goods plan needs and the deduction d it implies.

Household final demand = the other household products at 2015 + each good at its plan level + the trade
margin moving with the goods; every other final use stays at 2015. The labour of each final use counts
its imports at e, as closure-br does, and Algoritmos §5 takes gross income as the hours worked, so d is
computed over the labour the plan itself needs, with the common uses (investment, Mínimos,
administration, external balance) at their 2015 size: when the plan changes the goods' imports, exports
change to pay for them, so the external balance stays where it was. The domestic occupations the plan
needs (that extra export labour included), against 2015's, are the labour constraint of Planos de
Produção §2, reported as a feasibility signal.
"""
from dataclasses import dataclass, replace

import numpy as np

import planbr  # noqa: F401
from closure.categories import split
from closure.closure import adjust_individual_share, deduction
from closure.model import final_use_costs
from planbr.data import DAYS, Economy

B_VALUES = (0.3, 0.5)
RESERVE = 0.04  # closure-br's baseline reserve fund
READING = "net"


@dataclass(frozen=True)
class PlanClosure:
    c: float                     # individual-consumption share of all labour, after the reserve
    f: float                     # everything paid by d before B: the common uses and the reserve
    d: dict                      # b -> d, net reading
    occupations_required: float  # domestic occupation-years the plan needs
    ratio: float                 # over 2015's occupations
    individual_labour: float
    total_labour: float


def plan_closure(econ: Economy, plan: np.ndarray) -> PlanClosure:
    """plan: each good's planned supply relative to its 2015 household consumption (69 values)."""
    plan = np.asarray(plan, dtype=float)
    if plan.shape != econ.cons_dom.shape:
        raise ValueError(f"plan needs {econ.cons_dom.size} values, got {plan.shape}")
    mip = econ.mip
    dom, imp = mip.final_dom["households"].copy(), mip.final_imp["households"].copy()
    dom[econ.goods] = econ.cons_dom * DAYS * plan
    imp[econ.goods] = econ.cons_imp * DAYS * plan
    moving = float(econ.margin_share @ plan)
    dom[econ.margin_index] = econ.margin_dom_total * DAYS * moving
    imp[econ.margin_index] = econ.margin_imp_total * DAYS * moving
    final_dom = {**mip.final_dom, "households": dom}
    final_imp = {**mip.final_imp, "households": imp}
    costs = final_use_costs(replace(mip, final_dom=final_dom, final_imp=final_imp), econ.h_prod, econ.m)
    sp = split(costs, econ.rules, econ.product_codes)
    # exports pay for the plan's extra imports: the external balance keeps its 2015 size
    extra_exports = econ.external_balance_2015 - sp.occupation_years["external_balance"]
    total = sp.total + extra_exports
    c = sp.occupation_years["individual"] / total
    f = 1.0 - adjust_individual_share(c, 0.0, 0.0, "spread", 0.0) + RESERVE
    n_over_e = econ.population / econ.employed
    d = {b: deduction(f, b, 1.0, n_over_e, READING) for b in B_VALUES}
    occupations = float(econ.h_prod @ sum(final_dom.values())) + extra_exports
    return PlanClosure(c=1.0 - f, f=f, d=d, occupations_required=occupations,
                       ratio=occupations / econ.occupations_2015,
                       individual_labour=sp.occupation_years["individual"], total_labour=total)
