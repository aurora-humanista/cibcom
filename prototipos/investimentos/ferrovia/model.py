"""A finite decision tree with joint works, compulsory freight and grain drying.

An action is chosen once per information set. Outcomes are outside the
planner. Material returns from dismantling are credited at year end.
"""

from dataclasses import dataclass
from math import fsum, inf, isfinite


@dataclass(frozen=True)
class State:
    site: str
    dryer: bool
    steel: int


@dataclass(frozen=True)
class Case:
    prior: float = 0.65
    accuracy: float = 0.8
    years: int = 6
    rate: float = 0.02
    crews: int = 6
    steel: int = 6
    work_limit: int = 500
    ground_hours: int = 90
    low: int = 8
    high: int = 100
    rail: bool = True
    spur: bool = True
    dryer: bool = True

    def __post_init__(self):
        if not 0 <= self.prior <= 1 or not 0.5 <= self.accuracy <= 1:
            raise ValueError("Invalid prior or signal accuracy.")
        if not isfinite(self.rate) or not 0 <= self.rate <= 1:
            raise ValueError("Rate must lie between zero and one.")
        vals = (self.years, self.crews, self.steel, self.ground_hours, self.work_limit, self.low, self.high)
        if (
            any(type(v) is not int or v < 0 for v in vals)
            or not 3 <= self.years <= 20
            or self.low >= self.high
        ):
            raise ValueError("Require 3 to 20 periods and valid nonnegative integer quantities.")
        if any(type(b) is not bool for b in (self.rail, self.spur, self.dryer)):
            raise ValueError("Invalid project switches.")

    @property
    def initial(self):
        return State("empty", False, self.steel)


@dataclass(frozen=True)
class Move:
    work: str
    dryer: bool = False

    @property
    def name(self):
        return self.work + ("+dryer" if self.dryer else "")


@dataclass(frozen=True)
class Step:
    move: Move
    end: State
    crews: int
    used: int
    recovered: int
    build: int
    service: int
    freight: int
    train: int
    maintenance: int
    drying: int

    @property
    def total(self):
        return self.build + self.service


def outcomes(c):
    """Joint probabilities. A noisy survey is released one year before shipments."""
    for signal in (False, True):
        for high in (False, True):
            mass = c.prior if high else 1 - c.prior
            yield signal, high, mass * (c.accuracy if signal == high else 1 - c.accuracy)


def posterior(c, signal):
    a, b = (c.accuracy, 1 - c.accuracy) if signal else (1 - c.accuracy, c.accuracy)
    yes, no = c.prior * a, (1 - c.prior) * b
    if yes + no == 0:
        raise ValueError("Impossible survey under this prior.")
    return yes / (yes + no)


def information(year, signal, high):
    if year == 0:
        return "?"
    if year == 1:
        return "+" if signal else "-"
    return "H" if high else "L"


def branches(c, year, info):
    if year == 0 and info == "?":
        p = c.prior * c.accuracy + (1 - c.prior) * (1 - c.accuracy)
        pair = ("+", "-")
    elif year == 1 and info in ("+", "-"):
        p = posterior(c, info == "+")
        pair = ("H", "L")
    elif year >= 2 and info in ("H", "L"):
        return ((info, 1.0),)
    else:
        raise ValueError("Information is not available at that date.")
    return tuple((k, w) for k, w in zip(pair, (p, 1 - p)) if w > 0)


# Steel embodied in the corridor. The dryer is a separate two-lot commitment.
INSTALLED = {"empty": 0, "base": 3, "line": 5, "spur": 4}
OPERATING = {"empty": (0, 0), "base": (0, 0), "line": (100, 46), "spur": (42, 12)}


def operations(c, s, high):
    # Every load is moved: 3 hours by road or 1 hour by rail. No unmet freight.
    loads = 40 if high is None else c.high if high else c.low
    slots, maintenance = OPERATING[s.site]
    rail = min(slots, loads)
    dryer = 12 if s.dryer else 30
    hours = rail + 3 * (loads - rail) + maintenance + dryer
    return hours, loads, rail, maintenance, dryer


def service(c, s, high):
    return operations(c, s, high)[0]


def civil(c, s, left):
    # Work code, next site, teams, steel used, steel returned, work hours.
    if s.site == "base":
        if left >= 2:
            yield "line", "line", 6, 2, 0, 110
            if c.spur:
                yield "spur", "spur", 3, 1, 0, 42
            yield "protect", "base", 0, 0, 0, 6
    else:
        yield "wait", s.site, 0, 0, 0, 0
        if s.site == "empty" and c.rail and left >= 3:
            yield "start", "base", 6, 3, 0, c.ground_hours
    if s.site != "empty":
        yield "remove", "empty", 1, 0, INSTALLED[s.site] - 1, 12


def feasible(c, year, s, high):
    if not 0 <= year < c.years or (year < 2) != (high is None):
        raise ValueError("Use only freight observed at the date of the decision.")
    if s.site not in INSTALLED or s.steel < 0 or s.steel + INSTALLED[s.site] + 2 * s.dryer > c.steel:
        raise ValueError("Inconsistent opening stock.")
    left = c.years - year
    for work, site, teams, used, recovered, hours in civil(c, s, left):
        for dry in (False, True) if c.dryer and not s.dryer and left >= 2 else (False,):
            # Dismantling stops use immediately. New capacity starts next year.
            active = State("empty", s.dryer, s.steel) if work == "remove" else s
            op = operations(c, active, high)
            count = teams + 3 * dry
            cost = hours + 31 * dry
            steel = used + 2 * dry
            if count > c.crews or steel > s.steel or cost + op[0] > c.work_limit:
                continue
            end = State(site, s.dryer or dry, s.steel - steel + recovered)
            yield Step(Move(work, dry), end, count, steel, recovered, cost, *op)


@dataclass(frozen=True)
class Choice:
    step: Step
    cost: float  # all remaining social hours discounted to the start of the experiment
    future: float


class Policy:
    """Exact finite-horizon optimization. Cache belongs to this one planning case."""

    def __init__(self, case):
        self.case = case
        self._menus = {}

    def menu(self, year, state, info):
        key = year, state, info
        if key not in self._menus:
            self._menus[key] = self._evaluate(*key)
        return self._menus[key]

    def _evaluate(self, year, state, info):
        c = self.case
        next_info = branches(c, year, info)
        high = None if year < 2 else info == "H"
        rows = []
        for step in feasible(c, year, state, high):
            future = 0.0
            if year + 1 < c.years:
                costs = []
                for child, prob in next_info:
                    menu = self.menu(year + 1, step.end, child)
                    costs.append(prob * menu[0].cost if menu else inf)
                future = fsum(costs)
            if isfinite(future):
                rows.append(Choice(step, step.total / (1 + c.rate) ** year + future, future))
        return tuple(sorted(rows, key=lambda x: (x.cost, x.step.build, x.step.move.name)))

    def value(self):
        options = self.menu(0, self.case.initial, "?")
        if not options:
            raise ValueError("No feasible service plan for all positive-probability branches.")
        return options[0].cost
