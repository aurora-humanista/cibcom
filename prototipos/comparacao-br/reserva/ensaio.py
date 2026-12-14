"""Mesma capacidade e mesmo histórico de observações disponível a cada regra."""

from dataclasses import dataclass
from pathlib import Path
import sys

from duelo.design import MONTH, base
from duelo.engine import run
from duelo.metrics import summary
from duelo.market import RESERVATION_WAGE
from duelo.response import Trial
from duelo.study import PLANS
from convbr.brazil import WORK
import numpy as np
from .regras import balance

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Option:
    market: bool = False
    by_balance: bool = False
    adapt: bool = False
    risk: float = 0.0
    insure: bool = False
    hour: float = RESERVATION_WAGE


RISK = 0.15
HOUR = 0.40
RULES = {
    "atual": Option(),
    "saldo": Option(by_balance=True),
    "saldo_reserva": Option(by_balance=True, risk=RISK, insure=True),
    "flexivel": Option(by_balance=True, adapt=True, hour=HOUR),
    "loja": Option(by_balance=True, adapt=True, risk=RISK, hour=HOUR),
    "pedido": Option(by_balance=True, adapt=True, insure=True, hour=HOUR),
    "atual_reserva": Option(risk=RISK, insure=True),
    "proposta": Option(by_balance=True, adapt=True, risk=RISK, insure=True, hour=HOUR),
    "leilao": Option(market=True),
    "leilao_reserva": Option(market=True, by_balance=True, risk=RISK, insure=True, hour=HOUR),
    "leilao_75": Option(market=True, by_balance=True, risk=RISK, insure=True),
    "plano_75": Option(by_balance=True, adapt=True, risk=RISK, insure=True),
}


def enable_market_modules():
    """Permitir os imports locais do caderno de lucro, também executável em separado."""
    root = str(HERE.parent / "lucro")
    if root not in sys.path:
        sys.path.insert(0, root)


def execute(w, label, cap, *, episode=None, fee=0.0, ceilings=None, activate=0, phase=None, shop=None):
    """fee é trabalho adicional a cada mil horas da base, incluído no teto da unidade."""
    if not (0 < cap <= 100 and 0 <= fee < 10 * cap):
        raise ValueError("Custo adicional fora do orçamento de trabalho.")
    limit = WORK * (cap / 100.0 - fee / 1000.0)
    if label == "voluntario":
        if ceilings is not None or episode is not None or activate or phase is not None:
            raise ValueError("A compra voluntária só admite o calendário mensal do cenário.")
        enable_market_modules()
        from simular import simulate, Spec

        r = simulate(w, Spec(buyer=True), hours=limit, shop=shop).run
    else:
        o = RULES[label]
        if ceilings is None:
            ceilings = np.full(len(w.months), limit)
        else:
            ceilings = np.asarray(ceilings, dtype=float)
            if fee or np.any(ceilings > limit + 1.0e-6):
                raise ValueError("O perfil mensal deve caber no teto e ser avaliado sem custo adicional.")
        trial = None
        if o.insure or episode is not None:
            calendar = (
                episode.calendar(w) if episode else np.repeat([m.yield_ for m in w.months], MONTH, axis=0)
            )
            trial = Trial(calendar, False, o.insure)
        r = run(
            w,
            PLANS["contract" if o.market else "cibcom30"],
            trial=trial,
            monthly_work=ceilings,
            forecast=balance if o.by_balance else None,
            risk=o.risk,
            reallocate=o.adapt,
            hour_value=o.hour,
            activate=activate,
            phase=phase,
            shop=shop,
        )
    # As horas administrativas já saíram da capacidade. Registrar no numerador
    # uma única vez, sem criar qualquer receita ou despesa monetária adicional.
    for m in r.months:
        m["work"] += fee / 1000.0
        m["admin"] += fee / 1000.0
        if m["work"] > cap / 100.0 + 1.0e-7:
            raise ArithmeticError("Teto ultrapassado")
    return r


def metrics(r, start):
    if start < 1 or start + 60 > r.world.cfg.horizon:
        raise ValueError("Janela alimentar incompleta")
    m = summary(r)
    b = base()
    s = r.store
    d = s.data
    sc = s.scored
    first = slice(start, start + 60)
    food = r.world.minimum > 0
    short = np.flatnonzero(sc["d20"][first] > 1.0e-8)

    def mean(values):
        return 100 * float(np.mean(values))

    scores = {}
    for g in range(1, 6):
        portion = s.scalars[f"shares_{g}"][:, None]
        actual = d["served"] + 5 * portion * d["choice"]
        scores[f"group{g}"] = mean(np.minimum(actual, s.target) @ b.work / WORK)
    if not np.isclose(np.mean(list(scores.values())), m["service_full"], atol=1e-7, rtol=0.0):
        raise ArithmeticError("A cesta dos grupos não fecha.")
    if "held" in d:
        held = d["held"]
        if np.min(held) < -1.0e-8 or np.any(held > d["stock"] + 1.0e-7):
            raise ArithmeticError("Reserva excede o saldo ou inclui mercadoria vencida.")
    extra = np.maximum(0.0, d["served"] - d["arrivals"])
    first_food = np.maximum(0.0, s.bottom_gap[first][:, food] / r.world.minimum[food])
    d20 = mean(first_food)
    if abs(d20 - mean(sc["d20"][first])) > 1.0e-7:
        raise ArithmeticError("Falta incompatível")
    return dict(
        d20_60=d20,
        d20_full=mean(sc["d20"]),
        service=m["service_full"],
        service20=scores["group1"],
        service20_60=mean(sc["service20"][first]),
        service_60=mean(sc["service"][first]),
        labor_per_service=m["labor_per_service"],
        effort=m["effort"],
        spoil=m["spoil"],
        lost=m["lost"],
        excess=mean(sc["extra"]),
        first_deficit=int(short[0]) if len(short) else 60,
        deficit_days=len(short),
        worst_food=100 * first_food.mean(0).max(),
        stock_before=d["stock"][start - 1, food].mean(),
        stock_end=d["stock"][-1, food].mean(),
        pipeline=b.work @ r.pipeline / WORK,
        from_stock=extra[first][:, food].sum(0).mean(),
        delta=m["delta_stock"],
        error=m["error"],
        cash_error=m["cash_error"],
        **scores,
    )
