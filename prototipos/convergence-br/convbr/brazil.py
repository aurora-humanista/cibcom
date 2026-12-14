"""The plan-br basket and two *monetary* exposure indices from the MIP."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from planbr.closure import READING, RESERVE, plan_closure
from planbr.data import DATA_DIR as DATA_DIR
from planbr.data import DAYS, load_goods_table
from closure.closure import deduction
from eqcost.report import CLASSES

from .planner import Technology

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "base.json"
RESOURCES = ("07911", "36801")
WORK = 1000.0
FLOW = 100.0


def calibrate(econ, dest=BASE):
    """Rebuild the small portable snapshot from closure-br data."""
    # Disaggregate household demand including distribution margins by good.
    final = np.zeros((len(econ.product_codes), len(econ.goods)))
    final[econ.goods, np.arange(len(econ.goods))] = econ.cons_dom
    final[econ.margin_index] = econ.margin_dom_total * econ.margin_share
    mip = econ.mip
    activity = np.linalg.solve(np.eye(len(mip.A)) - mip.A, mip.D @ final)
    requirements = (mip.Bn + mip.Bm) @ activity
    ore, water = requirements[[econ.product_codes.index(code) for code in RESOURCES]]
    without_goods = plan_closure(econ, np.zeros(len(econ.goods)))
    data = {
        "occupations_2015": econ.occupations_2015,
        "other_individual_labour": without_goods.individual_labour,
        "population_per_employed": econ.population / econ.employed,
        "goods": [
            dict(code=code, occupation_years=w, ore_million_brl=o, water_services_million_brl=a)
            for code, w, o, a in zip(econ.codes, econ.pstar, ore, water)
        ],
    }
    Path(dest).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


@dataclass(frozen=True)
class Closure:
    occupations: float
    d03: float


class Base:
    @classmethod
    def load(cls, path=BASE):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def __init__(self, data):
        rows = data["goods"]
        self.codes = [r["code"] for r in rows]
        self.n = len(rows)
        table = {r["code"]: r for r in load_goods_table()}
        if sorted(table) != sorted(self.codes):
            raise ValueError("The snapshot must include every plan-br good exactly once")
        self.names = [table[c]["name"] for c in self.codes]
        self.classes = np.array([table[c]["product_class"] for c in self.codes])
        self.epsilon = np.array([table[c]["elasticity"] for c in self.codes])
        self.lag = np.array([CLASSES[c]["lag"] for c in self.classes])
        self.shelf = np.array([CLASSES[c]["shelf_days"] for c in self.classes])
        self.safety = np.array([CLASSES[c]["safety_days"] for c in self.classes])
        self.limit = np.array([CLASSES[c]["limit_days"] for c in self.classes])
        self.pstar = np.array([r["occupation_years"] for r in rows])
        self.work = WORK * self.pstar / self.pstar.sum()
        raw = np.array([[r[key] for r in rows] for key in ("ore_million_brl", "water_services_million_brl")])
        self.resource_totals = raw.sum(axis=1)
        self.inputs = FLOW * raw / self.resource_totals[:, None]
        self.occupations = float(data["occupations_2015"])
        self.other_individual = float(data["other_individual_labour"])
        self.n_over_e = float(data["population_per_employed"])

    def close(self, work):
        """Hold the other final uses fixed. Include work on alternative techniques."""
        goods = work / WORK * self.pstar.sum() * DAYS
        total = self.occupations - self.pstar.sum() * DAYS + goods
        f = 1 - (self.other_individual + goods) / total + RESERVE
        return Closure(total / self.occupations, deduction(f, 0.3, 1.0, self.n_over_e, READING))

    def technology(self, alternative):
        """An illustrative ore-saving technique in ore-intensive sectors."""
        active = (self.inputs[0] / FLOW > self.work / WORK) & alternative
        goods = np.r_[np.arange(self.n), np.flatnonzero(active)]
        labour = np.r_[self.work, 1.06 * self.work[active]]
        extra = self.inputs[:, active] * np.array([[0.6], [1.1]])
        return Technology(goods, labour, np.hstack((self.inputs, extra)))
