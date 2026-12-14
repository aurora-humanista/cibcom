"""Prazo de implantação. A regra usa apenas dias decorridos e prazos técnicos."""

from dataclasses import dataclass
import numpy as np
from duelo.design import MONTH


@dataclass(frozen=True)
class Phase:
    ramp: int = 0
    delay: int = 0
    rate: float = 0.0
    span: int = 120

    def __post_init__(self):
        if not all(type(k) is int and k >= 0 for k in (self.delay, self.ramp, self.span)):
            raise ValueError("Dias inválidos.")
        if not 0.0 <= self.rate <= 1.0 or (self.rate and not self.span):
            raise ValueError("Prioridade de prazo fora de faixa.")

    def fraction(self, elapsed):
        if elapsed < self.delay:
            return 0.0
        if not self.ramp:
            return 1.0
        return min(1.0, (1 + elapsed - self.delay) / self.ramp)

    def amend(self, elapsed, target, basic, lag):
        if not self.rate or elapsed >= self.span:
            return target
        spread = (lag - lag.min()) / MONTH
        weight = 1.0 - elapsed / self.span
        return basic + np.maximum(0.0, target - basic) * np.exp(-self.rate * spread * weight)
