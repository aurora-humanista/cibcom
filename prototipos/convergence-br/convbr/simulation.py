"""Daily withdrawals, delayed deliveries and periodic feasible replanning."""

from collections import deque
from dataclasses import dataclass

import numpy as np

from eqcost.model import replan_target, stock_push

from .brazil import Base, Closure, FLOW, WORK
from .planner import Limits, Schedule, Values
from .scenarios import END_LOSS, Movement, Reserve, Spec, environment, events, groups
from .shop import Flow, Inventory, clear, demand, feedback, signals, relative_gap


class Daily:
    def __init__(self, days, n):
        for name in ("orders", "posted", "wanted", "withdrawn", "arrivals", "loss", "stock", "spoiled"):
            setattr(self, name, np.empty((days, n)))
        self.budget = np.empty(days)
        self.unspent = np.empty(days)
        self.switched = np.empty(days)
        self.gap = np.empty(days)


@dataclass(frozen=True)
class Period:
    start: int
    stop: int
    review: bool
    requested: np.ndarray
    limits: Limits
    plan: Schedule
    unit_work: np.ndarray
    alternative_work: float
    closure: Closure
    reserve: Movement
    flow: Flow  # measured at the end, used only for the next review
    evaluation: Flow  # same 30-day diagnostic for all treatments
    values: Values
    gain_available: float


@dataclass(frozen=True)
class Run:
    base: Base
    spec: Spec
    day: Daily
    periods: list[Period]

    def audit(self):
        """Maximum absolute budget, inventory, dispatch or reserve violation."""
        d, b, s = self.day, self.base, self.spec
        if not all(np.isfinite(v).all() for v in vars(d).values()):
            raise FloatingPointError("Non-finite daily observation")
        opening = np.vstack((b.safety, d.stock[:-1]))
        source = np.arange(s.horizon)[:, None] - np.rint(b.lag * s.lag_scale).astype(int)
        ordered = np.take_along_axis(d.orders, np.maximum(source, 0), axis=0)
        due = np.where(source < 0, 1.0, ordered)
        residuals = [
            np.abs(due - d.arrivals - d.loss).max(),
            -d.loss.min(),
            np.abs(opening + d.arrivals - d.withdrawn - d.spoiled - d.stock).max(),
            np.abs((d.posted * d.withdrawn).sum(1) + d.unspent - d.budget).max(),
            np.abs((d.posted * d.wanted).sum(1) - d.budget).max(),
            -d.unspent.min(),
            -d.stock.min(),
            -d.spoiled.min(),
            -d.withdrawn.min(),
        ]
        balance = s.reserve_days * FLOW
        for p in self.periods:
            x, cap, m = p.plan, p.limits, p.reserve
            balance += m.refill - m.draw
            span = p.stop - p.start
            fresh = environment(b, s, p.start).ore
            residuals.extend(
                (
                    np.abs(d.orders[p.start : p.stop] - x.output).max(),
                    x.used[0] + (m.refill - m.draw) / span - fresh,
                    abs(m.draw / span - max(0.0, x.used[0] - fresh)),
                    0.2 * s.reserve_days * FLOW - balance,
                    balance - s.reserve_days * FLOW,
                    x.work - cap.work,
                    np.max(x.used - cap.materials),
                    np.max(x.output - cap.capacity),
                    s.floor - x.output.min(),
                    abs(balance - m.balance),
                    abs(x.work - x.output @ p.unit_work),
                    -p.gain_available,
                )
            )
        return float(max(residuals))


def propose(s, current, work, flow, epsilon, full_cost):
    """Translate observations into a request. Dispatch is a separate step."""
    estimate = epsilon * s.elasticity_error
    if s.rule == "band":
        target = replan_target(flow.queue / flow.days, flow.posted / flow.days / work, estimate)
        return current * (target / current) ** s.gain
    if s.rule == "limits" and full_cost is None:
        return current.copy()
    _, signal = signals(flow.paid, flow.units, full_cost if s.rule == "limits" else work)
    return current * signal ** (s.gain * estimate)


