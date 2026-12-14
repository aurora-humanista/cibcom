"""Recalcula as tabelas do parecer com a biblioteca padrão do Python."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean, median

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [*HERE.parents, Path.cwd()] if (p / "prototipos/convergence-br/convbr").is_dir())
PROTO = ROOT / "prototipos"


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".10g") if isinstance(v, float) else v for k, v in row.items()})


def group(rows, *keys):
    out = defaultdict(list)
    for row in rows:
        out[tuple(row[k] for k in keys)].append(row)
    return out


def one(rows, **where):
    (row,) = [r for r in rows if all(r[k] == v for k, v in where.items())]
    return row


def pair_results(rows):
    blocks = group(rows, "seed", "gain", "lag_scale", "elasticity_error")
    pairs = [(one(block, rule="curves"), one(block, rule="band")) for block in blocks.values()]
    delta = [100 * (float(left["consumed"]) - float(right["consumed"])) for left, right in pairs]

    def count(a, b):
        return sum(
            (left["status"] == "settled") == a and (right["status"] == "settled") == b
            for left, right in pairs
        )

    return dict(
        n=len(pairs),
        both=count(True, True),
        neither=count(False, False),
        only_curves=count(True, False),
        only_band=count(False, True),
        mean_pp=fmean(delta),
        median_pp=median(delta),
        min_pp=min(delta),
        max_pp=max(delta),
        more=sum(x > 1e-7 for x in delta),
        less=sum(x < -1e-7 for x in delta),
    )


def stability(out):
    grid = read(out / "cruzamento.csv")
    if len(grid) != 540 or len(set(r["seed"] for r in grid)) != 5:
        raise ValueError("Esperavam-se quatro combinações, 27 configurações e cinco sequências.")
    rows = []
    for (shop, rule), block in group(grid, "shop_used", "rule").items():

        def settled(tol):
            return sum(r["status"] in ("settled", "quiet_gap") and float(r["late_gap"]) <= tol for r in block)

        if settled(0.01) != sum(r["status"] == "settled" for r in block):
            raise ValueError("A classificação do protótipo mudou.")
        rows.append(
            dict(
                shop=shop,
                rule=rule,
                n=len(block),
                gap005=settled(0.005),
                gap010=settled(0.01),
                gap020=settled(0.02),
                gap050=settled(0.05),
                moving=sum(r["status"] == "moving" for r in block),
                quiet_gap=sum(r["status"] == "quiet_gap" for r in block),
                any_stockout=sum(int(r["stockout_good_days"]) > 0 for r in block),
            )
        )
    write(out / "estabilidade.csv", rows)
    raw = read(PROTO / "convergence-br/results/economies.csv")
    test = [r for r in raw if r["section"] == "holdout"]
    rows = []
    for origin, sample in (("grade", grid), ("validacao", test)):
        for (shop,), block in group(sample, "shop_used").items():
            rows.append(dict(sample=origin, shop=shop, **pair_results(block)))
    write(out / "pares.csv", rows)


def closure(out):
    data = read(PROTO / "closure-br/results/closure.csv")
    ne = json.loads((PROTO / "convergence-br/base.json").read_text(encoding="utf-8"))[
        "population_per_employed"
    ]
    rows = []
    for (scenario,), block in group([r for r in data if r["reading"] == "net"], "scenario").items():
        base = one(block, b="0.000000")
        r = one(block, b="0.300000")
        g, d = float(base["d"]), float(r["d"])
        # d(b) = (g + k b) / (1 + k b). As variantes mudam k e/ou g.
        # Para as variantes, recupere k a partir de dois pontos da tabela (seis casas).
        k = ne if scenario == "baseline" else (d - g) / (0.3 * (1 - d))
        if any(
            abs(float(t["d"]) - (g + k * float(t["b"])) / (1 + k * float(t["b"]))) > 0.000005 for t in block
        ):
            raise ValueError(f"Especificação de fechamento mudou em {scenario}.")
        rows.append(
            dict(
                scenario=scenario,
                g=g,
                k=k,
                d30=d,
                median_after_B30=r["net_burden_median"],
                d50=one(block, b="0.500000")["d"],
                max_b_at_d50=(0.5 - g) / (0.5 * k),
                max_b_gross_at_d50=(0.5 - g) / k,
                max_g_at_b30_d50=0.5 - 0.5 * 0.3 * k,
            )
        )
    write(out / "renda.csv", rows)


def forecasts(out):
    data = read(PROTO / "investimentos/results/previsoes.csv")
    blocks = list(group(data, "episode").values())
    if len(blocks) != 320 or any(
        len({(r["true_prob"], r["low"], r["signal"], r["high"]) for r in b}) != 1 for b in blocks
    ):
        raise ValueError("Os episódios de previsão não estão pareados.")
    comparisons = []
    for (rule,) in group(data, "rule"):
        before = [float(one(b, rule=rule)["excess"]) for b in blocks]
        after = [float(one(b, rule="independent")["excess"]) for b in blocks]
        diff = [a - b for a, b in zip(before, after, strict=True)]
        comparisons.append(
            dict(
                reference=rule,
                n=len(diff),
                excess_h=fmean(before),
                saved_by_two_h=fmean(diff),
                median_h=median(diff),
                better=sum(v > 1e-8 for v in diff),
                worse=sum(v < -1e-8 for v in diff),
                ties=sum(abs(v) <= 1e-8 for v in diff),
            )
        )
    write(out / "previsoes.csv", comparisons)
    fresh = [r for r in read(out / "vies.csv") if r["sample"] == "nova"]
    rows = []
    for (s, o), series in group(fresh, "sponsor_pp", "reviewers_pp").items():
        if len(set(r["seed"] for r in series)) != 12 or any(r["n"] != "320" for r in series):
            raise ValueError("Série de viés incompleta.")
        difference = [float(r["saved_h"]) for r in series]
        rows.append(
            dict(
                sponsor_pp=s,
                reviewers_pp=o,
                series=len(series),
                saved_h=fmean(difference),
                min_h=min(difference),
                max_h=max(difference),
                positive=sum(v > 0 for v in difference),
            )
        )
    write(out / "sensibilidade.csv", rows)


def context(out):
    rows = []
    eq = one(
        read(PROTO / "equilibrium-cost/results/runs.csv"),
        variant="timed",
        scenario="plan_short",
        noise="0.05",
        epsilon="0.5",
        g="0.2",
        lag="30",
        replan="365",
        stock_days="3.0",
        reset="False",
    )
    plan = one(
        read(PROTO / "plan-br/results/economies.csv"),
        rule="band",
        scenario="demand_shift",
        noise="0.0500",
        replan="365",
        elasticity_scale="1.0000",
        budget_mode="plan",
    )
    for name, record, keys in (
        ("equilibrium-cost", eq, ("stockout_days", "served_at_pstar")),
        ("plan-br", plan, ("ratio_max", "ratio_over_1pct", "drift_final", "consumed_vs_2015")),
    ):
        rows.extend(dict(experiment=name, metric=k, value=record[k]) for k in keys)
    write(out / "contexto.csv", rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE / "resultados")
    folder = cli.parse_args().out
    for fn in (context, stability, closure, forecasts):
        fn(folder)
    print(f"Tabelas atualizadas em {folder}")
