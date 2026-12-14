"""Escolha descentralizada de preço e volume. O único objetivo é resultado monetário esperado."""

from dataclasses import dataclass
import numpy as np

# A grade tem sempre o último preço. Empates de receita favorecem mantê-lo.
MULTIPLIERS = np.array(
    [
        1.0,
        0.99,
        1.01,
        0.975,
        1.025,
        0.95,
        1.05,
        0.90,
        1.10,
        0.83,
        1.20,
        0.72,
        1.35,
        0.60,
        1.55,
        0.45,
        1.8,
        0.30,
        2.2,
        0.15,
        3.0,
    ]
)
TOL = 1e-11


def intention(ratio, elasticity, limit):
    """Mesma curva do comprador no balcão, antes de normalizar a verba."""
    if not limit:
        return ratio ** (-elasticity)
    return np.where(
        ratio > 3.0,
        3.0 ** (-elasticity) * np.maximum(0.0, limit - ratio) / (limit - 3.0),
        ratio ** (-elasticity),
    )


def shares(prices, eta):
    """Proporção dos pedidos que procura cada marca. Todos os preços são positivos."""
    w = (prices / prices.min(axis=0)) ** (-eta)
    return w / w.sum(axis=0)


@dataclass
class Bid:
    """Preço e quantidade máximos de uma proposta de compra por fornecedor."""

    price: np.ndarray
    units: np.ndarray


@dataclass
class Choice:
    price: np.ndarray
    quantity: np.ndarray
    public: np.ndarray
    extra_profit: np.ndarray
    gross_profit: np.ndarray
    best_zero: np.ndarray
    expected_free: np.ndarray


@dataclass
class Menu:
    price: np.ndarray
    demand: np.ndarray
    bid: Bid

    def choose(self, cost, cap, arrival, carry):
        """Máximo exato no menu de preços e contínuo na quantidade.

        A receita por preço tem duas faixas, correspondentes aos dois compradores.
        O mais remunerador tem prioridade. Lotes em estoque entram a custo já pago.
        O fabricante pode ofertar zero a ambos. Uma perda prevista afeta receita,
        enquanto o custo de fabricação incide sobre a quantidade toda na origem.
        """
        pay = self.bid.price
        order = self.bid.units
        retail_first = self.price > pay
        higher_price = np.maximum(self.price, pay)
        lower_price = np.minimum(self.price, pay)
        a = np.where(retail_first, self.demand, order)
        b = np.where(retail_first, order, self.demand)
        # A receita marginal cai de higher_price para lower_price e depois para zero.
        ceiling = np.where(arrival * higher_price > cost + TOL, a, 0.0) + np.where(
            arrival * lower_price > cost + TOL, b, 0.0
        )
        x = np.minimum(cap, np.maximum(0.0, ceiling - carry) / np.maximum(arrival, 1e-12))
        stock = carry + x * arrival
        high = np.minimum(stock, a)
        low = np.minimum(np.maximum(0.0, stock - high), b)
        net = higher_price * high + lower_price * low - cost * x
        old_top = np.minimum(carry, a)
        old_bottom = np.minimum(np.maximum(0.0, carry - old_top), b)
        old = higher_price * old_top + lower_price * old_bottom
        i = net.argmax(0)
        j = old.argmax(0)

        def select(matrix, index):
            return np.take_along_axis(matrix, index[None, ...], axis=0)[0]

        best = select(net, i)
        zero = select(old, j)
        trade = best > zero + TOL
        winner = np.where(trade, i, j)
        volume = np.where(trade, select(x, i), 0.0)
        new_sales = np.where(retail_first, low, high)
        old_sales = np.where(retail_first, old_bottom, old_top)
        public = np.where(trade, select(new_sales, i), select(old_sales, j))
        free = np.where(trade, select(high + low, i), select(old_top + old_bottom, j)) - public
        selected = np.where(trade, best, zero)
        if np.any((volume > 1e-9) & (selected <= zero)) or not np.all(np.isfinite(selected)):
            raise ArithmeticError("Uma encomenda não superou a alternativa de parar")
        return Choice(select(self.price, winner), volume, public, selected - zero, selected, zero, free)


