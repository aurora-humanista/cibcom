"""Publicação autocontida. As figuras saem dos mesmos dados das tabelas."""

from collections import defaultdict
from statistics import fmean, median
import json

from duelo.design import base, CASES, FOOD
from .blocos import WATCH
from .conferir import HERE, identifier, rows
from .janela import TERMS

LABELS = {
    "atual": "Cibcom mensal",
    "saldo": "Saldo simples",
    "atual_reserva": "Mensal com proteção",
    "saldo_reserva": "Saldo com proteção",
    "flexivel": "Saldo com realocação",
    "loja": "Só reserva",
    "pedido": "Só reposição",
    "proposta": "Proposta",
    "leilao": "Leilão anterior",
    "leilao_reserva": "Leilão protegido",
    "plano_75": "Proposta a 0,75",
    "leilao_75": "Leilão protegido a 0,75",
    "voluntario": "Compra voluntária",
}
COMPARE = ("atual", "leilao_reserva", "voluntario", "saldo")
TIMES = ("atual", "proposta", "loja", "leilao_reserva", "flexivel")
DETAIL = (
    "d20_60",
    "service20",
    "service",
    "labor_per_service",
    "service20_60",
    "effort",
    "spoil",
    "lost",
    "first_deficit",
    "deficit_days",
    "service_60",
    "worst_food",
)
DAILY = ("stock", "held", "received", "floor", "extra", "order", "due", "shortage")
WINDOW = (*TERMS, "short", "food", "other", "before", "after", "late", "all", "minimum", "below")


def as_number(k, v):
    if k in ("block", "case", "rule", "code", "metric", "left", "right", "unit", "stamp", "source"):
        return v
    if v == "":
        return None
    return int(v) if v.isdigit() else float(v)


def payload(root):
    def table(name):
        return [{k: as_number(k, v) for k, v in x.items()} for x in rows(root, name)]

    b = base()
    daily = table("dias")
    averages = table("medias")
    data = dict(
        cases=CASES,
        labels=LABELS,
        compare=COMPARE,
        rows=averages,
        goods={c: b.names[b.codes.index(c)] for c in FOOD},
        products=table("produtos"),
        watch={},
        timing=[],
        windows=[],
        hours=[],
        scores=[],
        daily=DAILY,
    )
    for code in WATCH:
        data["watch"][code] = {}
        for rule in ("atual", "proposta", "leilao_reserva"):
            selected = [
                x for x in daily if x["rule"] == rule and x["case"] == "supply_cut" and x["code"] == code
            ]
            if [x["day"] for x in selected] != list(range(150, 361)):
                raise ValueError("Dias ausentes no extrato da loja")
            data["watch"][code][rule] = [[round(x[k], 7) for k in DAILY] for x in selected]
    by_date = defaultdict(dict)
    for row in table("datas"):
        by_date[row["start"]][row["rule"]] = row["d20_60"]
    data["timing"] = [dict(day=t, **{r: by_date[t][r] for r in TIMES}) for t in sorted(by_date)]
    windows = defaultdict(list)
    for row in table("janela"):
        windows[row["case"], row["cap"]].append(row)
    for (case, cap), series in windows.items():
        recovered = [x["recovery"] for x in series if x["recovery"] is not None]
        data["windows"].append(
            dict(
                case=case,
                cap=cap,
                n=len(series),
                recovered=len(recovered),
                median=median(recovered) if recovered else None,
                **{k: fmean(x[k] for x in series) for k in WINDOW},
            )
        )
    detailed = defaultdict(dict)
    for row in table("horas_pares"):
        detailed[row["case"], row["source"]][row["metric"]] = row["left_mean"]
    for (case, source), row in detailed.items():
        data["hours"].append(dict(case=case, source=source, **row))
    scores = defaultdict(dict)
    for row in table("decisao"):
        if row["block"] == "principal" and row["left"] == "proposta" and row["right"] in COMPARE:
            scores[row["case"], row["cap"]][row["right"]] = {
                k: row[k] for k in ("passed", "strict", "short", "sequences")
            }
    data["scores"] = [dict(case=c, cap=h, **s) for (c, h), s in scores.items()]
    data["pairs"] = []
    for row in table("pares"):
        if row["block"] != "principal" or row["right"] not in COMPARE or row["left"] != "proposta":
            continue
        if row["metric"] not in DETAIL:
            continue
        data["pairs"].append(
            [row[k] for k in ("case", "cap", "right", "metric", "gain", "low", "high", "worse", "worst10")]
        )
    return data


def build(root, dest):
    def asset(name):
        return (HERE / "web" / name).read_text(encoding="utf-8")

    content = asset("modelo.html")
    blob = json.dumps(payload(root), separators=(",", ":"), ensure_ascii=False, allow_nan=False).replace(
        "<", "\\u003c"
    )
    for key, value in (
        ("CSS", asset("papel.css")),
        ("JS", asset("leitura.js")),
        ("ID", identifier(root)),
        ("DATA", blob),
    ):
        tag = "{{" + key + "}}"
        if content.count(tag) != 1:
            raise ValueError("Marcador ausente ou duplicado " + key)
        content = content.replace(tag, value)
    dest.write_text(content, encoding="utf-8", newline="\n")
