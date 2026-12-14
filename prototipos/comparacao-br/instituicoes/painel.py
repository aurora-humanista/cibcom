"""Composição do painel estático. Não há requisições nem processamento das simulações no navegador."""

from collections import defaultdict
import json

from duelo.design import CASES
from .ensaios import LABELS, FOCUS, METHODS
from .execucao import ROOT, read_rows


def serialize(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")


def numbers(r, keys):
    return {k: round(float(r[k]), 7) for k in keys if k in r and r[k] != ""}


def index_means(rows):
    data = {}
    common = ("n service service20 d20_60 effort hours_search full_cost capacity tech").split()
    more = {
        "principal": (
            "volume nonfood20 end_service group2 group3 group4 group5 inventory_days worst60 "
            "passive_coverage passive_gross physical_passive net_search food20 treasury_days property_share "
            "working_coverage diffusion180 diffusion360 search failures projects"
        ).split(),
        "mecanismos": "shock20 gross_passive physical_passive diffusion180 diffusion360 days_to_use training discoveries adoptions".split(),
        "propriedade": (
            "property_share gross_passive net_passive cash_passive equity_end equity_begin physical_passive "
            "gross_output_passive wealth_begin partial_wealth wealth_growth physical20 spending_passive rent_share "
            "dividend_share interest_share passive_coverage wallet_days equity_bought"
        ).split(),
        "longo": "attempts discoveries adoptions diffusion360 end_service failures research".split(),
        "direitos": "treasury_days nonfood20 service20_60 end20".split(),
        "custos": "search governance failures".split(),
    }
    for row in rows:
        key = "/".join(str(row[i]) for i in ("block", "limit", "case", "key"))
        if key in data:
            raise ValueError("Chave duplicada em " + key)
        data[key] = numbers(row, common + more.get(row["block"], []))
    return data


def history(rows):
    shares = defaultdict(list)
    quantity = defaultdict(float)
    withdrawals = defaultdict(float)
    for d in rows:
        k = d["key"]
        if k == "cibcom":
            continue
        quantity[k] += float(d["volume"])
        withdrawals[k] += float(d["physical_passive"])
        if (int(d["day"]) + 1) % 30:
            continue
        total = float(d["wallet_total"])
        shares[k].append(
            dict(
                stock=round(float(d["partial"]), 7),
                deposit=round(100 * float(d["wallet_passive"]) / total, 7) if total > 1e-10 else None,
                goods=round(100 * withdrawals[k] / quantity[k], 7) if quantity[k] > 1e-10 else None,
            )
        )
    return shares


def renewal_bands(rows):
    bands = {}
    for r in rows:
        if r["case"] != "media" or r["metric"] != "service":
            continue
        if not r["comparison"].startswith(("cibcom vs leilao-", "cibcom vs firmas-")):
            continue
        key = r["block"] + "/" + r["comparison"].split(" vs ")[1]
        if key in bands:
            raise ValueError("Intervalo de reposição duplicado em " + key)
        bands[key] = numbers(r, ("difference", "low", "high"))
    return bands


def payload(out):
    means = index_means(read_rows(out / "medias.csv"))
    pairs = {}
    for r in read_rows(out / "pares.csv"):
        if r["metric"] not in ("service", "service20", "d20_60", "nonfood20", "full_cost", "capacity"):
            continue
        if not r["comparison"].startswith(("cibcom-", "base_c-")):
            continue
        key = "/".join(r[k] for k in ("limit", "case", "comparison", "metric"))
        pairs[key] = numbers(r, "low high difference joint_low joint_high".split())
    effects = {}
    for r in read_rows(out / "fatorial.csv"):
        if r["metric"] in ("service", "service20", "d20_60", "tech", "physical_passive"):
            effects["/".join(r[k] for k in ("case", "comparison", "metric"))] = numbers(
                r, ("difference", "low", "high")
            )
    days = defaultdict(list)
    trace = read_rows(out / "diario.csv.gz")
    for d in trace:
        if 165 <= int(d["day"]) <= 270:
            days[d["key"]].append(
                numbers(d, ("day", "known", "issued_change", "due_change", "received_change", "floor_gap"))
            )
    events = {
        e["key"]: numbers(
            e, ("n", "message", "review", "changed", "arrival", "shock", "changed_n", "arrival_n")
        )
        for e in read_rows(out / "tempos.csv")
    }
    limits = {}
    for r in read_rows(out / "fronteira.csv"):
        name = "/".join([format(float(r[k]), "g") for k in ("goal", "floor", "min_capacity")] + [r["key"]])
        limits[name] = numbers(r, "limit hours_search service service20 d20_60 capacity".split())
    matches = defaultdict(list)
    for r in read_rows(out / "horas_comuns.csv"):
        matches[r["comparison"]].append(numbers(r, ("hours", "gap_service", "gap_service20", "gap_d20_60")))
    majority = {}
    totals = read_rows(out / "maioria.csv")
    for metric in (
        "gross_passive",
        "physical_passive",
        "partial_wealth",
        "cash_passive",
        "gross_output_passive",
    ):
        group = [r for r in totals if r["block"] == "propriedade" and r["metric"] == metric]
        majority[metric] = dict(
            n=sum(int(r["n"]) for r in group),
            over=sum(int(r["over"]) for r in group),
            crossed=sum(int(r["crossed"] or 0) for r in group),
            peak=max(float(r["maximum"]) for r in group),
        )
    chosen = {
        r["system"]: dict(code=r["code"], **numbers(r, ("ok", "public_rate", "learning", "speed")))
        for r in read_rows(out / "candidatas.csv")
        if int(r["chosen"])
    }
    for row in read_rows(out / "avaliacao.csv"):
        if row["case"] != "media":
            continue
        k, arm = row["key"].split("-")
        chosen[k][arm] = numbers(row, "service service20 d20_60 capacity treasury_days full_cost".split())
    renewal = {}
    for row in read_rows(out / "reposicao.csv"):
        if row["case"] == "media":
            renewal[row["block"] + "/" + row["key"]] = numbers(
                row,
                (
                    "service service20 d20_60 capacity full_cost projects effort end_service "
                    "food20 nonfood20 d20_full worst60"
                ).split(),
            )
    challenge = defaultdict(dict)
    for row in read_rows(out / "ganhos.csv"):
        if row["comparison"] == "cibcom-leilao" and row["metric"] in (
            "service",
            "d20_60",
            "service20",
            "capacity",
        ):
            challenge[row["case"]][row["metric"]] = numbers(row, ("low", "difference", "high"))
        if row["case"] == "media" and row["metric"] == "service" and row["comparison"] in chosen:
            chosen[row["comparison"]]["gain"] = numbers(row, ("low", "difference", "high"))
    return dict(
        cases={"media": "Média dos oito ambientes", **CASES},
        names=LABELS,
        focus=FOCUS,
        methods=METHODS,
        values=means,
        pairs=pairs,
        effects=effects,
        diary=days,
        series=history(trace),
        timeline=events,
        limits=limits,
        chosen=chosen,
        matches=matches,
        challenge=challenge,
        renewal=renewal,
        bands=renewal_bands(read_rows(out / "diferencas_reposicao.csv")),
        majority=majority,
    )


def document(data, local):
    page = (ROOT / "modelo.html.in").read_text("utf8")
    for key, filename in (("CSS", "mesa.css"), ("JS", "mesa.js")):
        page = page.replace("{{" + key + "}}", (ROOT / filename).read_text("utf8"))
    page = page.replace("{{FOLDER}}", "dados/" if local else "")
    page = page.replace(
        "{{DOCS}}",
        '<a href="README.md">Método e fontes</a> <a href="PROTOCOLO.md">Protocolo</a> <a href="AJUSTE.md">Busca de parâmetros</a> <a href="REPOSICAO.md">Reposição dos equipamentos</a>'
        if local
        else "",
    )
    return page.replace("{{DATA}}", serialize(data))


def file_path(out):
    return ROOT / "painel.html" if out.resolve() == ROOT / "dados" else out / "painel.html"


def build(out):
    path = file_path(out)
    path.write_text(document(payload(out), path.parent == ROOT), "utf8", newline="\n")
    print("Painel gerado em", path)


def validate_panel(out):
    path = file_path(out)
    if path.read_text("utf8") != document(payload(out), path.parent == ROOT):
        raise ValueError("Painel divergente dos resultados.")
    print("Painel conferido com as tabelas.")
