"""Protocolo determinístico, independente dos resultados. Os decisores só recebem a própria regra."""

from dataclasses import asdict, dataclass, replace
from itertools import product
from duelo.design import CASES
from .config import Policy, policies

CUTOFF = 90
PRINCIPAL = tuple(CASES)
FOCUS = ("supply_cut", "combined", "demand_shift", "innovation")
TWO = ("supply_cut", "combined")
METHODS = ("cibcom", "leilao", "firmas", "precos", "precos_piso", "hibrido")
LABELS = {
    "cibcom": "Cibcom",
    "leilao": "Mercado protegido",
    "firmas": "Firmas com venda pública voluntária",
    "precos": "Só preços · venda voluntária",
    "precos_piso": "Só preços · protegido",
    "hibrido": "Mercado em rede aberta",
    "base_c": "Verba comum · Cibcom",
    "base_l": "Verba comum · protegido",
    "base_h": "Verba comum · rede aberta",
    "base_f": "Verba comum · voluntário",
}


@dataclass(frozen=True)
class Arm:
    policy: Policy
    profile: str = "alimentos"


@dataclass(frozen=True)
class Block:
    code: str
    arms: dict[str, Arm]
    cases: tuple[str, ...]
    seeds: tuple[int, ...]
    limits: tuple[int, ...] = (CUTOFF,)
    days: int = 900

    @property
    def size(self):
        return len(self.arms) * len(self.cases) * len(self.seeds) * len(self.limits)


@dataclass(frozen=True)
class Task:
    code: str
    key: str
    arm: Arm
    seed: int
    limit: int
    cases: tuple
    days: int
    audit: bool


def dimensions():
    # 0 em cada posição reproduz o protegido com registros locais, atraso, e licença.
    options = (("local", "rede"), (5, 0), ("licenca", "aberto"))
    return {
        "m" + "".join(map(str, bits)): tuple(v[i] for i, v in zip(bits, options))
        for bits in product((0, 1), repeat=len(options))
    }


