"""Projeção baseada em pedidos observáveis, saldo da loja e lotes em trânsito."""

from duelo.design import MONTH, base
from convbr.brazil import WORK
import numpy as np


def balance(signal, previous, pending, basic, lag, error, gain):
    """Atualiza o fluxo diário pelo desvio de estoque ao longo da reposição."""
    b = base()
    if not signal.exposed.any():
        return previous.copy()
    ratio = np.where(signal.exposed > 0, signal.price / b.work, 1.0)
    free = np.maximum(0.0, signal.requests - basic) * ratio ** (b.epsilon * error)
    latent = signal.exposed * free + (1.0 - signal.exposed) * np.maximum(0.0, previous - basic)
    budget = WORK - b.work @ basic
    scale = b.work @ latent
    if scale <= 1.0e-10:
        return previous.copy()
    q = basic + latent * (budget / scale)
    adjust = (b.safety + lag * q - signal.stock - pending) / (lag + MONTH)
    result = np.maximum(basic, previous + gain * (q + adjust - previous))
    if not np.isfinite(result).all():
        raise ArithmeticError("Previsão inválida")
    return result