def transfer(current, target, bid, estimate, gain):
    """Reallocate along a feasible direction until its estimated benefit vanishes.

    Along the segment x(a) = current + a * direction, assume inverse demand
    bid_j * (x_j(a) / current_j) ** (-1 / estimate_j). The directional
    derivative is decreasing. A common certificate conversion cancels.
    """
    direction = target - current
    weights = bid * direction
    if weights.sum() <= 1e-10 * (bid @ current):
        return current.copy()

    def derivative(a):
        return weights @ ((1 + a * direction / current) ** (-1 / estimate))

    lo, hi = 0.0, 1.0
    if derivative(1.0) < 0:
        for _ in range(42):
            mid = (lo + hi) / 2
            if derivative(mid) > 0:
                lo = mid
            else:
                hi = mid
    return current + min(1.0, gain * hi) * direction


def update_basket(tech, limits, floor, current, paid, units, estimate, *, faa=None, gain=0.5):
    """Return the feasible consumption proposal of Algoritmos §4.

    Inputs are production constraints and aggregated records from the last
    observation window. No supplier receives the cancelled certificates.
    """
    paid, units, estimate = (np.asarray(v, dtype=float) for v in (paid, units, estimate))
    weights = np.ones(tech.n) if faa is None else np.asarray(faa, dtype=float)
    for v in (paid, units, estimate, weights):
        if v.shape != (tech.n,) or not np.isfinite(v).all() or (v < 0).any():
            raise ValueError("Invalid observation vector")
    if (weights <= 0).any() or (estimate <= 0).any() or not 0 < gain <= 1:
        raise ValueError("Require positive FAA, elasticity and a step in (0, 1]")
    if ((paid > 0) != (units > 0)).any():
        raise ValueError("Recorded payments and withdrawals must correspond")
    # After an exogenous cut, restore feasibility before comparing options.
    anchor = tech.schedule(current, limits, floor).output
    known = (units > 0) & (anchor > 0)
    if not known.any():
        return anchor
    if (anchor <= 0).any():
        raise ValueError("Introduce a new variety through a positive trial quantity first")
    bid = np.divide(paid, units, out=np.zeros_like(paid), where=known) / weights
    # Never make up a bid for a good with no withdrawals.
    floor = np.where(known, floor, anchor)
    caps = np.where(known, limits.capacity, anchor)
    fixed = Limits(limits.work, limits.materials, caps)
    target = tech.rebalance(anchor, bid, estimate, fixed, floor)
    return transfer(anchor, target, bid, estimate, gain)


def _window(recent, n):
    flow = Flow(n)
    for sale, posted in recent:
        flow.add(sale, posted)
    return flow


def _dispatch(b, s, tech, limits, floor, periods, start):
    if not start:
        want = np.ones(b.n)
    elif start % s.replan:
        # An emergency can require a different feasible dispatch today.
        # Keep the last request until the scheduled review.
        want = periods[-1].requested
    elif s.rule == "curves":
        prev = periods[-1]
        want = update_basket(
            tech,
            limits,
            floor,
            prev.plan.output,
            prev.flow.paid,
            prev.flow.units,
            b.epsilon * s.elasticity_error,
            gain=s.gain,
        )
    elif s.rule == "transfer":
        prev = periods[-1]
        anchor = tech.schedule(prev.plan.output, limits, floor).output
        bid = prev.flow.bid
        target = tech.values(bid, limits, floor).target
        want = transfer(anchor, target, bid, b.epsilon * s.elasticity_error, s.gain)
    else:
        prev = periods[-1]
        full = None
        if s.rule == "limits":
            full = tech.values(prev.flow.bid, limits, floor).full_cost
        want = propose(s, prev.plan.output, prev.unit_work, prev.flow, b.epsilon, full)
    x = tech.schedule(want, limits, floor)
    amounts = tech.work * x.activities
    unit_work = np.bincount(tech.goods, weights=amounts) / x.output
    return want, x, unit_work, float(amounts[b.n :].sum())


