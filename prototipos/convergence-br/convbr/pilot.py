"""One scarce input, two uses and a third good, as in note 31.

Quantities are scaled by 100. Fixed expenditure shares and instantaneous
clearing are modelling assumptions. No stock, time delay or noise here.
"""

from dataclasses import dataclass
from math import copysign, isclose, isfinite

LABOUR = 5400
ORE = 400
SPENT = (1170, 2160, 2070)


@dataclass(frozen=True)
class Observation:
    p: float
    q: float
    other: float
    ratio: float
    ep: float
    eq: float

    @property
    def gap(self):
        return self.ep - self.eq

    @property
    def ore_value(self):
        return min(self.ep, self.eq)


@dataclass(frozen=True)
class PilotRun:
    states: tuple[Observation, ...]
    status: str
    settled_at: int | None = None


def observe(p: float) -> Observation:
    q = ORE - 2 * p
    other = LABOUR - 10 * (p + q)
    if not isfinite(p) or min(p, q, other) <= 0:
        raise ValueError("All three goods must have positive output")
    sp, sq, _ = (s / n for s, n in zip(SPENT, (p, q, other)))
    # Solve r = sum(spending)/(labour + ore*x) with each possible marginal
    # use. Only the lower, nonnegative surplus per unit of ore is admissible.
    for price, units in ((sp, 2), (sq, 1)):
        r = (sum(SPENT) - ORE * price / units) / (LABOUR - ORE * 10 / units)
        if r <= 0:
            continue
        state = Observation(p, q, other, r, (sp / r - 10) / 2, sq / r - 10)
        x = (price / r - 10) / units
        if x >= 0 and isclose(x, state.ore_value, abs_tol=1e-12):
            return state
    raise ValueError("Outside the domain of nonnegative marginal ore value")


def reference() -> float:
    """Solve the stationary condition independently of the adjustment rule.

    Along the feasible line one more P means two fewer Q and ten more
    units of the other good. The derivative of weighted log utility falls
    strictly from positive to negative on the interval below.
    """
    lo, hi = 1.0, 199.0
    a, b, c = SPENT
    for _ in range(80):
        p = (lo + hi) / 2
        derivative = a / p - 2 * b / (ORE - 2 * p) + 10 * c / (1400 + 10 * p)
        if derivative > 0:
            lo = p
        else:
            hi = p
    return (lo + hi) / 2


@dataclass(frozen=True)
class LocalStability:
    left: float
    right: float

    @property
    def critical_gain(self):
        return -1 / self.left - 1 / self.right

    def two_step(self, gain):
        a, b = 1 + gain * self.left, 1 + gain * self.right
        # The product describes a return map only if both sides switch.
        return a * b if max(a, b) < 0 else None


def local_stability():
    """Differentiate the gap at the root, using the marginal use on each side."""
    s = observe(reference())
    dp = -SPENT[0] / s.p**2
    dq = 2 * SPENT[1] / s.q**2
    # Left of the root Q is marginal. Right of it P is marginal.
    dr_left = -ORE * dq / (LABOUR - 10 * ORE)
    dr_right = -ORE * dp / (2 * LABOUR - 10 * ORE)

    def slope(dr):
        # At the root sp - 2*sq = -10*r.
        return ((dp - 2 * dq) / 2 + 5 * dr) / s.ratio

    return LocalStability(slope(dr_left), slope(dr_right))


def simulate(step: float, *, fixed: bool = False, periods: int = 60) -> PilotRun:
    if not isfinite(step) or step <= 0 or periods < 1:
        raise ValueError("Positive gain and number of periods required")
    states = []
    p = 100.0
    for _ in range(periods + 1):
        try:
            s = observe(p)
        except ValueError:
            return PilotRun(tuple(states), "outside_domain")
        states.append(s)
        if abs(s.gap) > 1e-12:
            p += copysign(step, s.gap) if fixed else step * s.gap

    at = len(states)
    while at and abs(states[at - 1].gap) < 1e-6:
        at -= 1
    if len(states) - at >= 6:
        return PilotRun(tuple(states), "settled", at)
    if len(states) >= 6 and all(s.p == t.p for s, t in zip(states[-6:-2], states[-4:])):
        return PilotRun(tuple(states), "cycle")
    return PilotRun(tuple(states), "unsettled")
