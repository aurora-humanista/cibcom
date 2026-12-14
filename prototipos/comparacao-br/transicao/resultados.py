"""Reconstituir pares, validar os controles e publicar efeitos com unidade explícita."""

from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import fmean
from duelo.design import world
from duelo.study import read, write
from duelo.evidence import TOL, ensure, number, paired
from .blocos import BLOCKS, MARKETS, groups, labels, scenario, stamp

IDENTITY = ("block", "case", "cap", "profile", "start")
META = {*IDENTITY, "seed", "stamp", "arm"}
METRICS = (
    "day1",
    "service20_60",
    "food_open",
    "shock20",
    "d20_60",
    "service20_240",
    "after60",
    "after",
    "service20",
    "service",
    "labor_per_service",
    "volume",
    "service_60",
    "d20_full",
    *(f"early{i}" for i in range(2, 6)),
    *(f"group{i}" for i in range(2, 6)),
)
HIGHER = set(METRICS) - {"d20_60", "d20_full", "food_open", "labor_per_service"}
PAIRS = (
    ("protegida", "atual"),
    ("reserva", "atual"),
    ("protegida", "reserva"),
    ("protegida", "mensal_comum"),
    ("mensal_comum", "atual"),
    ("continua", "protegida"),
    ("quinze", "mensal15"),
    ("mesmas_horas", "atual"),
    ("protegida", "leilao_comum"),
    ("protegida", "voluntario_comum"),
    ("quinze", "leilao15"),
    ("quinze", "voluntario15"),
    ("reserva", "leilao"),
    ("reserva", "voluntario"),
    ("parcela25", "atual"),
    ("balcao", "atual"),
    ("reforco", "atual"),
    ("mensal_reforco", "atual"),
    ("ritmo", "atual"),
    ("reforco", "mensal_reforco"),
    ("reforco", "protegida"),
    ("balcao", "parcela25"),
    ("ritmo", "protegida"),
    ("reforco", "leilao_reforco"),
    ("reforco", "voluntario_reforco"),
    ("plano35", "leilao35"),
    ("plano35", "voluntario35"),
    ("leilao_reforco", "leilao_comum"),
    ("voluntario_reforco", "voluntario_comum"),
)
PHYSICAL = {
    "atual": ("mensal_comum", "mensal15"),
    "reserva": ("protegida", "cinco", "quinze", "vinte", "continua"),
    "leilao": ("leilao_comum", "leilao15"),
    "voluntario": ("voluntario_comum", "voluntario15"),
}


def contrasts(left, right, metrics=METRICS):
    yield from paired(left, right, metrics, higher=HIGHER)


def decision(left, right):
    """Os mínimos por dia e as contagens já são relativos ao mensal, na mesma sequência."""
    ensure(left and set(left) == set(right), "Sequências incompatíveis.")
    values = list(left.values())

    def delta(metric):
        return fmean(number(left[i][metric]) - number(right[i][metric]) for i in left)

    def count(metric):
        return sum(number(r[metric]) == 0 for r in values)

    def lowest(k):
        return min(number(r[k]) for r in values)

    n = len(values)
    day = delta("day1")
    first = delta("service20_60")
    food = delta("food_open")
    shock = delta("shock20")
    deficit = delta("d20_60")
    long = delta("service20")
    whole = delta("service")
    labor = delta("labor_per_service")
    daily = count("bad60")
    return dict(
        n=n,
        transition=int(day > TOL and first > TOL and daily == n and food <= TOL),
        window=int(shock > TOL and deficit <= TOL),
        long_run=int(long > TOL and whole > TOL and labor < -TOL and deficit <= TOL),
        daily60=daily,
        daily240=count("bad240"),
        all_daily=count("bad_all"),
        late_daily=count("bad_late"),
        safe_sum=sum(number(r["minimum_sum"]) >= -TOL for r in values),
        worst_day60=lowest("min60"),
        worst_day240=lowest("min240"),
        worst_day=lowest("minimum"),
        worst_rolling=lowest("worst60"),
        worst_sum=lowest("minimum_sum"),
        losses60=sum(int(r["bad60"]) for r in values),
        losses240=sum(int(r["bad240"]) for r in values),
        losses_all=sum(int(r["bad_all"]) for r in values),
        losses_late=sum(int(r["bad_late"]) for r in values),
        day1=day,
        service20_60=first,
        food_open=food,
        shock20=shock,
        d20_60=deficit,
        service20=long,
        service=whole,
        labor_per_service=labor,
        after60=delta("after60"),
        after=delta("after"),
    )


def key_of(r):
    return (r["block"], r["case"], int(r["cap"]), r["profile"], int(r["start"]))


@lru_cache(maxsize=1600)
def fingerprint(block, case, profile, seed):
    return stamp(world(scenario(block, case, seed, profile)), profile)


def match(k, seeds, rows):
    block, case, cap, profile, start = k
    arms = {name: {} for name in labels(block, cap, start)}
    for r in rows:
        arm = r["arm"]
        i = int(r["seed"])
        ensure(
            key_of(r) == k and arm in arms and i in seeds and i not in arms[arm],
            f"Registro inesperado em {k}.",
        )
        ensure(r["stamp"] == fingerprint(block, case, profile, i), f"Insumos incompatíveis em {k}.")
        arms[arm][i] = {key: number(v) if key not in META else v for key, v in r.items()}
    ensure(all(set(vals) == set(seeds) for vals in arms.values()), f"Falta uma trajetória de {k}.")
    return arms


