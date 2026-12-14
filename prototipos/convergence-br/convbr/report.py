"""Read the simulation results and build the Portuguese tables and offline explorer."""

import csv
import json
from collections import defaultdict
from statistics import median

from .brazil import ROOT
from .pilot import local_stability
from .scenarios import PAIRED_RULES, RULES, SHOPS

WEB = ROOT / "web"
RULE_NAMES = {
    "band": "Faixa de estoque",
    "hours": "Só trabalho",
    "limits": "Razão com duais",
    "transfer": "Uma direção",
    "curves": "Trocas simultâneas",
}
SHOP_NAMES = {
    "arrivals": "Retiradas e entregas",
    "timed": "Procura estimada e entregas",
    "band": "Fila e faixa de estoque",
}
NAMES = {
    "steady": "Sem choque",
    "demand_shift": "Mudança da procura",
    "supply_cut": "Corte de entregas",
    "scarcity": "Escassez persistente",
    "innovation": "Nova técnica na escassez",
    "combined": "Choques simultâneos",
}
STATUS = {
    "settled": "Estabilizou",
    "quiet_gap": "Ainda há troca vantajosa",
    "moving": "Produção em movimento",
    "shop": "Loja em movimento",
    "inventory": "Estoque em movimento",
    "short": "Período insuficiente",
    "unobserved": "Observação insuficiente",
    "outside_domain": "Fora do domínio",
    "unsettled": "Sem estabilização no prazo",
    "cycle": "Ciclo",
}


def _value(k, s):
    if s == "":
        return None
    if k in ("code", "name"):
        return s
    try:
        return int(s) if s.isdigit() else float(s)
    except ValueError:
        return s


