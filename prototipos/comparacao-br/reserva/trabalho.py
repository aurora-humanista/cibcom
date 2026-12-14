"""Controle posterior. Limitar o plano às horas que a referência usou em cada mês."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product

from duelo.design import CASES, Config, world, pair_stamp
from duelo.evidence import ensure
from duelo.study import read, write
from convbr.brazil import WORK
import numpy as np
from .ensaio import execute, metrics
from .blocos import SEEDS
from .resultados import compare, PRIMARY

REFERENCES = ("atual", "leilao_reserva", "voluntario")
MEASURES = PRIMARY + ("service20_60", "effort", "spoil")


def observe(task):
    case, seed = task
    w = world(Config(case=case, seed=seed))
    stamp = sha256((pair_stamp(w) + "|95").encode()).hexdigest()[:20]
    scores, log = [], []
    for label in REFERENCES:
        reference = execute(w, label, 95)
        budget = np.array([m["work"] * WORK for m in reference.months])
        plan = execute(w, "proposta", 95, ceilings=budget)
        used = np.array([m["work"] * WORK for m in plan.months])
        ensure(
            plan.stamp == reference.stamp and (used <= budget + 1.0e-6).all(), "Uso acima do teto observado."
        )
        tag = dict(case=case, seed=seed, source=label)
        scores.append(
            dict(**tag, cap=95, stamp=stamp, reference=100 * budget.mean() / WORK, **metrics(plan, 180))
        )
        for month, (limit, actual) in enumerate(zip(budget, used), 1):
            log.append(dict(**tag, month=month, limit=limit, used=actual))
    return scores, log


def calculate(folder, jobs):
    tasks = list(product(CASES, SEEDS))
    scores, log = [], []

    def collect(results):
        for i, (batch, periods) in enumerate(results, 1):
            scores.extend(batch)
            log.extend(periods)
            if i % 60 == 0:
                print("horas", i, "de", len(tasks), flush=True)

    if jobs < 1:
        raise ValueError("Informe ao menos um processo.")
    if jobs == 1:
        collect(map(observe, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(observe, tasks))
    write(folder / "horas.csv", scores)
    write(folder / "limites.csv", log)


def analyze(folder):
    main = read(folder / "principal.csv")
    scores = read(folder / "horas.csv")
    out = []
    for case, source in product(CASES, REFERENCES):
        a = {int(x["seed"]): x for x in scores if x["case"] == case and x["source"] == source}
        b = {
            int(x["seed"]): x for x in main if x["case"] == case and x["cap"] == "95" and x["rule"] == source
        }
        ensure(set(a) == set(b) == set(SEEDS), "Amostra incompleta em horas.")
        for seed in a:
            ensure(abs(float(a[seed]["reference"]) - float(b[seed]["effort"])) < 1.0e-6, "Teto divergente.")
        out.extend(dict(case=case, source=source, **r) for r in compare(a, b, MEASURES))
    write(folder / "horas_pares.csv", out)
