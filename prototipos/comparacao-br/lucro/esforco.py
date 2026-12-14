"""Diagnóstico de trabalho após observar o uso de horas pelas empresas."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import ambiente  # noqa: F401
import numpy as np
from duelo.design import Config, world, CASES, MONTH
from duelo.study import SEEDS, PLANS, write
from duelo.engine import run
from duelo.metrics import summary
from convbr.brazil import WORK
from experimento import CORE
from simular import simulate, metrics

LIMITS = ("plan_cap", "nofloor_cap", "plan95", "nofloor95")
VERSIONS = (("buyer", "cibcom30", "plan_cap", "plan95"), ("free", "nofloor", "nofloor_cap", "nofloor95"))


def evaluate(pair):
    case, seed = pair
    w = world(Config(case=case, seed=seed))
    comparisons = []
    periods = []
    for firm, plan, replay, constant in VERSIONS:
        # Reproduzir a trajetória das empresas sem arredondar o teto mensal.
        result = simulate(w, CORE[firm])
        market = metrics(result)
        used = np.array([m["work"] * WORK for m in result.run.months])
        for rule, ceilings in ((replay, used), (constant, np.full_like(used, 0.95 * WORK))):
            capped = run(w, PLANS[plan], monthly_work=ceilings)
            row = summary(capped)
            spent = np.array([m["work"] * WORK for m in capped.months])
            if max(spent - ceilings) > 1.0e-6 or row["stamp"] != market["stamp"]:
                raise ArithmeticError("Trabalho acima do limite ou sequência trocada")
            tag = dict(case=case, rule=rule, seed=seed, firm=firm)
            comparisons.append(
                dict(
                    **tag,
                    **row,
                    firm_effort=market["effort"],
                    firm_gap=market["d20_60"],
                    firm_coverage=market["service"],
                    firm_work=market["labor_per_service"],
                    max_allowed=100 * ceilings.mean() / WORK,
                    slack=100 * (ceilings - spent).mean() / WORK,
                )
            )
            for i, (budget, actual, other) in enumerate(zip(ceilings, spent, used)):
                periods.append(dict(**tag, day=i * MONTH, limit=budget, work=actual, firm_work=other))
    return comparisons, periods


def investigate(folder, jobs):
    tasks = list(product(CASES, SEEDS))
    rows = []
    months = []

    def collect(values):
        for i, (out, period) in enumerate(values, 1):
            rows.extend(out)
            months.extend(period)
            if i % 30 == 0:
                print("horas", i, len(tasks), flush=True)

    if jobs == 1:
        collect(map(evaluate, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(evaluate, tasks))
    write(folder / "trabalho.csv", rows)
    write(folder / "limites_mensais.csv", months)
