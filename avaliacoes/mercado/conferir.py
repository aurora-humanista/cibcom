"""Conferência independente dos números usados no parecer de 13/12/2026."""

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import fmean, median

HERE = Path(__file__).resolve().parent


def table(folder, name):
    with (folder / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def select(rows, **filters):
    return [row for row in rows if all(row[k] == v for k, v in filters.items())]


def unique(rows, **filters):
    (row,) = select(rows, **filters)
    return row


def require(ok, info):
    if not ok:
        raise ValueError(info)


def check(value, expected, tol=1e-7):
    require(math.isclose(float(value), expected, rel_tol=0, abs_tol=tol), f"{value} difere de {expected}")


def verify_supply(folder):
    series = table(folder, "serie")
    cuts = table(folder, "corte")
    goods = table(folder, "produtos")
    require([int(r["day"]) for r in series] == list(range(170, 300)), "Série incompleta")
    require(len(cuts) == 17 and len(goods) == 119, "Conjunto de cortes incompleto")
    ref = {"scenario": "supply_cut", "noise": "0"}
    cut = unique(cuts, **ref)
    sample = [r for r in series if 180 <= int(r["day"]) < 240]
    check(cut["cut"], fmean(float(r["all_goods"]) for r in sample))
    check(cut["affected"], fmean(float(r["affected"]) for r in sample))
    check(cut["affected"], 0.735469421)
    check(cut["other"], 0.993710155)
    check(cut["cut"], 0.9390813074)
    check(cut["all_days"], 0.99889556)
    check(cut["cut_stockouts"], 0)
    check(cut["affected_d95"], 58)
    for r in sample:
        check(r["arrivals"], 0.7)
        check(r["orders_at_posted"], float(r["affected"]))
    affected = select(goods, **ref)
    require(len(affected) == 7 and all(int(r["d95"]) == 58 for r in affected), "Dias de corte")
    for product in affected:
        check(product["cut_mean"], float(cut["affected"]))
    w = sum(float(r["weight"]) for r in affected)
    check(cut["cut"], w * float(cut["affected"]) + (1 - w) * float(cut["other"]))
    q = [float(r["affected"]) for r in series if int(r["day"]) >= 240]
    for threshold, wait in [(90, 11), (95, 17), (99, 31)]:
        check(next(i for i in range(len(q) - 6) if min(q[i : i + 7]) >= threshold / 100), wait)
        check(cut[f"recovery{threshold}"], wait)
    for shop, consumed, unused in (
        ("timed", 0.842089, 0.037082),
        ("arrivals", 0.859151, 0.138487),
        ("band", 0.838722, 0.031581),
    ):
        severe = select(cuts, shop=shop, delivery="0.3")
        require(len(severe) == 5, "Corte severo incompleto")
        for k, v in [("cut", consumed), ("cut_unspent", unused)]:
            check(median(float(r[k]) for r in severe), v, 1e-6)
    html = (HERE / "parecer.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const series=(\[.*\]);", html).group(1))
    for point, row in zip(data, series, strict=True):
        for value, k in zip(point, ("all_goods", "affected", "posted"), strict=True):
            check(value, float(row[k]))
    print("Corte, produtos, recuperação, série do gráfico e cenários severos conferidos.")


