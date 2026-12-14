"""Regras anunciadas antes da trajetória. Quem decide não recebe os sorteios futuros."""

from dataclasses import dataclass, replace
from functools import lru_cache
import math
import numpy as np

from duelo.design import base, FOOD
from convbr.brazil import WORK

POP = np.array([0.20, 0.20, 0.20, 0.20, 0.19, 0.01])
WAGE = np.array([0.12, 0.16, 0.20, 0.24, 0.28, 0.0])
CAPITAL = np.array([0.025, 0.05, 0.10, 0.225, 0.60, 0.0])
for arr in (POP, WAGE, CAPITAL):
    arr.flags.writeable = False


@dataclass(frozen=True)
class Policy:
    coordination: str = "plano"  # plano, leilao ou rodadas finitas de lances
    procurement: str = "contrato"
    channel: str = "rede"  # rede, local ou preco
    delay: int = 0
    review: int = 10
    access: str = "aberto"  # aberto, licenca ou segredo
    exclusivity: int = 180
    adoption: int = 30
    royalty: float = 0.025
    research: bool = True
    endogenous: bool = False
    trial_cost: float = 1.5
    adaptive: bool = False
    share: str = "vales"  # vales, renda ou comum (controle)
    public: float = 0.35  # fração social da verba adicional
    fade: bool = False
    passive: float = 0.60  # fração do rendimento de propriedade paga à conta sem salário
    buy: float = 0.0  # participação negociável do excedente de depósitos
    lease: float = 0.10  # aluguel de capacidade por unidade produzida em horas de referência
    wage: float = 0.68
    payout: float = 0.40
    save: float = 0.35
    risk: float = 0.15
    fee: float = 0.006  # trabalho administrativo, proporção da dotação de horas
    equity: float = 0.0
    learning: float = 0.5
    report: float = 0.75  # fração dos pedidos frustrados registrados na rede
    bias: float = 0.0
    speed: float = 0.001
    rounds: int = 8

    def __post_init__(self):
        for name, options in {
            "coordination": ("plano", "leilao", "rodadas"),
            "procurement": ("contrato", "voluntaria"),
            "channel": ("rede", "local", "preco"),
            "access": ("aberto", "licenca", "segredo"),
            "share": ("vales", "renda", "comum"),
        }.items():
            if getattr(self, name) not in options:
                raise ValueError("Configuração inválida em " + name)
        if self.coordination == "plano" and self.procurement != "contrato":
            raise ValueError("O plano experimental assume o fornecimento básico.")
        if (self.coordination == "plano" and self.share == "renda") or (
            self.coordination != "plano" and self.share == "vales"
        ):
            raise ValueError("Conta de pagamento incompatível com o arranjo.")
        if any(type(getattr(self, k)) is not bool for k in ("research", "endogenous", "fade", "adaptive")):
            raise ValueError("Indicador lógico inválido.")
        for k, lo, hi in (
            ("delay", 0, 180),
            ("review", 1, 30),
            ("exclusivity", 0, 3600),
            ("adoption", 1, 360),
            ("rounds", 1, 50),
        ):
            x = getattr(self, k)
            if type(x) is not int or not lo <= x <= hi:
                raise ValueError("Calendário inválido em " + k)
        if 30 % self.review:
            raise ValueError("A revisão deve dividir o mês de 30 dias.")
        for k, lo, hi in (
            ("fee", 0, 0.15),
            ("trial_cost", 0.1, 10.0),
            ("learning", 0.01, 1),
            ("passive", 0, 1),
            ("payout", 0, 1),
            ("public", 0, 1),
            ("risk", 0, 1),
            ("save", 0, 1),
            ("buy", 0, 1),
            ("lease", 0, 0.6),
            ("wage", 0.25, 1.5),
            ("equity", 0, 2),
            ("report", 0, 1),
            ("royalty", 0, 0.5),
            ("bias", -0.8, 1),
            ("speed", 0.001, 0.1),
        ):
            x = getattr(self, k)
            if not math.isfinite(x) or not lo <= x <= hi:
                raise ValueError("Parâmetro fora da faixa em " + k)


def policies():
    plan = Policy()
    protected = Policy(coordination="leilao", share="renda", access="licenca", channel="local", delay=5)
    market = replace(protected, coordination="rodadas", procurement="voluntaria", risk=0.0)
    return dict(
        cibcom=plan,
        leilao=protected,
        firmas=market,
        precos=replace(market, channel="preco", delay=15, access="segredo"),
        precos_piso=replace(protected, channel="preco", delay=15, access="segredo"),
        hibrido=replace(protected, access="aberto", channel="rede", delay=0),
    )


def rate(t, p):
    if not p.fade:
        return p.public
    return p.public * min(1.0, max(0.0, (360 - t) / 120))


def combine(x):
    """Agrega indicadores por pessoa. Os dois últimos grupos compõem o quinto superior."""
    a = np.asarray(x)
    return np.concatenate((a[:4], (0.95 * a[4] + 0.05 * a[5])[None, ...]), axis=0)


# POF 2017–2018, tabela 7. Quilogramas por pessoa e ano. Aproximação por família de bens.
POF = {
    "carnes": (("10911", "10912", "10913"), (15.087, 18.653, 20.246, 22.397, 26.302)),
    "pescados": (("02802", "10914"), (3.286, 3.258, 2.460, 2.267, 2.835)),
    "laticinios": (("01922", "10915", "10916"), (19.267, 26.820, 30.914, 34.017, 47.466)),
    "cereais": (("01911",), (30.646, 30.371, 29.594, 25.169, 23.851)),
}


@lru_cache
def weights(profile):
    b = base()
    x = np.ones((6, b.n))
    if profile == "alimentos":
        x += 0.4 * np.array([1, 0.5, 0, -0.5, -1, -1])[:, None] * np.where(np.isin(b.codes, FOOD), 1, -1)
    elif profile == "pof":
        # Composição relativa, sem traduzir o nível comprado em uma necessidade menor.
        m = np.asarray([kg for _, kg in POF.values()]).T
        mix = m / m.sum(axis=1, keepdims=True)
        mix = mix / mix.mean(axis=0, keepdims=True)
        for j, (codes, _) in enumerate(POF.values()):
            x[:, np.isin(b.codes, codes)] = mix[[0, 1, 2, 3, 4, 4], j, None]
    elif profile != "comum":
        raise ValueError("Perfil de consumo inexistente.")
    x.flags.writeable = False
    return x


def targets(tastes, minimum, mix):
    """Usar só na avaliação. Nem o planejador nem a firma recebem esta matriz."""
    work = base().work
    extra = mix * tastes * (1 - minimum)
    return minimum + extra * ((WORK - work @ minimum) / (extra @ work))[:, None]
