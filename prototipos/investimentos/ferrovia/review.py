"""Replay a policy without feeding survey results or later outcomes to earlier decisions."""

from dataclasses import dataclass
from math import fsum

from .model import Move, Step, State, Policy, information, outcomes


@dataclass(frozen=True)
class Record:
    year: int
    info: str
    opening: State
    step: Step
    recommended: Move
    expected: float  # selected action, then best plans, from the current period
    avoidable: float  # gap at the information available when acting
    surprise: float  # repricing of future cost when the next observation arrives


@dataclass(frozen=True)
class Trial:
    signal: bool
    high: bool
    log: tuple[Record, ...]
    pv: float

    @property
    def steps(self):
        return tuple(r.step for r in self.log)

    @property
    def avoidable(self):
        return fsum(r.avoidable for r in self.log)

    @property
    def surprise(self):
        return fsum(r.surprise for r in self.log)


def simulate(policy: Policy, signal: bool, high: bool, overrides=None):
    c = policy.case
    opening = c.initial
    log = []
    changes = {} if overrides is None else overrides
    if any(type(t) is not int or not 0 <= t < c.years for t in changes):
        raise ValueError("Unknown decision date.")
    for year in range(c.years):
        info = information(year, signal, high)
        menu = policy.menu(year, opening, info)
        if not menu:
            raise ValueError("No feasible continuation.")
        best = menu[0]
        move = changes.get(year, best.step.move)
        chosen = next((x for x in menu if x.step.move == move), None)
        if chosen is None:
            raise ValueError(f"Action {move} not available in year {year + 1}.")
        # Read next period only after committing the current action.
        revised = 0.0
        if year + 1 < c.years:
            new_info = information(year + 1, signal, high)
            updated = policy.menu(year + 1, chosen.step.end, new_info)
            if not updated:
                raise ValueError("Service cannot be delivered in this realization.")
            revised = updated[0].cost
        log.append(
            Record(
                year,
                info,
                opening,
                chosen.step,
                best.step.move,
                chosen.cost,
                chosen.cost - best.cost,
                revised - chosen.future,
            )
        )
        opening = chosen.step.end
    pv = fsum(r.step.total / (1 + c.rate) ** r.year for r in log)
    return Trial(signal, high, tuple(log), pv)


def evaluate(policy, environment, overrides=None):
    """Evaluate reports under the experimental distribution, never shown to the actor."""
    return fsum(
        mass * simulate(policy, s, h, overrides).pv for s, h, mass in outcomes(environment) if mass > 0
    )