def price_menu(current, reference, estimate, eps, eta, bid, limit, flexibility=1.0):
    """Desvio unilateral. Cada loja mantém as últimas cotações das concorrentes na sua previsão."""
    # O preço de referência é a unidade em que se estimou a demanda do consumidor.
    # Nenhuma meta de quantidade de consumo, de emprego ou de atendimento é recebida.
    quote = current[None, :, :] * MULTIPLIERS[:, None, None] ** flexibility
    if limit:
        quote = np.minimum(quote, reference * (limit - 1.0e-5))
    # Normalizar cada desvio pelo menor preço disponível evita perder o peso das
    # concorrentes quando uma loja barata concentra quase todos os pedidos.
    if len(current) < 2 or current.shape != estimate.shape:
        raise ValueError("É preciso haver preços e estimativas para cada concorrente")
    rivals = np.stack([np.delete(current, i, axis=0) for i in range(len(current))])
    low = rivals.min(1)
    weights = (rivals / low[:, None, :]) ** (-eta)
    other_weight = weights.sum(1)
    other_price = (rivals * weights).sum(1) / other_weight
    norm = np.minimum(quote, low)
    own = (quote / norm) ** (-eta)
    other = (low / norm) ** (-eta) * other_weight
    share = own / (own + other)
    index = quote * share + other_price * (1.0 - share)
    forecasts = estimate * intention(index / reference, eps, limit) * share
    return Menu(quote, forecasts, bid)


@dataclass
class Costs:
    wage: float
    rents: np.ndarray
    work: np.ndarray
    material: np.ndarray
    unit: np.ndarray
    alternative: np.ndarray


def technology(tech, factors):
    """Cada fornecedor escolhe a técnica mais barata às cotações disponíveis."""
    n = tech.n
    w = factors[0]
    r = factors[1:]
    values = w * tech.work + r @ tech.inputs
    index = np.arange(n)
    alt = tech.goods[n:]
    options = np.arange(n, len(values))
    if len(alt):
        take = values[options] < values[alt]
        index[alt[take]] = options[take]
    return Costs(w, r.copy(), tech.work[index], tech.inputs[:, index], values[index], index >= n)


def resources(quantity, costs):
    totals = quantity.sum(0)
    return np.r_[costs.work @ totals, costs.material @ totals]


def post(factors, asked, available, velocity, scale):
    """O fornecedor de cada fator atualiza sua própria cotação pelo excesso de pedidos."""
    gap = asked / available - 1.0
    return np.maximum([0.75, 0.0, 0.0], factors + scale * velocity * np.clip(gap, -0.40, 0.40))


@dataclass
class Transaction:
    plan: Choice
    costs: Costs
    factors: np.ndarray
    next_factors: np.ndarray
    use: np.ndarray
    asked: np.ndarray
    ratio: float
    full: Choice
    cost_financed: np.ndarray


def negotiate(menu, tech, initial, cap, arrival, carry, funds, finance, available, rounds, velocity, scale):
    """Rodadas finitas. Não há minimização do custo social ou maximização da cesta atendida."""
    factors = initial.copy()
    for turn in range(rounds):
        costs = technology(tech, factors)
        financed = costs.unit * finance
        limit = np.minimum(cap, funds / financed)
        first = menu.choose(financed, limit, arrival, carry)
        asked = resources(first.quantity, costs)
        updated = post(factors, asked, available, velocity, scale)
        if turn + 1 < rounds:
            factors = updated
    # Um fator escasso rateia pedidos. A firma pode desistir ou reduzir o lote.
    ratio = min(1.0, float(np.min(available / np.maximum(asked, 1.0e-12))))
    choice = first if ratio >= 1 - 1e-12 else menu.choose(financed, first.quantity * ratio, arrival, carry)
    use = resources(choice.quantity, costs)
    if np.any(use > available + 1e-6) or np.any(choice.quantity * financed > funds + 1e-6):
        raise ArithmeticError("Compra de fatores sem recursos")
    return Transaction(choice, costs, factors.copy(), updated, use, asked, ratio, first, financed)
