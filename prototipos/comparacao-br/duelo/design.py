"""Mundo exógeno e tratamentos. Decisores só recebem o presente e o histórico."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from convbr.brazil import Base
from convbr.scenarios import Spec, SHOCK_DAY, END_LOSS, environment

MONTH = 30
N_FIRMS = 3
N_GROUPS = 5
FOOD = ("01922", "10911", "10912", "10913", "10914", "10915", "10916", "10934", "10935", "01924", "02802")
HARVEST = ("01922", "01924", "01911", "01912", "01916", "01917", "01919", "10934", "10935")
CASES = {
    "steady": "Sem choque estrutural",
    "supply_cut": "Interrupção logística",
    "harvest": "Quebra de safra",
    "demand_shift": "Mudança de preferências",
    "innovation": "Nova técnica sob escassez",
    "combined": "Choques combinados",
    "forecast": "Erro de previsão",
    "repeated": "Interrupções repetidas",
}
SYSTEMS = {
    "cibcom": "Cibcom",
    "contract": "Mercado com piso",
    "private": "Mercado sem piso",
    "hybrid": "Rede híbrida",
}
GROUPS = np.arange(1, N_GROUPS + 1)
SHARES = np.array([0.6, 0.8, 1.0, 1.2, 1.4]) / N_GROUPS


@lru_cache(maxsize=1)
def base():
    return Base.load()


@dataclass(frozen=True)
class Config:
    case: str = "combined"
    seed: int = 101
    horizon: int = 900
    noise: float = 0.05
    meal: float = 0.80
    need: float = 0.80
    delivery: float = 0.70
    lag_scale: float = 1.0
    reserve: float = 10.0
    investment: float = 0.025
    installed: float = 1.15
    heterogeneous: bool = True
    bid_limit: float = 8.0

    def __post_init__(self):
        if self.case not in CASES or self.horizon < 240 or self.horizon % MONTH or self.seed < 0:
            raise ValueError("Cenário, horizonte ou semente inválidos")
        if not (
            0 <= self.noise <= 0.5
            and 0 <= self.meal <= 0.95
            and 0 < self.need <= 0.95
            and 0 < self.delivery <= 1
            and self.lag_scale in (0, 1, 2)
            and 0 <= self.reserve <= 50
            and 0 <= self.investment <= 0.05
            and 1.0 <= self.installed <= 1.5
            and self.bid_limit in (0.0, 4.0, 8.0, 16.0)
        ):
            raise ValueError("Parâmetro fora da faixa do experimento")


@dataclass(frozen=True)
class Policy:
    kind: str
    review: int = 30
    window: int = 30
    gain: float = 0.5
    price_gain: float = 0.20
    inventory: float = 0.0
    incomes: str = "matched"
    protect: bool | None = None
    label: str = ""
    spot: bool = False
    protect_stock: bool = False

    @property
    def key(self):
        return self.label or self.kind

    @property
    def has_floor(self):
        return self.kind != "private" if self.protect is None else self.protect

    @property
    def market(self):
        return self.kind != "cibcom"

    def __post_init__(self):
        if self.kind not in SYSTEMS or self.review not in (30, 60, 90, 180) or not 1 <= self.window <= 180:
            raise ValueError("Tratamento inválido")
        if not (0 < self.gain <= 1 and 0 < self.price_gain <= 0.5 and 0 <= self.inventory <= 0.5):
            raise ValueError("Ganho fora da faixa")
        if self.incomes not in ("matched", "cash", "equal"):
            raise ValueError("Distribuição desconhecida")
        if not self.market and self.incomes == "cash":
            raise ValueError("Renda de propriedade não se aplica ao plano")


@dataclass(frozen=True)
class Shock:
    ore: float
    water: float
    caps: np.ndarray
    alt: bool
    level: np.ndarray
    yield_: np.ndarray
    release_left: int
    refill_left: int
    error: float


def shock(cfg, day):
    b = base()
    name = {"harvest": "steady", "repeated": "supply_cut", "forecast": "combined"}.get(cfg.case, cfg.case)
    s = Spec(scenario=name, delivery_share=cfg.delivery)
    e = environment(b, s, day)
    caps = e.caps.copy()
    delivery = e.loss_factor.copy()
    if cfg.case == "harvest" and SHOCK_DAY <= day < SHOCK_DAY + 180:
        caps[np.isin(b.codes, HARVEST)] = 0.55
    if (
        cfg.case == "repeated"
        and SHOCK_DAY <= day < SHOCK_DAY + 540
        and (day - SHOCK_DAY) % 180 < END_LOSS - SHOCK_DAY
    ):
        delivery[np.isin(b.codes, FOOD[:7])] = cfg.delivery
    return Shock(
        e.ore,
        e.water,
        caps,
        e.alternative,
        e.level,
        delivery,
        e.shortage_left,
        e.refill_left,
        2.0 if cfg.case == "forecast" and day >= SHOCK_DAY else 1.0,
    )


@dataclass(frozen=True)
class World:
    cfg: Config
    months: tuple
    tastes: np.ndarray
    minimum: np.ndarray
    lag: np.ndarray
    shares: np.ndarray


def world(cfg):
    b = base()
    months = tuple(shock(cfg, d) for d in range(0, cfg.horizon, MONTH))
    rng = np.random.default_rng(cfg.seed)
    noise = rng.lognormal(-0.5 * cfg.noise**2, cfg.noise, size=(cfg.horizon, b.n))
    level = np.repeat([x.level for x in months], MONTH, axis=0)
    tastes = level * noise
    minimum = np.isin(b.codes, FOOD) * cfg.need
    lag = (b.lag * cfg.lag_scale).astype(int)
    shares = SHARES.copy() if cfg.heterogeneous else np.full(5, 0.2)
    for a in (tastes, minimum, lag, shares):
        a.flags.writeable = False
    for m in months:
        for a in (m.caps, m.level, m.yield_):
            a.flags.writeable = False
    return World(cfg, months, tastes, minimum, lag, shares)


def pair_stamp(w):
    """Assinatura dos insumos externos e sorteios, excluídas decisões endógenas."""
    import hashlib

    h = hashlib.sha256(str(w.cfg).encode())
    for arr in (w.tastes, w.minimum, w.lag, w.shares):
        h.update(arr.tobytes())
    for e in w.months:
        h.update(e.caps.tobytes())
        h.update(e.yield_.tobytes())
        h.update(str((e.ore, e.water, e.alt, e.release_left, e.refill_left, e.error)).encode())
    return h.hexdigest()[:20]
