"""Execuções pareadas. Uma unidade estatística é uma sequência, não cada corte ou produto."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from itertools import product
from hashlib import sha256
from duelo.design import base, Config, world, CASES, FOOD, pair_stamp
from duelo.response import Episode
from duelo.study import write
from .ensaio import RULES, execute, metrics

SEEDS = tuple(range(86201, 86231))
CLOCK = tuple(range(86301, 86331))
CAPS = (95, 90, 100)
MAIN = tuple(RULES) + ("voluntario",)
SENS = ("atual", "saldo", "proposta", "leilao_reserva", "voluntario")
DATE = ("atual", "flexivel", "loja", "proposta", "leilao_reserva")
STRESS = ("atual", "flexivel", "loja", "proposta", "leilao_reserva")
EXTRA = ("proposta", "leilao_reserva")
EPISODES = {
    "breve": Episode("Interrupção de um dia", before=1, duration=1),
    "leve": Episode("Perda de 10%", before=1, delivery=0.90),
    "grave": Episode("Perda de 70%", before=1, delivery=0.30),
}
BLOCKS = ("principal", "calendario", "custos", "duracao")
PRODUCTS = ("atual", "proposta", "saldo", "flexivel", "loja", "leilao_reserva", "voluntario")
WATCH = ("01922", "10911")


@dataclass
class Batch:
    scores: list = field(default_factory=list)
    food: list = field(default_factory=list)
    days: list = field(default_factory=list)


def tasks(block):
    if block == "principal":
        return list(product([block], CASES, CAPS, SEEDS))
    if block == "calendario":
        return list(product([block], range(151, 181), [95], CLOCK))
    if block == "custos":
        return list(product([block], CASES, [95], SEEDS))
    if block == "duracao":
        return list(product([block], EPISODES, [95], SEEDS))
    raise ValueError(block)


def settings(block, case, cap):
    if block == "calendario":
        return "steady", Episode("Dia do corte", before=180 - int(case)), 300, [(k, 0) for k in DATE]
    if block == "duracao":
        return "steady", EPISODES[case], 900, [(k, 0) for k in STRESS]
    if block == "custos":
        return case, None, 900, list(product(EXTRA, (1, 5)))
    if block == "principal":
        return case, None, 900, [(k, 0) for k in (MAIN if cap == 95 else SENS)]
    raise ValueError(block)


def products(r, head):
    b = base()
    s = r.store
    d = s.data
    for code in FOOD:
        j = b.codes.index(code)
        yield dict(
            **head,
            code=code,
            lag=r.world.lag[j],
            life=b.shelf[j],
            d20_60=100 * s.bottom_gap[180:240, j].mean() / r.world.minimum[j],
            d20_full=100 * s.bottom_gap[:, j].mean() / r.world.minimum[j],
            inventory=d["stock"][179, j],
            end=d["stock"][-1, j],
            waste=d["spoiled"][:, j].mean(),
            held=d["held"][179, j] if "held" in d else 0.0,
            delivered=d["arrivals"][180:240, j].mean(),
            order180=d["output"][180, j],
            order210=d["output"][210, j],
        )


def daily(r, head):
    b = base()
    s = r.store
    d = s.data
    for code in WATCH:
        j = b.codes.index(code)
        for t in range(150, 361):
            yield dict(
                **head,
                day=t,
                code=code,
                opening=d["stock"][t - 1, j],
                due=d["due"][t, j],
                received=d["arrivals"][t, j],
                lost=d["lost"][t, j],
                floor=d["served"][t, j],
                extra=d["choice"][t, j],
                waste=d["spoiled"][t, j],
                held=d["held"][t, j] if "held" in d else 0.0,
                stock=d["stock"][t, j],
                order=d["output"][t, j],
                shortage=100 * s.bottom_gap[t, j] / r.world.minimum[j],
            )


def job(task, *, sample=False):
    block, case, cap, seed = task
    source, episode, horizon, options = settings(block, case, cap)
    w = world(Config(case=source, seed=seed, horizon=horizon))
    stamp = pair_stamp(w)
    h = sha256((stamp + "|" + str(cap)).encode())
    if episode is not None:
        h.update(episode.calendar(w).tobytes())
    start = 180 if episode is None else episode.start
    out = Batch()
    for label, fee in options:
        r = execute(w, label, cap, episode=episode, fee=fee)
        if r.stamp != stamp:
            raise ArithmeticError("Mudança inesperada nos sorteios")
        header = dict(
            case="corte" if block == "calendario" else case,
            cap=cap,
            seed=seed,
            rule=label,
            start=start,
            fee=fee,
            stamp=h.hexdigest()[:20],
        )
        scores = metrics(r, start)
        out.scores.append(dict(**header, **scores))
        if block == "principal" and cap == 95 and label in PRODUCTS:
            out.food.extend(products(r, header))
            if (sample or seed == SEEDS[0]) and case in ("supply_cut", "combined") and label != "voluntario":
                out.days.extend(daily(r, header))
    return out


def calculate(folder, block, jobs):
    args = tasks(block)
    if jobs < 1:
        raise ValueError("Informe ao menos um processo.")
    table = Batch()

    def collect(iterator):
        for n, part in enumerate(iterator, 1):
            table.scores.extend(part.scores)
            table.days.extend(part.days)
            table.food.extend(part.food)
            if n % 60 == 0 or n == len(args):
                print(block, n, "de", len(args), flush=True)

    if jobs == 1:
        collect(map(job, args))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(job, args))
    write(folder / (block + ".csv"), table.scores)
    if block == "principal":
        write(folder / "alimentos.csv", table.food)
        write(folder / "dias.csv", table.days)
