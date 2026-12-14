"""Contrastes, calibração separada e variantes. O mesmo mundo é reusado em cada bloco."""

import csv
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from statistics import fmean
import numpy as np

from .design import CASES, Config, Policy, world
from .engine import run
from .metrics import summary, by_good, monthly, daily

SEEDS = tuple(range(2001, 2031))
TRAIN = (11, 23, 37)
TRAIN_CASES = ("supply_cut", "harvest", "demand_shift", "combined")
PLANS = {
    "cibcom": Policy("cibcom", 180, 90),
    "cibcom30": Policy("cibcom", label="cibcom30"),
    "contract": Policy("contract"),
    "contract180": Policy("contract", 180, 90, label="contract180"),
    "private": Policy("private"),
    "hybrid": Policy("hybrid"),
    "spot": Policy("contract", spot=True, label="spot"),
    "owners": Policy("contract", incomes="cash", label="owners"),
    "equal": Policy("cibcom", 180, 90, incomes="equal", label="equal"),
    "transfer": Policy("private", incomes="equal", label="transfer"),
    "contract_equal": Policy("contract", 180, 90, incomes="equal", label="contract_equal"),
    "guard": Policy("cibcom", protect_stock=True, label="guard"),
    "guard180": Policy("cibcom", 180, 90, protect_stock=True, label="guard180"),
    "guard_contract": Policy("contract", protect_stock=True, label="guard_contract"),
    "spot_plan": Policy("cibcom", spot=True, label="spot_plan"),
    "nofloor": Policy("cibcom", protect=False, label="nofloor"),
}
LABELS = {
    "cibcom": "Cibcom · 180 dias",
    "cibcom30": "Cibcom · 30 dias",
    "contract": "Mercado com piso",
    "contract180": "Mercado com piso · 180 dias",
    "private": "Mercado sem piso",
    "hybrid": "Rede híbrida",
    "spot": "Mercado à vista com piso",
    "owners": "Mercado com renda da propriedade",
    "equal": "Cibcom com vales iguais",
    "transfer": "Mercado com transferência integral",
    "contract_equal": "Mercado com piso e verba igual · 180 dias",
    "guard": "Cibcom com reserva na loja",
    "guard180": "Cibcom com reserva · 180 dias",
    "guard_contract": "Mercado com reserva na loja",
    "spot_plan": "Cibcom com leilão de vales",
    "nofloor": "Cibcom sem piso · 30 dias",
    "tuned_plan": "Cibcom ajustado",
    "tuned_firms": "Mercado ajustado",
}
# Alterar um fator por vez. O mínimo do avaliador se mantém em 0,80.
ROBUST = {
    "severe": ("supply_cut", dict(delivery=0.30)),
    "short_lag": ("combined", dict(lag_scale=0.0)),
    "long_lag": ("combined", dict(lag_scale=2.0)),
    "reserve0": ("combined", dict(reserve=0.0)),
    "investment0": ("combined", dict(investment=0.0)),
    "low_floor": ("supply_cut", dict(meal=0.60)),
    "high_floor": ("supply_cut", dict(meal=0.95)),
    "limit4": ("harvest", dict(bid_limit=4.0)),
    "limit16": ("harvest", dict(bid_limit=16.0)),
    "unbounded": ("harvest", dict(bid_limit=0.0)),
    "uniform": ("combined", dict(heterogeneous=False)),
    "no_noise": ("combined", dict(noise=0.0)),
}


def write(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = iter(rows)
    head = next(rows)

    def fmt(x):
        if isinstance(x, (float, np.floating)):
            if not np.isfinite(x):
                raise ArithmeticError("Número não finito")
            return format(x, ".10g") if x else "0"
        return x

    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(head), lineterminator="\n")
        w.writeheader()
        w.writerow({k: fmt(v) for k, v in head.items()})
        for row in rows:
            w.writerow({k: fmt(v) for k, v in row.items()})


