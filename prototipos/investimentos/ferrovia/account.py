"""Independent columns for ex ante choice, new information and extra execution work."""

from dataclasses import dataclass, replace
from math import fsum, isfinite

from .model import Case, Policy, outcomes
from .review import Trial, simulate


@dataclass(frozen=True)
class Account:
    case: Case
    trace: Trial
    base: float
    planned: float
    gap: float
    news: float
    extra: float
    net: float


def road(case, high):
    # Same freight and same grain. No new works on this path.
    return fsum(
        (3 * (40 if k < 2 else case.high if high else case.low) + 30) / (1 + case.rate) ** k
        for k in range(case.years)
    )


def account(plan, signal, high, overrides=None, extra_hours=None):
    c = plan.case
    trace = simulate(plan, signal, high, overrides)
    expected_base = fsum(prob * road(c, d) for s, d, prob in outcomes(c))
    actual_base = road(c, high)
    # Extra work has already taken place, with no change to outputs or material stock.
    # If it would break a physical limit this bookkeeping example no longer applies.
    extra_hours = extra_hours or {}
    for t, h in extra_hours.items():
        if type(t) is not int or not 0 <= t < c.years or not isfinite(h) or h < 0:
            raise ValueError("Invalid execution record.")
        if trace.steps[t].total + h > c.work_limit:
            raise ValueError("Extra hours exceed the ceiling. Replan the operation.")
    extra = fsum(v / (1 + c.rate) ** k for k, v in extra_hours.items())
    return Account(
        c,
        trace,
        actual_base,
        expected_base - plan.value(),
        trace.avoidable,
        actual_base - expected_base - trace.surprise,
        extra,
        actual_base - trace.pv - extra,
    )


@dataclass(frozen=True)
class Receipt:
    dispatch: int | None
    receipt: int | None


def register(c, evidence):
    """Resolve only the common, externally checkable freight observation."""
    if evidence.receipt != evidence.dispatch or evidence.receipt not in (c.low, c.high):
        return None
    return evidence.receipt == c.high


def disposition(a, evidence, *, confirmed=0):
    """Prompt for review, never infer deceit from demand or cut income.
    confirmed counts separate procedural findings after an adversarial hearing.
    """
    if type(confirmed) is not int or confirmed < 0:
        raise ValueError("Invalid count of confirmed findings.")
    if register(a.case, evidence) != a.trace.high:
        return "verify"
    if confirmed >= 2:
        return "review"
    if a.extra > 1e-7:
        return "reconcile"
    if a.gap > 1e-7:
        return "explain"
    return "publish"


@dataclass(frozen=True)
class Pilot:
    without: float
    with_spur: float
    chance: float
    cost: float

    @property
    def option(self):
        return self.without - self.with_spur

    @property
    def trial_net(self):
        return self.chance * self.option - self.cost


def initiative(c, *, chance=0.5, cost=6.0):
    """Independent design trial before year 1. Its separate protected budget
    supplies cost hours. A failed trial leaves exactly the no-spur menu.
    """
    if not 0 <= chance <= 1 or not isfinite(cost) or cost < 0:
        raise ValueError("Invalid pilot cost or success probability.")
    baseline = Policy(replace(c, spur=False))
    enabled = Policy(replace(c, spur=True))
    return Pilot(baseline.value(), enabled.value(), chance, cost)
