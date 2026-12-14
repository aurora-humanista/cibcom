"""Aproveitamento de recursos e velocidade de ajuste. Variantes externas à regra do projeto."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
import numpy as np
from convbr.brazil import WORK
from .design import base, Config, MONTH, world, CASES
from .study import PLANS, write
from .engine import run
from .metrics import summary

ADJUST_SEEDS = tuple(range(7001, 7031))
VARIANTS = {
    "current": ("cibcom30", False, False, "Cibcom mensal"),
    "fill": ("cibcom30", True, False, "Cibcom com encomenda adicional"),
    "delay": ("cibcom30", False, True, "Cibcom com ajuste por prazo"),
    "joint": ("cibcom30", True, True, "Cibcom com os dois ajustes"),
    "market": ("contract", False, False, "Mercado com piso"),
    "delayed_market": ("contract", False, True, "Mercado com ajuste por prazo"),
    "shared": ("hybrid", False, False, "Rede híbrida"),
}
ADJUST_PAIRS = {
    "fill": ("fill", "current", "Encomenda adicional"),
    "delay": ("delay", "current", "Ajuste por prazo"),
    "joint": ("joint", "current", "Ambos no plano"),
    "market": ("delayed_market", "market", "Ajuste por prazo nas empresas"),
    "controls": ("current", "market", "Regras de referência"),
    "same": ("delay", "delayed_market", "Mesma redução de velocidade"),
    "joint_market": ("joint", "market", "Dois ajustes diante do mercado habitual"),
    "joint_delayed": ("joint", "delayed_market", "Dois ajustes diante do mercado por prazo"),
    "joint_shared": ("joint", "shared", "Dois ajustes diante da rede híbrida"),
}


@dataclass
class Adjustment:
    fill: bool
    slow: bool
    extras: list = field(default_factory=list)

    def speed(self, lag):
        # Uma intervenção integral por prazo de entrega, distribuída entre as revisões.
        return MONTH / np.maximum(MONTH, lag) if self.slow else None

    def amend(self, tech, limits, floor, last, proposal, signal, protected, lag, error):
        b = base()
        if self.slow:
            anchor = tech.schedule(last, limits, floor).output
            candidate = anchor + self.speed(lag) * (proposal - anchor)
            # Passos diferentes por bem podem exceder um limite conjunto.
            proposal = tech.schedule(candidate, limits, floor).output
        if not self.fill:
            return proposal
        valid = signal.exposed > 0
        # Calcular quanto do pedido observado corresponde ao valor de referência.
        # A correção de elasticidade se aplica só à parcela não garantida.
        extra = np.maximum(0.0, signal.requests - protected)
        expected = protected + extra * (signal.price / b.work) ** (b.epsilon * error)
        demand = proposal + signal.exposed * np.maximum(0.0, expected - proposal)
        low = np.clip(proposal, floor, limits.capacity)
        want = np.where(valid, np.minimum(demand, limits.capacity), low)
        # Toda encomenda original continua garantida nessa segunda tentativa.
        result = low
        if np.any(want > low + 1e-8):
            original = tech.minimum(low, limits)
            if original.work < limits.work - 1e-7:
                result = tech.schedule(np.maximum(want, low), limits, low).output
        if np.any(result < low - 1e-7) or np.any(result > np.maximum(low, want) + 1e-7):
            raise ArithmeticError("Encomenda adicional fora das margens observadas")
        self.extras.append(float(b.work @ (result - low) / WORK))
        return result


def block(job):
    case, seed = job
    w = world(Config(case=case, seed=seed))
    rows = []
    for rule, (source, fill, slow, _) in VARIANTS.items():
        change = Adjustment(fill, slow) if fill or slow else None
        try:
            r = run(w, PLANS[source], adjustment=change)
            m = summary(r)
        except Exception as exc:
            raise RuntimeError(f"Falha no ajuste {case}, {seed}, {rule}: {exc}") from exc
        extra = sum(change.extras) if change else 0.0
        rows.append(
            dict(
                case=case,
                seed=seed,
                rule=rule,
                stamp=r.stamp,
                extra=100 * extra / len(r.months),
                first_work=100 * r.months[6]["work"],
                **{
                    k: m[k]
                    for k in (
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
                        "error",
                        "cash_error",
                    )
                },
            )
        )
    return rows


def calculate_adjustment(out, jobs):
    tasks = [(c, s) for c in CASES for s in ADJUST_SEEDS]
    rows = []

    def consume(it):
        for i, block_rows in enumerate(it, 1):
            rows.extend(block_rows)
            if not i % 30:
                print(f"ajustes.csv: {i}/{len(tasks)} blocos", flush=True)

    if jobs == 1:
        consume(map(block, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            consume(pool.map(block, tasks))
    write(out / "ajustes.csv", rows)
