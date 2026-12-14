"""Contraprovas da análise. Lê o protótipo sem alterar as suas saídas."""

import argparse
import csv
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [*HERE.parents, Path.cwd()] if (p / "prototipos/convergence-br/convbr").is_dir())
CONV = ROOT / "prototipos/convergence-br"
sys.path.insert(0, str(CONV))
import numpy as np  # noqa: E402

from convbr.brazil import Base, WORK  # noqa: E402
from convbr.experiments import design  # noqa: E402
from convbr.metrics import summarize  # noqa: E402
from convbr.scenarios import SHOCK_DAY, END_LOSS, Spec, environment  # noqa: E402
from convbr.simulation import simulate  # noqa: E402

FIELDS = ("seed", "gain", "lag_scale", "elasticity_error", "rule", "shop_used")
OUTCOMES = (
    "status",
    "consumed",
    "cut_consumed",
    "first_unmet",
    "spoiled",
    "unspent",
    "stockout_good_days",
    "late_gap",
    "late_step",
    "late_shop",
    "late_inventory",
)


def save(path, rows):
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            if not math.isfinite(v):
                raise ValueError(v)
            return format(v, ".10g")
        return v

    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: fmt(v) for k, v in row.items()})


@lru_cache(maxsize=1)
def base():
    return Base.load()


def key(row):
    return tuple(row[k] if k in ("shop_used", "rule") else float(row[k]) for k in FIELDS)


def check(row, old):
    for k in OUTCOMES:
        if k == "status":
            ok = row[k] == old[k]
        else:
            ok = math.isclose(float(row[k]), float(old[k]), rel_tol=1e-7, abs_tol=1e-8)
        if not ok:
            raise ValueError(f"{k} difere da tabela de origem: {row[k]} / {old[k]}.")


def trial(spec):
    d = dict(summarize(simulate(base(), spec)), shop_used=spec.shop_rule)
    return {k: d[k] for k in (*FIELDS, *OUTCOMES)}


def cross(out, workers, archived):
    ref = {key(r): r for r in archived if r["section"] == "window" and int(r["window"]) == 90}
    settings = [s for group, s in design() if group == "window" and s.rule == "curves" and s.window == 90]
    cases = [
        replace(s, rule=rule, shop=shop)
        for s in settings
        for rule in ("curves", "band")
        for shop in ("timed", "band")
    ]
    if len(settings) != 135 or len(ref) != 270 or len(set(cases)) != 540:
        raise ValueError("A grade de referência mudou. Revise a comparação.")
    rows = []

    def collect(results):
        for i, row in enumerate(results, 1):
            if key(row) in ref:
                check(row, ref.pop(key(row)))
            rows.append(row)
            if i % 60 == 0:
                print(f"{i}/{len(cases)}", flush=True)

    if workers == 1:
        collect(map(trial, cases))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            collect(pool.map(trial, cases))
    if ref:
        raise ValueError("Há casos da grade sem reprodução.")
    save(out / "cruzamento.csv", rows)


def recovery(q, share, count=7):
    # Primeiro dia após o corte = 0. A janela inclui o primeiro dia.
    ok = (q[END_LOSS:] >= share - 1e-9).astype(int)
    starts = np.flatnonzero(np.convolve(ok, np.ones(count), mode="valid") == count)
    return int(starts[0]) if len(starts) else None


def cut(out, archived):
    b = base()
    sel = slice(SHOCK_DAY, END_LOSS)
    cases = [("project", Spec(scenario=k)) for k in ("supply_cut", "combined")]
    cases += [(g, s) for g, s in design() if g == "shortage"]
    aggregate, goods, series = [], [], []
    for section, spec in cases:
        r = simulate(b, spec)
        d, stats = r.day, summarize(r)
        (old,) = [
            row
            for row in archived
            if row["section"] == section
            and row["scenario"] == spec.scenario
            and row["shop_used"] == spec.shop_rule
            and int(row["seed"]) == spec.seed
        ]
        check(stats, old)
        affected = np.flatnonzero(environment(b, spec, SHOCK_DAY).loss_factor < 1)
        if len(affected) != 7 or END_LOSS - SHOCK_DAY != 60:
            raise ValueError("Mudou o tratamento do corte.")
        # Uma unidade normalizada por produto e dia é a cesta inicial, não uma necessidade.
        q = d.withdrawn[sel]
        miss = np.maximum(d.wanted[sel] - q, 0)
        w = b.work[affected]
        subset = d.withdrawn[:, affected] @ w / w.sum()
        cost = d.posted[:, affected].sum(axis=1) / w.sum()
        ids = dict(
            scenario=spec.scenario,
            seed=spec.seed,
            delivery=spec.delivery_share,
            noise=spec.noise,
            shop=spec.shop_rule,
        )
        aggregate.append(
            dict(
                **ids,
                all_days=stats["consumed"],
                cut=stats["cut_consumed"],
                affected=subset[sel].mean(),
                other=(q.mean(0) @ b.work - subset[sel].mean() * w.sum()) / (WORK - w.sum()),
                capped=np.minimum(q, 1).mean(axis=0) @ b.work / WORK,
                cut_unspent=stats["cut_unspent"],
                cut_first_unmet=miss.sum(0) @ b.work / (d.wanted[sel].sum(0) @ b.work),
                cut_stockouts=int((miss > 1e-9).sum()),
                all_stockouts=stats["stockout_good_days"],
                affected_cost_max=cost[sel].max(),
                affected_d95=int((subset[sel] < 0.95 - 1e-9).sum()),
                recovery90=recovery(subset, 0.90),
                recovery95=recovery(subset, 0.95),
                recovery99=recovery(subset, 0.99),
            )
        )
        for i in affected:
            goods.append(
                dict(
                    **ids,
                    code=b.codes[i],
                    product=b.names[i],
                    weight=b.work[i] / WORK,
                    cut_mean=q[:, i].mean(),
                    cut_min=q[:, i].min(),
                    cost_max=d.posted[sel, i].max() / b.work[i],
                    d95=int((q[:, i] < 0.95 - 1e-9).sum()),
                    recovery95=recovery(d.withdrawn[:, i], 0.95),
                )
            )
        if section == "project" and spec.scenario == "supply_cut":
            for t in range(SHOCK_DAY - 10, END_LOSS + 60):
                series.append(
                    dict(
                        day=t,
                        cut=int(SHOCK_DAY <= t < END_LOSS),
                        all_goods=d.withdrawn[t] @ b.work / WORK,
                        affected=subset[t],
                        orders_at_posted=d.wanted[t, affected] @ w / w.sum(),
                        posted=cost[t],
                        arrivals=d.arrivals[t, affected] @ w / w.sum(),
                        stock=d.stock[t, affected] @ w / w.sum(),
                    )
                )
    for name, rows in [("corte", aggregate), ("produtos", goods), ("serie", series)]:
        save(out / f"{name}.csv", rows)
    print("Cortes verificados.", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--out", type=Path, default=HERE / "resultados")
    cli.add_argument("--only", choices=("cut", "cross", "both"), default="both")
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with (CONV / "results/economies.csv").open(encoding="utf-8") as f:
        stored = list(csv.DictReader(f))
    if args.only in ("cut", "both"):
        cut(args.out, stored)
    if args.only in ("cross", "both"):
        cross(args.out, args.workers, stored)
