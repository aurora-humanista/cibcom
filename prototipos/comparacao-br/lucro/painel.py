"""Gera o caderno local a partir dos dados verificados e do otimizador de cada empresa."""

from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import quote
import os

from ambiente import HERE
import numpy as np
from duelo.design import CASES
from duelo.study import read
from duelo.evidence import ensure
from evidencia import tables
from experimento import CHECKS, PROFILES
from produtor import Bid, Menu

LABELS = {
    "plan_cap": "Cibcom · piso e teto mensal observado",
    "nofloor_cap": "Cibcom · sem piso e teto mensal observado",
    "plan95": "Cibcom · piso e teto fixo de 95%",
    "nofloor95": "Cibcom · sem piso e teto fixo de 95%",
    "income": "Empresas · renda de salários e propriedade",
    "free": "Empresas · verba fixa",
    "equal": "Empresas · verba igual",
    "buyer": "Empresas · compra voluntária",
    "buyer_income": "Compra voluntária · renda de salários e propriedade",
    "buyer_equal": "Compra voluntária · verba igual",
    "refund": "Compra voluntária · saldo devolvido",
    "cibcom30": "Cibcom · piso alimentar",
    "nofloor": "Cibcom · sem piso alimentar",
    "plan_equal": "Cibcom · piso e verba igual",
    "nofloor_equal": "Cibcom · sem piso e verba igual",
    "private": "Leilão · mínimo técnico",
    "released": "Leilão · sem mínimo técnico",
    "contract": "Leilão · piso obrigatório",
    "owners": "Leilão com piso · renda de salários e propriedade",
    "transfer": "Leilão sem piso · verba igual",
}
BASICS = (
    "d20_60",
    "no_shock",
    "extra_gap",
    "extra_low",
    "extra_high",
    "service",
    "service20",
    "labor_per_service",
    "effort",
    "d20",
    "service_taste",
    "delivered60",
    "short60",
    "private60",
    "missed60",
    "offset60",
    "stops",
    "losses",
    "mean_price",
)
COMPARE = ("d20_60", "service", "labor_per_service")
STATS = ("gain", "low", "high", "better", "tie", "worse")
FILES = (
    "auditoria",
    "exemplo",
    "mercados",
    "meses",
    "firmas",
    "medias",
    "pares",
    "trabalho",
    "limites_mensais",
)


def shop():
    """Exemplo didático. O navegador consulta escolhas reais de Menu.choose."""
    grid = np.arange(8.0, 17.01, 0.25)
    cost, bid = np.meshgrid(grid, grid, indexing="ij")
    prices = np.array([12.0, 14.0, 16.0])[:, None, None]
    demand = np.array([6.0, 4.0, 2.0])[:, None, None]
    shape = (3, *cost.shape)
    menu = Menu(np.broadcast_to(prices, shape), np.broadcast_to(demand, shape), Bid(bid, 6.0 + cost * 0))
    result = menu.choose(cost, 10.0 + cost * 0, np.ones_like(cost), np.zeros_like(cost))
    return np.stack(
        (result.price, result.expected_free, result.public, result.extra_profit), axis=-1
    ).tolist()


def brief(r, keys):
    return {k: round(float(r[k]), 8) for k in keys if r.get(k) is not None}


def payload(folder):
    summary, pairs = tables(folder)
    by_case = {name: {} for name in CASES}
    contrasts = {name: {} for name in CASES}
    for row in summary:
        by_case[row["case"]][row["rule"]] = brief(row, BASICS)
    for row in pairs:
        a, b = row["left"], row["right"]
        if a in LABELS and b in LABELS and row["metric"] in COMPARE:
            tests = contrasts[row["case"]].setdefault(a + "+" + b, {})
            tests[row["metric"]] = brief(row, STATS)
    audit = read(folder / "auditoria.csv")
    control = [r for r in audit if r["rule"] == "released"]
    example = next(
        r
        for r in read(folder / "exemplo.csv")
        if r["day"] == "180" and r["rule"] == "contract" and r["code"] == "10934"
    )
    steel = {
        r["rule"]: float(r["made"])
        for r in read(folder / "exemplo.csv")
        if r["code"] == "24912" and r["day"] == "180"
    }
    detail = next(
        r
        for r in read(folder / "firmas.csv")
        if r["day"] == "180"
        and r["rule"] == "buyer"
        and r["case"] == "combined"
        and r["code"] == "10912"
        and r["firm"] == "1"
    )
    good = next(
        r
        for r in read(folder / "exemplo.csv")
        if r["day"] == "180" and r["rule"] == "contract" and r["code"] == detail["code"]
    )
    return dict(
        cases=CASES,
        labels=LABELS,
        checks={k: v[0] for k, v in CHECKS.items()},
        means=by_case,
        pairs=contrasts,
        shop=shop(),
        profiles=len(PROFILES),
        halted=sum(int(r["zero"]) > 0 for r in control),
        audited=len(control),
        example=brief(example, ("public_price", "cost")),
        steel=steel,
        detail=dict(
            good=good["good"],
            price=float(good["public_price"]),
            **brief(
                detail,
                (
                    "posted",
                    "public_refused",
                    "public_short",
                    "public_bid",
                    "public_sale",
                    "incremental",
                    "profit",
                    "sales",
                    "arrival_cost",
                    "output",
                ),
            ),
        ),
    )


def render(out):
    root = Path(out).resolve()
    folder = root / "dados"
    raw = json.dumps(payload(folder), ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
        "<", r"\u003c"
    )
    web = HERE / "web"
    common = (HERE.parent / "web" / "estilo.css").read_text("utf8")
    local = (web / "estilo.css").read_text("utf8")
    script = (web / "painel.js").read_text("utf8")
    template = (web / "painel.html").read_text("utf8")
    html = (
        template.replace("@@CSS@@", common + "\n" + local).replace("@@JS@@", script).replace("@@DATA@@", raw)
    )
    if root != HERE:
        # Uma reprodução fora da pasta do caderno ainda encontra fontes e links do projeto.
        try:
            origin = quote(Path(os.path.relpath(HERE, root)).as_posix(), safe="/.")
        except ValueError:
            origin = HERE.as_uri()
        html = html.replace("../../../docs/", origin + "/../../../docs/")
        html = html.replace('href="../results/', 'href="' + origin + "/../results/")
        html = html.replace('href="README.md"', 'href="' + origin + '/README.md"')
    ensure("@@" not in html, "Painel incompleto")
    (root / "painel.html").write_text(html, encoding="utf8", newline="\n")
    names = ["dados/" + name + ".csv" for name in FILES] + ["painel.html"]
    hashes = "".join(f"{sha256((root / f).read_bytes()).hexdigest()}  {f}\n" for f in sorted(names))
    (root / "SHA256SUMS").write_text(hashes, encoding="ascii", newline="\n")
    print("Painel local em", root / "painel.html", flush=True)
