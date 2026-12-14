"""Exhaustive check for small, indivisible projects with independent net savings."""

from dataclasses import dataclass
from itertools import combinations
import math


@dataclass(frozen=True)
class Project:
    name: str
    slots: tuple[int, ...]
    net: float


EXAMPLE = (Project("A", (6,), 90), Project("B", (5,), 70), Project("C", (5,), 70))


@dataclass(frozen=True)
class Package:
    names: str
    used: tuple[int, ...]
    net: float


def portfolios(jobs, capacity):
    jobs = tuple(sorted(jobs, key=lambda x: x.name))
    if len({x.name for x in jobs}) != len(jobs) or not capacity:
        raise ValueError("Use distinct project identifiers and at least one resource.")
    if any(len(x.slots) != len(capacity) or len(x.name) != 1 or not math.isfinite(x.net) for x in jobs):
        raise ValueError("Use one letter per project, finite values and all resource columns.")
    if any(type(v) is not int or v < 0 for row in [capacity, *(x.slots for x in jobs)] for v in row):
        raise ValueError("Requirements and capacities must be nonnegative whole units.")
    options = []
    for n in range(len(jobs) + 1):
        for package in combinations(jobs, n):
            used = tuple(sum(p.slots[j] for p in package) for j in range(len(capacity)))
            if all(x <= c for x, c in zip(used, capacity)):
                options.append(Package("".join(p.name for p in package), used, sum(p.net for p in package)))
    return sorted(options, key=lambda p: (-p.net, p.used, p.names))


def select(jobs, capacity, *, require=None, exclude=None):
    for p in portfolios(jobs, capacity):
        if (not require or require in p.names) and (not exclude or exclude not in p.names):
            return p
    raise ValueError("No feasible package meets the selection.")
