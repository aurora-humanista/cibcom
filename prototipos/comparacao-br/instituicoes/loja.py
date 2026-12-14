"""Balcão comum. As compras são limitadas pelo saldo e pela mercadoria presente."""

from dataclasses import dataclass
import numpy as np

from convbr.brazil import WORK
from convbr.shop import Inventory
from convbr.scenarios import groups
from duelo.design import base
from duelo.retail import free_offer, reserve_target
from .config import POP, targets
from .sinais import Evidence


def split_orders(want, available, price, alternatives):
    demand = want.sum(0)
    first = want * np.minimum(1.0, available / np.maximum(demand, 1.0e-16))
    missing = np.maximum(0.0, want - first)
    left = np.maximum(0.0, available - first.sum(0))
    switched = 0.0
    for g in alternatives:
        money = 0.5 * (missing[:, g] @ price[g])
        total = money.sum()
        if total < 1.0e-12:
            continue
        amount = min(total, left[g] @ price[g])
        if amount > 0:
            first[:, g] += money[:, None] / total * left[g] * (amount / (left[g] @ price[g]))
            switched += amount
    return first, missing, switched


@dataclass
class Trade:
    notice: Evidence
    paid: np.ndarray
    sales: np.ndarray
    public: float
    release: np.ndarray
    spoiled: np.ndarray
    received: np.ndarray
    coverage: np.ndarray
    volume: np.ndarray
    food: np.ndarray
    deficit: float
    search: float
    missed: float
    refusal: float
    held: float
    error: float


class Shop:
    def __init__(self, basic, p, mix):
        self.b = base()
        b = self.b
        self.p = p
        self.basic = basic
        self.food = basic > 0
        self.mix = mix
        self.post = b.work.copy()
        self.groups = groups(b.codes)
        self.inv = Inventory(np.tile(b.safety / 3, 3), np.tile(b.shelf, 3))
        self.reserve = reserve_target(basic, b.lag, b.shelf, p.risk)
        self.ceiling = np.tile(self.reserve / 3, 3)
        self.scale = np.maximum(b.safety, 1.0)

    @property
    def stock(self):
        return self.inv.stock.reshape(3, -1)

    def target(self, channel):
        if not self.p.adaptive:
            return self.ceiling
        release = np.minimum(0.5, np.maximum(0.0, 5 * channel.gap))
        return self.ceiling * np.tile(1 - release, 3)

    def trade(self, tastes, due, arrived, budget, channel):
        b = self.b
        price = self.post
        stock = self.stock + arrived
        total = stock.sum(0)
        share = stock / np.maximum(total, 1.0e-15)
        # A loja separa o piso. Com compra voluntária, a firma compara a oferta
        # pública à expectativa de venda privada pelos próprios sinais recebidos.
        can = np.minimum(total, self.basic)
        proc = share * can
        if self.p.procurement == "voluntaria":
            extra = np.maximum(channel.want - self.basic / 3, 0.0)
            alternative = np.where(channel.level > b.work + 1e-9, extra, 0.0)
            proc = np.minimum(proc, np.maximum(0.0, stock - alternative))
        basic = proc.sum(0)
        refusal = np.maximum(can - basic, 0.0) @ b.work
        balance = np.maximum(0.0, stock - proc)
        if self.p.risk:
            # Estoque por fornecedor. Limitar o que é retido pela idade e pelo consumo antes de vencer.
            candidate = free_offer(self.inv, arrived.ravel(), proc.ravel(), self.target(channel)).reshape(
                3, -1
            )
            # Se faltou parte do mínimo, esse alimento não pode ser retido para amanhã.
            offers = np.where(basic + 1e-9 < self.basic, balance, candidate)
        else:
            offers = balance
        held = ((balance - offers).sum(0)) @ b.work
        room = offers.sum(0)
        # Primeiro pedido por grupo, antes de ver o rateio. O saldo ainda não usado fica na conta.
        relative = price / b.work
        desire = self.mix * (tastes * (1.0 - basic) * relative ** (-b.epsilon))
        ordered = desire * (budget / (desire @ price))[:, None]
        carts, missing, _ = split_orders(ordered, room, price, self.groups)
        sold = carts.sum(0)
        paid = carts @ price
        free = offers * (sold / np.maximum(room, 1.0e-15))
        release = free + proc
        sales = proc * b.work + free * price
        public = basic @ b.work
        loss = self.inv.close(arrived.ravel(), release.ravel()).reshape(3, -1)
        # A procura pessoal, inclusive as compras privadas que cobrem um mínimo não contratado.
        received = carts + POP[:, None] * basic
        actual = received / POP[:, None]
        score = np.minimum(actual, targets(tastes, self.basic, self.mix))
        coverage = 100.0 * (score @ b.work) / WORK
        volume = 100.0 * (actual @ b.work) / WORK
        food = 100.0 * (score[:, self.food] @ b.work[self.food]) / WORK
        deficit = 100.0 * np.maximum(0.0, 1.0 - actual[0, self.food] / self.basic[self.food]).mean()
        missed = missing.sum(0)
        # Preço de balcão (em VT no plano). Sobe com faltas e cai com sobra de estoque.
        # O histórico do dia não contém preferências futuras nem o indicador usado pelo avaliador.
        excess = ordered.sum(0) + basic - arrived.sum(0)
        openstock = self.stock.sum(0)
        pressure = 0.5 * excess + 0.5 * (b.safety - openstock) / self.scale
        self.post = b.work * np.clip(
            relative * np.exp(self.p.speed * np.clip(pressure, -1.0, 1.0) - 0.002 * np.log(relative)),
            0.25,
            3.0,
        )
        # Pedidos não atendidos só são conhecidos na proporção em que foram registrados.
        # O compromisso público é conhecido pelas três unidades. Uma reposição privada do piso
        # já recebido pelo consumidor não deve duplicar a previsão desse piso.
        above = np.maximum(0.0, sold + missed * self.p.report - np.maximum(0.0, self.basic - basic))
        if self.p.channel == "rede":
            registered = np.broadcast_to((self.basic + above) / 3.0, stock.shape)
        else:
            # A firma só tem registros das próprias vendas e tentativas em sua loja.
            registered = self.basic / 3 + np.maximum(
                0.0, free + (missed * self.p.report) / 3 - np.maximum(0.0, self.basic - basic) / 3
            )
        notice = Evidence(
            self.post, registered, release, self.stock, arrived, due, missing[0] * self.p.report / POP[0]
        )
        error = max(
            abs(paid.sum() + public - sales.sum()),
            float(np.max(np.abs(stock - release - loss - self.stock))),
            float(np.max(np.abs(release.sum(0) - received.sum(0)))),
            float((paid - budget).max()),
            float(-received.min()),
            float(coverage.max() - 100.0),
            float(-held),
        )
        if error > 1e-6 or not np.isfinite(error):
            raise ArithmeticError(f"Falha no balanço da loja {error}")
        # Conversão ilustrativa de esforço de busca. O volume bruto de pedidos frustrados fica disponível.
        missing_hours = missed @ b.work
        return Trade(
            notice,
            paid,
            sales,
            public,
            release,
            loss,
            received,
            coverage,
            volume,
            food,
            float(deficit),
            0.04 * missing_hours,
            missing_hours,
            refusal,
            held,
            error,
        )
