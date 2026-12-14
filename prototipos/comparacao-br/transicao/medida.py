"""Incidência diária no balcão. Atribuir a cada grupo compras, saldos e faltas."""

from dataclasses import dataclass
import numpy as np

from duelo.design import base, MONTH, N_GROUPS
from duelo.evidence import TOL
from duelo.metrics import summary
from convbr.brazil import WORK
from .regra import Rule, index_gap, split


@dataclass(frozen=True)
class Access:
    fraction: np.ndarray
    parts: np.ndarray
    moved: np.ndarray
    coverage: np.ndarray
    volume: np.ndarray
    deficit: np.ndarray
    error: float
    balance: float


def check_window(size, start, minimum=1):
    if type(start) is not int or start < 0 or start + minimum > size:
        raise ValueError("A janela não cabe na simulação.")


def monthly_balance(run, parts, paid):
    """Reconciliar a transferência e a despesa de cada família no fechamento mensal.

    Nos dois mercados com renda equiparada, o saldo original de cada grupo é
    proporcional à sua parcela em TODOS os meses. A mudança de dotação bruta
    (p-s)V e a nova despesa (p-s)P deixam apenas (p-s)(V-P) de saldo adicional.
    A contrapartida entre famílias soma zero. O caixa das firmas é o mesmo.
    """
    s = run.store
    shares = run.world.shares
    days = np.array([m["household_draw"] for m in run.months])
    original = (365.0 - days[:, None]) * WORK * shares
    transfer = (parts - shares) * s.vouchers
    expense = (parts - shares) * paid[:, None]
    delta = (transfer - expense).reshape(len(days), MONTH, N_GROUPS).sum(1).cumsum(0)
    balances = original + delta
    error = np.max(abs(balances.sum(1) - original.sum(1)))
    if not np.isfinite(balances).all() or balances.min() < -1.0e-7 or error > 1.0e-7:
        raise ArithmeticError("Transferência sem cobertura de caixa.")
    return float(balances.min()), float(error)


def assess(run, start, rule=Rule()):
    """Solução exata em bloco quando todos têm a mesma composição marginal.

    A parcela multiplica cada pedido, o saldo de cada substituição e cada venda.
    A divisão é definida na abertura, antes de qualquer pedido. A oferta e os
    pagamentos agregados são os da trajetória original. Ver o controle que abre
    as cinco contas durante a própria simulação em perfis.py.
    """
    s = run.store
    w = run.world
    d, q = s.data, s.scalars
    size = w.cfg.horizon
    check_window(size, start)
    if (
        run.policy.incomes != "matched"
        or run.policy.spot
        or run.policy.protect_stock
        or getattr(s, "refund", False)
        or getattr(s, "separate", False)
    ):
        raise ValueError("Este cálculo exige parcelas fixas e a mesma composição dos pedidos.")
    original = np.column_stack([q[f"shares_{i}"] for i in range(1, N_GROUPS + 1)])
    if not np.allclose(original, w.shares, atol=1.0e-12, rtol=0.0):
        raise ValueError("As parcelas originais variam no período.")
    b = base()
    # Só se conhece o fechamento de ontem e o que já chegou e foi reservado hoje.
    opening = np.vstack([b.safety, d["stock"][:-1]])
    access = opening + d["arrivals"] - d.get("held", 0.0)
    gap = index_gap(access, b.work)
    fraction = rule.weight(np.arange(size) - start, gap)
    parts = split(w.shares, fraction)
    moved = 0.5 * np.abs(parts - original).sum(1)
    paid = d["income"].sum(1) - q["food_bill"]
    balance, casherr = monthly_balance(run, parts, paid) if run.policy.market else (0.0, 0.0)
    error = max(
        casherr,
        float(np.max(abs(parts.sum(1) - 1.0))),
        float(np.max(abs((parts - original).sum(1) * s.vouchers))),
        float(np.max(abs(parts * (s.vouchers - paid - q["unspent"])[:, None]))),
        float(-paid.min()),
        float(-q["unspent"].min()),
    )
    food = w.minimum > 0
    coverage = np.zeros_like(parts)
    volume = np.zeros_like(parts)
    totals = np.zeros_like(d["choice"])
    for i in range(N_GROUPS):
        got = d["served"] + N_GROUPS * parts[:, [i]] * d["choice"]
        totals += got / N_GROUPS
        coverage[:, i] = np.minimum(got, s.target) @ b.work * (100.0 / WORK)
        volume[:, i] = got @ b.work * (100.0 / WORK)
        if i == 0:
            deficit = 100 * np.maximum(0, 1.0 - got[:, food] / w.minimum[food]).mean(1)
    error = max(error, float(np.max(abs(totals - d["served"] - d["choice"]))))
    if not np.isfinite(error) or error > 1.0e-7 or not np.isfinite(coverage).all():
        raise ArithmeticError("O rateio não conserva as entregas, o pagamento ou o saldo.")
    return Access(fraction, parts, moved, coverage, volume, deficit, error, balance)


def measure(run, a, start):
    """Indicadores em % da cesta ou da dotação. Trabalho por cesta é um quociente."""
    check_window(len(a.coverage), start, 420)
    c = a.coverage
    first = slice(start, start + 60)
    shock = slice(180, 240)
    q = c[:, 0]
    end = start + 360
    m = summary(run)
    net = m["effort"] - 100 * m["delta_stock"] / len(c)
    out = dict(
        day1=q[start],
        week=q[start : start + 7].mean(),
        month=q[start : start + 30].mean(),
        service20_60=q[first].mean(),
        service20_240=q[start : start + 240].mean(),
        shock20=q[shock].mean(),
        after60=q[end : end + 60].mean(),
        after=q[end:].mean(),
        service20=q.mean(),
        service_60=c[first].mean(),
        service=c.mean(),
        volume=a.volume.mean(),
        food_open=a.deficit[first].mean(),
        d20_60=a.deficit[shock].mean(),
        d20_full=a.deficit.mean(),
        effort=m["effort"],
        delta=m["delta_stock"],
        labor_per_service=net / c.mean(),
        spoil=m["spoil"],
        lost=m["lost"],
        fraction=100 * a.fraction.mean(),
        share1=100 * a.parts[first, 0].mean(),
        moved=100 * a.moved.mean(),
        moved60=100 * a.moved[first].mean(),
        peak=100 * a.moved.max(),
        error=max(m["error"], a.error),
        cash_error=m["cash_error"],
        balance=a.balance,
    )
    for i in range(N_GROUPS):
        out[f"group{i + 1}"] = c[:, i].mean()
        out[f"early{i + 1}"] = c[first, i].mean()
        out[f"volume{i + 1}"] = a.volume[:, i].mean()
        out[f"raw60_{i + 1}"] = a.volume[first, i].mean()
    return out


def compare_days(diff, start):
    """Diferença diária do primeiro quinto. Incluir toda a cauda depois da retirada."""
    check_window(len(diff), start, 420)
    z = np.asarray(diff)[start:]
    negative = z < -TOL
    rolling = np.convolve(z, np.full(60, 1 / 60.0), mode="valid")
    return dict(
        min60=z[:60].min(),
        min240=z[:240].min(),
        minimum=z.min(),
        bad60=int(negative[:60].sum()),
        bad240=int(negative[:240].sum()),
        bad_all=int(negative.sum()),
        bad_late=int(negative[360:].sum()),
        worst60=rolling.min(),
        worst_start=int(start + rolling.argmin()),
        minimum_sum=z.cumsum().min(),
    )
