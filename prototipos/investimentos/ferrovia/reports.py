"""Paired forecasting experiment with independently generated demand for each corridor."""

from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from math import exp, fsum
from random import Random
from statistics import fmean

from .model import Case, Policy
from .review import evaluate, simulate
from .account import Receipt, register

RULES = ("sponsor", "equal", "history", "independent", "joint_bias", "honest")


def loss(prob, observed):
    if not 0 <= prob <= 1 or type(observed) is not bool:
        raise ValueError("A probability and an observed binary event are required.")
    return (prob - int(observed)) ** 2


def blend(reports, weights, *, exclude=None):
    if len(reports) != 3 or len(weights) != 3 or exclude not in (None, 0, 1, 2):
        raise ValueError("Expected three authors.")
    if not all(0 <= q <= 1 for q in (*reports, *weights)):
        raise ValueError("Invalid probability or weight.")
    pairs = [(p, w) for i, (p, w) in enumerate(zip(reports, weights)) if i != exclude]
    total = fsum(w for p, w in pairs)
    if not total:
        raise ValueError("No eligible reports.")
    return fsum(w * p for p, w in pairs) / total


@dataclass
class History:
    # Four neutral pseudo-events keep short histories from deciding alone.
    count: int = 0
    errors: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])

    def weights(self):
        unscaled = [exp(-10 * (1 + s) / (4 + self.count)) for s in self.errors]
        return tuple(x / fsum(unscaled) for x in unscaled)

    def resolve(self, reports, observed):
        if observed is None:
            return
        if len(reports) != 3:
            raise ValueError("Need the same three authors for every event.")
        self.errors = [s + loss(p, observed) for s, p in zip(self.errors, reports)]
        self.count += 1


@dataclass(frozen=True)
class Event:
    true_prob: float
    reports: tuple[float, ...]
    low: int
    signal: bool
    high: bool


def series(n=320, seed=20261212):
    """Synthetic corridors. The actors see their own 12 preliminary observations.
    Cases are sequential: earlier events have settled before the next submission.
    """
    if type(n) is not int or n <= 0:
        raise ValueError("At least one episode is required.")
    rng = Random(seed)
    events = []
    for j in range(n):
        p = rng.choice((0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85))
        low = rng.choice((8, 20))
        reports = tuple((1 + sum(rng.random() < p for _ in range(12))) / 14 for _ in range(3))
        high = rng.random() < p
        signal = high if rng.random() < Case.accuracy else not high
        events.append(Event(p, reports, low, signal, high))
    return events


def experiment(events):
    """Score all reports including rejected projects. No true probability
    enters the decision; it is used exclusively to evaluate the resulting rule.
    """
    hist = History()
    biased = History()
    neutral = History()
    rows = []

    @lru_cache(maxsize=32)
    def policy(low, prob):
        return Policy(Case(prior=prob, low=low))

    for j, event in enumerate(events, 1):
        p, a, b = event.reports
        reports = (min(0.95, p + 0.25), a, b)
        cartel = tuple(min(0.95, x + 0.25) for x in event.reports)
        w = hist.weights()
        wc = biased.weights()
        wn = neutral.weights()

        def outside(weights):
            total = fsum(weights[1:])
            return (0.0, weights[1] / total, weights[2] / total)

        allocation = ((1.0, 0.0, 0.0), (1 / 3,) * 3, w, outside(w), outside(wc), wn)
        # One exogenous realization for all six policies, even without a railway.
        field = Case(prior=event.true_prob, low=event.low)
        observed = field.high if event.high else field.low
        settled = register(field, Receipt(observed, observed))
        informed_cost = policy(event.low, event.true_prob).value()
        for rule, weights in zip(RULES, allocation, strict=True):
            published = event.reports if rule == "honest" else cartel if rule == "joint_bias" else reports
            forecast = blend(published, weights)
            planner = policy(event.low, forecast)
            trace = simulate(planner, event.signal, event.high)
            # Reweight all four leaves using the hidden generating distribution.
            # This benchmark knows the true frequency, never the realized leaf.
            cost = evaluate(planner, field)
            rows.append(
                dict(
                    episode=j,
                    rule=rule,
                    low=event.low,
                    true_prob=event.true_prob,
                    report_1=published[0],
                    report_2=published[1],
                    report_3=published[2],
                    weight_1=weights[0],
                    weight_2=weights[1],
                    weight_3=weights[2],
                    forecast=forecast,
                    choice=trace.steps[0].move.name,
                    signal=event.signal,
                    high=event.high,
                    brier=loss(forecast, settled),
                    expected_cost=planner.value(),
                    realized_cost=trace.pv,
                    reference_cost=informed_cost,
                    evaluated_cost=cost,
                    excess=cost - informed_cost,
                )
            )
        hist.resolve(reports, settled)
        biased.resolve(cartel, settled)
        neutral.resolve(event.reports, settled)
    return rows


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["rule"]].append(row)
    out = []
    for name in RULES:
        items = groups[name]
        averages = {
            k: fmean(x[k] for x in items)
            for k in ("weight_1", "weight_2", "weight_3", "brier", "realized_cost", "excess")
        }
        out.append(
            dict(rule=name, count=len(items), starts=sum(x["choice"] == "start" for x in items), **averages)
        )
    return out


def manipulation():
    """The sponsor knows the shared 40% belief, likes ground-breaking and
    cares about the expected score. Exhaust its possible integer reports
    holding the two other reports fixed. Private points are not social hours.
    """
    field = Case(prior=0.4)
    informed = Policy(field).value()
    rows = []
    for rule, w in (("sponsor", (1, 0, 0)), ("equal", (1 / 3,) * 3), ("independent", (0, 0.5, 0.5))):
        for k in range(101):
            report = k / 100
            p = blend((report, field.prior, field.prior), w)
            plan = Policy(Case(prior=p))
            first = plan.menu(0, plan.case.initial, "?")[0]
            cost = evaluate(plan, field)
            rows.append(
                dict(
                    rule=rule,
                    belief=field.prior,
                    report=report,
                    forecast=p,
                    starts=first.step.move.name == "start",
                    penalty=(k - 40) ** 2 / 100,
                    excess=0.0 if abs(cost - informed) < 1e-9 else cost - informed,
                )
            )
    return rows


def responses(rows, benefit):
    """Best report given a private benefit in points. Break ties in favour
    of the smaller distortion. All alternatives remain auditable.
    """
    if not 0 <= benefit < float("inf"):
        raise ValueError("Invalid private benefit.")
    groups = defaultdict(list)
    for row in rows:
        groups[row["rule"]].append(row)
    return [
        max(variants, key=lambda x: (benefit * x["starts"] - x["penalty"], -x["penalty"]))
        for variants in groups.values()
    ]