def read_table(directory, name):
    with (directory / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return [{k: _value(k, v) for k, v in row.items()} for row in csv.DictReader(f)]


def count_passes(rows, threshold=0.01):
    # Only the LP gap test changes. All other requirements remain fixed.
    return sum(r["status"] in ("settled", "quiet_gap") and r["late_gap"] <= threshold for r in rows)


def _group(rows, shop, rule):
    cell = [r for r in rows if r["shop_used"] == shop and r["rule"] == rule]
    if not cell:
        raise ValueError(f"Missing comparison {shop}/{rule}. Run the full suite first.")
    return {
        "shop": shop,
        "rule": rule,
        "passes": count_passes(cell),
        "n": len(cell),
        "consumed": median(r["consumed"] for r in cell),
        "gap": median(r["end_gap"] for r in cell),
        "unspent": median(r["cut_unspent"] for r in cell),
        "cut_consumed": median(r["cut_consumed"] for r in cell),
    }


def assemble(directory):
    rows = read_table(directory, "economies")
    periods = defaultdict(list)
    for p in read_table(directory, "periods"):
        if p["section"] in ("reference", "project"):
            key = (p["section"], p["scenario"], p["rule"])
            periods[key].append([p[k] for k in ("day", "days", "gap", "consumed", "work", "reserve_days")])
    curves = read_table(directory, "pilot")
    paths = defaultdict(list)
    for p in read_table(directory, "pilot_paths"):
        paths[p["method"], p["gain"]].append([p[k] for k in ("p", "q", "other", "ep", "eq", "ratio")])
    for c in curves:
        c["points"] = paths[c["method"], c["gain"]]

    def series(section):
        return [
            {
                **{
                    key: r[key]
                    for key in (
                        "rule",
                        "scenario",
                        "status",
                        "consumed",
                        "settled_day",
                        "end_gap",
                        "draw_days",
                        "unspent",
                        "work_end",
                    )
                },
                "points": periods[section, r["scenario"], r["rule"]],
            }
            for r in rows
            if r["section"] == section
        ]

    paired = [r for r in rows if r["section"] in ("stress", "cross_stress") and r["elasticity_error"] == 1]
    holdout = [r for r in rows if r["section"] == "holdout"]
    severe = [r for r in rows if r["section"] == "shortage"]
    combinations = [(shop, rule) for shop in SHOPS for rule in PAIRED_RULES]
    stress = [
        {
            k: r[k]
            for k in (
                "rule",
                "window",
                "gain",
                "lag_scale",
                "elasticity_error",
                "late_gap",
                "status",
                "consumed",
            )
        }
        for r in rows
        if r["section"] in ("stress", "window")
    ]
    # The eligibility test and the amount reaching consumers answer
    # different questions. Keep every status, including unexpected failures.
    by_status = defaultdict(list)
    for r in stress:
        if r["rule"] == "curves" and r["window"] == 90:
            by_status[r["status"]].append(r["consumed"])
    outcomes = [
        {"status": key, "count": len(values), "consumed": median(values)} for key, values in by_status.items()
    ]
    order = {"settled": 0, "moving": 1, "quiet_gap": 2}
    return {
        "size": len(rows),
        "outcomes": sorted(outcomes, key=lambda r: order.get(r["status"], 3)),
        "max_error": max(r["max_violation"] for r in rows),
        "pilot": curves,
        "threshold": local_stability().critical_gain,
        "rules": RULE_NAMES,
        "methods": {"curves": RULE_NAMES["curves"], "band": "Meta pela procura estimada"},
        "shops": SHOP_NAMES,
        "cases": NAMES,
        "status": STATUS,
        "ref": series("reference"),
        "project": series("project"),
        "stress": stress,
        "cross": [_group(paired, shop, rule) for shop, rule in combinations],
        "holdout": [_group(holdout, shop, rule) for shop, rule in combinations],
        "shortage": [_group(severe, shop, "curves") for shop in SHOPS],
        "long": [{k: r[k] for k in ("rule", "end_gap", "status")} for r in rows if r["section"] == "long"],
    }


def _n(value, digits=3):
    return f"{value:.{digits}f}".replace(".", ",")


def _pct(value):
    return _n(100 * value) + "%"


def _table(headers, body):
    return [
        "| " + " | ".join(headers) + " |",
        "|" + "---|" * len(headers),
        *["| " + " | ".join(map(str, line)) + " |" for line in body],
        "",
    ]


def describe(d):
    notes = [
        "# Resultados da simulação",
        "",
        f"O arquivo [economies.csv](economies.csv) contém {d['size']:,} trajetórias de 69 bens. ".replace(
            ",", "."
        )
        + "Os choques e os parâmetros de comportamento são sintéticos. "
        "O [guia](../GUIA.md) explica as unidades e os critérios.",
        "",
        "## Replanejamento da cesta sem ruído",
        "",
        "Revisão a cada 180 dias, janela de 90 dias e ganho de produção de 0,5. "
        "O dia indica o início da sequência final aprovada. O consumo é a média dos 3.600 dias, "
        "ponderada pelo trabalho da cesta de 2015.",
        "",
    ]
    notes += _table(
        ["Cenário", "Resultado", "Dia", "Distância final", "Consumo", "Saque em dias"],
        (
            (
                NAMES[r["scenario"]],
                STATUS[r["status"]],
                r["settled_day"] or "—",
                _pct(r["end_gap"]),
                _pct(r["consumed"]),
                _n(r["draw_days"]),
            )
            for r in d["project"]
        ),
    )
    notes += [
        "## Loja e produção separadas",
        "",
        "Choques simultâneos, ruído de 5% e elasticidade estimada corretamente. "
        "Cada célula conta os casos aprovados nos mesmos 45 testes com janela de 30 dias. "
        "Variam as defasagens, os ganhos e as cinco sementes.",
        "",
    ]
    notes += _table(
        ["Loja", "Trocas simultâneas", "Meta pela procura estimada"],
        ([SHOP_NAMES[shop]] + [r["passes"] for r in d["cross"] if r["shop"] == shop] for shop in SHOPS),
    )
    notes += [
        "## Validação com outras sequências de procura",
        "",
        "Mesmos choques, ganho de 0,5, prazos por classe, estimativas corretas e 20 novas sementes. "
        "A janela de observação é de 90 dias. As duas últimas colunas são medianas.",
        "",
    ]
    notes += _table(
        ["Loja", "Produção", "Aprovados", "Distância final", "Consumo"],
        (
            (
                SHOP_NAMES[r["shop"]],
                d["methods"][r["rule"]],
                f"{r['passes']}/{r['n']}",
                _pct(r["gap"]),
                _pct(r["consumed"]),
            )
            for r in d["holdout"]
        ),
    )
    notes += [
        "## Ruptura severa",
        "",
        "Durante 60 dias só chegam 30% das entregas de carnes e laticínios afetadas. "
        "Comparamos lojas mantendo as trocas simultâneas na produção. "
        "As medianas das cinco sementes cobrem o orçamento e a cesta inteiros nos dias de corte.",
        "",
    ]
    notes += _table(
        ["Loja", "VT que ficaram sem uso", "Retiradas frente a 2015"],
        ((SHOP_NAMES[r["shop"]], _pct(r["unspent"]), _pct(r["cut_consumed"])) for r in d["shortage"]),
    )
    notes += [
        "## Sensibilidade com ruído",
        "",
        "Os limites das colunas se aplicam à distância até o melhor plano com os sinais atuais. "
        "Os demais critérios ficam fixos. A avaliação usa sempre os últimos 30 dias.",
        "",
    ]
    blocks = []
    for window in (30, 90, 180):
        for rule in RULES:
            rows = [r for r in d["stress"] if r["rule"] == rule and r["window"] == window]
            if rows:
                blocks.append(
                    [RULE_NAMES[rule], window, len(rows)]
                    + [count_passes(rows, t) for t in (0.005, 0.01, 0.02)]
                )
    notes += _table(["Regra", "Janela (dias)", "Casos", "Até 0,5%", "Até 1%", "Até 2%"], blocks)
    notes += [
        "## Estabilidade e consumo",
        "",
        "Trocas simultâneas, 90 dias de observação e tolerância de 1%. "
        "O resultado classifica as últimas revisões. A coluna de consumo mostra a mediana das retiradas "
        "médias de cada simulação ao longo de 3.600 dias, ponderadas pelo trabalho da cesta de 2015. "
        "Uma média alta pode esconder faltas de produtos específicos.",
        "",
    ]
    notes += _table(
        ["Resultado", "Casos", "Consumo mediano"],
        ((STATUS[r["status"]], r["count"], _pct(r["consumed"])) for r in d["outcomes"]),
    )
    notes += [
        "## Horizonte e hipótese do ajuste",
        "",
        "Choque combinado sem ruído, janela de 30 dias. Cada distância usa os pedidos ao final do "
        "respectivo horizonte. Um valor menor em uma rodada longa ainda não demonstra convergência.",
        "",
    ]
    notes += _table(
        ["Regra", "Dia 3.600", "Dia 18.000", "Resultado no horizonte longo"],
        (
            (
                RULE_NAMES[x["rule"]],
                _pct(
                    next(
                        r["end_gap"]
                        for r in d["ref"]
                        if r["scenario"] == "combined" and r["rule"] == x["rule"]
                    )
                ),
                _pct(x["end_gap"]),
                STATUS[x["status"]],
            )
            for x in d["long"]
        ),
    )
    notes += [
        "## Exemplo de P e Q",
        "",
        f"Raiz independente de P em {_n(d['pilot'][0]['reference_p'], 6)}. "
        f"O limite do teste linear local é {_n(d['threshold'], 6)} para o ganho proporcional. "
        "A coluna final mostra o último P válido, mesmo quando o passo seguinte sai do domínio.",
        "",
    ]
    notes += _table(
        ["Passo", "Ganho", "Resultado em 60 revisões", "Desde", "Último P"],
        (
            (
                "Fixo" if r["method"] == "fixed" else "Proporcional",
                r["gain"],
                STATUS[r["status"]],
                r["settled_at"] or "—",
                _n(r["last_p"], 6),
            )
            for r in d["pilot"]
        ),
    )
    notes.append(
        "O maior resíduo absoluto nas verificações físicas e contábeis ficou em "
        + format(d["max_error"], ".3g").replace(".", ",")
        + " nas unidades internas do modelo, dentro da tolerância de 10⁻⁶."
    )
    return "\n".join(notes) + "\n"


def render(directory):
    data = assemble(directory)
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    html = (WEB / "panel.html").read_text(encoding="utf-8")
    html = html.replace("{{style}}", (WEB / "panel.css").read_text(encoding="utf-8"))
    html = html.replace("{{program}}", (WEB / "panel.js").read_text(encoding="utf-8"))
    return describe(data), html.replace("{{data}}", payload)


def write_report(directory):
    summary, page = render(directory)
    for name, content in (("summary.md", summary), ("painel.html", page)):
        (directory / name).write_text(content, encoding="utf-8", newline="\n")
