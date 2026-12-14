"""Verificações independentes das tabelas, inclusive reconstruções a partir das séries."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from collections import defaultdict
from statistics import fmean

HERE = Path(__file__).resolve().parent


def check(ok, what):
    if not ok:
        raise ValueError(what)


def equal(x, y, tol=2e-6):
    if x in ("", None) or y in ("", None):
        check(x in ("", None) and y in ("", None), "Célula vazia fora do lugar")
        return
    check(math.isclose(float(x), float(y), abs_tol=tol, rel_tol=3e-8), f"Valores diferentes: {x} e {y}")


def load(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def integrity(folder):
    declared = {}
    for row in (folder / "SHA256SUMS").read_text("ascii").splitlines():
        value, name = row.split("  ", 1)
        check(name not in declared and Path(name).name == name, "Nome de arquivo inválido")
        declared[name] = value
    check(
        set(declared) == {p.name for p in folder.glob("*.csv")} | {"painel.html"},
        "Lista de arquivos divergente",
    )
    for name, value in declared.items():
        check(
            hashlib.sha256((folder / name).read_bytes()).hexdigest() == value,
            f"Assinatura alterada em {name}",
        )
    print(f"{len(declared)} arquivos conferidos por SHA-256")


def verify(folder):
    integrity(folder)
    html = (folder / "painel.html").read_text(encoding="utf8")
    panel = json.loads(
        html.split('<script type="application/json" id="data">', 1)[1].split("</script>", 1)[0]
    )
    main = load(folder, "trajetorias")
    by = defaultdict(dict)
    for row in main:
        key = row["case"], row["rule"]
        s = int(row["seed"])
        check(s not in by[key], "Duplicata")
        by[key][s] = row
        check(0 <= float(row["effort"]) <= 100.000001, "Trabalho acima da dotação")
        check(0.2 * float(row["reserve"]) - 1e-6 <= float(row["reserve_min"]), "Reserva essencial consumida")
        check(
            float(row["investment"]) <= float(row["expansion_limit"]) * 100 + float(row["transition"]) + 1e-6,
            "Investimento excede limite",
        )
        if int(row["protection"]):
            equal(row["d20"], row["gap_all"])
    check(
        len(by) == 8 * 18 and all(set(x) == set(range(2001, 2031)) for x in by.values()),
        "Painel principal incompleto",
    )
    for m in load(folder, "medias"):
        key = m["case"], m["rule"]
        article = panel["means"][key[0]][key[1]]
        for k in ("d20", "d20_60", "service", "service_60", "labor_per_service", "service_full", "spoil"):
            x = fmean(float(z[k]) for z in by[key].values())
            equal(x, m[k])
            equal(x, article[k])
        series = panel["curves"][key[0]][key[1]]
        equal(fmean(series[0][36:48]), m["d20_60"], 6e-5)
        equal(fmean(series[1][36:108]), m["service"], 6e-5)
    for rec in load(folder, "pares"):
        k = rec["metric"]
        # Refazer o ganho diretamente da tabela de trajetórias, pareando por semente.
        sign = 1 if k.startswith("service") else -1
        a = by[rec["case"], rec["left"]]
        b = by[rec["case"], rec["right"]]
        gains = []
        for s, r in a.items():
            check(r["stamp"] == b[s]["stamp"], "Cenários divergentes no par")
            gains.append(sign * (float(r[k]) - float(b[s][k])))
        equal(fmean(gains), rec["gain"])
        equal(min(gains), rec["minimum"])
        equal(fmean(sorted(gains)[:3]), rec["worst10"])
        equal(sum(v > 1e-7 for v in gains), rec["better"])
        equal(sum(abs(v) <= 1e-7 for v in gains), rec["tie"])
        equal(sum(v < -1e-7 for v in gains), rec["worse"])
        equal(fmean(gains), panel["stats"][rec["case"]][rec["pair"]][k][0])

    months = defaultdict(list)
    for row in load(folder, "meses"):
        months[row["case"], row["rule"]].append(row)
        check(
            float(row["ore"]) <= float(row["ore_limit"]) + 1e-7
            and float(row["water"]) <= float(row["water_limit"]) + 1e-7,
            "Uso acima do limite mensal",
        )
        equal(float(row["manufacture"]) + float(row["investment"]), row["work"])
    check(months.keys() == by.keys(), "Faltam contas mensais")
    for key, seq in months.items():
        check([int(r["day"]) for r in seq] == list(range(0, 900, 30)), "Meses ausentes")
        baseline = by[key][2001]
        equal(fmean(float(x["d20"]) for x in seq[6:8]), baseline["d20_60"])
        equal(fmean(float(x["service"]) for x in seq[6:18]), baseline["service"])
        equal(fmean(float(x["work"]) for x in seq) * 100, baseline["effort"])
        equal(sum(int(x["failure"]) for x in seq), baseline["firms_replaced"])
        for field in ("wages", "sales", "recap", "profit", "transfer"):
            equal(sum(float(x[field]) for x in seq), baseline[field], 0.0003)
    days = defaultdict(list)
    for row in load(folder, "dias"):
        days[row["case"], row["rule"]].append(row)
    check(len(days) == 36, "Amostra diária incorreta")
    for key, seq in days.items():
        check([int(r["day"]) for r in seq] == list(range(900)), "Dias ausentes")
        equal(fmean(float(x["d20"]) for x in seq[180:240]), by[key][2001]["d20_60"])
    for file, expected in (
        ("calibracao", 216),
        ("sensibilidade", 888),
        ("bairros", 2640),
        ("resposta", 2700),
        ("calendario", 5400),
        ("componentes", 1440),
        ("ajustes", 1680),
    ):
        data = load(folder, file)
        check(len(data) == expected, "Quantidade de trajetórias incorreta em " + file)
        for r in data:
            check(
                0 <= float(r["error"]) <= 1e-5 and 0 <= float(r["cash_error"]) <= 1e-4,
                "Erro de balanço em " + file,
            )
    for r in load(folder, "bairros"):
        equal(r["d20_60"], 0.75 * float(r["area_a"]) + 0.25 * float(r["area_b"]))
        equal(r["gap_all_60"], 0.5 * (float(r["area_a"]) + float(r["area_b"])))
        check(float(r["a_to_b"]) + float(r["b_to_a"]) <= 30.00001, "Capacidade da rota excedida")
    for r in load(folder, "fronteira"):
        a, f, b = map(float, (r["actual"], r["stock_only"], r["minimum"]))
        check(b <= f + 1e-6 and f <= a + 1e-6, "Limite físico invertido")
        equal(a, by["supply_cut", r["rule"]][int(r["seed"])]["d20_60"])
    for policy in ("cibcom30", "contract"):
        calendar = load(folder, "calendario")
        for act in ("base", "both", "confirm"):
            key = policy + "." + act
            rows = [r for r in calendar if r["rule"] == policy and r["action"] == act]
            check(len({(int(r["seed"]), int(r["episode"])) for r in rows}) == 900, "Calendário incompleto")
            equal(fmean(float(r["d20"]) for r in rows), panel["month"][key]["d20"])
            for i in range(30):
                equal(
                    fmean(float(r["d20"]) for r in rows if int(r["episode"]) == i),
                    panel["dates"][str(i)][key]["d20"],
                )
    print("Balanços, trajetórias, séries, pares, taxas locais e calendário conferidos")


def replay(folder):
    from duelo.study import PLANS, execute, SEEDS
    from duelo.design import Config

    samples = load(folder, "trajetorias")
    for case in ("supply_cut", "combined"):
        selected = [r for r in samples if r["case"] == case and int(r["seed"]) == SEEDS[0]]
        block = ("main", Config(case=case, seed=SEEDS[0]), tuple(PLANS.values()))
        for r in execute(block)[0]:
            recorded = next(z for z in selected if z["rule"] == r["rule"])
            for k, v in r.items():
                if isinstance(v, str):
                    check(recorded[k] == v, f"Campo divergente em {case}, {k}")
                else:
                    equal(v, recorded[k])
    print("32 trajetórias refeitas com o motor da produção")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=HERE / "results")
    p.add_argument("--repetir", action="store_true", help="Refazer dois blocos de 16 regras com o simulador")
    args = p.parse_args()
    verify(args.out)
    if args.repetir:
        replay(args.out)
