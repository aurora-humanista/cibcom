"""Mede o que é obrigatório no comparador e muda apenas o mínimo técnico."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from dataclasses import replace

import ambiente  # noqa: F401
import numpy as np
from convbr.brazil import WORK
from duelo.design import CASES, MONTH, Config, world, base
from duelo.market import CREDIT_RATE
from duelo.study import PLANS, SEEDS, write
from duelo.engine import run
from duelo.metrics import summary


class Voluntary:
    """Desliga somente a ordem técnica. Só é usada sem compra pública."""

    def __init__(self, w):
        self.calendar = np.repeat([e.yield_ for e in w.months], MONTH, axis=0)

    def contract(self, t, d, minimum, floor):
        if floor.any():
            raise ValueError("Este controle requer um sistema sem piso alimentar")
        return np.zeros_like(minimum)

    def protect(self, t, d, floor):
        return None


def diagnose(r, released=False):
    b = base()
    w = r.world
    plan = r.policy
    moments = []
    bills = np.zeros(b.n)
    flags = np.zeros(b.n, dtype=int)
    for i, dec in enumerate(r.decisions):
        if i * MONTH < plan.review:
            continue
        delivered = dec.output
        technical = np.zeros(b.n) if released else np.minimum(w.months[i].caps, 0.2)
        public = np.minimum(w.months[i].caps, r.store.floor)
        at_technical = (abs(delivered - technical) <= 1e-8) & (public < technical) & (technical > 0)
        below = delivered < 0.2 - 1e-8
        zero = delivered < 1e-9
        cost = dec.unit_cost * (1 + CREDIT_RATE * w.lag / MONTH)
        # Teste de cobertura de custo pela parcela contratada, sem supor perda no trajeto.
        gap = np.maximum(0, cost - b.work) * public if plan.market else np.zeros(b.n)
        flags += gap > 1e-8
        bills += gap * MONTH
        moments.append(
            dict(
                at_technical=at_technical.sum(),
                below20=below.sum(),
                zero=zero.sum(),
                procurement_below_cost=(gap > 1e-8).sum(),
                procurement_gap=gap.sum() * MONTH,
                monthly_losses=r.months[i]["loss_making"],
                locked=100 * (b.work @ np.maximum(technical, public)) / WORK,
            )
        )
    return {
        **{k: sum(m[k] for m in moments) for k in moments[0] if k != "locked"},
        "locked": np.mean([m["locked"] for m in moments]),
        "sectors_below_cost": int((flags > 0).sum()),
    }


def single(pair):
    case, seed = pair
    w = world(Config(case=case, seed=seed))
    data = []
    examples = []
    policies = {
        "private": PLANS["private"],
        "released": PLANS["private"],
        "contract": PLANS["contract"],
        "plan_equal": replace(PLANS["cibcom30"], incomes="equal"),
        "nofloor_equal": replace(PLANS["nofloor"], incomes="equal"),
    }
    for name, policy in policies.items():
        r = run(w, policy, trial=Voluntary(w) if name == "released" else None)
        m = summary(r)
        data.append(
            dict(
                case=case,
                seed=seed,
                rule=name,
                **diagnose(r, name == "released"),
                **{
                    k: m[k]
                    for k in (
                        "stamp",
                        "d20_60",
                        "d20",
                        "gap_all",
                        "service",
                        "service20",
                        "service_60",
                        "effort",
                        "labor_per_service",
                        "firms_replaced",
                        "profit",
                        "recap",
                        "cash_error",
                        "error",
                        "service_taste",
                        "service_full",
                        "spoil",
                        "public_bill",
                        "unspent",
                        "transfer",
                        "investment",
                    )
                },
            )
        )
        if seed == SEEDS[0] and case == "combined" and policy.market:
            b = base()
            for i in (6, 7):
                dec = r.decisions[i]
                cost = dec.unit_cost * (1 + CREDIT_RATE * w.lag / MONTH)
                for j, c in enumerate(b.codes):
                    examples.append(
                        dict(
                            day=i * MONTH,
                            rule=name,
                            code=c,
                            good=b.names[j],
                            made=dec.output[j],
                            technical=0.0 if name == "released" else 0.2,
                            public=r.store.floor[j],
                            cost=cost[j],
                            public_price=b.work[j] if r.store.floor[j] > 0 else None,
                            price_last=r.store.data["posted"][i * MONTH - 1, j],
                        )
                    )
    return data, examples


def audit(folder, jobs):
    tasks = list(product(CASES, SEEDS))
    rows = []
    details = []

    def collect(result):
        for n, (part, extra) in enumerate(result, 1):
            rows.extend(part)
            details.extend(extra)
            if n % 30 == 0:
                print("auditoria", n, len(tasks), flush=True)

    if jobs == 1:
        collect(map(single, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(single, tasks))
    write(folder / "auditoria.csv", rows)
    write(folder / "exemplo.csv", details)
