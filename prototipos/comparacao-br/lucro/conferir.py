"""Auditoria independente dos arquivos e das contas publicadas. Sem dependências externas."""

from collections import defaultdict
from statistics import fmean
from pathlib import Path
from hashlib import sha256
import argparse
import csv
import json
import math

HERE = Path(__file__).resolve().parent
SEEDS = tuple(range(2001, 2031))
TABLES = (
    "mercados",
    "meses",
    "firmas",
    "auditoria",
    "exemplo",
    "medias",
    "pares",
    "trabalho",
    "limites_mensais",
)
HIGH = {"service", "service20", "service_60"}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def equal(x, y, atol=2.0e-6):
    check(math.isclose(float(x), float(y), rel_tol=3.0e-8, abs_tol=atol), f"Conta divergente entre {x} e {y}")


def load(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def verify(root):
    def read(name):
        return load(root / "dados" / (name + ".csv"))

    expected = {"dados/" + k + ".csv" for k in TABLES} | {"painel.html"}
    for line in (root / "SHA256SUMS").read_text("ascii").splitlines():
        digest, name = line.split("  ", 1)
        check(name in expected, "Arquivo não declarado ou repetido")
        expected.remove(name)
        check(sha256((root / name).read_bytes()).hexdigest() == digest, "Arquivo alterado " + name)
    check(not expected, "Assinaturas ausentes")
    html = (root / "painel.html").read_text("utf8")
    panel = json.loads(
        html.split('<script type="application/json" id="data">', 1)[1].split("</script>", 1)[0]
    )
    cases = panel["cases"]
    check(len(cases) == 8 and len(panel["shop"]) == 37, "Painel incompleto")
    markets = read("mercados")
    controls = read("auditoria")
    hours = read("trabalho")
    old = [
        r
        for r in load(HERE.parent / "results" / "trajetorias.csv")
        if r["rule"] in ("cibcom30", "nofloor", "contract", "private", "owners", "transfer")
    ]
    data = defaultdict(dict)
    stamps = {}
    for batch, amount in ((old, 6), (controls, 5), (markets, 23), (hours, 4)):
        rules = set(r["rule"] for r in batch)
        check(len(rules) == amount and len(batch) == 8 * 30 * amount, "Bloco incompleto")
        seen = set()
        for r in batch:
            case, rule, s = r["case"], r["rule"], int(r["seed"])
            key = (case, rule, s)
            check(key not in seen and case in cases and s in SEEDS, "Mundo inválido ou duplicado")
            seen.add(key)
            check(stamps.setdefault((case, s), r["stamp"]) == r["stamp"], "Trajetória exógena divergente")
            check(float(r["error"]) < 1.0e-5 and float(r["cash_error"]) < 1.0e-5, "Balanço inválido")
            if s in data[case, rule]:
                for k in ("d20_60", "service", "effort", "labor_per_service", "profit"):
                    equal(r[k], data[case, rule][s][k])
            data[case, rule][s] = r
    for r in markets:
        if r["buyer"] == "True":
            equal(sum(float(r[k]) for k in ("paid_share", "redirected", "incapable", "undelivered")), 100)
            equal(sum(float(r[k]) for k in ("delivered60", "private60", "short60", "missed60")), 100)
            equal(sum(float(r[k]) for k in ("delivered60", "offset60", "d20_60")), 100)
        else:
            equal(r["public_bill"], 0)
            check(r["paid_share"] == "", "Fração de oferta sem comprador")
        if r["incomes"] == "cash":
            equal(r["transfer"], 0.0)
        equal(r["recap"], 0)
        check(0 <= float(r["effort"]) <= 100.00001, "Trabalho indisponível")
    means = read("medias")
    check(len(means) == len(set((r["rule"], r["case"]) for r in means)) == 8 * 36, "Quadro de médias")
    for r in means:
        case, rule = r["case"], r["rule"]
        src = data[case, rule]
        for k in ("d20_60", "d20", "service", "service20", "effort", "labor_per_service", "service_taste"):
            equal(r[k], fmean(float(src[s][k]) for s in SEEDS))
        equal(
            r["extra_gap"],
            fmean(float(src[s]["d20_60"]) - float(data["steady", rule][s]["d20_60"]) for s in SEEDS),
        )
        for k, v in panel["means"][case][rule].items():
            equal(v, r[k])
    pairs = read("pares")
    unique = set()
    for r in pairs:
        name, x, y, k = r["case"], r["left"], r["right"], r["metric"]
        unique.add((name, x, y, k))
        a, b = data[name, x], data[name, y]
        sign = 1 if k in HIGH else -1
        diffs = [(float(a[s][k]) - float(b[s][k])) * sign for s in SEEDS]
        equal(r["gain"], fmean(diffs))
        equal(r["minimum"], min(diffs))
        equal(r["maximum"], max(diffs))
        equal(r["worst10"], fmean(sorted(diffs)[:3]))
        equal(r["better"], sum(v > 1.0e-7 for v in diffs))
        equal(r["tie"], sum(abs(v) <= 1.0e-7 for v in diffs))
        equal(r["worse"], sum(v < -1.0e-7 for v in diffs))
        check(
            float(r["minimum"]) - 1e-6 <= float(r["low"]) <= float(r["high"]) <= float(r["maximum"]) + 1e-6,
            "Intervalo impossível",
        )
        nested = panel["pairs"][name].get(x + "+" + y, {}).get(k, {})
        for field, value in nested.items():
            equal(value, r[field])
    check(len(unique) == len(pairs) == 8 * 68 * 7, "Pares ausentes ou repetidos")
    check_months(data, read("meses"))
    check_firms(read("firmas"), read("exemplo"))
    check_work(hours, read("limites_mensais"))
    print(
        f"{len(markets)} trajetórias de mercado, {len(controls)} controles, {len(hours)} testes de horas, "
        f"{len(pairs)} contrastes e {len(TABLES) + 1} assinaturas conferidos."
    )


def check_months(data, months):
    series = defaultdict(dict)
    for r in months:
        key = (r["case"], r["rule"])
        day = int(r["day"])
        check(day not in series[key] and r["seed"] == "2001", "Mês duplicado ou outra semente")
        series[key][day] = r
        equal(float(r["sales"]), float(r["paid"]) + float(r["public"]), 3e-5)
        equal(float(r["public_bid"]), sum(float(r[k]) for k in ("incapable", "redirected", "given")), 1e-5)
        equal(float(r["given"]), float(r["public"]) + float(r["undelivered"]), 1e-5)
        check(float(r["min_balance"]) >= -1e-6, "Firma sem caixa")
    check(len(series) == 7 * 8, "Amostra mensal incompleta")
    for key, rows in series.items():
        check(set(rows) == set(range(0, 900, 30)), "Janela incompleta")
        ref = data[key][2001]
        for metric, field, start, stop in (
            ("d20_60", "d20", 180, 240),
            ("service", "service", 180, 540),
            ("service_full", "service", 0, 900),
            ("d20", "d20", 180, 540),
        ):
            equal(ref[metric], fmean(float(rows[d][field]) for d in range(start, stop, 30)))
        for metric, field in (
            ("stops", "stop"),
            ("interruptions", "sector_stop"),
            ("profit", "profit"),
            ("losses", "losses"),
            ("sales", "sales"),
            ("flow", "flow"),
        ):
            equal(ref[metric], sum(float(r[field]) for r in rows.values()), 0.0005)


def check_firms(rows, examples):
    prices = {r["code"]: float(r["public_price"]) for r in examples if r["public_price"]}
    unique = set()
    check(len(prices) == 11, "Cesta de alimentos inválida")
    kinds = set()
    for row in rows:
        case, rule, day, code, j = row["case"], row["rule"], int(row["day"]), row["code"], int(row["firm"])
        key = (case, rule, day, code, j)
        check(key not in unique and 1 <= j <= 3 and row["seed"] == "2001", "Firma duplicada")
        unique.add(key)

        def n(k):
            return float(row[k])

        check(0 <= n("output") <= n("limit") + 1e-7 and n("cash") >= -1e-6, "Capacidade ou caixa")
        equal(n("profit"), n("sales") - n("arrival_cost"), 2e-5)
        equal(n("public_bid"), n("public_offer") + n("public_refused") + n("public_short"))
        check(n("public_sale") <= n("public_offer") + 1e-8, "Compra sem aceite")
        if n("public_refused") > 1e-7:
            check(n("posted") > prices[code], "Recusa sem melhor oferta")
            kinds.add("recusa")
        equal(n("incremental"), n("profit_with_order") - n("profit_without_order"))
        value = (
            prices.get(code, 0.0) * n("public_plan")
            + n("expected_price") * n("order_free")
            - n("cost") * n("output")
        )
        equal(value, n("profit_with_order"), 2e-6)
        check(
            n("public_plan") + n("order_free")
            <= n("estimated_carry") + n("output") * n("expected_yield") + 1.0e-6,
            "Vendas previstas sem produto",
        )
        if n("output") > 1e-8:
            check(n("incremental") > 0, "Lote que não aumenta o lucro esperado")
        else:
            kinds.add("parada")
        if n("profit") < -0.01:
            kinds.add("prejuízo")
    check(
        len(kinds) == 3 and len(unique) == 4 * 30 * 3 * 11 + 2 * 2 * 3 * (69 - 11),
        "Painel de firmas incompleto",
    )


def check_work(rows, months):
    grouped = defaultdict(dict)
    for r in months:
        key = (r["case"], r["rule"], r["seed"])
        d = int(r["day"])
        check(d not in grouped[key], "Limite mensal duplicado")
        grouped[key][d] = r
        equal(r["limit"], 950.0 if r["rule"].endswith("95") else r["firm_work"])
        check(float(r["work"]) <= float(r["limit"]) + 2.0e-6, "Teto mensal excedido")
    check(len(grouped) == len(rows), "Limite de horas ausente")
    for r in rows:
        series = grouped[r["case"], r["rule"], r["seed"]]
        check(set(series) == set(range(0, 900, 30)), "Falta um mês no teto de horas")
        for total, key in (("effort", "work"), ("firm_effort", "firm_work"), ("max_allowed", "limit")):
            equal(r[total], fmean(float(x[key]) for x in series.values()) / 10.0)
        equal(r["slack"], float(r["max_allowed"]) - float(r["effort"]))


def repeat(root):
    from experimento import block, CORE
    from auditoria import single
    from esforco import evaluate

    def compare(filename, rows):
        def key(r):
            return (
                r.get("case", "combined"),
                r["rule"],
                int(r.get("seed", 2001)),
                int(r.get("day", -1)),
                r.get("code", ""),
                str(r.get("firm", "")),
            )

        source = {key(r): r for r in load(root / "dados" / (filename + ".csv"))}
        for r in rows:
            original = source[key(r)]
            check(set(original) == set(r), "Mudança de colunas")
            for k, v in r.items():
                if isinstance(v, (str, bool)) or v is None:
                    check(original[k] == ("" if v is None else str(v)), f"Valor alterado em {k}")
                else:
                    equal(v, original[k])

    for case in ("combined", "supply_cut"):
        selected = block((case, 2001, (*CORE, "buyer_weekly", "free_mobile")))
        for name, series in zip(("mercados", "meses", "firmas"), selected):
            compare(name, series)
        for name, series in zip(("auditoria", "exemplo"), single((case, 2001))):
            compare(name, series)
        for name, series in zip(("trabalho", "limites_mensais"), evaluate((case, 2001))):
            compare(name, series)
    print("As duas sequências de controle reproduziram as tabelas, inclusive as contas por firma.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE)
    cli.add_argument("--repetir", action="store_true")
    args = cli.parse_args()
    verify(args.out)
    if args.repetir:
        repeat(args.out)
