"""Validação dos blocos e inferência pareada. Cada semente, com todos os dias, é uma unidade."""

from collections import defaultdict
from functools import lru_cache
from itertools import product
from statistics import fmean
import math
import numpy as np

from .design import CASES, pair_stamp, world
from .study import (
    SEEDS,
    TRAIN,
    LABELS,
    train_blocks,
    standard_blocks,
    stress_blocks,
    select,
    read,
    write,
)
from .local import GEOGRAPHIES, ROUTES
from .response import EPISODES, NEW_SEEDS, ACTIONS, DATE_SEEDS, DATE_ACTIONS
from .decompose import DIAG_SEEDS, COMPONENTS, DATES, COMPARISONS
from .adjust import ADJUST_SEEDS, VARIANTS, ADJUST_PAIRS

# Ordem invariável. Em todos os arquivos de pares, ganho positivo favorece a esquerda.
PAIRS = {
    "original": ("cibcom", "contract180", "Produção · revisão em 180 dias"),
    "clock": ("cibcom", "contract", "Cibcom em 180 dias e empresas em 30"),
    "rate": ("cibcom30", "cibcom", "Mudar a frequência do Cibcom"),
    "rate_firms": ("contract", "contract180", "Mudar a frequência das empresas"),
    "hybrid": ("cibcom30", "hybrid", "Mercado com encomendas em trânsito visíveis"),
    "pipeline": ("hybrid", "contract", "Compartilhar a fila entre empresas"),
    "tune": ("tuned_plan", "tuned_firms", "Parâmetros escolhidos no treino"),
    "public": ("contract", "private", "Contratar o piso no mercado"),
    "income": ("transfer", "private", "Igualar a verba sem piso"),
    "cash": ("cibcom30", "transfer", "Cibcom e mercado com transferência"),
    "protected_plan": ("cibcom30", "nofloor", "Garantir o piso no Cibcom"),
    "private": ("nofloor", "private", "Produção sem piso alimentar"),
    "property": ("contract", "owners", "Fixar parcelas da verba ou seguir a renda"),
    "equal": ("equal", "contract_equal", "Verba igual e piso nos dois sistemas"),
    "reserve": ("guard", "guard_contract", "Mesma reserva na loja"),
    "reserve_plan": ("guard", "cibcom30", "Guardar estoque no Cibcom mensal"),
    "reserve_long": ("guard180", "cibcom", "Guardar estoque no Cibcom em 180 dias"),
    "reserve_market": ("guard_contract", "contract", "Guardar estoque no mercado"),
    "spot": ("cibcom30", "spot", "Cibcom e mercado à vista"),
    "auction": ("spot_plan", "spot", "Mesmo leilão diário nos dois sistemas"),
    "spot_price": ("spot", "guard_contract", "Leilão ou preço anunciado no mercado"),
    "spot_price_plan": ("spot_plan", "guard", "Leilão ou vales anunciados no Cibcom"),
    "voluntary": ("equal", "cibcom", "Igualar vales no Cibcom em 180 dias"),
}
LOCAL_PAIRS = {
    "network": ("plan", "protected", "Produção com a mesma rota"),
    "routing": ("protected", "unit", "Contrato por cobertura ou unidade"),
    "local_plan": ("plan", "fixed", "Efeito da rota no Cibcom"),
    "local_firms": ("protected", "fixed_contract", "Efeito da rota no mercado"),
    "info": ("plan", "hybrid", "Cibcom e rede híbrida"),
    "safety": ("reserve", "reserve_contract", "Mesma rota e estoque protegido"),
    "buffer": ("reserve", "plan", "Reserva na loja do Cibcom"),
}
MAIN_METRICS = (
    "d20_60",
    "d20",
    "d20_long",
    "gap_all_60",
    "incidence_60",
    "d20_sub",
    "d20_weight",
    "service_60",
    "service",
    "service20",
    "service_full",
    "service_end",
    "service_taste",
    "spoil",
    "lost",
    "labor_per_service",
    "unspent",
)
LOCAL_METRICS = (
    "d20_60",
    "gap_all_60",
    "service_60",
    "service",
    "area_a",
    "area_b",
    "worst",
    "severe",
    "labor_per_service",
    "spoil",
    "travel_loss",
)
RESPONSE_METRICS = (
    "d20",
    "event",
    "after",
    "service",
    "service20",
    "spoil",
    "lost",
    "labor_per_service",
    "unspent",
    "d20_long",
)
HIGH = {"service", "service20", "service_full", "service_60", "service_end", "service_taste"}
REPS = 4000
BOOT = 20261213
TOL = 1e-7


def ensure(test, msg):
    if not test:
        raise ValueError(msg)


