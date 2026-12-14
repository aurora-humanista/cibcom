"""Comparações com sinais orientados e reamostragem das sequências completas."""

from collections import defaultdict
from hashlib import sha256
from itertools import product
from statistics import fmean

from duelo.evidence import HIGH, TOL, ensure, number, paired
from duelo.study import read, write
from .blocos import BLOCKS, CASES, MAIN, settings, tasks

PRIMARY = ("d20_60", "service20", "service", "labor_per_service")
GROUPS = tuple("group" + str(i) for i in range(1, 6))
HIGHER = HIGH | set(GROUPS) | {"service20_60", "first_deficit"}
METRICS = (
    PRIMARY
    + (
        "service20_60",
        "service_60",
        "effort",
        "spoil",
        "lost",
        "d20_full",
        "first_deficit",
        "deficit_days",
        "worst_food",
    )
    + GROUPS[1:]
)
CLOCK_METRICS = ("d20_60", "service20_60", "service_60", "first_deficit", "deficit_days", "worst_food")
DATES = CLOCK_METRICS + ("stock_before", "from_stock")
FOOD_METRICS = (
    "d20_60",
    "d20_full",
    "inventory",
    "end",
    "waste",
    "held",
    "delivered",
    "order180",
    "order210",
)
PAIRS = [("proposta", r) for r in MAIN if r != "proposta"] + [
    ("loja", "flexivel"),
    ("pedido", "flexivel"),
    ("saldo", "atual"),
    ("flexivel", "saldo"),
    ("atual_reserva", "atual"),
    ("leilao_reserva", "leilao"),
    ("plano_75", "leilao_75"),
    ("leilao_reserva", "leilao_75"),
]
FEES = ((1, 0), (5, 0), (0, 1), (0, 5), (1, 1), (5, 5))


def collapse(rows, metrics):
    """Em cada sequência a data tem peso igual. A ordem de gravação é indiferente."""
    groups = defaultdict(dict)
    for row in rows:
        seed, t = int(row["seed"]), int(row["start"])
        ensure(t not in groups[seed], "Repetição de uma data na sequência")
        groups[seed][t] = row
    ensure(groups and len({tuple(sorted(x)) for x in groups.values()}) == 1, "Datas incompatíveis")
    out = {}
    for seed, g in groups.items():
        series = [(t, g[t]["stamp"]) for t in sorted(g)]
        out[seed] = dict(
            stamp=sha256(repr(series).encode()).hexdigest(),
            dates=len(series),
            **{m: fmean(number(r[m]) for r in g.values()) for m in metrics},
        )
    return out


def compare(left, right, metrics=METRICS):
    for row in paired(left, right, metrics, higher=HIGHER):
        if row["metric"] in ("first_deficit", "deficit_days"):
            row["unit"] = "days"
        yield row


def passes(gains):
    return (
        gains["d20_60"] >= -TOL
        and gains["service20"] >= -TOL
        and gains["service"] > TOL
        and gains["labor_per_service"] > TOL
    )


def expected(block):
    cells = set()
    for _, case, cap, seed in tasks(block):
        _, episode, _, options = settings(block, case, cap)
        start = 180 if episode is None else episode.start
        name = "corte" if block == "calendario" else case
        cells.update((name, cap, seed, start, k, fee) for k, fee in options)
    return cells


def load(folder, block):
    cells = expected(block)
    table = read(folder / (block + ".csv"))
    stamps = {}
    for x in table:
        for k in ("cap", "seed", "start", "fee"):
            x[k] = int(x[k])
        key = tuple(x[k] for k in ("case", "cap", "seed", "start", "rule", "fee"))
        ensure(key in cells, f"Linha repetida ou imprevista em {block} {key}")
        cells.remove(key)
        ensure(stamps.setdefault(key[:4], x["stamp"]) == x["stamp"] and x["stamp"], "Ambientes diferentes")
        for k in ("error", "cash_error"):
            ensure(abs(number(x[k])) <= 1.0e-5, "Erro físico ou monetário em " + block)
        ensure(0 < number(x["effort"]) <= x["cap"] + TOL, "Violação do teto de trabalho")
    ensure(not cells, f"Faltam {len(cells)} linhas em {block}")
    return table


def average(rows, keys, fields):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    for key, series in groups.items():
        yield dict(zip(keys, key), n=len(series), **{m: fmean(number(r[m]) for r in series) for m in fields})


def analyze(folder):
    means, pairs, decisions = [], [], []
    samples = {}

    def contrast(block, case, cap, left, right, lfee=0, rfee=0):
        metrics = CLOCK_METRICS if block == "calendario" else METRICS

        def arm(rule, fee):
            k = "principal" if block == "custos" and not fee else block
            return samples[k, case, cap, rule, fee]

        a, b = arm(left, lfee), arm(right, rfee)
        head = dict(block=block, case=case, cap=cap, left=left, right=right, lfee=lfee, rfee=rfee)
        delta = list(compare(a, b, metrics))
        pairs.extend(dict(**head, **r) for r in delta)
        if block == "calendario":
            return
        score = {r["metric"]: r["gain"] for r in delta}
        lower = {r["metric"]: r["low"] for r in delta}

        def ok(i):
            return passes({k: (a[i][k] - b[i][k]) * (1 if k in HIGHER else -1) for k in PRIMARY})

        decisions.append(
            dict(
                **head,
                n=len(a),
                passed=int(passes(score)),
                strict=int(passes(lower)),
                sequences=sum(ok(i) for i in a),
                short=int(score["service20_60"] >= -TOL),
                **{m: score[m] for m in PRIMARY + ("service20_60",)},
            )
        )

    for block in BLOCKS:
        raw = load(folder, block)
        groups = defaultdict(list)
        scenarios = defaultdict(set)
        fields = [k for k in raw[0] if k not in ("case", "cap", "seed", "start", "rule", "fee", "stamp")]
        for x in raw:
            groups[x["case"], x["cap"], x["rule"], x["fee"]].append(x)
            scenarios[x["case"], x["cap"]].add(x["rule"])
        for (case, cap, rule, fee), series in groups.items():
            sample = collapse(series, fields)
            samples[block, case, cap, rule, fee] = sample
            means.append(
                dict(
                    block=block,
                    case=case,
                    cap=cap,
                    rule=rule,
                    fee=fee,
                    n=len(sample),
                    dates=next(iter(sample.values()))["dates"],
                    **{k: fmean(r[k] for r in sample.values()) for k in fields},
                )
            )
        if block == "calendario":
            write(folder / "datas.csv", average(raw, ("start", "rule"), DATES))
        if block == "custos":
            for case, (a, b) in product(CASES, FEES):
                contrast(block, case, 95, "proposta", "leilao_reserva", a, b)
        else:
            for (case, cap), rules in scenarios.items():
                for left, right in PAIRS:
                    if {left, right} <= rules:
                        contrast(block, case, cap, left, right)
    goods = read(folder / "alimentos.csv")
    write(folder / "produtos.csv", average(goods, ("case", "rule", "code", "lag", "life"), FOOD_METRICS))
    write(folder / "medias.csv", means)
    write(folder / "pares.csv", pairs)
    write(folder / "decisao.csv", decisions)
