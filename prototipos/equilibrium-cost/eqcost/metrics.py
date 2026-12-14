"""Numbers drawn from one run's trajectories."""
import numpy as np


def settle_day(ratio: np.ndarray, band: float = 0.05) -> int | None:
    """First index from which |ratio − 1| < band holds to the end; None if it never does."""
    outside = np.flatnonzero(np.abs(np.asarray(ratio) - 1.0) >= band)
    if outside.size == 0:
        return 0
    last = int(outside[-1])
    return last + 1 if last + 1 < len(ratio) else None


def overshoot(ratio: np.ndarray, from_below: bool) -> float:
    """How far the ratio went past the target on the far side (0 if it never crossed)."""
    ratio = np.asarray(ratio)
    beyond = ratio - 1.0 if from_below else 1.0 - ratio
    return float(max(0.0, beyond.max()))


def sign_reversals(delta: np.ndarray, dead: float = 0.0) -> int:
    """Sign changes between consecutive values whose magnitude exceeds `dead`."""
    x = np.asarray(delta)
    signs = np.sign(x[np.abs(x) > dead])
    return int(np.count_nonzero(signs[1:] != signs[:-1]))


def replans_to_settle(q_errors_row: np.ndarray, band: float = 0.05) -> int | None:
    """1-based count of the replanning from which the plan error stays within `band` to the end,
    for at least the last two replannings; None if it never does (an on-target year between two
    misses does not count)."""
    e = np.asarray(q_errors_row)
    e = e[~np.isnan(e)]
    outside = np.flatnonzero(np.abs(e) >= band)
    first_inside = int(outside[-1]) + 1 if outside.size else 0
    return first_inside + 1 if e.size - first_inside >= 2 else None


def late_max_error(q_errors_row: np.ndarray) -> float | None:
    """Largest |plan error| over the second half of the replannings."""
    e = np.asarray(q_errors_row)
    e = e[~np.isnan(e)]
    return float(np.abs(e[e.size // 2:]).max()) if e.size else None


def detection(fired: np.ndarray, underplanned: np.ndarray) -> tuple[float | None, int]:
    """(share of under-planned days on which the diagnostic fired, or None if there were none;
    days it fired without under-planning)."""
    fired, underplanned = np.asarray(fired, bool), np.asarray(underplanned, bool)
    n = int(underplanned.sum())
    share = float((fired & underplanned).sum()) / n if n else None
    return share, int((fired & ~underplanned).sum())


CONVERGED = 1e-6  # a plan error below this is convergence; ratios of rounding noise mean nothing


def q_error_ratios(q_errors_row: np.ndarray) -> np.ndarray:
    """Successive ratios of the recorded plan errors (NaN padding dropped), skipping pairs whose
    earlier error had already converged."""
    e = np.asarray(q_errors_row)
    e = e[~np.isnan(e)]
    keep = np.abs(e[:-1]) >= CONVERGED
    return e[1:][keep] / e[:-1][keep]


def equilibrium_cost(demand_level: float, supply: float, epsilon: float) -> float:
    """P/P* at which latent demand equals supply."""
    return (demand_level / supply) ** (1.0 / epsilon)


def days_to_clear(stock_days: np.ndarray, limit: float, band: float = 0.05) -> int | None:
    """First day the stock (in days of planned supply) is within `band` of the limit, for a run that
    started above it; None if it did not start above the limit or never got there."""
    x = np.asarray(stock_days)
    if x.size == 0 or x[0] <= limit:
        return None
    inside = np.flatnonzero(x <= limit * (1 + band))
    return int(inside[0]) if inside.size else None
