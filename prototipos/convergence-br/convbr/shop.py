"""Daily shop and observations. Only actual withdrawals cancel certificates."""

from dataclasses import dataclass

import numpy as np

from eqcost.model import exposure_fraction


def demand(level, relative, work, epsilon, budget):
    """First choices at current posted costs under a shared daily budget."""
    q = level * relative ** (-epsilon)
    return q * (budget / ((relative * work) @ q))


@dataclass(frozen=True)
class Sales:
    withdrawn: np.ndarray
    first_unmet: np.ndarray
    estimated: np.ndarray
    paid: np.ndarray
    switched: float
    unspent: float


def _extrapolate(first, fraction, extra):
    rate = np.divide(first, fraction, out=np.zeros_like(fraction, dtype=float), where=fraction > 0)
    return rate + extra


def relative_gap(measured, offered):
    return np.divide(measured - offered, offered, out=np.zeros_like(measured, dtype=float), where=offered > 0)


def clear(wanted, available, price, groups, substitution):
    """Serve first choices, then offer a single round of alternatives.

    Inside each disjoint group the switchable balance buys what remains,
    in proportion to the value of each remaining stock. The estimate uses
    uniform first-choice arrivals with the stockout time rounded up to
    1/24 of the trading day. Zero exposure provides no estimate.
    """
    first = np.minimum(wanted, available)
    missing = wanted - first
    exposed = exposure_fraction(first, wanted)
    extra = np.zeros_like(first, dtype=float)
    if substitution and missing.any():
        for idx in groups:
            freed = price[idx] @ missing[idx]
            if freed <= 0:
                continue
            leftover = available[idx] - first[idx]
            worth = price[idx] @ leftover
            if worth > 0:
                extra[idx] = leftover * min(1.0, substitution * freed / worth)
    switched = float(price @ extra)
    units = first + extra
    return Sales(
        units,
        missing,
        _extrapolate(first, exposed, extra),
        price * units,
        switched,
        float(price @ missing) - switched,
    )


class Inventory:
    """FIFO. Sell oldest first, then discard stock older than eligible deliveries."""

    def __init__(self, initial, shelf):
        self.stock = np.array(initial, dtype=float)
        self.shelf = np.asarray(shelf)
        self.recent = self.stock.copy()
        self.history = np.zeros((int(self.shelf.max()) + 1, len(initial)))
        self.history[-1] = self.stock  # opening stock arrived on day -1
        self.rows = np.arange(len(initial))
        self.day = 0

    def close(self, arrivals, withdrawals):
        size = len(self.history)
        self.history[self.day % size] = arrivals
        cutoff = (self.day - self.shelf + 1) % size
        self.recent += arrivals - self.history[cutoff, self.rows]
        left = self.stock + arrivals - withdrawals
        spoiled = np.where(self.shelf > 0, np.maximum(left - np.maximum(self.recent, 0.0), 0.0), 0.0)
        self.stock = np.maximum(left - spoiled, 0.0)
        self.day += 1
        return spoiled


def feedback(price, deviation, gain=0.2, cap=0.1):
    return price * (1 + np.clip(gain * deviation, -cap, cap))


@dataclass(frozen=True)
class ShopUpdate:
    next_price: np.ndarray
    estimated: np.ndarray
    interrupted: np.ndarray
    cancelled: np.ndarray


def shop_update(price, delivered, withdrawn, open_fraction, switched=None, *, gain=0.2, cap=0.1):
    """Apply Algoritmos §4 to item-level counter records, with no latent demand.

    All quantities are per item and reporting period. Switched units are a
    subset of recorded withdrawals. NaN represents an unusable observation.
    """
    p, a, r, f = (np.asarray(v, dtype=float) for v in (price, delivered, withdrawn, open_fraction))
    t = np.zeros_like(r) if switched is None else np.asarray(switched, dtype=float)
    if (
        p.ndim != 1
        or not p.size
        or any(x.shape != p.shape or not np.isfinite(x).all() or (x < 0).any() for x in (p, a, r, f, t))
    ):
        raise ValueError("Shop records must be nonnegative finite vectors of the same length")
    if (p == 0).any() or (f > 1).any() or (t > r).any() or not 0 < cap < 1 or not 0 < gain <= 1:
        raise ValueError("Invalid cost, exposure, substitution or daily adjustment")
    interrupted = (a == 0) | (f == 0)
    estimate = _extrapolate(r - t, f, t)
    delta = np.where(interrupted, 0.0, relative_gap(estimate, a))
    return ShopUpdate(
        feedback(p, delta, gain, cap), np.where(interrupted, np.nan, estimate), interrupted, p * r
    )


class Flow:
    """Sufficient statistics for one observation window."""

    def __init__(self, n):
        self.paid = np.zeros(n)
        self.units = np.zeros(n)
        self.queue = np.zeros(n)
        self.posted = np.zeros(n)
        self.days = 0

    def add(self, sales, price):
        self.paid += sales.paid
        self.units += sales.withdrawn
        self.queue += sales.withdrawn + 0.5 * sales.first_unmet
        self.posted += price
        self.days += 1

    @property
    def bid(self):
        # The flexible LP can still use the last window's posted average if
        # nobody took the good. No fictitious payment enters normalization.
        return np.divide(self.paid, self.units, out=self.posted / self.days, where=self.units > 0)


def signals(paid, units, full_cost):
    """Return the aggregate ratio and each relative signal. No sale means hold."""
    if paid.sum() <= 0 or units @ full_cost <= 0:
        raise ValueError("Cannot normalize a window without sales")
    ratio = paid.sum() / (units @ full_cost)
    signal = np.divide(paid, units * full_cost * ratio, out=np.ones_like(paid, dtype=float), where=units > 0)
    return float(ratio), signal
