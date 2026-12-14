"""O plano recebe encomendas estimadas. O leiloeiro recebe lances, sem metas das famílias."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import hstack, eye, csr_matrix
from duelo.design import base
from duelo.market import CREDIT_RATE
from convbr.brazil import WORK, FLOW

ENDS = np.array([0.0, 0.50, 0.78, 0.90, 0.97, 1.025, 1.11, 1.29, 1.80, 3.0])
MID = (ENDS[1:] + ENDS[:-1]) / 2.0
TOL = 1.0e-7


@dataclass
class Decision:
    quantity: np.ndarray
    use: np.ndarray
    sweat: np.ndarray
    rent: np.ndarray
    interest: np.ndarray
    premium: np.ndarray
    error: float
    asked: float
    margin: np.ndarray


def delivery_floor(p, signal, basic, cap):
    if p.procurement != "contrato":
        return np.zeros_like(cap)
    correction = np.maximum(0.45, signal.delivery)
    share = cap / np.maximum(cap.sum(0), 1.0e-12)
    return np.minimum(cap, share * basic / correction)


def blocks(target, elasticity, quote):
    # Receita marginal estimada em parcelas, sujeita a risco de não vender a última.
    values = quote[..., None] * np.clip(MID ** (-1.0 / elasticity[..., None]), 0.04, 2.2)
    return target[..., None] * np.diff(ENDS), values


def bids(p, signal, room, basic, error):
    b = base()
    z = np.maximum(signal.target - basic / 3, 1.0e-5)
    eps = b.epsilon * error * np.array([0.9, 1.0, 1.1])[:, None]
    # Cada fornecedor estima o preço de realização. A previsão de vendas incorpora o
    # último sinal conhecido e o risco da entrega. O comprador público pode perder para o varejo.
    # Aplicar o desconto só a cotações acima da referência. Nunca prometer
    # arrecadar mais que a última cotação conhecida em um bloco privado.
    price = np.minimum(signal.price, 0.65 * signal.price + 0.35 * b.work) * signal.delivery
    widths = z[..., None] * np.diff(ENDS)
    probability = 1.0 / (1.0 + 0.125 * MID ** (4.0 / eps[..., None]))
    value = price[..., None] * probability
    if p.procurement == "voluntaria":
        units = (basic / 3) / np.maximum(signal.delivery, 0.05)
        widths = np.concatenate([widths, units[..., None]], axis=2)
        value = np.concatenate([value, (b.work * signal.delivery)[..., None]], axis=2)
        order = (-value).argsort(axis=2, kind="stable")
        widths = np.take_along_axis(widths, order, axis=2)
        value = np.take_along_axis(value, order, axis=2)
    cum = np.minimum(room[..., None], np.cumsum(widths, axis=2))
    return np.diff(cum, axis=2, prepend=0.0), value


@lru_cache
def equations(n, k):
    identity = eye(n, format="csr")
    return hstack([identity, identity, identity] + [-identity] * k, format="csc")


def plan(p, sig, res, cap, basic, available, error):
    b = base()
    n = b.n
    floor = delivery_floor(p, sig, basic, cap).sum(0)
    # O compromisso é por bem. A rede pode escolher a unidade que o cumpre.
    guaranteed = cap * (floor / np.maximum(cap.sum(0), 1.0e-12))
    used = (res * guaranteed).sum(axis=(1, 2))
    floor = floor * min(1.0, np.min(available / np.maximum(used, 1.0e-12)))
    forecast = sig.target.sum(0)
    neutral = np.maximum(forecast - basic, 1.0e-5)
    boost = 1.0 + p.equity * np.minimum(sig.gap * 5, 1.0)
    width, benefit = blocks(neutral, b.epsilon * error, boost * b.work)
    # A soma das linhas físicas iguala piso mais acréscimos. Só os três insumos entram nas restrições.
    prices = np.r_[p.wage * res[0].ravel(), -benefit.T.ravel()]
    bounds = np.empty((len(prices), 2))
    bounds[:, 0] = 0.0
    bounds[:, 1] = np.r_[cap.ravel(), width.T.ravel()]
    upper = hstack([csr_matrix(res.reshape(3, -1)), csr_matrix((3, width.size))], format="csc")
    out = linprog(
        prices,
        A_ub=upper,
        b_ub=available,
        A_eq=equations(n, len(MID)),
        b_eq=floor,
        bounds=bounds,
        method="highs",
    )
    if not out.success:
        raise ArithmeticError(out.message)
    q = out.x[: cap.size].reshape(cap.shape)
    # Critério de desempate para linhas tecnicamente idênticas.
    for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
        same = (res[:, i] == res[:, j]).all(axis=0)
        all_equal = same & (res[:, i] == res[:, k]).all(axis=0)
        mask = same & ~all_equal
        common = (q[i] + q[j]) / np.maximum(cap[i] + cap[j], 1.0e-12)
        q[i, mask] = cap[i, mask] * common[mask]
        q[j, mask] = cap[j, mask] * common[mask]
    ratio = q.sum(0) / np.maximum(cap.sum(0), 1.0e-12)
    q[:, all_equal] = cap[:, all_equal] * ratio[all_equal]
    err = max(0.0, float(np.max(floor - q.sum(0))))
    return q, np.maximum(0.0, -out.ineqlin.marginals), err, float((forecast * b.work).sum())


def clear_auction(width, returns, unit, left):
    # Blocos independentes. As restrições comuns são só trabalho, minério e água.
    # O preço dual de cada fator deve tornar a escolha individual ótima.
    ok = (width > 1.0e-12) & (returns > 1.0e-11)
    if not ok.any():
        return np.zeros_like(width), np.zeros(3), 0.0
    costs = np.broadcast_to(unit[..., None], (3, *width.shape))[:, ok]
    supply = width[ok]
    out = linprog(
        -returns[ok],
        A_ub=costs,
        b_ub=left,
        bounds=np.column_stack((np.zeros(len(supply)), supply)),
        method="highs",
    )
    if not out.success:
        raise ArithmeticError(out.message)
    premium = np.maximum(0.0, -out.ineqlin.marginals)
    surplus = returns[ok] - premium @ costs
    result = np.zeros_like(width)
    result[ok] = out.x
    loss = np.maximum(surplus, 0.0) @ supply - surplus @ out.x
    gap = np.abs(premium * (left - costs @ out.x)).max()
    return result, premium, float(max(abs(loss), gap))


def rounds(p, width, returns, unit, left, previous):
    # Alternativa sem leiloeiro que conheça todos os lances. Cada firma compara receita e custo.
    # Ao fim, a oferta excedente sofre o mesmo rateio por restrição de fatores.
    premium = previous.copy()
    steps = np.array([1.0, WORK / FLOW, WORK / FLOW])
    for i in range(p.rounds):
        gain = returns - (premium[:, None, None] * unit).sum(0)[..., None]
        wanted = np.where(gain > 1.0e-11, width, 0.0)
        demand = (unit * wanted.sum(2)).sum(axis=(1, 2))
        if i == p.rounds - 1:
            break
        gap = demand / np.maximum(left, 1.0e-9) - 1.0
        premium = np.maximum(0.0, premium + 0.15 / (1.0 + i * 0.16) * steps * np.clip(gap, -0.4, 0.4))
    factor = min(1.0, np.min(left / np.maximum(demand, 1.0e-12)))
    actual = factor * wanted
    loss = np.maximum(0.0, -gain) * actual
    return actual, premium, float(loss.sum())


def dispatch(p, sig, work, mat, royalty, cap, basic, available, error, previous):
    b = base()
    if np.min(available) <= 0 or np.min(cap) < 0 or not np.isfinite(available).all():
        raise ValueError("Disponibilidade inválida.")
    res = np.concatenate((work[None, :, :], mat))
    if p.coordination == "plano":
        q, premium, err, asked = plan(p, sig, res, cap, basic, available, error)
        zeros = np.zeros_like(q)
        wage, lease, interest, margin = zeros, zeros, zeros, zeros
    else:
        floor = delivery_floor(p, sig, basic, cap)
        needed = (res * floor).sum(axis=(1, 2))
        floor *= min(1.0, np.min(available / np.maximum(needed, 1.0e-12)))
        left = np.maximum(0.0, available - (res * floor).sum(axis=(1, 2)))
        width, value = bids(p, sig, np.maximum(0.0, cap - floor), basic, error)
        # O uso de capacidade alugada e o crédito durante o prazo geram rendimentos de propriedade.
        gross = p.wage * work + p.lease * b.work + royalty
        finance = gross * CREDIT_RATE * b.lag / 30.0
        returns = value - (gross + finance)[..., None]
        if p.coordination == "leilao":
            accepted, premium, err = clear_auction(width, returns, res, left)
        else:
            accepted, premium, err = rounds(p, width, returns, res, left, previous)
        q = floor + accepted.sum(axis=2)
        wage = (p.wage + premium[0]) * work * q
        lease = q * (p.lease * b.work + premium[1] * mat[0] + premium[2] * mat[1])
        interest = finance * q
        gains = value - (gross + finance + (premium[:, None, None] * res).sum(0))[..., None]
        margin = (accepted * gains).sum(axis=2) / np.maximum(q * b.work, 1.0e-12)
        asked = float((work * (floor + np.where(gains > 1.0e-11, width, 0.0).sum(2))).sum())
    used = (res * q).sum(axis=(1, 2))
    check = max(err, float((used - available).max()), float((q - cap).max()), float(-q.min()))
    if check > 1.0e-5 or not np.isfinite(used).all():
        raise ArithmeticError(f"Seleção industrial inviável {check}")
    return Decision(q, used, wage, lease, interest, premium, check, asked, margin)