def blocks():
    p = policies()
    c, protected, f, h = (p[k] for k in ("cibcom", "leilao", "firmas", "hibrido"))

    def group(**kw):
        return {k: Arm(v) for k, v in kw.items()}

    def seeds(start, n):
        return tuple(range(start, start + n))

    main = group(
        **p,
        **{"base_" + key: replace(rule, share="comum") for key, rule in zip("clhf", (c, protected, h, f))},
    )
    ans = [Block("principal", main, PRINCIPAL, seeds(89201, 24), (85, 90, 95, 100))]
    # Fatorial completo, mais observações que separam preço, segredo e velocidade.
    mech = {
        key: Arm(replace(protected, channel=scope, delay=d, access=access))
        for key, (scope, d, access) in dimensions().items()
    }
    mech.update(
        group(
            l_preco0=replace(protected, channel="preco", delay=0),
            l_preco5=replace(protected, channel="preco"),
            l_preco15=replace(protected, channel="preco", delay=15),
            l_segredo=replace(protected, access="segredo"),
            l_livre_hoje=replace(protected, exclusivity=0),
            l_preco_segredo=p["precos_piso"],
            c=c,
            c_rede5=replace(c, delay=5),
            c_rede15=replace(c, delay=15),
            c_local=replace(c, channel="local"),
            c_licenca=replace(c, access="licenca"),
            c_segredo=replace(c, access="segredo"),
            c_preco=replace(c, channel="preco", delay=15),
            f=f,
            f_local0=replace(f, delay=0),
            f_rede0=replace(f, channel="rede", delay=0),
            f_aberto=replace(f, access="aberto"),
            f_segredo=replace(f, access="segredo"),
            f_preco=replace(f, channel="preco", delay=15),
            f_hibrido=replace(f, channel="rede", delay=0, access="aberto"),
        )
    )
    ans.append(Block("mecanismos", mech, FOCUS, seeds(89301, 16)))
    # Nenhuma parcela dos bens finais é fixada para a conta dos proprietários.
    owners = {}
    for prefix, rule in (("l", protected), ("f", f)):
        owns = {
            "base": {},
            "zero": {"passive": 0.0},
            "um": {"passive": 0.01},
            "quarto": {"passive": 0.25},
            "total": {"passive": 1.0},
            "sem_poupanca": {"save": 0.0},
            "poupa": {"save": 0.75},
            "retem": {"payout": 0.05},
            "distribui": {"payout": 1.0},
            "compra": {"buy": 0.8},
            "compra_quarto": {"passive": 0.25, "buy": 0.8},
            "compra_um": {"passive": 0.01, "buy": 0.8},
            "sem_parcela": {"public": 0.0},
            "renda_alta": {"passive": 1.0, "wage": 0.45, "lease": 0.30, "payout": 0.8, "public": 0.0},
            "igual": {"public": 1.0},
        }
        for key, var in owns.items():
            owners[prefix + "_" + key] = Arm(replace(rule, **var))
    ans.append(Block("propriedade", owners, ("steady", "combined"), seeds(89401, 16)))
    # Mesmos direitos adicionais por grupo, redistribuição e distribuição de preferências.
    dist = {}
    for prefix, rule in (("c", c), ("l", protected), ("h", h), ("f", f)):
        for key, public, fade in (
            ("zero", 0.0, False),
            ("quinze", 0.15, True),
            ("trinta", 0.35, True),
            ("fixa", 0.35, False),
            ("igual", 1.0, False),
        ):
            dist[prefix + "_" + key] = Arm(replace(rule, share="comum", public=public, fade=fade))
        for profile in ("comum", "pof", "alimentos"):
            dist[prefix + "_" + profile] = Arm(rule, profile)
        dist[prefix + "_igual_renda"] = Arm(replace(rule, public=1.0))
    ans.append(Block("direitos", dist, TWO, seeds(89501, 12)))
    # Perturbações em ambos os sentidos. O custo de registro e governança usa horas da própria dotação.
    sens = {}
    for prefix, rule in (("c", c), ("l", protected), ("h", h), ("f", f)):
        for key, var in {
            "base": {},
            "intermedio": {"speed": 0.003},
            "rapido": {"speed": 0.012},
            "muito_rapido": {"speed": 0.028},
            "barato": {"fee": 0.002},
            "caro": {"fee": 0.025},
            "alto": {"fee": 0.05},
            "subregistro": {"report": 0.2, "bias": -0.15},
            "exagero": {"bias": 0.20},
            "lento": {"review": 30},
            "suave": {"learning": 0.25},
            "reativo": {"learning": 0.8},
            "sem_pesquisa": {"research": False},
            "sem_reserva": {"risk": 0.0},
            "fila": {"adaptive": True, "equity": 0.3, "fee": 0.012},
        }.items():
            if prefix == "f" and key == "sem_reserva":
                continue
            sens[prefix + "_" + key] = Arm(replace(rule, **var))
    # Apenas a rede recebe a declaração voluntária de faltas do primeiro quinto.
    for key, rule in (("c", c), ("h", h)):
        sens[key + "_fila_custo"] = Arm(replace(rule, fee=0.012))
        sens[key + "_reserva"] = Arm(replace(rule, adaptive=True, fee=0.012))
        sens[key + "_sem_registro"] = Arm(replace(rule, report=0.0))
    ans.append(Block("custos", sens, TWO, seeds(89601, 10)))
    clock = {}
    for key, rule in (("c", c), ("l", protected), ("h", h), ("p", p["precos_piso"]), ("f", f)):
        for review in (1, 10, 30):
            clock[f"{key}_{review}"] = Arm(replace(rule, review=review))
    ans.append(Block("calendario", clock, TWO, seeds(89701, 8), days=450))
    years = {}
    for key, rule in (("c", c), ("l", protected), ("h", h), ("f", f), ("p", p["precos_piso"])):
        for k, var in {
            "fixa": {},
            "decide": {"endogenous": True},
            "medio": {"endogenous": True, "trial_cost": 2.5},
            "alto": {"endogenous": True, "trial_cost": 3.5},
            "veloz": {"speed": 0.003},
        }.items():
            years[key + "_" + k] = Arm(replace(rule, **var))
    ans.append(Block("longo", years, ("combined", "repeated"), seeds(89801, 10), days=3600))
    return ans


def experiments(selected=None):
    for b in blocks() if selected is None else selected:
        for limit, seed, (key, arm) in product(b.limits, b.seeds, b.arms.items()):
            paired = b.code == "principal" and limit == CUTOFF
            if paired:
                yield Task(
                    b.code,
                    key,
                    arm,
                    seed,
                    limit,
                    ("steady", "supply_cut"),
                    b.days,
                    seed == b.seeds[0] and key in METHODS,
                )
            for case in b.cases:
                if paired and case in ("steady", "supply_cut"):
                    continue
                yield Task(b.code, key, arm, seed, limit, (case,), b.days, False)


def protocol():
    plan = blocks()
    return {
        "version": 2,
        "trajectories": sum(b.size for b in plan),
        "evaluation": {
            "primary": ["service", "service20", "d20_60", "nonfood20", "full_cost", "capacity"],
            "secondary": [
                "effort",
                "end20",
                "inventory_days",
                "physical_passive",
                "partial_wealth",
                "diffusion360",
            ],
            "pairing": "seed,case,limit,block",
            "resamples": 4000,
            "generator": 131226,
            "weights": "uniforme nos oito cenários, sem interpretar como probabilidades reais",
            "cutoff": CUTOFF,
            "early": [0, 60],
            "shock_window": [180, 240],
            "thresholds": {
                "coverage": [80, 82, 84, 86, 88, 90],
                "floor_max": [1, 3, 5],
                "capacity_min": [0, 1.05, 1.15],
            },
        },
        "factors": dimensions(),
        "blocks": [asdict(b) for b in plan],
    }
