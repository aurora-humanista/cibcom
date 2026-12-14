"""Conferir o pareamento, calcular incerteza por semente e formar as tabelas."""

from collections import defaultdict
from dataclasses import asdict
from itertools import product
from statistics import fmean

import ambiente
import numpy as np
from duelo.design import CASES, Config, world, pair_stamp
from duelo.evidence import paired, draws, ensure, number
from duelo.study import SEEDS, read, write
from experimento import PROFILES, CHECKS
from esforco import LIMITS, VERSIONS

REFERENCE = ambiente.HERE.parent / "results" / "trajetorias.csv"
OLD = ("cibcom30", "nofloor", "contract", "private", "transfer", "owners")
MORE = ("released", "plan_equal", "nofloor_equal")
RULES = (*OLD, *MORE, *LIMITS, *PROFILES)
SCORES = ("d20_60", "d20", "gap_all", "service", "service_60", "service20", "labor_per_service")
ADDITIONAL = (
    "effort",
    "profit",
    "recap",
    "service_taste",
    "service_full",
    "spoil",
    "public_bill",
    "unspent",
    "mean_price",
    "stops",
    "interruptions",
    "losses",
    "forecast",
    "credit_ration",
    "ration",
    "flow",
    "paid_share",
    "incapable",
    "undelivered",
    "redirected",
    "transfer",
    "investment",
    "delivered60",
    "short60",
    "private60",
    "missed60",
    "offset60",
)
COMPARISONS = (
    *(
        (x, y)
        for firm, plan, replay, constant in VERSIONS
        for x, y in ((replay, firm), (constant, firm), (replay, plan), (constant, plan))
    ),
    ("refund", "buyer"),
    ("cibcom30", "refund"),
    ("plan_equal", "buyer_equal"),
    ("nofloor_equal", "equal"),
    ("nofloor", "private"),
    ("private", "released"),
    ("released", "free"),
    ("contract", "buyer"),
    ("private", "free"),
    ("transfer", "equal"),
    ("owners", "buyer_income"),
    ("cibcom30", "buyer"),
    ("cibcom30", "income"),
    ("cibcom30", "buyer_income"),
    ("cibcom30", "buyer_equal"),
    ("cibcom30", "free"),
    ("cibcom30", "equal"),
    ("nofloor", "income"),
    ("nofloor", "free"),
    ("nofloor", "equal"),
    ("buyer", "free"),
    ("buyer_income", "income"),
    ("buyer_equal", "equal"),
    ("equal", "free"),
    ("free", "income"),
    ("buyer_equal", "buyer"),
    ("buyer", "buyer_income"),
    ("cibcom30", "nofloor"),
    *(
        (plan, f"{firm}_{key}")
        for plan, firm in (("nofloor", "free"), ("cibcom30", "buyer"))
        for key in CHECKS
    ),
    *((firm, f"{firm}_{key}") for firm in ("free", "buyer") for key in CHECKS),
)


def grouped(rows, rules):
    data = defaultdict(dict)
    for r in rows:
        case, label, seed = r["case"], r["rule"], int(r["seed"])
        key = case, label
        ensure(seed not in data[key], "Semente duplicada")
        ensure(number(r["cash_error"]) < 1e-5 and number(r["error"]) < 1e-5, "Erro de balanço")
        ensure(0 <= number(r["effort"]) <= 100.00001, "Carga de trabalho inválida")
        for metric in SCORES:
            ensure(0 <= number(r[metric]) <= 100.00001, "Métrica inválida")
        data[key][seed] = r
    ensure(set(data) == set(product(CASES, rules)), "Cenários ou tratamentos incompletos")
    ensure(all(set(batch) == set(SEEDS) for batch in data.values()), "Sementes incompletas")
    return data


def check_profile(r):
    spec = PROFILES[r["rule"]]
    for key, value in asdict(spec).items():
        ok = r[key] == str(value) if isinstance(value, (str, bool)) else abs(number(r[key]) - value) < 1e-10
        ensure(ok, f"Configuração divergente {key}")
    ensure(number(r["recap"]) == 0 and number(r["firms_replaced"]) == 0, "Resgate de firma")
    if spec.incomes == "cash":
        ensure(number(r["transfer"]) == 0, "Transferência fora do controle")
    for key in ("stops", "losses", "credit_ration", "forecast", "interruptions", "cash"):
        ensure(number(r[key]) >= -1e-8, "Contagem ou saldo inválido")
    fields = ("paid_share", "incapable", "redirected", "undelivered")
    if spec.buyer:
        totals = [number(r[k]) for k in fields]
        ensure(min(totals) >= -1e-8 and abs(sum(totals) - 100.0) < 1e-6, "Valor público inconsistente")
        ensure(number(r["bid_value"]) > 0, "Proposta ausente")
        acute = [number(r[k]) for k in ("delivered60", "short60", "private60", "missed60")]
        ensure(min(acute) >= -1e-8 and abs(sum(acute) - 100.0) < 1e-6, "Divisão da encomenda em 60 dias")
        ensure(
            abs(acute[0] + number(r["offset60"]) + number(r["d20_60"]) - 100.0) < 1e-6,
            "Falta no grupo inicial",
        )
    else:
        ensure(
            all(r[k] == "" for k in fields) and number(r["bid_value"]) == 0 and number(r["public_bill"]) == 0,
            "Pagamento público indevido",
        )


