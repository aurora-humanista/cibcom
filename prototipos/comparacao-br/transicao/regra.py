"""Parcela igual sobre a nova dotação livre. O mínimo em espécie fica separado."""

from dataclasses import dataclass
import math
import numpy as np


def split(shares, fraction):
    """Separar uma fração por igual, mantendo o total e sem mover vales já emitidos."""
    s = np.asarray(shares, dtype=float)
    a = np.asarray(fraction, dtype=float)
    if (
        s.ndim != 1
        or not s.size
        or (s < 0).any()
        or not math.isclose(s.sum(), 1.0, rel_tol=0.0, abs_tol=1.0e-10)
    ):
        raise ValueError("As parcelas de partida devem ser não negativas e somar um.")
    if not np.all((a >= 0) & (a <= 1)):
        raise ValueError("Fração da dotação fora do intervalo.")
    return s + a[..., None] * (1.0 / s.size - s)


def index_gap(access, work):
    """Parte de uma cesta fixa ausente na abertura da loja, a pesos de trabalho."""
    w = np.asarray(work, dtype=float)
    x = np.asarray(access, dtype=float)
    if w.ndim != 1 or not w.size or x.shape[-1:] != w.shape or not np.isfinite(w).all() or np.min(w) <= 0:
        raise ValueError("Pesos de referência inválidos.")
    if not np.isfinite(x).all() or np.min(x) < -1.0e-8:
        raise ValueError("Oferta inválida.")
    return np.clip(1.0 - np.minimum(x, 1.0) @ w / w.sum(), 0.0, 1.0)


@dataclass(frozen=True)
class Rule:
    """Limites e prazos deliberados antes da implantação."""

    initial: float = 0.0
    slope: float = 0.0
    cap: float = 0.20
    hold: int = 240
    fade: int = 120

    def __post_init__(self):
        if not 0 <= self.initial <= self.cap <= 1 or not math.isfinite(self.slope) or self.slope < 0.0:
            raise ValueError("Parâmetro de proteção inválido.")
        if not all(type(v) is int and v >= 0 for v in (self.hold, self.fade)):
            raise ValueError("Prazo deve conter dias inteiros não negativos.")

    def weight(self, elapsed, gap):
        t = np.asarray(elapsed)
        if t.dtype.kind not in "iu":
            raise ValueError("O prazo deve ser informado em dias inteiros.")
        t = t.astype(np.int64, copy=False)
        x = np.asarray(gap, dtype=float)
        if not np.all((x >= 0.0) & (x <= 1.0)):
            raise ValueError("A lacuna de oferta deve estar entre zero e um.")
        envelope = (
            (t >= 0) * np.clip((self.hold + self.fade - t) / self.fade, 0.0, 1.0)
            if self.fade
            else (t >= 0) & (t < self.hold)
        )
        return envelope * np.minimum(self.cap, self.initial + self.slope * x)


# Parâmetros fixados no desenvolvimento. Ambas as datas contam a partir da troca.
PROTECTION = Rule(initial=0.10, slope=2.0, cap=0.20, hold=240, fade=120)