def audit(k, arms):
    block, case, cap, profile, start = k

    def check(cond, reason):
        ensure(cond, f"{reason} em {k}.")

    def equal(x, y, reason):
        check(abs(x - y) <= 1.0e-6, reason)

    for seed in arms["atual"]:
        data = {arm: vals[seed] for arm, vals in arms.items()}
        for name, r in data.items():
            ceiling = (
                4.2 if name.endswith(("reforco", "35")) else (3.0 if name in ("parcela25", "balcao") else 2.4)
            )
            check(
                0 < r["effort"] <= cap + TOL
                and 0 <= r["moved"] <= r["peak"] + TOL
                and r["peak"] <= ceiling + TOL,
                "Orçamento de trabalho ou verba",
            )
            check(max(r["cash_error"], r["error"]) < 1.0e-5, "Falha contábil")
            check(
                0 <= r["bad60"] <= min(60, r["bad240"])
                and r["bad240"] <= min(240, r["bad_all"])
                and r["bad240"] + r["bad_late"] <= r["bad_all"] <= 900 - start,
                "Contagem diária",
            )
            check(
                (r["min60"] < -TOL) == (r["bad60"] > 0) and (r["min240"] < -TOL) == (r["bad240"] > 0),
                "Pior dia incoerente",
            )
            equal(r["service"], fmean(r[f"group{i}"] for i in range(1, 6)), "Cesta geral")
            equal(r["service_60"], fmean(r[f"early{i}"] for i in range(1, 6)), "Cesta inicial")
            equal(r["volume"], fmean(r[f"volume{i}"] for i in range(1, 6)), "Volume agregado")
            equal(
                r["labor_per_service"] * r["service"],
                r["effort"] - r["delta"] / 9.0,
                "Trabalho e variação de estoque",
            )
            if name in MARKETS or name.startswith(("leilao", "voluntario")):
                check(r["balance"] > 0, "Caixa familiar negativo")
            if start == 180:
                equal(r["shock20"], r["service20_60"], "Janela do corte")
                equal(r["d20_60"], r["food_open"], "Falta no corte")
            if start >= 240:
                equal(r["shock20"], data["atual"]["shock20"], "Alteração retroativa")
            if name == "mesmas_horas":
                check(r["effort"] <= data["atual"]["effort"] + TOL, "Horas acima do mensal")
        if block == "mercados":
            for arm in ("plano35", "leilao35", "voluntario35"):
                equal(data[arm]["moved60"], 4.2, "O controle fixo deve transferir a mesma verba")
                equal(data[arm]["moved"], data["plano35"]["moved"], "Calendário de retirada")
            continue
        if block == "ajuste":
            if profile == "iguais":
                for r in data.values():
                    equal(r["moved"], 0.0, "Igualdade inicial")
                for field in ("service20", "volume", "d20_60"):
                    equal(data["protegida"][field], data["reforco"][field], "Controle de renda inicial")
            if profile == "comum":
                for field in ("volume", "effort", "spoil", "d20_60"):
                    equal(data["protegida"][field], data["reforco"][field], "Preferências comuns")
            continue
        if block == "preferencias":
            continue
        for old, options in PHYSICAL.items():
            for opt in options:
                if opt not in data:
                    continue
                for metric in ("volume", "effort", "delta", "lost", "spoil", "group3", "early3"):
                    equal(data[opt][metric], data[old][metric], f"Mudança física em {metric}")
                if opt != "continua":
                    equal(data[opt]["after"], data[old]["after"], "Parcela fora do prazo")
                if case == "iguais":
                    equal(data[opt]["moved"], 0, "Transferência com rendas iguais")
                    equal(data[opt]["service20"], data[old]["service20"], "Controle negativo")
        for fixed in ("mensal15", "quinze", "leilao15", "voluntario15"):
            if fixed in data:
                equal(data[fixed]["moved60"], 1.8, "Parcela fixa")


def analyze(root):
    dest = Path(root) / "dados"
    means = []
    pairs = []
    decisions = []
    expected = list(groups())
    for block in BLOCKS:
        by_key = defaultdict(list)
        for row in read(dest / (block + ".csv")):
            by_key[key_of(row)].append(row)
        for k, seeds in expected:
            if k[0] != block:
                continue
            header = dict(zip(IDENTITY, k))
            arms = match(k, seeds, by_key.pop(k, []))
            audit(k, arms)
            for arm, data in arms.items():
                first = next(iter(data.values()))
                averages = {key: fmean(r[key] for r in data.values()) for key in first if key not in META}
                means.append(dict(**header, arm=arm, n=len(seeds), **averages))
                if arm != "atual":
                    decisions.append(dict(**header, arm=arm, **decision(data, arms["atual"])))
            for a, b in PAIRS:
                if a in arms and b in arms:
                    for result in contrasts(arms[a], arms[b]):
                        pairs.append(dict(**header, left=a, right=b, **result))
        ensure(not by_key, "Há cenários fora do protocolo.")
    write(dest / "medias.csv", means)
    write(dest / "pares.csv", pairs)
    write(dest / "decisao.csv", decisions)
