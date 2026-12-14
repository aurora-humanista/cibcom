"""Physical feasibility, minimum work and the opportunity cost of a change.

A column is one technique producing one unit of one good. Inputs and work
already include upstream requirements. All constraints refer to the same
production period. No dual is used to debit a consumer's account.
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, hstack, csr_matrix

TOL = 1e-7


class Infeasible(ValueError):
    """No production mix satisfies the given quantities and limits."""


def _array(values, shape, name):
    a = np.asarray(values, dtype=float)
    if a.shape != shape or not np.isfinite(a).all() or (a < 0).any():
        raise ValueError(f"Expected finite nonnegative {name} with shape {shape}")
    return a


def _solve(c, a, b, **kwargs):
    fit = linprog(c, A_ub=a, b_ub=b, method="highs", **kwargs)
    if fit.status == 2:
        raise Infeasible(fit.message)
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit


@dataclass(frozen=True)
class Limits:
    work: float
    materials: np.ndarray
    capacity: np.ndarray


@dataclass(frozen=True)
class Schedule:
    activities: np.ndarray
    output: np.ndarray
    used: np.ndarray
    work: float
    marginal_work: np.ndarray  # fixed output, hours per extra unit
    material_value: np.ndarray  # fixed output, hours saved per extra input


@dataclass(frozen=True)
class Values:
    value: float
    target: np.ndarray  # one feasible maximizer at current bids
    work_price: float  # flexible output, certificates per hour
    material_price: np.ndarray  # certificates per unit of material
    capacity_price: np.ndarray  # certificates per extra unit of capacity
    full_cost: np.ndarray | None  # hours per unit, undefined if work is slack


class Technology:
    def __init__(self, goods, work, inputs):
        g = np.asarray(goods)
        if (
            g.ndim != 1
            or not g.size
            or g.dtype.kind not in "iu"
            or not np.array_equal(np.unique(g), np.arange(len(np.unique(g))))
        ):
            raise ValueError("Every good from 0 to n-1 must have a technique")
        self.goods = g
        self.n = int(g.max()) + 1
        self.work = _array(work, g.shape, "work")
        if (self.work == 0).any():
            raise ValueError("Every technique must use work")
        self.inputs = _array(inputs, (len(inputs), len(g)), "inputs")
        self.make = np.eye(self.n)[:, g]
        self.base_cost = self.cheapest(self.work)

    def cheapest(self, costs):
        result = np.full(self.n, np.inf)
        np.minimum.at(result, self.goods, costs)
        return result

    def _bounds(self, limits):
        labour = _array(limits.work, (), "available work")
        inputs = _array(limits.materials, (len(self.inputs),), "resources")
        caps = _array(limits.capacity, (self.n,), "capacity")
        return labour, inputs, caps

    def minimum(self, output, limits):
        """Minimize work at fixed output. Reject even the cheapest mix if over budget."""
        y = _array(output, (self.n,), "output")
        labour, inputs, capacity = self._bounds(limits)
        if (y > capacity + TOL).any():
            raise Infeasible("Output exceeds capacity")
        fit = _solve(self.work, self.inputs, inputs, A_eq=self.make, b_eq=y)
        if fit.fun > labour + TOL:
            raise Infeasible("Insufficient work")
        return Schedule(
            fit.x,
            self.make @ fit.x,
            self.inputs @ fit.x,
            float(fit.fun),
            fit.eqlin.marginals,
            -fit.ineqlin.marginals,
        )

    def schedule(self, requested, limits, floor):
        """Protect the floor, then maximize the common fraction of extra requests.

        Capacity clips the request first. If every request fits, dispatch it.
        Otherwise use leftover resources to maximize filled requests weighted
        by baseline work. Finally choose the least-work mix for that basket.
        """
        want = _array(requested, (self.n,), "requests")
        floor = _array(floor, (self.n,), "floor")
        labour, inputs, capacity = self._bounds(limits)
        if (floor > capacity).any():
            raise Infeasible("Protected floor exceeds capacity")
        want = np.clip(want, floor, capacity)
        try:
            return self.minimum(want, limits)
        except Infeasible:
            pass

        # -make @ x + t * (want - floor) <= -floor with 0 <= t <= 1.
        a = np.vstack((self.work, self.inputs, self.make, -self.make))
        b = np.r_[labour, inputs, want, -floor]
        col = np.r_[np.zeros(len(b) - self.n), want - floor]
        t = _solve(
            np.r_[np.zeros(len(self.work)), -1],
            np.column_stack((a, col)),
            b,
            bounds=[(0, None)] * len(self.work) + [(0, 1)],
        ).x[-1]
        b[-self.n :] = -(floor + t * (want - floor))
        try:
            filled = _solve(-self.base_cost[self.goods], a, b)
        except Infeasible:
            # These bounds already have a feasible witness from the first LP.
            # Very narrow intervals can be rounded away during presolve.
            # Solve the same problem without that simplification.
            filled = _solve(-self.base_cost[self.goods], a, b, options={"presolve": False})
        return self.minimum(np.clip(self.make @ filled.x, floor, want), limits)

    def rebalance(self, current, bid, estimate, limits, floor, *, protected=None, hour_value=0.0):
        """Allow several independent moves in one review via decreasing bids.

        Each extra segment has its own marginal bid, evaluated at its
        midpoint. Segments are capped by their width. The highest bids fill
        first within each good, so no integer variables are required.
        Optional protected consumption is outside the flexible demand curve.
        The opportunity value of one hour can leave labour unused.
        """
        labour, inputs, caps = self._bounds(limits)
        current = _array(current, (self.n,), "anchor")
        bid = _array(bid, (self.n,), "bids")
        estimate = _array(estimate, (self.n,), "elasticity")
        floor = _array(floor, (self.n,), "floor")
        if (estimate <= 0).any() or (current <= 0).any() or (floor > caps).any():
            raise ValueError("Invalid elasticity, anchor or floor")
        basic = np.zeros(self.n) if protected is None else _array(protected, (self.n,), "protected")
        if np.any(basic > floor) or not (np.isfinite(hour_value) and hour_value >= 0):
            raise ValueError("Invalid protected consumption or hour value")
        flexible = np.maximum(0.0, current - basic)
        # Dense close to today's output. Always include the feasible anchor,
        # floor and capacity, even after a large change in constraints.
        delta = np.r_[0.002, 0.005, 0.01, 0.02, 0.05, np.arange(1, 11) / 10]
        knots = np.r_[1 - delta[::-1], 1.0, 1 + delta]
        grid = np.clip(basic[:, None] + flexible[:, None] * knots, floor[:, None], caps[:, None])
        grid = np.column_stack((grid, caps))
        width = np.diff(grid, axis=1)
        row, col = np.nonzero(width > 1e-12)
        amount = width[row, col]
        mid = grid[row, col] + amount / 2
        marginal = np.zeros_like(mid)
        valid = flexible[row] > 0
        j = row[valid]
        marginal[valid] = bid[j] * ((mid[valid] - basic[j]) / flexible[j]) ** (-1 / estimate[j])
        n, k = len(self.goods), len(row)
        link = coo_matrix((-np.ones(k), (row, np.arange(k))), shape=(self.n, k))
        equality = hstack((self.make, link))
        limits_matrix = hstack((np.vstack((self.work, self.inputs)), csr_matrix((len(inputs) + 1, k))))
        bounds = np.column_stack((np.zeros(n + k), np.r_[np.full(n, np.inf), amount]))
        fit = _solve(
            np.r_[hour_value * self.work, -marginal],
            limits_matrix,
            np.r_[labour, inputs],
            A_eq=equality,
            b_eq=floor,
            bounds=bounds,
        )
        return np.clip(self.make @ fit.x[:n], floor, caps)

    def values(self, bid, limits, floor=None):
        """Local marginal values when output can move between uses.

        Maximize current bids subject to all physical limits. The optimum is a
        benchmark. The transfer rule uses its direction for a damped step.
        """
        bid = _array(bid, (self.n,), "bids")
        labour, inputs, capacity = self._bounds(limits)
        a = np.vstack((self.work, self.inputs, self.make))
        b = np.r_[labour, inputs, capacity]
        if floor is not None:
            a = np.vstack((a, -self.make))
            b = np.r_[b, -_array(floor, (self.n,), "floor")]
        fit = _solve(-bid[self.goods], a, b)
        rents = -fit.ineqlin.marginals
        start = 1 + len(inputs)
        mu = float(rents[0])
        material = rents[1:start]
        capacity_rent = rents[start : start + self.n]
        cost = None
        if mu > 1e-10:
            # Apply the joint rents to physical coefficients once. Adding
            # them to the fixed-basket dual would count scarcity twice.
            cost = self.cheapest(self.work + (material / mu) @ self.inputs) + capacity_rent / mu
        return Values(float(-fit.fun), self.make @ fit.x, mu, material, capacity_rent, cost)
