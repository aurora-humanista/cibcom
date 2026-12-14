"""Declared treatments. All shocks, technologies and reserve sizes are synthetic."""

from dataclasses import dataclass
from math import isfinite

import numpy as np

from eqcost.model import SHOCK_DAY, SHOCK_DAYS

from .brazil import FLOW

RULES = ("curves", "band", "hours", "limits", "transfer")
SHOPS = ("timed", "arrivals", "band")
PAIRED_RULES = ("curves", "band")
SCENARIOS = ("steady", "demand_shift", "supply_cut", "scarcity", "innovation", "combined")
CHANGE = SHOCK_DAY + 90
RECOVERY = SHOCK_DAY + 180
REFILLED = RECOVERY + 120
END_LOSS = SHOCK_DAY + SHOCK_DAYS
SUBSTITUTES = (
    ("10911", "10912", "10913", "10914", "02802"),  # meat and fish
    ("10934", "10935"),  # starchy foods
    ("19912", "19921"),  # fuels
)


def groups(codes):
    return tuple(np.array([codes.index(code) for code in group]) for group in SUBSTITUTES)


@dataclass(frozen=True)
class Spec:
    rule: str = "curves"
    scenario: str = "combined"
    shop: str = "auto"
    horizon: int = 3600
    replan: int = 180
    window: int = 90
    gain: float = 0.5
    elasticity_error: float = 1.0
    lag_scale: float = 1.0
    noise: float = 0.0
    seed: int = 1
    reserve_days: float = 10.0
    substitution: float = 0.5
    delivery_share: float = 0.7
    floor: float = 0.2
    budget: str = "plan"

    @property
    def shop_rule(self):
        if self.shop != "auto":
            return self.shop
        return "band" if self.rule == "band" else "timed"

    def __post_init__(self):
        if self.shop_rule not in SHOPS:
            raise ValueError("Unknown shop rule")
        if self.rule not in RULES or self.scenario not in SCENARIOS or self.budget not in ("plan", "fixed"):
            raise ValueError("Unknown rule, scenario or budget mode")
        for k in ("replan", "horizon", "seed", "window"):
            if type(getattr(self, k)) is not int or getattr(self, k) < (0 if k == "seed" else 1):
                raise ValueError(f"Invalid {k}")
        for k in ("lag_scale", "noise", "reserve_days", "substitution"):
            x = getattr(self, k)
            if not isfinite(x) or x < 0:
                raise ValueError(f"Invalid {k}")
        if self.rule == "curves" and self.gain > 1:
            raise ValueError("The adopted rule limits the step to one feasible segment")
        if not 0 < self.delivery_share <= 1:
            raise ValueError("Delivery share must be in (0, 1]")
        if self.substitution > 1 or not 0 < self.floor <= 0.8:
            raise ValueError("Substitution must be in [0,1] and the floor in (0,.8]")
        for x in (self.gain, self.elasticity_error):
            if not isfinite(x) or x <= 0:
                raise ValueError("Gain and estimated elasticity must be positive")


def events(s):
    """Split an order period if resources or techniques change between reviews."""
    days = set(range(0, s.horizon, s.replan))
    if s.scenario != "steady":
        days.add(SHOCK_DAY)
    if s.scenario in ("innovation", "combined"):
        days.add(CHANGE)
    if s.scenario == "combined":
        days.update((RECOVERY, REFILLED))
    return sorted(d for d in days if d < s.horizon) + [s.horizon]


@dataclass(frozen=True)
class Environment:
    ore: float
    water: float
    caps: np.ndarray
    alternative: bool
    level: np.ndarray
    loss_factor: np.ndarray
    shortage_left: int
    refill_left: int


def environment(b, s, day):
    case = s.scenario
    after = day >= SHOCK_DAY
    temp = case == "combined" and SHOCK_DAY <= day < RECOVERY
    scarce = (case in ("scarcity", "innovation") and after) or temp
    alternative = case in ("innovation", "combined") and day >= CHANGE
    caps = np.full(b.n, 1.5)
    if scarce:
        caps[b.codes.index("29911")] = 0.8
    level = np.ones(b.n)
    if case in ("demand_shift", "combined") and after:
        level[b.shelf > 0] = 0.8
        level[b.classes == "durable"] = 1.2
    losses = np.ones(b.n)
    if case in ("supply_cut", "combined") and SHOCK_DAY <= day < END_LOSS:
        losses[[c == "01922" or c.startswith("1091") for c in b.codes]] = s.delivery_share
    refill = case == "combined" and RECOVERY <= day < REFILLED
    return Environment(
        78.0 if scarce else 105.0,
        93.0 if scarce else 105.0,
        caps,
        alternative,
        level,
        losses,
        RECOVERY - day if temp else 0,
        REFILLED - day if refill else 0,
    )


@dataclass(frozen=True)
class Allowance:
    days: int
    fresh: float
    limit: float  # usable input per day, including a release or net of refill
    refill: float  # total physical units for this period


@dataclass(frozen=True)
class Movement:
    draw: float
    refill: float
    balance: float


class Reserve:
    """Ore in kind, separate from the certificate gap and the closure's fund.

    Only a known temporary disruption authorizes a release. Reserve 20% as
    a protected floor. Refill from new inflows over the recovery window.
    """

    def __init__(self, days):
        self.target = FLOW * days
        self.balance = self.target

    def offer(self, fresh, days, *, shortage_left=0, refill_left=0):
        release = refill = 0.0
        if shortage_left:
            release = max(0.0, self.balance - 0.2 * self.target) / shortage_left
        elif refill_left:
            refill = min(fresh, max(0.0, self.target - self.balance) / refill_left)
        return Allowance(days, fresh, fresh + release - refill, days * refill)

    def commit(self, slot, used):
        if not isfinite(used) or used < 0 or used > slot.limit + 1e-7:
            raise ValueError("Ore use outside allowance")
        # HiGHS can return an active bound a few ulps above the limit.
        draw = max(0.0, min(used, slot.limit) - slot.fresh) * slot.days
        draw = min(draw, max(0.0, self.balance - 0.2 * self.target))
        balance = self.balance - draw + slot.refill
        if not 0.2 * self.target - 1e-5 <= balance <= self.target + 1e-5:
            raise ValueError("Reserve ledger outside bounds")
        self.balance = balance
        return Movement(draw, slot.refill, balance)