def number(x):
    f = float(x)
    ensure(math.isfinite(f), "Valor não finito na entrada")
    return f


@lru_cache(maxsize=4)
def draws(n):
    # Mesmos pesos para a mesma lista ordenada de sementes em todos os cenários.
    rng = np.random.default_rng(BOOT)
    chosen = rng.integers(0, n, (REPS, n))
    counts = np.zeros((REPS, n))
    np.add.at(counts, (np.arange(REPS)[:, None], chosen), 1)
    return counts / n


def paired(left, right, metrics, *, higher=HIGH):
    ensure(set(left) == set(right) and left, "Sementes incompatíveis")
    seeds = sorted(left)
    ensure(all(left[i]["stamp"] == right[i]["stamp"] for i in seeds), "Ambientes distintos no par")
    n = len(seeds)

    def matrix(x):
        return np.array([[number(x[i][k]) for k in metrics] for i in seeds])

    a, b = matrix(left), matrix(right)
    gain = (a - b) * np.array([1 if k in higher else -1 for k in metrics])
    med = np.median(gain, axis=0)
    worst = np.sort(gain, axis=0)[: math.ceil(0.10 * n)].mean(0)
    low, high = (
        np.quantile(draws(n) @ gain, [0.025, 0.975], axis=0)
        if n > 1
        else ([None] * len(metrics), [None] * len(metrics))
    )
    for j, k in enumerate(metrics):
        delta = gain[:, j]
        yield dict(
            metric=k,
            n=n,
            unit="index" if k == "labor_per_service" else "pp",
            left_mean=a[:, j].mean(),
            right_mean=b[:, j].mean(),
            gain=delta.mean(),
            median=med[j],
            low=low[j],
            high=high[j],
            worst10=worst[j],
            minimum=delta.min(),
            maximum=delta.max(),
            better=int((delta > TOL).sum()),
            tie=int((abs(delta) <= TOL).sum()),
            worse=int((delta < -TOL).sum()),
        )


def blocks(rows, category, expected, arm=lambda x: x["rule"]):
    """Exige a presença de cada célula e o mesmo sorteio em todas as alternativas."""
    grouped = defaultdict(lambda: defaultdict(dict))
    stamps = {}
    for r in rows:
        k = r[category]
        rule = arm(r)
        s = int(r["seed"])
        ensure(
            k in expected and s in expected[k][0] and rule in expected[k][1],
            f"Célula imprevista {k}, {s}, {rule}",
        )
        ensure(s not in grouped[k][rule], f"Célula duplicada {k}, {s}, {rule}")
        stamp = r["stamp"]
        ensure(stamp and stamps.setdefault((k, s), stamp) == stamp, "Choques ou histórias externas distintos")
        if "error" in r:
            ensure(number(r["error"]) <= 1e-5 and number(r["cash_error"]) <= 1e-4, "Balanço inconsistente")
        for key in (
            "service",
            "service_60",
            "service20",
            "d20",
            "d20_60",
            "event",
            "actual",
            "minimum",
            "stock_only",
        ):
            if key in r:
                ensure(-1e-7 <= number(r[key]) <= 100.000001, "Percentual fora da escala")
        grouped[k][rule][s] = r
    for k, (seeds, rules) in expected.items():
        ensure(set(grouped[k]) == set(rules), f"Faltam regras em {k}")
        for rule, block in grouped[k].items():
            ensure(set(block) == set(seeds), f"Sementes incompletas em {k}, {rule}")
    return grouped


def validate_model(rows, design):
    expected = {}
    for name, cfg, policies in design:
        expected.setdefault((name, cfg.case, cfg.seed), [cfg, {}])[1].update({p.key: p for p in policies})
    stamps = {}
    seen = set()
    for r in rows:
        key = r["variant"], r["case"], int(r["seed"])
        rule = r["rule"]
        ensure(key in expected and rule in expected[key][1], "Célula fora do desenho")
        cfg, plans = expected[key]
        policy = plans[rule]
        if key not in stamps:
            stamps[key] = pair_stamp(world(cfg))
        ensure(r["stamp"] == stamps[key], "Assinatura não reproduzida pelo ambiente")
        ensure((key, rule) not in seen, "Repetição de semente em uma regra")
        seen.add((key, rule))
        for k, expected_value in dict(
            review=policy.review,
            window=policy.window,
            gain=policy.gain,
            price_gain=policy.price_gain,
            protection=int(policy.has_floor),
            protect_stock=int(policy.protect_stock or policy.spot),
            spot=int(policy.spot),
            need=cfg.need,
            meal=cfg.meal,
            noise=cfg.noise,
            delivery=cfg.delivery,
            reserve=cfg.reserve,
            lag=cfg.lag_scale,
            bid_limit=cfg.bid_limit,
            expansion_limit=cfg.investment,
        ).items():
            ensure(number(r[k]) == expected_value, f"Configuração divergente em {k}")
        ensure(r["kind"] == policy.kind and r["incomes"] == policy.incomes, "Política incorreta")
        ensure(number(r["error"]) <= 1e-5 and number(r["cash_error"]) <= 1e-4, "Erro na calibração")
    ensure(len(seen) == sum(len(v[1]) for v in expected.values()), "Grade incompleta")


