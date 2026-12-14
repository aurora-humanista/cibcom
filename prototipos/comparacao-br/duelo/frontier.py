"""Limite físico condicional do corte simples, com prova construtiva em duas metades."""

from concurrent.futures import ProcessPoolExecutor
import copy
import numpy as np
from convbr.brazil import WORK, FLOW
from convbr.shop import Inventory
from convbr.scenarios import SHOCK_DAY, END_LOSS
from .design import base, world, MONTH, FOOD, Config
from .engine import run
from .study import SEEDS, PLANS, select, read, write


def benchmark(r):
    """No dia 180, só as encomendas com prazo de 30 podem mudar os últimos 30 dias.

    Por bem, servir o mínimo assim que possível com FIFO maximiza unidades úteis até
    o dia 239. Antecipar uma entrega admissível não deixa o lote mais velho na fila
    e libera uma vaga futura. A segunda metade alcança o piso em TODOS os bens
    rápidos simultaneamente, sob a dotação real. Nenhum bem lento admite reforço.
    """
    b = base()
    cfg = r.world.cfg
    if (
        cfg.case != "supply_cut"
        or cfg.lag_scale != 1
        or not r.policy.has_floor
        or cfg.meal != cfg.need
        or cfg.delivery != 0.7
    ):
        raise ValueError("Este certificado só vale para o corte de 30% com o piso comum")
    if END_LOSS - SHOCK_DAY != 2 * MONTH or cfg.horizon < END_LOSS:
        raise ValueError("Calendário incompatível")
    s = r.store
    m = r.world.minimum
    food = m > 0
    fast = r.world.lag == MONTH
    if not (r.world.lag[~fast] >= 2 * MONTH).all():
        raise ValueError("Prazo não coberto pela prova")
    env = r.world.months[SHOCK_DAY // MONTH]
    feasible = np.maximum(0.20, m)
    feasible[fast] = np.maximum(0.20, m[fast] / env.yield_[fast])
    # Qualquer capacidade já instalada é pelo menos a inicial, sem depreciação.
    if (
        np.any(feasible > np.minimum(cfg.installed, env.caps) + 1e-9)
        or b.work @ feasible > WORK
        or np.any(b.inputs @ feasible > np.array([env.ore, env.water]))
    ):
        raise ArithmeticError("O certificado exigiria capacidade ou insumos indisponíveis")
    # Reconstruir inclusive as idades dos lotes no instante anterior ao choque.
    inv = Inventory(b.safety, b.shelf)
    for t in range(SHOCK_DAY):
        inv.close(s.data["arrivals"][t], s.received[t])
    if np.max(abs(inv.stock - s.data["stock"][SHOCK_DAY - 1])) > 1e-7:
        raise ArithmeticError("Estoque inicial da contraprova não confere")

    def replay(allow_new):
        q = copy.deepcopy(inv)
        gaps = []
        for t in range(SHOCK_DAY, END_LOSS):
            arrivals = s.data["arrivals"][t].copy()
            if allow_new and t >= SHOCK_DAY + MONTH:
                arrivals[fast] = feasible[fast] * env.yield_[fast]
            use = np.minimum(m, q.stock + arrivals)
            q.close(arrivals, use)
            gaps.append((m[food] - use[food]) / m[food])
        a = np.asarray(gaps)
        return 100 * a.mean(), 100 * a[:MONTH].mean(), 100 * a[MONTH:].mean()

    actual = 100 * s.scored["d20"][SHOCK_DAY:END_LOSS].mean()
    fixed, first, second = replay(False)
    lower, early, late = replay(True)
    if not (lower - 1e-7 <= fixed <= actual + 1e-7 and abs(first - early) < 1e-7):
        raise ArithmeticError("Violação do limite de atendimento")
    return dict(
        actual=actual,
        stock_only=fixed,
        minimum=lower,
        stock_gap=max(0.0, actual - fixed),
        schedule_gap=max(0.0, fixed - lower),
        early_min=early,
        late_min=late,
        late_fixed=second,
        work=100 * float(b.work @ feasible) / WORK,
        ore=100 * float(b.inputs[0] @ feasible) / FLOW,
        water=100 * float(b.inputs[1] @ feasible) / FLOW,
        initial_stock=inv.stock[food].mean(),
        fast_food=int((fast & food).sum()),
        fast_disrupted=int((fast & np.isin(b.codes, FOOD[:7])).sum()),
    )


def one(job):
    seed, p = job
    r = run(world(Config(seed=seed, case="supply_cut")), p)
    return dict(seed=seed, rule=p.key, stamp=r.stamp, **benchmark(r))


def calculate_frontier(output, jobs):
    tuned = select(read(output / "calibracao.csv"))
    experiments = [(seed, p) for seed in SEEDS for p in (*PLANS.values(), *tuned) if p.has_floor]
    if jobs == 1:
        rows = list(map(one, experiments))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            rows = list(pool.map(one, experiments))
    write(output / "fronteira.csv", rows)
    print(f"fronteira.csv: {len(rows)} reconstruções", flush=True)
