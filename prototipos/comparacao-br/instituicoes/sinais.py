"""Atraso de comunicação e previsão observável, separados dos prazos de fabricação."""

from dataclasses import dataclass
import numpy as np
from duelo.design import base


@dataclass(frozen=True)
class Quote:
    price: np.ndarray


@dataclass(frozen=True)
class Evidence(Quote):
    registered: np.ndarray
    sold: np.ndarray
    stock: np.ndarray
    arrived: np.ndarray
    due: np.ndarray
    gap: np.ndarray


@dataclass(frozen=True)
class Forecast:
    target: np.ndarray
    price: np.ndarray
    delivery: np.ndarray
    gap: np.ndarray
    known_through: int


class Channel:
    """Uma linha por fornecedor. Só a rede consolida os pedidos das três lojas."""

    def __init__(self, p, basic):
        self.p = p
        self.b = base()
        self.basic = basic.copy()
        self.want = np.full((3, self.b.n), 1 / 3)
        self.level = self.b.work.copy()
        self.onhand = self.want * self.b.safety
        self.delivery = np.ones_like(self.want)
        self.gap = np.zeros_like(basic)
        self.pending = {}
        self.last = self.sent = -1
        self.beta = 0.18

    def send(self, t, e):
        if t != self.sent + 1:
            raise ValueError("Mensagem fora do calendário.")
        self.sent = t
        p = self.p
        # Remover os campos antes do trânsito. Até em memória o canal de preço só contém a cotação.
        if p.channel == "preco":
            msg = Quote(e.price.copy())
        elif p.channel == "local":
            msg = Evidence(
                e.price.copy(),
                e.registered.copy(),
                e.sold.copy(),
                e.stock.copy(),
                e.arrived.copy(),
                e.due.copy(),
                np.zeros_like(e.gap),
            )
        else:
            msg = Evidence(
                e.price.copy(),
                *(a.mean(axis=0, keepdims=True) for a in (e.registered, e.sold, e.stock, e.arrived, e.due)),
                e.gap.copy(),
            )
        self.pending[t] = msg
        source = t - p.delay
        if source < 0:
            return
        rec = self.pending.pop(source)
        self.last = source
        self.level += self.beta * (rec.price - self.level)
        if type(rec) is Quote:
            # Resposta à variação de preço em relação ao referencial inicial, sem observar volumes.
            observed = (
                self.basic + (1 - self.basic) * np.clip(rec.price / self.b.work, 0.3, 3.0) ** self.b.epsilon
            ) / 3
        else:
            observed = rec.registered * (1 + p.bias)
            self.onhand[:] = rec.stock
            ratio = np.divide(rec.arrived, rec.due, out=np.ones_like(rec.due), where=rec.due > 1.0e-9)
            self.delivery += np.where(rec.due > 1.0e-9, 0.45 * (ratio - self.delivery), 0.0)
            self.gap += self.beta * (rec.gap - self.gap)
        self.want += self.beta * (observed - self.want)

    def forecast(self, previous, pending, lag, error):
        p = self.p
        floor = self.basic / 3
        if self.last < 0:
            return Forecast(previous.copy(), self.level.copy(), self.delivery.copy(), self.gap.copy(), -1)
        q = self.want
        rate = np.clip(self.level / self.b.work, 0.25, 3.0)
        if p.channel != "preco":
            # Leitura da quantidade a custo de referência. Uma percepção errada também pode ser compartilhada.
            q = floor + np.maximum(self.want - floor, 0.0) * rate ** (self.b.epsilon * error)
            stock = self.b.safety / 3 - self.onhand
        else:
            stock = 0.0
        if p.channel == "rede":
            # Apenas encomendas já emitidas pela própria rede entram no saldo.
            pending = pending.mean(axis=0, keepdims=True)
            previous = previous.mean(axis=0, keepdims=True)
        # Corrigir pelo estoque em trânsito sem supor que o choque vai durar até a entrega.
        # A fila não se torna produção disponível na loja no instante da notícia.
        correction = (stock + lag * q - pending) / (lag + 30.0)
        intensity = 1 - (1 - p.learning) ** (p.review / 30.0)
        target = np.maximum(0.005, previous + intensity * (q + correction - previous))
        return Forecast(
            np.broadcast_to(target, self.want.shape).copy(),
            self.level.copy(),
            self.delivery.copy(),
            self.gap.copy(),
            self.last,
        )
