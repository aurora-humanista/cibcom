"""Repetição sem recalibrar parâmetros. Dois cenários em 30 sequências nunca usadas no painel."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from statistics import fmean
from pathlib import Path

from ambiente import HERE
from duelo.study import PLANS, SEEDS, write
from duelo.design import Config, world
from duelo.engine import run
from duelo.metrics import summary
from convbr.brazil import WORK
from experimento import CORE
from simular import simulate, metrics

CASES = ("steady", "supply_cut")
UNUSED = range(81001, 81031)


def one(task):
    case, seed = task
    w = world(Config(seed=seed, case=case))
    firms = simulate(w, CORE["buyer"])
    caps = [m["work"] * WORK for m in firms.run.months]
    a = summary(run(w, PLANS["cibcom30"]))
    m = metrics(firms)
    c = summary(run(w, PLANS["cibcom30"], monthly_work=caps))
    if not a["stamp"] == m["stamp"] == c["stamp"]:
        raise ValueError("Sequência diversa")
    out = dict(case=case, seed=seed, stamp=a["stamp"])
    for k in ("d20_60", "service", "labor_per_service", "effort"):
        out["plan_" + k] = a[k]
        out["firms_" + k] = m[k]
        out["cap_" + k] = c[k]
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE / "scratch")
    cli.add_argument("--jobs", type=int, default=1)
    args = cli.parse_args()
    if args.jobs < 1 or set(UNUSED) & set(SEEDS):
        cli.error("Use processos positivos e sequências novas")
    tasks = product(CASES, UNUSED)
    if args.jobs == 1:
        rows = list(map(one, tasks))
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            rows = list(pool.map(one, tasks))
    write(args.out / "amostra_extra.csv", rows)
    print("Indicador | Cibcom | Firmas | Cibcom com teto mensal")
    for case in CASES:
        part = [r for r in rows if r["case"] == case]
        print(case, len(part))
        for k in ("d20_60", "service", "labor_per_service", "effort"):
            print(k, " ".join(f"{fmean(r[x + '_' + k] for r in part):.5f}" for x in ("plan", "firms", "cap")))
        print(
            "Diferença de cobertura com teto (p.p.)",
            fmean(r["cap_service"] - r["firms_service"] for r in part),
        )


if __name__ == "__main__":
    main()