def verify_grid(folder):
    grid = table(folder, "cruzamento")
    groups = Counter((r["seed"], r["gain"], r["lag_scale"], r["elasticity_error"]) for r in grid)
    require(len(groups) == 135 and set(groups.values()) == {4}, "Pares incompletos")
    design = ("seed", "gain", "lag_scale", "elasticity_error", "rule", "shop_used")
    require(len({tuple(r[k] for k in design) for r in grid}) == 540, "Trajetória repetida")
    counts = {
        ("timed", "curves"): (0, 87, 110, 110),
        ("timed", "band"): (0, 35, 84, 113),
        ("band", "curves"): (0, 85, 110, 110),
        ("band", "band"): (0, 34, 82, 114),
    }
    for (shop, rule), expected in counts.items():
        block = select(grid, shop_used=shop, rule=rule)
        require(len(block) == 135, "Condição ausente")
        for tol, n in zip((0.005, 0.01, 0.02, 0.05), expected, strict=True):
            # A grade tem quatro revisões finais observadas em todas as trajetórias.
            total = sum(
                float(r["late_gap"]) <= tol
                and float(r["late_step"]) <= 0.05
                and float(r["late_shop"]) <= 0.05
                and float(r["late_inventory"]) <= 0.01
                for r in block
            )
            check(total, n)
    stress = select(grid, shop_used="timed", gain="1", lag_scale="2", elasticity_error="2")
    severe = select(stress, rule="curves")
    counts = [int(r["stockout_good_days"]) for r in severe]
    require(
        len(severe) == 5
        and min(counts) == 3562
        and max(counts) == 3952
        and all(r["status"] == "moving" for r in severe),
        "Condição adversa",
    )
    require(all(r["stockout_good_days"] == "0" for r in select(stress, rule="band")), "Condição de controle")
    pairs = table(folder, "pares")
    for label, diff, fields in [
        ("grade", 0.64797554, (33, 46, 54, 2, 95, 40)),
        ("validacao", 0.322819475, (20, 0, 0, 0, 20, 0)),
    ]:
        row = unique(pairs, sample=label, shop="timed")
        require(
            tuple(int(row[k]) for k in ("both", "neither", "only_curves", "only_band", "more", "less"))
            == fields,
            "Comparação pareada inconsistente",
        )
        check(row["median_pp"], diff, 2e-5)
    print("540 trajetórias, sensibilidades e validação nas 20 sequências conferidas.")


def verify_renda(folder):
    rows = table(folder, "renda")
    require(
        len(rows) == 24
        and sum(float(r["d30"]) <= 0.5 for r in rows) == 2
        and all(float(r["d50"]) > 0.5 for r in rows),
        "Faixas de renda",
    )
    for r in rows:
        g, x = float(r["g"]), float(r["k"]) * float(r["max_b_at_d50"])
        check((g + x) / (1 + x), 0.5)
    ref = unique(rows, scenario="baseline")
    for k, v in [
        ("d30", 0.644372),
        ("d50", 0.719444),
        ("max_b_at_d50", 0.084181242),
        ("median_after_B30", 0.537684),
    ]:
        check(ref[k], v)
    print("Fronteira distributiva dos 24 cenários conferida.")


def verify_investment(folder):
    values = table(folder, "vies")
    original = table(folder, "previsoes")
    base = unique(original, reference="history")
    check(base["saved_by_two_h"], 0.823044266)
    check(unique(original, reference="sponsor")["saved_by_two_h"], 18.86051269)
    check(
        unique(values, sample="original", sponsor_pp="25", reviewers_pp="0")["saved_h"],
        float(base["saved_by_two_h"]),
    )
    require(len(values) == 91 and all(int(r["n"]) == 320 for r in values), "Tamanho das séries")
    rows = table(folder, "sensibilidade")
    for row, expected, positive in zip(
        rows,
        (-0.475099, -0.373877, -0.004505, 0.375829, 0.744443, 0.999560, -0.190737),
        (1, 1, 5, 10, 11, 11, 5),
        strict=True,
    ):
        block = select(values, sample="nova", sponsor_pp=row["sponsor_pp"], reviewers_pp=row["reviewers_pp"])
        require({int(r["seed"]) for r in block} == set(range(3001, 3013)), "Sementes do teste de viés")
        check(row["saved_h"], expected, 1e-6)
        check(row["saved_h"], fmean(float(r["saved_h"]) for r in block))
        check(row["positive"], positive)
    print("Série original e sete hipóteses de viés nas 12 novas sequências conferidas.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE / "resultados")
    folder = cli.parse_args().out
    for verify in (verify_supply, verify_grid, verify_renda, verify_investment):
        verify(folder)
