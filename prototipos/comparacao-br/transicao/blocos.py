"""Grade de cenários e controles do protocolo. Uma tarefa por mundo, com todas as datas."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import product, groupby
from pathlib import Path
from duelo.design import Config, world, CASES, pair_stamp, MONTH
from duelo.study import write
import numpy as np
from reserva.ensaio import execute
from convbr.brazil import WORK
from .fase import Phase
from .medida import assess, measure, compare_days
from .perfis import Households, profiles
from .regra import Rule, PROTECTION

ROOT = Path(__file__).resolve().parent
SEEDS = tuple(range(88101, 88131))
CAPS = (90, 95, 100)
BLOCKS = ("principal", "datas", "resistencia", "preferencias", "ajuste", "mercados")
PROFILES = ("alimentos", "inverso", "variados")
STRESS = {
    "grave": dict(delivery=0.3),
    "ruido": dict(noise=0.15),
    "demora": dict(lag_scale=2),
    "iguais": dict(heterogeneous=False),
}
DATES = (90, 150, 210, 240, 360)
BASE = ("atual", "mensal_comum", "reserva", "protegida")
EXTRA = ("atual", "protegida", "parcela25", "balcao", "reforco", "mensal_reforco", "ritmo")
RATES = ("mensal15", "cinco", "quinze", "vinte", "continua")
MACHINES = ("gradual", "rapida", "mesmas_horas")
MARKETS = ("leilao", "leilao_comum", "leilao15", "voluntario", "voluntario_comum", "voluntario15")
CONTEST = {
    "atual": "atual",
    "mensal_reforco": "atual",
    "protegida": "proposta",
    "leilao_comum": "leilao_reserva",
    "voluntario_comum": "voluntario",
    "reforco": "proposta",
    "leilao_reforco": "leilao_reserva",
    "voluntario_reforco": "voluntario",
    "plano35": "proposta",
    "leilao35": "leilao_reserva",
    "voluntario35": "voluntario",
}
CURVES = ("atual", "reserva", "protegida", "continua")
RULES = {
    **{name: Rule(0.35, cap=0.35) for name in ("plano35", "leilao35", "voluntario35")},
    **{name: Rule(0.1, 5.0, 0.35) for name in ("leilao_reforco", "voluntario_reforco")},
    "parcela25": Rule(0.1, 3.0, 0.25),
    "balcao": Rule(0.1, 3.0, 0.25),
    "reforco": Rule(0.1, 5.0, 0.35),
    "mensal_reforco": Rule(0.1, 5.0, 0.35),
    "ritmo": PROTECTION,
    "mensal_comum": PROTECTION,
    "mensal15": Rule(0.15),
    "protegida": PROTECTION,
    "cinco": Rule(0.05),
    "quinze": Rule(0.15),
    "vinte": Rule(0.20),
    "continua": Rule(0.10, 2.0, hold=900, fade=0),
    "mesmas_horas": PROTECTION,
    "leilao_comum": PROTECTION,
    "voluntario_comum": PROTECTION,
    "leilao15": Rule(0.15),
    "voluntario15": Rule(0.15),
}


def tasks(block):
    if block == "principal":
        return list(product([block], CASES, CAPS, ["comum"], SEEDS))
    if block == "datas":
        return list(product([block], CASES, [90], ["comum"], range(88201, 88216)))
    if block == "resistencia":
        return list(product([block], STRESS, [90], ["comum"], range(88301, 88316)))
    if block == "preferencias":
        return list(product([block], CASES, [90], PROFILES, range(88401, 88416)))
    if block == "ajuste":
        return list(product([block], CASES, [90], (*PROFILES, "comum", "iguais"), range(88501, 88516)))
    if block == "mercados":
        return list(product([block], CASES, [90], ["alimentos"], range(88601, 88631)))
    raise ValueError("Bloco inexistente.")


def labels(block, cap, start):
    if block == "mercados":
        return tuple(CONTEST)
    if block == "ajuste":
        return EXTRA
    if block != "principal":
        return BASE
    return BASE + RATES + (MACHINES if cap == 95 else ()) + (MARKETS if start == 0 else ())


def dates(block):
    if block == "mercados":
        return (0,)
    return DATES if block == "datas" else (0, 180)


def groups():
    for block in BLOCKS:
        for main, items in groupby(tasks(block), lambda a: a[:-1]):
            seeds = tuple(a[-1] for a in items)
            for t in dates(block):
                yield (*main, t), seeds


def scenario(block, case, seed, profile="comum"):
    if block == "ajuste":
        return Config(case=case, seed=seed, heterogeneous=profile != "iguais")
    if block == "resistencia":
        return Config(case="supply_cut", seed=seed, **STRESS[case])
    return Config(case=case, seed=seed)


def stamp(w, profile):
    h = sha256(pair_stamp(w).encode())
    h.update(profiles(profile, w.cfg.seed).tobytes())
    return h.hexdigest()[:20]


@dataclass
class Batch:
    rows: list = field(default_factory=list)
    curves: dict = field(default_factory=dict)


def same_past(original, other, start):
    """Comprovar a herança inclusive da fila de produção em curso e dos preços."""
    if not start:
        return
    for key in ("posted", "stock", "output", "arrivals", "spoiled", "served", "choice", "due"):
        if not np.array_equal(other.store.data[key][:start], original.store.data[key][:start]):
            raise ArithmeticError(f"Histórico diferente antes da implantação em {key}.")
    for a, b in zip(original.months, other.months):
        if a["day"] >= start:
            break
        if a != b:
            raise ArithmeticError(f"Contabilidade anterior à mudança diverge no dia {a['day']}.")


def job(args):
    block, case, cap, profile, seed = args
    w = world(scenario(block, case, seed, profile))
    batch = Batch()
    header = dict(block=block, case=case, cap=cap, profile=profile, seed=seed, stamp=stamp(w, profile))
    separate = block in ("preferencias", "ajuste", "mercados")

    def simulate(label, start=0, rule=Rule(), release_food=False, **options):
        shop = Households(profile, start, rule, release_food) if separate else None
        return execute(w, label, cap, activate=0 if label == "atual" else start, shop=shop, **options)

    baseline = simulate("atual")
    original = baseline.store.access() if separate else assess(baseline, 0)
    hours = np.array([x["work"] * WORK for x in baseline.months])
    for start in dates(block):
        if block == "principal":
            batch.curves[start] = {}

        def record(arm, r):
            if r.stamp != baseline.stamp:
                raise ArithmeticError("Amostras desemparelhadas.")
            a = r.store.access() if separate else assess(r, start, RULES.get(arm, Rule()))
            score = measure(r, a, start)
            delta = a.coverage[:, 0] - original.coverage[:, 0]
            if np.max(abs(delta[:start]), initial=0.0) > 1.0e-7:
                raise ArithmeticError("A regra alcançou uma data anterior à troca.")
            batch.rows.append(dict(**header, start=start, arm=arm, **score, **compare_days(delta, start)))
            if block == "principal" and arm in CURVES:
                curve = batch.curves[start]
                curve[arm] = a.coverage[:, 0].copy()
                if arm in ("atual", "protegida"):
                    curve["food_" + arm] = a.deficit.copy()
                if arm == "protegida":
                    curve["moved"] = 100 * a.moved
                    curve["fraction"] = 100 * a.fraction
                    curve["share1"] = 100 * a.parts[:, 0]

        record("atual", baseline)
        if block == "mercados":
            for arm, label in CONTEST.items():
                if arm != "atual":
                    record(arm, simulate(label, start, RULES[arm]))
            continue
        if block == "ajuste":
            for arm in EXTRA[1:]:
                label = "atual" if arm == "mensal_reforco" else "proposta"
                phase = Phase(ramp=45, rate=0.08, span=30) if arm == "ritmo" else None
                change = simulate(label, start, RULES[arm], release_food=arm == "balcao", phase=phase)
                same_past(baseline, change, start)
                record(arm, change)
            continue
        record("mensal_comum", simulate("atual", start, PROTECTION) if separate else baseline)
        proposal = simulate("proposta", start)
        same_past(baseline, proposal, start)
        record("reserva", proposal)
        if separate:
            change = simulate("proposta", start, PROTECTION)
            same_past(baseline, change, start)
            record("protegida", change)
        else:
            record("protegida", proposal)
        if block != "principal":
            continue
        for arm in RATES:
            record(arm, baseline if arm == "mensal15" else proposal)
        if cap == 95:
            record("gradual", simulate("proposta", start, phase=Phase(ramp=90)))
            record("rapida", simulate("proposta", start, phase=Phase(rate=0.08)))
            ceilings = hours.copy()
            # Até a troca, preservar inclusive o limite disponível, mesmo quando não foi usado.
            ceilings[: start // MONTH] = WORK * cap / 100.0
            matched = simulate("proposta", start, ceilings=ceilings)
            same_past(baseline, matched, start)
            if np.any(np.array([m["work"] * WORK for m in matched.months]) > hours + 1.0e-5):
                raise ArithmeticError("O diagnóstico excedeu as horas da referência.")
            record("mesmas_horas", matched)
        if start == 0:
            for arm, key in (("leilao", "leilao_reserva"), ("voluntario", "voluntario")):
                market = simulate(key)
                for suffix in ("", "_comum", "15"):
                    record(arm + suffix, market)
    return batch


def run_block(out, block, jobs):
    if not 1 <= jobs <= 48:
        raise ValueError("Número inválido de processos.")
    files = Path(out) / "dados"
    queue = tasks(block)
    results = []
    days = []
    completed = 0
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for (name, case, cap, profile), items in groupby(queue, lambda a: a[:-1]):
            runs = list(pool.map(job, items))
            for r in runs:
                results.extend(r.rows)
            completed += len(runs)
            if block == "principal":
                for start in dates(block):
                    series = {
                        k: np.mean([r.curves[start][k] for r in runs], axis=0) for k in runs[0].curves[start]
                    }
                    for day in range(900):
                        days.append(
                            dict(
                                case=case,
                                cap=cap,
                                start=start,
                                day=day,
                                **{k: v[day] for k, v in series.items()},
                            )
                        )
            print(f"{name} {completed}/{len(queue)} · {case} {cap}% {profile}", flush=True)
    write(files / (block + ".csv"), results)
    if days:
        write(files / "dias.csv", days)
