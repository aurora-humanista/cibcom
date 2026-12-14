"""Leontief model: embodied labour per product and the labour cost of each final use.

Labour is counted in occupation-years (IBGE "Fator trabalho (ocupações)"); money in R$ million
of 2015 at basic prices.
"""
from dataclasses import dataclass

import numpy as np

from closure.ibge import Mip


def leontief_inverse(A: np.ndarray) -> np.ndarray:
    return np.linalg.inv(np.eye(A.shape[0]) - A)


def labour_coefficients(output: np.ndarray, occupations: np.ndarray, activity_codes: list[str]) -> np.ndarray:
    """Occupations per R$ million of output, per activity."""
    bad = [code for code, x in zip(activity_codes, output) if not x > 0]
    if bad:
        raise ValueError(f"activities with output <= 0: {', '.join(bad)}")
    return occupations / output


def embodied_by_product(l: np.ndarray, linv: np.ndarray, D: np.ndarray) -> np.ndarray:
    """Occupation-years embodied per R$ million of domestic final demand, per product."""
    return l @ linv @ D


def imports_per_unit(Bm: np.ndarray, linv: np.ndarray, D: np.ndarray) -> np.ndarray:
    """R$ million of imported inputs pulled per R$ million of domestic final demand, per product."""
    return np.ones(Bm.shape[0]) @ Bm @ linv @ D


@dataclass(frozen=True)
class FinalUseCosts:
    domestic: dict[str, np.ndarray]  # occupation-years, per final use and product
    imported: dict[str, np.ndarray]  # R$ million of imports (final + inputs), per final use and product
    e: float  # R$ million of net export earnings per occupation-year of export labour


def final_use_costs(mip: Mip, h_prod: np.ndarray, m: np.ndarray) -> FinalUseCosts:
    domestic = {k: h_prod * y for k, y in mip.final_dom.items()}
    imported = {k: mip.final_imp[k] + m * mip.final_dom[k] for k in mip.final_dom}
    # Net earnings: export revenue (domestic products and re-exported imports) minus the imports
    # the exports themselves contain, so that every import is paid exactly once.
    earnings = mip.final_dom["exports"].sum() + mip.final_imp["exports"].sum() - imported["exports"].sum()
    return FinalUseCosts(domestic=domestic, imported=imported, e=earnings / domestic["exports"].sum())