def aggregates(grouped, tag, fields):
    rows = []
    for name, arms in grouped.items():
        for rule, block in arms.items():
            values = list(block.values())
            avg = {k: fmean(number(r[k]) for r in values) for k in fields}
            if "recover" in values[0]:
                for key in ("recover", "back90", "back99"):
                    data = [number(r[key]) for r in values if r[key] != ""]
                    avg[key + "_n"] = len(data)
                    avg[key] = fmean(data) if data else None
            rows.append({tag: name, "rule": rule, "n": len(block), **avg})
    return rows


def contrasts(grouped, tag, pairs, metrics):
    rows = []
    for name, arms in grouped.items():
        for key, (left, right, _) in pairs.items():
            if left not in arms or right not in arms:
                continue
            for x in paired(arms[left], arms[right], metrics):
                rows.append({tag: name, "pair": key, "left": left, "right": right, **x})
    return rows


def response_pairs():
    pairs = {}
    for action, (_, _, label) in ACTIONS.items():
        pairs[action] = (f"cibcom30.{action}", f"contract.{action}", label)
    for side in ("cibcom30", "contract"):
        for act, baseline in (
            ("both", "base"),
            ("hold", "base"),
            ("order", "base"),
            ("both", "hold"),
            ("both", "order"),
            ("confirm", "base"),
            ("confirm", "both"),
        ):
            pairs[f"{side}_{act}_{baseline}"] = (f"{side}.{act}", f"{side}.{baseline}", side)
    return pairs