def collect(folder):
    baseline = grouped((r for r in read(REFERENCE) if r["variant"] == "main" and r["rule"] in OLD), OLD)
    audit = grouped(read(folder / "auditoria.csv"), ("contract", "private", *MORE))
    company = grouped(read(folder / "mercados.csv"), PROFILES)
    limits = grouped(read(folder / "trabalho.csv"), LIMITS)
    for case, seed in product(CASES, SEEDS):
        stamp = pair_stamp(world(Config(case=case, seed=seed)))
        for rule in ("contract", "private"):
            initial = baseline[case, rule][seed]
            repeat = audit[case, rule][seed]
            for k in ("stamp", *SCORES, "profit", "effort", "firms_replaced", "recap"):
                ensure(initial[k] == repeat[k], f"Controle antigo mudou em {case} {seed} {rule} {k}")
        for rule in MORE:
            baseline[case, rule] = audit[case, rule]
        for rule in LIMITS:
            row = limits[case, rule][seed]
            reference = company[case, row["firm"]][seed]
            ensure(stamp == row["stamp"], "Sequência discrepante no limite de horas")
            for key, original in (
                ("firm_effort", "effort"),
                ("firm_gap", "d20_60"),
                ("firm_coverage", "service"),
                ("firm_work", "labor_per_service"),
            ):
                ensure(row[key] == reference[original], "A trajetória empresarial não foi reproduzida")
            ceiling = 95.0 if rule.endswith("95") else number(reference["effort"])
            ensure(
                abs(number(row["max_allowed"]) - ceiling) < 1.0e-6
                and number(row["effort"]) <= ceiling + 1.0e-6,
                "Teto de trabalho inválido",
            )
        for rule in OLD + MORE:
            ensure(baseline[case, rule][seed]["stamp"] == stamp, "Mundo diferente no controle")
        for label in PROFILES:
            r = company[case, label][seed]
            ensure(r["stamp"] == stamp, "Mundo diferente na decisão por lucro")
            check_profile(r)
        # A composição da cesta privada é homotética. Mudar apenas a partilha
        # do mesmo montante não pode alterar preços agregados, vendas e produção.
        for trio in (("income", "free", "equal"), ("buyer_income", "buyer", "buyer_equal")):
            for metric in (
                "mean_price",
                "effort",
                "gross",
                "sales",
                "profit",
                "flow",
                "stops",
                "public_bill",
            ):
                ensure(
                    len({company[case, j][seed][metric] for j in trio}) == 1,
                    f"Renda afetou indevidamente o total de {metric}",
                )
    return {**baseline, **company, **limits}


def summarize(data):
    weights = draws(len(SEEDS))
    for case, rule in product(CASES, RULES):
        series = data[case, rule]
        base = data["steady", rule]

        def mean(key):
            values = [series[s].get(key) for s in SEEDS]
            if all(v in (None, "") for v in values):
                return None
            return fmean(number(v) for v in values)

        change = np.array([number(series[s]["d20_60"]) - number(base[s]["d20_60"]) for s in SEEDS])
        low, high = np.quantile(weights @ change, [0.025, 0.975])
        yield dict(
            case=case,
            rule=rule,
            n=len(series),
            **{k: mean(k) for k in (*SCORES, *ADDITIONAL)},
            no_shock=fmean(number(base[s]["d20_60"]) for s in SEEDS),
            extra_gap=change.mean(),
            extra_low=low,
            extra_high=high,
        )


def compare(data):
    for case, (left, right) in product(CASES, COMPARISONS):
        for r in paired(data[case, left], data[case, right], SCORES):
            yield {"case": case, "left": left, "right": right, **r}


def tables(folder):
    data = collect(folder)
    summary = list(summarize(data))
    pairs = list(compare(data))
    write(folder / "medias.csv", summary)
    write(folder / "pares.csv", pairs)
    return summary, pairs
