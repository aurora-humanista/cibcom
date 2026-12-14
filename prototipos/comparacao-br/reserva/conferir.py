"""Conferência dos resultados com a biblioteca padrão. Não requer NumPy nem internet."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import argparse
import csv
import math

HERE = Path(__file__).resolve().parent
BLOCKS = {"principal": 5520, "calendario": 4500, "duracao": 450, "custos": 960}
DATA = (
    *BLOCKS,
    "alimentos",
    "dias",
    "medias",
    "pares",
    "decisao",
    "produtos",
    "datas",
    "janela",
    "horas",
    "limites",
    "horas_pares",
)
CSV = tuple("dados/" + name + ".csv" for name in DATA)
FILES = (*CSV, "painel.html")
TOL = 1e-7


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def close(x, y, reason):
    require(abs(x - y) < 1.0e-6, f"{reason} ({x} e {y})")


def digest(root, name):
    return sha256((root / name).read_bytes()).hexdigest()


def manifest(root, files):
    return "".join(f"{digest(root, name)}  {name}\n" for name in files)


def identifier(root):
    return sha256(manifest(root, CSV).encode("utf-8")).hexdigest()


def sign(root):
    (root / "SHA256SUMS").write_text(manifest(root, FILES), encoding="utf-8", newline="\n")


def verify(root):
    expected = manifest(root, FILES)
    require(
        (root / "SHA256SUMS").read_bytes() == expected.encode("utf-8"),
        "Arquivo alterado ou manifesto incompleto",
    )


def check_score(x, horizon):
    def v(k):
        return float(x[k])

    for k in (
        "service",
        "service20",
        "service20_60",
        "service_60",
        "d20_60",
        "d20_full",
        *(f"group{i}" for i in range(1, 6)),
    ):
        require(0 <= v(k) <= 100 + TOL, "Percentual fora de faixa em " + k)
    for k in ("error", "cash_error"):
        require(0 <= v(k) <= 1.0e-5, "Erro de balanço em " + k)
    for k in ("first_deficit", "deficit_days"):
        require(0 <= v(k) <= 60 and v(k).is_integer(), "Contagem de dias inválida")
    require(0 < v("effort") <= v("cap") + TOL and v("service") > 0, "Teto de horas excedido")
    close(v("service20"), v("group1"), "Parcela do primeiro quinto")
    close(v("service"), fmean(v("group" + str(i)) for i in range(1, 6)), "Média dos grupos")
    close(
        v("labor_per_service"),
        (v("effort") - 100 * v("delta") / horizon) / v("service"),
        "Trabalho por cesta",
    )


def check_day(x):
    def v(k):
        return float(x[k])

    for k in ("opening", "due", "received", "lost", "floor", "extra", "waste", "stock", "held", "shortage"):
        require(math.isfinite(v(k)) and v(k) >= -TOL, "Fluxo negativo ou inválido em " + k)
    close(v("received") + v("lost"), v("due"), "Remessa esperada")
    available = v("opening") + v("received")
    close(available, v("floor") + v("extra") + v("waste") + v("stock"), "Estoque na loja")
    close(v("floor"), min(available, 0.8), "Prioridade do básico")
    close(v("shortage"), 100 * max(0, 0.8 - v("floor") - 0.6 * v("extra")) / 0.8, "Falta diária")
    require(v("held") <= v("stock") + TOL, "Reserva sem saldo")


def rows(root, name):
    with (root / "dados" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def counted(root, name, n):
    a = list(rows(root, name))
    require(len(a) == n, f"Faltam ou sobram linhas em {name}")
    return a


def key(x):
    return x["case"], int(x["cap"]), int(x["seed"]), int(x["start"]), x["rule"], int(x["fee"])


def check_details(root, raw):
    main = raw["principal"]
    products = defaultdict(dict)
    for x in counted(root, "alimentos", 18480):
        k = key(x)
        require(
            k in main and main[k]["stamp"] == x["stamp"] and x["code"] not in products[k], "Produto sem par"
        )
        require(
            -TOL <= float(x["held"]) <= float(x["inventory"]) + TOL, "Reserva maior que o estoque na véspera"
        )
        require(
            float(x["held"]) <= 0.8 * min(0.15 * int(x["lag"]), int(x["life"]) - 1) + TOL,
            "Reserva maior que o alvo",
        )
        products[k][x["code"]] = x
    for k, goods in products.items():
        require(len(goods) == 11, "Falta um alimento")
        for m in ("d20_60", "d20_full"):
            close(fmean(float(y[m]) for y in goods.values()), float(main[k][m]), "Falta por alimento")
    last = {}
    gaps = defaultdict(list)
    for x in counted(root, "dias", 5064):
        k, c, t = key(x), x["code"], int(x["day"])
        require(x["stamp"] == main[k]["stamp"], "Dia com ambiente diferente")
        check_day(x)
        if (k, c) in last:
            day, q = last[k, c]
            require(day + 1 == t, "Data ausente ou repetida")
            close(q, float(x["opening"]), "Virada do dia")
        else:
            require(t == 150, "Data inicial inválida")
        last[k, c] = t, float(x["stock"])
        if t == 179:
            close(float(x["stock"]), float(products[k][c]["inventory"]), "Estoque de partida")
        if 180 <= t < 240:
            gaps[k, c].append(float(x["shortage"]))
    require(len(last) == 24 and all(t == 360 for t, _ in last.values()), "Extrato diário incompleto")
    for (k, c), values in gaps.items():
        close(fmean(values), float(products[k][c]["d20_60"]), "Extrato de faltas")
    seen = set()
    for x in counted(root, "janela", 720):
        idx = x["case"], int(x["cap"]), int(x["seed"])
        require(idx not in seen, "Janela duplicada")
        seen.add(idx)
        a, b = (main[(*idx, 180, k, 0)] for k in ("proposta", "atual"))
        require(a["stamp"] == b["stamp"] == x["stamp"], "Janela sem o mesmo sorteio")
        close(float(x["short"]), float(a["service20_60"]) - float(b["service20_60"]), "Curto prazo")
        close(float(x["all"]), float(a["service20"]) - float(b["service20"]), "Longo prazo")
        close(float(x["short"]), float(x["food"]) + float(x["other"]), "Grupos de produtos")
        terms = ("production", "transit", "stock", "loss", "waste", "floor", "extra")
        close(float(x["short"]), sum(float(x[k]) for k in terms), "Contribuições da janela")
        require(0 <= int(x["below"]) <= 661, "Janelas sobrepostas")


def primary(g):
    return (
        g["d20_60"] >= -TOL and g["service20"] >= -TOL and g["service"] > TOL and g["labor_per_service"] > TOL
    )


def check_summary(root, raw):
    groups = defaultdict(list)
    for block, table in raw.items():
        for (case, cap, seed, start, rule, fee), x in table.items():
            groups[block, case, cap, rule, fee].append(x)
    means = {}
    for x in counted(root, "medias", len(groups)):
        k = x["block"], x["case"], int(x["cap"]), x["rule"], int(x["fee"])
        require(k not in means and k in groups, "Média repetida ou inesperada")
        data = groups[k]
        require(int(x["n"]) == 30 and int(x["dates"]) * 30 == len(data), "Tamanho de amostra incorreto")
        for metric in x:
            if metric not in ("case", "cap", "rule", "fee", "block", "n", "dates"):
                close(fmean(float(r[metric]) for r in data), float(x[metric]), "Média em " + metric)
        means[k] = x

    def arm(x, side):
        fee = int(x[side[0] + "fee"])
        block = x["block"] if fee or x["block"] != "custos" else "principal"
        return means[block, x["case"], int(x["cap"]), x[side], fee]

    def pairing(x):
        return tuple(x[k] for k in ("block", "case", "cap", "left", "right", "lfee", "rfee"))

    pairs = defaultdict(dict)
    for x in rows(root, "pares"):
        k = pairing(x)
        metric = x["metric"]
        require(metric not in pairs[k] and int(x["n"]) == 30, "Par repetido ou unidade de análise inválida")
        require(sum(int(x[q]) for q in ("better", "tie", "worse")) == 30, "Contagem dos pares")
        a, b = (float(arm(x, side)[metric]) for side in ("left", "right"))
        close(a, float(x["left_mean"]), "Média à esquerda")
        close(b, float(x["right_mean"]), "Média à direita")
        up = metric.startswith(("service", "group")) or metric == "first_deficit"
        close(float(x["gain"]), (a - b if up else b - a), "Sinal em " + metric)
        require(float(x["low"]) <= float(x["high"]), "Limites invertidos")
        pairs[k][metric] = x
    all_decisions = {k for k in pairs if k[0] != "calendario"}
    passed = 0
    cases = set()
    for x in rows(root, "decisao"):
        k = pairing(x)
        require(k in all_decisions, "Decisão sem par ou repetida")
        all_decisions.remove(k)
        for column, stat in (("passed", "gain"), ("strict", "low")):
            check = primary({m: float(r[stat]) for m, r in pairs[k].items()})
            require(int(x[column]) == int(check), "Placar incompatível")
        if k[0] == "principal" and k[2:5] == ("95", "proposta", "atual"):
            cases.add(k[1])
            passed += int(x["passed"])
    require(len(cases) == 8 and not all_decisions, "Placar incompleto")
    return passed


def check_average(raw, output, keys, fields):
    def index(x):
        return tuple(x[k] for k in keys)

    by_key = defaultdict(list)
    for x in raw:
        by_key[index(x)].append(x)
    for row in output:
        sample = by_key.pop(index(row), [])
        require(
            len(sample) == int(row["n"]) == 30 and len({r["seed"] for r in sample}) == 30,
            "Detalhe duplicado ou ausente",
        )
        for m in fields:
            close(fmean(float(r[m]) for r in sample), float(row[m]), "Média detalhada em " + m)
    require(not by_key, "Resumo incompleto")


def check_profile(profile, ref, actual):
    require(
        len(profile) == 30 and {int(x["month"]) for x in profile} == set(range(1, 31)),
        "Perfil mensal incompleto",
    )
    for x in profile:
        require(
            0 < float(x["used"]) <= float(x["limit"]) + 1.0e-6 <= 950.00001, "Trabalho acima do permitido"
        )
    close(fmean(float(x["limit"]) for x in profile) / 10, ref, "Uso da referência")
    close(fmean(float(x["used"]) for x in profile) / 10, actual, "Uso da proposta")


def check_hours(root, main):
    log = defaultdict(list)

    def idx(x):
        return x["case"], int(x["seed"]), x["source"]

    for x in counted(root, "limites", 21600):
        log[idx(x)].append(x)
    taken = set()
    groups = defaultdict(list)
    for x in counted(root, "horas", 720):
        k = idx(x)
        case, seed, rule = k
        require(
            k not in taken and rule in ("atual", "leilao_reserva", "voluntario"),
            "Referência repetida ou incorreta",
        )
        taken.add(k)
        ref = main[case, 95, seed, 180, rule, 0]
        require(ref["stamp"] == x["stamp"], "Outra trajetória no controle de horas")
        check_profile(log[k], float(ref["effort"]), float(x["effort"]))
        close(float(x["reference"]), float(ref["effort"]), "Trabalho no teste principal")
        check_score(x, 900)
        groups[case, rule].append((x, ref))
    seen = set()
    for row in counted(root, "horas_pares", 168):
        k = row["case"], row["source"]
        m = row["metric"]
        require((k, m) not in seen and len(groups[k]) == int(row["n"]) == 30, "Falta um par de horas")
        seen.add((k, m))
        a, b = (fmean(float(pair[i][m]) for pair in groups[k]) for i in (0, 1))
        close(a, float(row["left_mean"]), "Proposta sob limite")
        close(b, float(row["right_mean"]), "Referência do limite")
        close(a - b if m.startswith("service") else b - a, float(row["gain"]), "Diferença com o teto mensal")


def audit(root):
    raw = {}
    stamps = {}
    for block, count in BLOCKS.items():
        raw[block] = {}
        for x in counted(root, block, count):
            k = key(x)
            require(k not in raw[block] and x["stamp"], "Trajetória repetida ou sem identificação")
            start = 86301 if block == "calendario" else 86201
            require(start <= k[2] < start + 30, "Semente imprevista")
            scope = "principal" if block == "custos" else block
            require(
                stamps.setdefault((scope, *k[:4]), x["stamp"]) == x["stamp"], "Ambientes diferentes no par"
            )
            check_score(x, 300 if block == "calendario" else 900)
            raw[block][k] = x
    check_details(root, raw)
    check_hours(root, raw["principal"])
    check_average(
        rows(root, "alimentos"),
        rows(root, "produtos"),
        ("case", "rule", "code", "lag", "life"),
        ("d20_60", "d20_full", "inventory", "end", "waste", "held", "delivered", "order180", "order210"),
    )
    check_average(
        raw["calendario"].values(),
        rows(root, "datas"),
        ("start", "rule"),
        (
            "d20_60",
            "service20_60",
            "service_60",
            "first_deficit",
            "deficit_days",
            "worst_food",
            "stock_before",
            "from_stock",
        ),
    )
    passed = check_summary(root, raw)
    require(
        identifier(root) in (root / "painel.html").read_text(encoding="utf-8"), "Painel fora de sincronia"
    )
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    root = parser.parse_args().out
    verify(root)
    passed = audit(root)
    print(
        f"{sum(BLOCKS.values())} trajetórias, 720 pares de janelas e 720 controles de horas e {len(FILES)} arquivos conferidos."
    )
    print(f"Critérios simultâneos contra o Cibcom mensal a 95% das horas em {passed} de 8 cenários.")


if __name__ == "__main__":
    main()
