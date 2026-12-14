"""Diagnóstico posterior ao ensaio. Nenhum dado desta conta volta à produção."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from duelo.design import Config, base, world, pair_stamp
from duelo.evidence import TOL, ensure
from duelo.study import write
from convbr.brazil import WORK
import numpy as np

from .ensaio import execute
from .blocos import tasks

TERMS = ("production", "transit", "stock", "loss", "waste", "floor", "extra")
N_WINDOWS = 900 - 180 - 60 + 1


def recovery(delta):
    """Dias desde o choque até compensar toda perda acumulada sem recair até o fim."""
    negative = np.flatnonzero(np.cumsum(delta) < -TOL)
    if not len(negative):
        return 0
    if negative[-1] + 1 == len(delta):
        return None
    return int(negative[-1] + 2)


def balance(r):
    b = base()
    days = slice(180, 240)
    d = r.store.data
    ensure(
        np.max(abs(r.store.scalars["shares_1"] - 0.12)) < TOL, "A decomposição exige a parcela fixa de 12%."
    )
    food = r.world.minimum > 0
    weight = 100 * b.work / WORK
    floor = d["served"][days]
    actual = floor + 0.6 * d["choice"][days]
    basket = np.minimum(actual, r.store.target[days])
    parts = basket.mean(0) * weight

    def value(k):
        return float(d[k][days].mean(0) @ weight)

    output = value("output")
    change = (d["stock"][239] - d["stock"][179]) @ weight / 60.0
    # Todas as unidades de produto valem o trabalho da técnica de referência.
    # O quinto recebe o piso inteiro e 5 x 12% da distribuição adicional.
    return dict(
        production=0.6 * output,
        transit=0.6 * (value("due") - output),
        stock=-0.6 * change,
        loss=-0.6 * value("lost"),
        waste=-0.6 * value("spoiled"),
        floor=0.4 * value("served"),
        extra=-(actual - basket).mean(0) @ weight,
        food=parts[food].sum(),
        other=parts[~food].sum(),
    )


def breakdown(a, b):
    ensure(a.stamp == b.stamp and a.world.cfg.horizon == 900, "Par incompatível")
    left, right = balance(a), balance(b)
    row = {k: left[k] - right[k] for k in left}
    raw = 100 * (a.store.scored["service20"] - b.store.scored["service20"])
    gap = raw[180:240].mean()
    ensure(abs(sum(row[k] for k in TERMS) - gap) < TOL, "A decomposição de estoque e fila não fecha")
    ensure(abs(row["food"] + row["other"] - gap) < TOL, "A decomposição da cesta não fecha")
    rolling = np.convolve(raw[180:], np.full(60, 1 / 60.0), mode="valid")
    ensure(len(rolling) == N_WINDOWS, "Janelas incompletas")
    return dict(
        short=gap,
        **row,
        before=raw[:180].mean(),
        after=raw[240:300].mean(),
        late=raw[180:].mean(),
        all=raw.mean(),
        minimum=rolling.min(),
        below=int(sum(rolling < -TOL)),
        recovery=recovery(raw[180:]),
    )


def diagnose(task):
    _, case, cap, seed = task
    w = world(Config(case=case, seed=seed))
    stamp = sha256((pair_stamp(w) + "|" + str(cap)).encode()).hexdigest()[:20]
    a, b = (execute(w, k, cap) for k in ("proposta", "atual"))
    return dict(case=case, cap=cap, seed=seed, stamp=stamp, **breakdown(a, b))


def calculate(folder, jobs):
    args = tasks("principal")
    if jobs < 1:
        raise ValueError("Informe ao menos um processo.")
    if jobs == 1:
        rows = list(map(diagnose, args))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            rows = list(pool.map(diagnose, args))
    write(folder / "janela.csv", rows)
    print("janela", len(rows), "pares", flush=True)
