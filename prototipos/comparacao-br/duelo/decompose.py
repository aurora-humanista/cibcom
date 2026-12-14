"""Decomposição do choque combinado em novos episódios, com os mesmos registros iniciais."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import hashlib

import numpy as np
from convbr.brazil import WORK
from convbr.scenarios import SHOCK_DAY

from .design import FOOD, base, world, Config, pair_stamp
from .engine import run
from .metrics import average, summary
from .response import Trial, Episode
from .study import PLANS, write

DIAG_SEEDS = tuple(range(6001, 6031))
COMPONENTS = {
    "cut": (False, False, "Só o corte nas entregas"),
    "demand": (False, True, "Corte e mudança de gostos"),
    "inputs": (True, False, "Corte e restrição de insumos"),
    "joint": (True, True, "Todos os choques juntos"),
}
COMPARISONS = {
    "base": ("cibcom30", "contract", "Regras mensais"),
    "warehouse": ("guard", "guard_contract", "Reserva nas duas lojas"),
    "react": ("cibcom30", "contract", "Aviso e reposição nos dois sistemas"),
}
DATES = {"together": 0, "prior": 7}


def component_world(component, seed):
    scarce, shift, _ = COMPONENTS[component]
    source = world(Config(case="combined", seed=seed, horizon=540))
    single = world(replace(source.cfg, case="supply_cut"))
    # O calendário físico controla o aperto temporário, o teto de automóveis,
    # a reserva e a técnica alternativa. A preferência é cruzada à parte.
    physical = source if scarce else single
    tastes = source if shift else single
    months = tuple(replace(m, level=n.level) for m, n in zip(physical.months, tastes.months))
    return replace(physical, months=months, tastes=tastes.tastes)


def one_block(job):
    date, comp, seed = job
    b = base()
    w = component_world(comp, seed)
    event = Episode("Corte", before=DATES[date])
    deliveries = event.calendar(w)
    stamp = hashlib.sha256((pair_stamp(w) + date).encode() + deliveries.tobytes()).hexdigest()[:20]
    idx = np.isin(b.codes, FOOD[:7]) & (w.lag == 30)
    start = event.start
    rows = []
    for setting, (plan, market, _) in COMPARISONS.items():
        for rule, key in (("plan", plan), ("market", market)):
            trial = Trial(deliveries, setting == "react", setting == "react")
            r = run(w, PLANS[key], trial=trial)
            q = r.store
            y = q.data
            m = summary(r)
            early = slice(start, start + 30)
            late = slice(start + 30, start + 60)
            focus = slice(start, start + 60)
            out = y["output"][SHOCK_DAY]
            rows.append(
                dict(
                    case=f"{date}.{comp}",
                    seed=seed,
                    rule=f"{setting}.{rule}",
                    stamp=stamp,
                    d20_60=average(q.scored["d20"], focus),
                    early=average(q.scored["d20"], early),
                    late=average(q.scored["d20"], late),
                    service_60=average(q.scored["service"], focus),
                    order_fast=100 * out[idx].mean(),
                    order_rest=100 * (out[~idx] @ b.work[~idx]) / b.work[~idx].sum(),
                    output=100 * (out @ b.work) / WORK,
                    labor_per_service=m["labor_per_service"],
                    service=m["service"],
                    error=m["error"],
                    cash_error=m["cash_error"],
                )
            )
    return rows


def calculate_diagnostic(out, jobs):
    tasks = [(date, k, s) for date in DATES for k in COMPONENTS for s in DIAG_SEEDS]
    rows = []

    def consume(it):
        for i, block in enumerate(it, 1):
            rows.extend(block)
            if not i % 30:
                print(f"componentes.csv: {i}/{len(tasks)} blocos", flush=True)

    if jobs == 1:
        consume(map(one_block, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            consume(pool.map(one_block, tasks))
    write(out / "componentes.csv", rows)
