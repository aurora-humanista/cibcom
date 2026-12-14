"""Fornecedores tomadores de preços. Leilão simultâneo de fatores com lances locais.

O livro de ofertas vê lances e coeficientes. Não vê utilidades, os choques de amanhã
ou o placar de atendimento. A cada bloco aceito corresponde uma técnica realizável.
"""

from dataclasses import dataclass
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, hstack
from convbr.planner import Infeasible
from .design import base, MONTH, N_FIRMS

RESERVATION_WAGE = 0.75
CREDIT_RATE = 0.003  # custo por mês de financiamento da produção em trânsito
KNOTS = np.array([0.35, 0.62, 0.82, 0.92, 0.975, 1.0, 1.025, 1.08, 1.18, 1.38])


@dataclass(frozen=True)
class Dispatch:
    quantities: np.ndarray  # fornecedor x produto
    activities: np.ndarray  # produção por técnica
    material: np.ndarray
    labour: float
    unit_cost: np.ndarray
    wage: float
    rents: np.ndarray
    auction_error: float = 0.0

    @property
    def output(self):
        return self.quantities.sum(0)


def firm_forecasts(
    signal, capacities, previous, lag, gain, error, hybrid, transit, basic, speed=None, *, common=None
):
    """Previsões concorrentes. Nenhum fornecedor escolhe quanto será feito em outro setor."""
    b = base()
    share = capacities / capacities.sum(0)
    quotes = b.work[None, :] / (1 + CREDIT_RATE * lag[None, :] / MONTH)
    slope = np.array([0.9, 1.0, 1.1])[:, None] * b.epsilon * error
    if common is not None:
        # Mesmo pedido de referência para os dois regimes. Cada firma continua
        # responsável por seu lance, com o custo de crédito e inclinação próprios.
        return share * common, quotes, slope, share * basic
    # Em cada atividade há um fornecedor mais cauteloso e um mais rápido.
    # Cada qual usa registros locais dos mesmos intervalos que alimentam a revisão do plano.
    adjust = np.minimum(1.0, gain * np.array([0.70, 1.0, 1.30]))[:, None]
    if speed is not None:
        adjust = adjust * speed
    exposure = signal.exposed
    # Não extrapolar o período sem observação como se a procura fosse zero.
    observed = exposure * signal.requests + (1 - exposure) * previous
    stock_gap = (b.safety - signal.stock) / np.maximum(lag, MONTH)
    local = observed + np.array([0.4, 0.8, 1.2])[:, None] * stock_gap
    if hybrid:
        # Registro de entregas futuras já contratadas, não de vendas futuras.
        deviation = (observed * lag - transit) / np.maximum(lag + MONTH, 1)
        local = local + deviation
    # O preço das retiradas livres sinaliza só a procura acima da encomenda pública.
    # Reconstituir a quantidade ao preço-base usando o par preço e quantidade observado.
    # Se a loja não observou a procura livre, não inferir nada do último preço.
    response = (np.where(exposure > 0, signal.price / b.work, 1.0)) ** slope
    equivalent = basic + np.maximum(observed - basic, 0.0) * response + (local - observed)
    target = np.maximum(0.01, previous + adjust * (equivalent - previous))
    return share * target, quotes, slope, share * basic


def auction(tech, limits, caps, floor, forecasts, quotes, elasticity, basic, *, hour_value=RESERVATION_WAGE):
    """Liquidação competitiva, inclusive preço de escassez e certificado de otimalidade."""
    b = base()
    if caps.shape != (N_FIRMS, b.n) or np.any(caps <= 0) or np.any(floor > caps.sum(0) + 1e-8):
        raise Infeasible("Contratos acima da capacidade física")
    committed = caps * (floor / caps.sum(0))
    # Venda adicional esperada por blocos. O risco de não vender reduz o lance marginal.
    predicted = np.maximum(1e-6, forecasts - basic)
    grid = np.clip(basic[..., None] + predicted[..., None] * KNOTS, committed[..., None], caps[..., None])
    grid = np.concatenate([committed[..., None], grid, caps[..., None]], axis=2)
    width = np.diff(grid, axis=2)
    firm, good, tier = np.nonzero(width > 1e-11)
    room = width[firm, good, tier]
    midpoint = grid[firm, good, tier] + room / 2
    price = np.broadcast_to(quotes, caps.shape)[firm, good]
    ratio = (midpoint - basic[firm, good]) / predicted[firm, good]
    value = price * np.clip(np.maximum(1e-8, ratio) ** (-1 / elasticity[firm, good]), 0.05, 6.0)
    # y = técnicas. z = blocos de cada produtor. make @ y = contratos + soma z.
    n, k = tech.goods.size, len(room)
    link = coo_matrix((-np.ones(k), (good, np.arange(k))), shape=(b.n, k))
    eq = hstack([tech.make, link], format="csc")
    factors = np.vstack([tech.work, tech.inputs])
    upper = hstack([factors, csr_matrix((3, k))], format="csc")
    bounds = np.column_stack([np.zeros(n + k), np.r_[np.full(n, np.inf), room]])
    objective = np.r_[hour_value * tech.work, -value]
    result = linprog(
        objective,
        A_ub=upper,
        b_ub=np.r_[limits.work, limits.materials],
        A_eq=eq,
        b_eq=floor,
        bounds=bounds,
        method="highs",
    )
    if not result.success:
        if result.status == 2:
            raise Infeasible(result.message)
        raise RuntimeError(result.message)
    activity = result.x[:n]
    accepted = result.x[n:]
    q = committed.copy()
    np.add.at(q, (firm, good), accepted)
    premium = -result.ineqlin.marginals
    wage = hour_value + premium[0]
    rent = premium[1:]
    all_cost = wage * tech.work + rent @ tech.inputs
    cost = tech.cheapest(all_cost)
    # À cotação dos fatores, bloco não aceito não oferece margem positiva.
    # Blocos compulsórios são contratos e ficam fora desta condição.
    potential = np.maximum(0, value - cost[good]) @ room
    realized = (value - cost[good]) @ accepted
    dual_gap = abs(potential - realized)
    used = factors @ activity
    market_error = max(
        dual_gap,
        abs(all_cost @ activity - cost @ q.sum(0)),
        np.max(abs(premium * (np.r_[limits.work, limits.materials] - used))),
        np.max(q - caps),
    )
    if not np.isfinite(market_error) or market_error > 1e-5:
        raise ArithmeticError(f"Leilão sem liquidação competitiva: {market_error}")
    return Dispatch(q, activity, used[1:], used[0], cost, wage, rent, float(market_error))