def read(path):
    with Path(path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def train_blocks():
    grid = tuple(
        Policy(k, gain=g, price_gain=price, label=f"{k}_{g}_{price}")
        for k, g, price in product(["cibcom", "contract"], (0.25, 0.50, 0.85), (0.08, 0.20, 0.35))
    )
    # Dividir em blocos menores para poder distribuir a grade pelos processos.
    for s, case, policy in product(TRAIN, TRAIN_CASES, grid):
        yield "train", Config(case=case, seed=s, horizon=540), (policy,)


def select(train):
    keys = defaultdict(list)
    for r in train:
        keys[r["kind"], float(r["gain"]), float(r["price_gain"])].append(r)
    best = []
    for kind in ("cibcom", "contract"):
        scores = {}
        for (k, g, p), rows in keys.items():
            if k != kind:
                continue
            if {(int(r["seed"]), r["case"]) for r in rows} != set(product(TRAIN, TRAIN_CASES)) or len(
                rows
            ) != 12:
                raise ValueError("Calibração incompleta")
            scores[g, p] = (
                fmean(float(r["d20"]) for r in rows),
                -fmean(float(r["service"]) for r in rows),
                g,
                p,
            )
        if len(scores) != 9:
            raise ValueError("Faltam parâmetros da grade")
        g, p = min(scores, key=scores.get)
        best.append(
            Policy(kind, gain=g, price_gain=p, label="tuned_plan" if kind == "cibcom" else "tuned_firms")
        )
    return tuple(best)


def standard_blocks(seeds=SEEDS, tuned=()):
    for case, s in product(CASES, seeds):
        yield "main", Config(case=case, seed=s), tuple(PLANS.values()) + tuple(tuned)


def stress_blocks():
    arms = tuple(
        PLANS[k]
        for k in ("cibcom", "cibcom30", "contract", "spot", "hybrid", "guard", "guard_contract", "spot_plan")
    )
    for name, (case, params) in ROBUST.items():
        for seed in SEEDS[: 1 if name == "no_noise" else 10]:
            yield name, Config(case=case, seed=seed, **params), arms


def execute(block):
    variant, cfg, policies = block
    w = world(cfg)
    rows, months, goods, days = [], [], [], []
    curves = {}
    for p in policies:
        key = dict(variant=variant, case=cfg.case, seed=cfg.seed, rule=p.key)
        try:
            r = run(w, p)
            sim = summary(r)
        except Exception as exc:
            raise RuntimeError(f"Erro no bloco {key}, {p}, {cfg}: {exc}") from exc
        row = {
            **key,
            "kind": p.kind,
            "review": p.review,
            "window": p.window,
            "gain": p.gain,
            "price_gain": p.price_gain,
            "protection": int(p.has_floor),
            "spot": int(p.spot),
            "protect_stock": int(p.protect_stock or p.spot),
            "incomes": p.incomes,
            "need": cfg.need,
            "meal": cfg.meal,
            "delivery": cfg.delivery,
            "lag": cfg.lag_scale,
            "noise": cfg.noise,
            "reserve": cfg.reserve,
            "expansion_limit": cfg.investment,
            "bid_limit": cfg.bid_limit,
            **sim,
        }
        rows.append(row)
        if variant == "main":
            # Séries em todas as sementes e inspeção detalhada da primeira.
            a = r.store.scored
            curves[p.key] = np.column_stack((a["d20"], a["service"], a["service20"], a["volume"])) * 100
            goods.extend({**key, **x} for x in by_good(r))
            if cfg.seed == SEEDS[0]:
                months.extend({**key, **x} for x in monthly(r))
                if cfg.case in ("supply_cut", "combined"):
                    days.extend({**key, **x} for x in daily(r))
    if len({x["stamp"] for x in rows}) != 1:
        raise ValueError("Mundos diferentes no par")
    return rows, months, goods, days, curves


def calculate(blocks, jobs, path):
    blocks = list(blocks)
    path = Path(path)
    rows, months, goods, days = [], [], [], []
    means = {}
    per_good = {}

    def consume(results):
        for i, (group, m, g, d, c) in enumerate(results, 1):
            rows.extend(group)
            months.extend(m)
            for x in g:
                if x["seed"] == SEEDS[0]:
                    goods.append(x)
                k = x["case"], x["rule"], x["code"]
                if k not in per_good:
                    keys = ("case", "rule", "code", "name", "lag", "shelf")
                    per_good[k] = [
                        {k: x[k] for k in keys},
                        0,
                        {
                            f: None if v is None else 0.0
                            for f, v in x.items()
                            if f not in (*keys, "seed", "variant")
                        },
                    ]
                item = per_good[k]
                item[1] += 1
                for f in item[2]:
                    if item[2][f] is not None:
                        item[2][f] += x[f]
            days.extend(d)
            case = group[0]["case"]
            for arm, value in c.items():
                k = case, arm
                if k not in means:
                    means[k] = [0, np.zeros_like(value)]
                means[k][0] += 1
                means[k][1] += value
            if not i % 10 or i == len(blocks):
                print(f"{path.name}: {i}/{len(blocks)} blocos, {len(rows)} trajetórias", flush=True)

    if jobs == 1:
        consume(map(execute, blocks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            consume(pool.map(execute, blocks))
    write(path, rows)
    if months:
        write(path.parent / "meses.csv", months)
        write(path.parent / "bens.csv", goods)
        write(
            path.parent / "bens_medias.csv",
            (
                {**k, "n": n, **{f: (v / n if v is not None else None) for f, v in values.items()}}
                for k, n, values in per_good.values()
            ),
        )
        write(path.parent / "dias.csv", days)
        write(
            path.parent / "curvas.csv",
            (
                dict(case=case, rule=arm, n=n, day=i, d20=a, service=b, service20=c, gross=d)
                for (case, arm), (n, totals) in means.items()
                for i, (a, b, c, d) in enumerate(totals / n)
            ),
        )
    return rows