def deviation(b, rule, sale, stock, order, arrivals):
    """Select the shop observation and its reference independently of production."""
    if rule in ("arrivals", "timed"):
        # A missing delivery signals an interruption. The shop holds the cost.
        measured = sale.estimated if rule == "timed" else sale.withdrawn
        return relative_gap(measured, arrivals)
    if rule == "band":
        measured = sale.withdrawn + 0.5 * sale.first_unmet
        push = stock_push(stock, arrivals, order, b.safety, b.limit, 0.1, 0.25, True)
        return np.where(arrivals > 0, relative_gap(measured, arrivals) + push, 0.0)
    raise ValueError(f"Unknown shop rule {rule}")


def simulate(b: Base, s: Spec) -> Run:
    """The planner sees lagged sales. Only the shop sees today's customers."""
    days = Daily(s.horizon, b.n)
    periods = []
    calendar = events(s)
    techs = {flag: b.technology(flag) for flag in (True, False)}
    floor = np.full(b.n, s.floor)
    reserve = Reserve(s.reserve_days)
    inventory = Inventory(b.safety, b.shelf)
    posted = b.work.copy()
    lag = np.rint(b.lag * s.lag_scale).astype(int)
    idx = np.arange(b.n)
    recent = deque(maxlen=min(s.replan, max(s.window, 30)))
    options = groups(b.codes)
    rng = np.random.default_rng(s.seed)
    noise = rng.lognormal(-0.5 * s.noise**2, s.noise, size=(s.horizon, b.n))

    for start, stop in zip(calendar, calendar[1:]):
        env = environment(b, s, start)
        tech = techs[env.alternative]
        slot = reserve.offer(
            env.ore, stop - start, shortage_left=env.shortage_left, refill_left=env.refill_left
        )
        limits = Limits(WORK, np.array([slot.limit, env.water]), env.caps)
        want, plan, unit_work, extra = _dispatch(b, s, tech, limits, floor, periods, start)
        movement = reserve.commit(slot, plan.used[0])
        supply = plan.output
        days.orders[start:stop] = supply
        budget = plan.work if s.budget == "plan" else WORK
        for day in range(start, stop):
            source = day - lag
            due = np.where(source < 0, 1.0, days.orders[np.maximum(source, 0), idx])
            arrived = due * env.loss_factor if day < END_LOSS else due
            wanted = demand(env.level * noise[day], posted / b.work, b.work, b.epsilon, budget)
            sale = clear(wanted, inventory.stock + arrived, posted, options, s.substitution)
            spoiled = inventory.close(arrived, sale.withdrawn)
            days.wanted[day] = wanted
            days.posted[day] = posted
            days.withdrawn[day] = sale.withdrawn
            days.arrivals[day] = arrived
            days.loss[day] = due - arrived
            days.stock[day] = inventory.stock
            days.spoiled[day] = spoiled
            days.budget[day] = budget
            days.unspent[day] = sale.unspent
            days.switched[day] = sale.switched
            days.gap[day] = sale.paid.sum() - unit_work @ sale.withdrawn
            recent.append((sale, posted))
            change = deviation(b, s.shop_rule, sale, inventory.stock, supply, arrived)
            posted = feedback(posted, change)

        # Hold the last observed unit bids fixed. The relative LP gap asks
        # how much more could be obtained by a feasible change of output.
        history = list(recent)
        flow = _window(history[-s.window :], b.n)
        evaluation = flow if s.window == 30 else _window(history[-30:], b.n)
        values = tech.values(evaluation.bid, limits, floor)
        gain = 1 - (evaluation.bid @ supply) / values.value
        periods.append(
            Period(
                start,
                stop,
                bool(start and start % s.replan == 0),
                want,
                limits,
                plan,
                unit_work,
                extra,
                b.close(plan.work),
                movement,
                flow,
                evaluation,
                values,
                float(gain),
            )
        )

    return Run(b, s, days, periods)