def produce(out):
    """Gera resumos somente depois de conferir as unidades experimentais."""
    all_seeds = TRAIN + SEEDS + NEW_SEEDS + DATE_SEEDS + DIAG_SEEDS + ADJUST_SEEDS
    ensure(len(set(all_seeds)) == len(all_seeds), "Vazamento entre amostras")
    train = read(out / "calibracao.csv")
    validate_model(train, train_blocks())
    tuned = select(train)
    main = read(out / "trajetorias.csv")
    validate_model(main, standard_blocks(tuned=tuned))
    normal = blocks(main, "case", {c: (SEEDS, tuple(LABELS)) for c in CASES})
    stress = read(out / "sensibilidade.csv")
    validate_model(stress, stress_blocks())
    expect = {}
    for k, cfg, policies in stress_blocks():
        expect.setdefault(k, ([], tuple(p.key for p in policies)))[0].append(cfg.seed)
    varied = blocks(stress, "variant", expect)
    records = read(out / "bairros.csv")
    network = blocks(records, "geo", {k: (SEEDS, tuple(ROUTES)) for k in GEOGRAPHIES})
    trials = read(out / "resposta.csv")
    arms = [f"{r}.{k}" for r, k in product(("cibcom30", "contract"), ACTIONS)]
    action = blocks(
        trials,
        "episode",
        {e: (NEW_SEEDS, arms) for e in EPISODES},
        arm=lambda r: r["rule"] + "." + r["action"],
    )
    for r in trials:
        ep = EPISODES[r["episode"]]
        ensure(
            int(r["start"]) == ep.start
            and int(r["duration"]) == ep.duration
            and float(r["delivery"]) == ep.delivery,
            "Cronologia do corte divergente",
        )

    frontier = read(out / "fronteira.csv")
    reference = normal["supply_cut"]
    eligible = [k for k, rr in reference.items() if int(rr[SEEDS[0]]["protection"])]
    boundary = blocks(
        [{**r, "case": "supply_cut"} for r in frontier], "case", {"supply_cut": (SEEDS, eligible)}
    )
    for r in frontier:
        other = reference[r["rule"]][int(r["seed"])]
        ensure(
            r["stamp"] == other["stamp"] and abs(float(r["actual"]) - float(other["d20_60"])) < 1e-6,
            "O estado inicial da fronteira não reproduz o ensaio",
        )
        a, f, b = (float(r[k]) for k in ("actual", "stock_only", "minimum"))
        ensure(
            b <= f + TOL
            and f <= a + TOL
            and abs(a - b - float(r["stock_gap"]) - float(r["schedule_gap"])) < 1e-6,
            "Decomposição física inválida",
        )

    fields = tuple(
        k for k in list(main[0])[list(main[0]).index("d20_60") :] if k not in ("recover", "back90", "back99")
    )
    local_fields = (
        *fields,
        "area_a",
        "area_b",
        "worst",
        "severe",
        "a_to_b",
        "b_to_a",
        "travel_loss",
        "operation",
    )
    trial_fields = tuple(list(trials[0])[list(trials[0]).index("d20") :])
    bound_fields = tuple(list(frontier[0])[list(frontier[0]).index("actual") :])
    data = {
        "medias": aggregates(normal, "case", fields),
        "pares": contrasts(normal, "case", PAIRS, MAIN_METRICS),
        "variantes": aggregates(varied, "variant", fields),
        "robustez": contrasts(varied, "variant", PAIRS, MAIN_METRICS),
        "locais": aggregates(network, "geo", local_fields),
        "pares_bairros": contrasts(network, "geo", LOCAL_PAIRS, LOCAL_METRICS),
        "intervencoes": aggregates(action, "episode", trial_fields),
        "pares_resposta": contrasts(action, "episode", response_pairs(), RESPONSE_METRICS),
        "limites": aggregates(boundary, "case", bound_fields),
    }
    reports = []
    for rule in ROUTES:
        for left, right in [
            ("current", "stale"),
            ("confirmed", "stale"),
            ("current", "confirmed"),
            ("a", "cost"),
            ("inflated", "b"),
        ]:
            for y in paired(network[left][rule], network[right][rule], LOCAL_METRICS):
                reports.append(dict(rule=rule, left=left, right=right, **y))
    data["informacao"] = reports
    data.update(calendar_tables(read(out / "calendario.csv"), trial_fields))
    labels = [f"{k}.{s}" for k, s in product(COMPARISONS, ("plan", "market"))]
    factors = blocks(
        read(out / "componentes.csv"),
        "case",
        {f"{d}.{c}": (DIAG_SEEDS, labels) for d, c in product(DATES, COMPONENTS)},
    )
    pairs = {k: (f"{k}.plan", f"{k}.market", v[2]) for k, v in COMPARISONS.items()}
    data["decomposicao"] = aggregates(
        factors,
        "case",
        (
            "d20_60",
            "early",
            "late",
            "service_60",
            "order_fast",
            "order_rest",
            "output",
            "labor_per_service",
            "service",
        ),
    )
    data["pares_componentes"] = contrasts(
        factors, "case", pairs, ("d20_60", "early", "late", "service_60", "service", "labor_per_service")
    )
    revised = blocks(read(out / "ajustes.csv"), "case", {c: (ADJUST_SEEDS, tuple(VARIANTS)) for c in CASES})
    data["ajustes_medias"] = aggregates(
        revised,
        "case",
        (
            "extra",
            "first_work",
            "service",
            "service20",
            "service_full",
            "d20_60",
            "d20",
            "labor_per_service",
            "effort",
            "spoil",
            "lost",
            "investment",
        ),
    )
    data["pares_ajustes"] = contrasts(
        revised,
        "case",
        ADJUST_PAIRS,
        ("d20_60", "d20", "service", "service20", "service_full", "spoil", "labor_per_service"),
    )
    for name, table in data.items():
        write(out / (name + ".csv"), table)
    print("Blocos pareados e conferidos. A amostra principal contém", len(main), "trajetórias.", flush=True)
    return data


def calendar_tables(rows, fields):
    """Cruzar integralmente 30 datas x 30 sementes e reamostrar a semente inteira."""
    import hashlib

    labels = [f"{r}.{k}" for r, k in product(("cibcom30", "contract"), DATE_ACTIONS)]
    phases = blocks(
        rows,
        "episode",
        {str(i): (DATE_SEEDS, labels) for i in range(30)},
        arm=lambda r: r["rule"] + "." + r["action"],
    )
    for r in rows:
        ensure(
            int(r["start"]) + int(r["episode"]) == 180
            and int(r["duration"]) == 60
            and number(r["delivery"]) == 0.7,
            "Corte fora do calendário",
        )
    per_seed = []
    for label, s in product(labels, DATE_SEEDS):
        block = [phases[str(i)][label][s] for i in range(30)]
        stamp = hashlib.sha256("".join(r["stamp"] for r in block).encode()).hexdigest()[:20]
        avg = {k: fmean(number(r[k]) for r in block) for k in fields}
        per_seed.append(dict(set="full", seed=s, rule=label, stamp=stamp, **avg))
    complete = blocks(per_seed, "set", {"full": (DATE_SEEDS, labels)})
    return {
        "por_data": aggregates(phases, "before", fields),
        "por_semente": per_seed,
        "mes_completo": aggregates(complete, "set", fields),
        "pares_calendario": contrasts(complete, "set", response_pairs(), RESPONSE_METRICS),
    }
