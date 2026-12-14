"""Cibcom's closure (Algoritmos §5, Planos de Produção §6) on aggregate labour shares.

(1 − d)·(L + S) + B·N·(1 + s) = c·L, with L the labour that produces goods, S the paid labour that
produces none (care, study; sigma = S/L), c the individual-consumption share of L, B the basic
income per citizen, s the B supplements as a fraction of B·N, and ΔS = 0. B is a fraction b of the
median income of an employed person, mu·(L + S)/E, taken gross or net of d.
"""
READINGS = ("gross", "net")
MODES = ("spread", "limit")


def adjust_individual_share(c: float, i: float, phi: float, mode: str, reserve: float) -> float:
    """Moves the replacement part phi of investment labour into the cost of goods, then sets the
    reserve fund aside. "spread" shares it among all final uses in proportion to their labour;
    "limit" puts all of it on individual consumption (a lower bound for d)."""
    if mode not in MODES:
        raise ValueError(f"unknown mode '{mode}' (known: {', '.join(MODES)})")
    if not 0 <= phi <= 1:
        raise ValueError(f"phi is a share of investment and must be in [0, 1], got {phi}")
    if phi * i >= 1:
        raise ValueError(f"phi * i = {phi * i} must be below 1")
    shifted = c / (1 - phi * i) if mode == "spread" else c + phi * i
    if not 0 <= reserve < shifted:
        raise ValueError(f"reserve {reserve} must be in [0, {shifted:.4f}) (the individual-consumption share)")
    return shifted - reserve


def rescale_common_share(f_common: float, employment_ratio: float) -> float:
    """Share of the common uses when employment_ratio times as many people work and the common
    uses (investment, Mínimos, administration, external balance) stay the same size, so all the
    extra labour goes to individual consumption."""
    if not employment_ratio > 0:
        raise ValueError(f"employment ratio must be positive, got {employment_ratio}")
    return f_common / employment_ratio


def deduction(f: float, b: float, mu: float, n_over_e: float, reading: str,
              sigma: float = 0.0, supplements: float = 0.0) -> float:
    if reading not in READINGS:
        raise ValueError(f"unknown reading '{reading}' (known: {', '.join(READINGS)})")
    _check_extra(sigma, supplements)
    beta = b * mu * n_over_e * (1 + supplements)
    g = (f + sigma) / (1 + sigma)
    return g + beta if reading == "gross" else (g + beta) / (1 + beta)


def net_burden_median(d: float, b: float, reading: str) -> float:
    """What the median employed person loses, as a fraction of gross income, after B comes back."""
    if reading not in READINGS:
        raise ValueError(f"unknown reading '{reading}' (known: {', '.join(READINGS)})")
    return d - b if reading == "gross" else d - b * (1 - d)


def average_burden(f: float, sigma: float = 0.0) -> float:
    """Aggregate net burden (d·(L + S) − B·N·(1 + s)) / (L + S), the same for every b."""
    _check_extra(sigma, 0.0)
    return (f + sigma) / (1 + sigma)


def _check_extra(sigma: float, supplements: float) -> None:
    if sigma < 0 or supplements < 0:
        raise ValueError(f"sigma and supplements are shares and must not be negative, got {sigma}, {supplements}")
