"""Painel local gerado só a partir dos registros numéricos de comparação."""

from collections import defaultdict
from pathlib import Path
import csv
import hashlib
import json
import numpy as np

from . import ROOT
from .design import CASES, FOOD, base
from .study import LABELS, SEEDS, read
from .local import GEOGRAPHIES, ROUTES
from .response import ACTIONS, EPISODES
from .decompose import COMPONENTS, COMPARISONS
from .adjust import VARIANTS
from .evidence import produce, PAIRS, LOCAL_PAIRS, ensure

SERIES = ("d20", "service", "service20", "gross")
GOOD_METRICS = ("d20_60", "first60", "produced", "delivered", "target", "spoiled", "lost", "d20")
TRIAL_METRICS = ("d20", "event", "service", "service20", "spoil", "labor_per_service", "after", "d20_long")
ROBUST_LABELS = {
    "severe": "Entrega de só 30% da remessa",
    "short_lag": "Produção sem espera",
    "long_lag": "Prazos duplicados",
    "reserve0": "Sem reserva de minério",
    "investment0": "Sem novas instalações",
    "low_floor": "Piso ofertado de 60%",
    "high_floor": "Piso ofertado de 95%",
    "limit4": "Preço de reserva de 4 vezes a base",
    "limit16": "Preço de reserva de 16 vezes a base",
    "unbounded": "Sem preço de reserva",
    "uniform": "Verba livre igual para todos",
    "no_noise": "Preferências sem ruído",
}


def compact(rows, keys, values=None):
    result = {}
    for r in rows:
        dst = result
        for k in keys[:-1]:
            dst = dst.setdefault(r[k], {})
        last = r[keys[-1]]
        ensure(last not in dst, "Chave repetida nos dados do painel")
        fields = values if values else [k for k in r if k not in keys]
        dst[last] = {k: round(float(r[k]), 7) if r[k] is not None else None for k in fields}
    return result


def packs(table, tag, chosen=None):
    result = {}
    for row in table:
        if chosen and row["metric"] not in chosen:
            continue
        node = result.setdefault(row[tag], {}).setdefault(row["pair"], {})
        node[row["metric"]] = [
            round(float(row[k]), 7) if row[k] is not None else None
            for k in ("gain", "low", "high", "better", "tie", "worse", "worst10", "median")
        ]
    return result


def curves(out, means):
    result = defaultdict(dict)
    points = defaultdict(list)
    with (out / "curvas.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            series = points[r["case"], r["rule"]]
            ensure(int(r["day"]) == len(series) and int(r["n"]) == len(SEEDS), "Sequência diária incompleta")
            series.append([float(r[k]) for k in SERIES])
    ensure(len(points) == len(CASES) * len(LABELS), "Faltam curvas")
    for (case, rule), rows in points.items():
        ensure(len(rows) == 900, "Horizonte inesperado")
        a = np.asarray(rows)
        m = means[case][rule]
        for k, val in (
            ("d20_60", a[180:240, 0].mean()),
            ("d20", a[180:540, 0].mean()),
            ("service", a[180:540, 1].mean()),
            ("service20", a[180:540, 2].mean()),
            ("gross", a[180:540, 3].mean()),
            ("service_full", a[:, 1].mean()),
        ):
            ensure(abs(val - m[k]) < 1e-5, f"Média diária incompatível em {case}, {rule}, {k}")
        # Quinzenas e meses são reconstituíveis sem partir as janelas de cinco dias.
        result[case][rule] = a.reshape(180, 5, len(SERIES)).mean(axis=1).T.round(4).tolist()
    return result


def details(out, means):
    b = base()
    products = [
        dict(code=c, name=b.names[i], lag=int(b.lag[i]), shelf=int(b.shelf[i]), food=c in FOOD)
        for i, c in enumerate(b.codes)
    ]
    goods = defaultdict(dict)
    for r in read(out / "bens_medias.csv"):
        line = goods[r["case"]].setdefault(r["rule"], [])
        ensure(int(r["n"]) == len(SEEDS) and r["code"] == b.codes[len(line)], "Grade de bens inconsistente")
        line.append([round(float(r[k]), 6) if r[k] else None for k in GOOD_METRICS])
    for case in CASES:
        for rule in LABELS:
            g = goods[case][rule]
            ensure(len(g) == b.n, "Faltam bens")
            food = [x[0] for x in g if x[0] is not None]
            ensure(
                len(food) == len(FOOD) and abs(np.mean(food) - means[case][rule]["d20_60"]) < 1e-5,
                "A falta por bem não confere",
            )
    return products, goods


def payload(out, tables):
    main = compact(tables["medias"], ["case", "rule"])
    products, goods = details(out, main)
    clocks = compact(tables["por_data"], ["before", "rule"], TRIAL_METRICS)
    return {
        "components": {k: v[2] for k, v in COMPONENTS.items()},
        "diagnostics": {k: v[2] for k, v in COMPARISONS.items()},
        "factor": compact(tables["decomposicao"], ["case", "rule"]),
        "adjusted": compact(tables["ajustes_medias"], ["case", "rule"]),
        "variants": {k: v[3] for k, v in VARIANTS.items()},
        "cases": CASES,
        "labels": LABELS,
        "pairs": PAIRS,
        "means": main,
        "stats": packs(tables["pares"], "case"),
        "curves": curves(out, main),
        "products": products,
        "goods": goods,
        "bounds": compact(
            tables["limites"], ["rule"], ("actual", "stock_only", "minimum", "stock_gap", "schedule_gap")
        ),
        "geo": {k: g.label for k, g in GEOGRAPHIES.items()},
        "routes": {k: v[2] for k, v in ROUTES.items()},
        "localPairs": LOCAL_PAIRS,
        "local": compact(
            tables["locais"],
            ["geo", "rule"],
            (
                "d20_60",
                "gap_all_60",
                "worst",
                "area_a",
                "area_b",
                "service_60",
                "a_to_b",
                "b_to_a",
                "operation",
                "travel_loss",
                "severe",
            ),
        ),
        "localStats": packs(tables["pares_bairros"], "geo", ("d20_60", "worst")),
        "episodes": {k: v.label for k, v in EPISODES.items()},
        "actions": {k: v[2] for k, v in ACTIONS.items()},
        "tests": compact(tables["intervencoes"], ["episode", "rule"], TRIAL_METRICS),
        "dates": clocks,
        "month": compact(tables["mes_completo"], ["rule"], TRIAL_METRICS),
        "monthStats": packs(tables["pares_calendario"], "set"),
        "stressNames": ROBUST_LABELS,
        "stress": compact(
            tables["variantes"],
            ["variant", "rule"],
            ("d20_60", "service", "signal_peak", "firms_replaced", "n"),
        ),
    }


def render(output):
    out = Path(output)
    data = produce(out)
    web = ROOT / "web"
    content = payload(out, data)
    raw = json.dumps(content, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
        "<", r"\u003c"
    )

    def load(name):
        return (web / name).read_text(encoding="utf-8")

    html = (
        load("painel.html")
        .replace("@@CSS@@", load("estilo.css"))
        .replace("@@JS@@", load("painel.js"))
        .replace("@@DATA@@", raw)
    )
    ensure("@@" not in html, "Substituição incompleta")
    (out / "painel.html").write_text(html, encoding="utf8", newline="\n")
    files = sorted([*out.glob("*.csv"), out / "painel.html"], key=lambda p: p.name)
    signatures = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in files)
    (out / "SHA256SUMS").write_text(signatures, encoding="ascii", newline="\n")
    print("Painel local gravado em", out / "painel.html", flush=True)
