"""Dois pontos de entrega. Produção, preços, caixa e reposição recebem os dados locais."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
import hashlib

import numpy as np
from convbr.brazil import WORK
from convbr.scenarios import SHOCK_DAY, END_LOSS

from .design import base, FOOD, Config, world, pair_stamp, MONTH
from .retail import Trace
from .engine import run
from .metrics import average, summary
from .study import PLANS, SEEDS, write

# Composição da população dentro de cada bairro. Populações de mesmo tamanho.
# Três quartos do primeiro quinto moram em A, um quarto em B.
POP = np.array([[0.30, 0.20, 0.20, 0.20, 0.10], [0.10, 0.20, 0.20, 0.20, 0.30]])
ROUTES = {
    "plan": ("cibcom30", "cover", "Cibcom · cobertura"),
    "protected": ("contract", "cover", "Mercado · cobertura"),
    "unit": ("contract", "unit", "Mercado · unidade"),
    "hybrid": ("hybrid", "cover", "Rede híbrida · cobertura"),
    "fixed": ("cibcom30", "off", "Cibcom sem remanejamento"),
    "fixed_contract": ("contract", "off", "Mercado sem remanejamento"),
    "reserve": ("guard", "cover", "Cibcom · cobertura e reserva"),
    "reserve_contract": ("guard_contract", "cover", "Mercado · cobertura e reserva"),
}


@dataclass(frozen=True)
class Geography:
    name: str
    label: str
    case: str = "supply_cut"
    side: int = 0
    capacity: float = 0.30
    loss: float = 0.0
    closed: int = 0
    delay: int = 0
    inflate: float = 0.0
    flip: bool = False
    administration: float = 0.0005
    freight: float = 0.0020
    migration: bool = False


GEOGRAPHIES = {
    e.name: e
    for e in (
        Geography("a", "Corte concentrado em A"),
        Geography("b", "Corte concentrado em B", side=1),
        Geography("blocked", "Rota fechada durante 30 dias", closed=30),
        Geography("loss", "Perda de 10% no trajeto", loss=0.10),
        Geography("stale", "Dados atrasados em sete dias", delay=7, flip=True),
        Geography("current", "Carga invertida a cada dez dias", flip=True),
        Geography("confirmed", "Conferir a carga do dia com estoque atrasado", delay=7, flip=True),
        Geography("inflated", "A declara 30% a mais de necessidade", inflate=0.30, side=1),
        Geography("cost", "Operação dez vezes mais cara", administration=0.005, freight=0.020),
        Geography("shift", "Preferências trocam de bairro", migration=True),
        Geography("mixed", "Corte local e falta de insumos", case="combined"),
    )
}


def divert(landing, report, entitlement, mode, capacity, loss, weight):
    """Desvio de cargas do próprio dia. Nenhum estoque antigo muda de idade ou bairro.

    A meta por unidade deixa intacto o piso já coberto na origem.
    A meta de cobertura permite repartir uma insuficiência entre os dois locais.
    """
    if mode not in ("cover", "unit", "off") or not 0 <= loss < 1 or capacity < 0:
        raise ValueError("Transporte inválido")
    if mode == "off" or capacity == 0:
        return landing.copy(), np.zeros_like(landing)
    valid = entitlement > 0
    rates = np.divide(report, entitlement, where=valid, out=np.zeros_like(report, dtype=float))
    deficit = np.maximum(0, entitlement - report)
    destination = deficit[::-1] / (1 - loss)
    if mode == "unit":
        wish = np.maximum(0, report - entitlement)
    else:
        # (origem - x) / mínimo_o = (destino + (1-perda)*x) / mínimo_d
        numerator = report * entitlement[::-1] - report[::-1] * entitlement
        denominator = entitlement[::-1] + (1 - loss) * entitlement
        wish = np.maximum(0, np.divide(numerator, denominator, out=np.zeros_like(rates), where=valid))
    send = np.maximum(0, np.minimum(landing, np.minimum(destination, wish)))
    load = send.sum(0) @ weight
    if load > capacity:
        send *= capacity / load
    delivered = landing - send + (1 - loss) * send[::-1]
    if (
        np.min(delivered) < -1e-9
        or send.sum(0) @ weight > capacity + 1e-8
        or np.max(abs(delivered.sum(0) + loss * send.sum(0) - landing.sum(0))) > 1e-8
    ):
        raise ArithmeticError("Falha no balanço da rota")
    return delivered, send


def local_worlds(w, geo):
    if not geo.migration:
        return [w, w]
    b = base()
    # Mesmas preferências médias. A e B se especializam em substitutos distintos.
    shifts = np.zeros(b.n)
    for a, z in [("10911", "10913"), ("10934", "10935")]:
        shifts[b.codes.index(a)] = 0.35
        shifts[b.codes.index(z)] = -0.35
    pattern = np.ones(w.cfg.horizon)
    pattern[SHOCK_DAY:] = -1.0
    return [replace(w, tastes=w.tastes * (1 + sign * shifts * pattern[:, None])) for sign in (-1, 1)]


class LocalTrace(Trace):
    def __init__(self, w, p, network):
        super().__init__(w, p)
        geo, mode = network
        if p.incomes != "matched" or not p.has_floor:
            raise ValueError("O teste de rotas controla a renda e o piso")
        self.geo = geo
        self.mode = mode
        b = base()
        self.locations = [Trace(i, p) for i in local_worlds(w, geo)]
        self.rates = w.shares * 5
        self.power = POP @ self.rates
        for j, store in enumerate(self.locations):
            store.vouchers = self.vouchers * self.power[j]
            store.shares = POP[j] * self.rates / self.power[j]
        self.required = np.stack([self.floor * (1 + geo.inflate), self.floor])
        self.weights = b.work / (b.work @ np.isin(b.codes, FOOD[:7]))
        size = w.cfg.horizon
        self.before = np.zeros((size, 2, b.n))
        self.arriving = np.zeros((size, 2, b.n))
        self.route = np.zeros((size, 2))
        self.loss = np.zeros(size)
        self.on_hand = np.zeros((size, 2))
        self.unit = base().work @ self.floor
        self.bottom_weight = POP[:, 0] / POP[:, 0].sum()

    def open(self, t):
        return self.mode != "off" and SHOCK_DAY + self.geo.closed <= t < END_LOSS

    def costs(self, t):
        # Horas reservadas para a rota de emergência e o registro dos dois locais.
        # Cobradas pela disponibilidade da equipe, ainda que não haja deslocamento.
        if not self.open(t):
            return 0.0, 0.0
        return WORK * self.geo.administration, WORK * self.geo.freight

    def payments(self, period):
        # Verbas livres gastas, por quinto, somadas nos dois bairros.
        return (
            sum(
                s.shares * (s.vouchers * (period.stop - period.start) - s.scalars["unspent"][period].sum())
                for s in self.locations
            )
            / 2
        )

    def sell(self, t, due, delivery):
        a, z = self.locations
        geo = self.geo
        amount = due * delivery
        side = geo.side
        if geo.flip and t >= SHOCK_DAY:
            side = (side + (t - SHOCK_DAY) // 10) % 2
        landing = np.zeros((2, len(amount)))
        landing[1 - side] = np.minimum(2 * amount, due)
        landing[side] = 2 * amount - landing[1 - side]
        self.arriving[t] = landing
        self.before[t] = landing + np.stack((a.inv.stock, z.inv.stock))
        cap = geo.capacity if self.open(t) else 0.0
        observed = max(0, t - geo.delay)
        reported = self.before[observed]
        if geo.name == "confirmed":
            # A equipe lê a carga a desviar, mantendo os estoques antigos do boletim.
            reported = reported - self.arriving[observed] + landing
        final, send = divert(landing, reported, self.required, self.mode, cap, geo.loss, self.weights)
        self.route[t] = send @ self.weights
        self.loss[t] = geo.loss * (send.sum(0) @ base().work) / (2 * WORK)
        self.on_hand[t] = np.minimum(self.before[t], self.floor) @ base().work / self.unit
        # O lote é medido já na loja. A perda de transporte se contabiliza uma vez no agregado.
        a.sell(t, final[0], 1.0)
        z.sell(t, final[1], 1.0)
        d = self.data
        for k in ("served", "first", "choice", "seen", "requested", "arrivals", "spoiled", "stock", "income"):
            d[k][t] = 0.5 * (a.data[k][t] + z.data[k][t])
        d["lost"][t] = due - d["arrivals"][t]
        d["due"][t] = due
        # O registro central conhece pagamentos e retiradas efetivos. Preço médio
        # ponderado das compras opcionais, sem atribuir venda a uma loja vazia.
        value = 0.5 * (a.data["posted"][t] * a.data["choice"][t] + z.data["posted"][t] * z.data["choice"][t])
        d["posted"][t] = np.divide(
            value,
            d["choice"][t],
            out=0.5 * (a.data["posted"][t] + z.data["posted"][t]),
            where=d["choice"][t] > 0,
        )
        self.post = 0.5 * (a.post + z.post)
        self.inv.stock = d["stock"][t].copy()
        for k in ("unspent", "food_bill", "unused_contract", "first_gap", "switched"):
            self.scalars[k][t] = 0.5 * (a.scalars[k][t] + z.scalars[k][t])
        for k in ("inventory_error", "budget_error"):
            self.scalars[k][t] = max(a.scalars[k][t], z.scalars[k][t])
        for i, h in enumerate(self.shares, 1):
            self.scalars[f"shares_{i}"][t] = h
        if np.min(d["lost"][t]) < -1e-8:
            raise ArithmeticError("Remanejamento criou mercadoria")

    def score(self):
        b = base()
        m = self.world.minimum
        food = m > 0
        self.received = self.data["choice"] + self.data["served"]
        self.bottom_gap = np.zeros_like(self.received)
        self.target = np.zeros_like(self.received)
        self.short = np.zeros((5, len(self.received)))
        self.neighborhood = np.zeros((2, len(self.received)))
        a = {
            k: np.zeros(len(self.received))
            for k in (
                "d20",
                "d20_weight",
                "d20_sub",
                "incidence",
                "service",
                "service20",
                "service_taste",
                "all_food",
                "severe",
            )
        }
        check = np.zeros_like(self.received)
        for j, s in enumerate(self.locations):
            taste = s.world.tastes
            flexible = (1 - m) * taste
            target = m + flexible * ((WORK - b.work @ m) / (flexible @ b.work))[:, None]
            neutral = taste * (WORK / (taste @ b.work))[:, None]
            self.target += target / 2
            d = s.data
            for group, propensity in enumerate(self.rates):
                actual = d["served"] + d["choice"] * propensity / self.power[j]
                gap = np.maximum(0, m - actual)
                depth = (gap[:, food] / m[food]).mean(1)
                fraction = POP[j, group] / 2
                check += actual * fraction
                self.short[group] += depth * fraction * 5
                self.neighborhood[j] += depth * POP[j, group]
                a["all_food"] += fraction * depth
                coverage = np.minimum(actual, target) @ b.work / WORK
                a["service"] += fraction * coverage
                a["service_taste"] += fraction * (np.minimum(actual, neutral) @ b.work / WORK)
                if group == 0:
                    weight = self.bottom_weight[j]
                    self.bottom_gap += gap * weight
                    a["service20"] += weight * coverage
                    a["d20"] += weight * depth
                    a["d20_weight"] += weight * gap @ b.work / (m @ b.work)
                    a["incidence"] += weight * (gap[:, food] > 1e-8).mean(1)
                    a["severe"] += weight * (gap[:, food] > m[food] / 2 + 1e-8).mean(1)
                    for idx in self.groups:
                        if food[idx].all():
                            gap[:, idx] = np.maximum(0, (m[idx] - actual[:, idx]).sum(1))[:, None] / len(idx)
                    a["d20_sub"] += weight * (gap[:, food] / m[food]).mean(1)
        if (
            np.max(abs(check - self.received)) > 1e-7
            or np.max(abs(self.short[0] - a["d20"])) > 1e-8
            or np.max(abs(self.short.mean(0) - a["all_food"])) > 1e-8
        ):
            raise ArithmeticError("A soma dos bairros não restitui as vendas")
        self.scored = {
            **a,
            "volume": self.received @ b.work / WORK,
            "spoiled": self.data["spoiled"] @ b.work / WORK,
            "shipment_loss": self.data["lost"] @ b.work / WORK,
            "posted_food": self.data["posted"][:, food].sum(1) / (b.work[food].sum()),
        }
        return self.scored


def local_results(r):
    q = r.store
    s = slice(SHOCK_DAY, END_LOSS)
    day = np.zeros(r.world.cfg.horizon)
    for i, m in enumerate(r.months):
        day[i * MONTH : (i + 1) * MONTH] = m["admin"] + m["freight"]
    x = summary(r)
    return dict(
        **x,
        area_a=average(q.neighborhood[0], s),
        area_b=average(q.neighborhood[1], s),
        worst=average(q.neighborhood.max(0), s),
        severe=average(q.scored["severe"], s),
        a_to_b=average(q.route[:, 0], s),
        b_to_a=average(q.route[:, 1], s),
        travel_loss=average(q.loss, s),
        operation=average(day, s),
    )


def daily_local(r):
    q = r.store
    for t in range(SHOCK_DAY - 10, END_LOSS + 60):
        yield dict(
            day=t,
            area_a=q.neighborhood[0, t] * 100,
            area_b=q.neighborhood[1, t] * 100,
            d20=q.scored["d20"][t] * 100,
            service=q.scored["service"][t] * 100,
            a_to_b=q.route[t, 0] * 100,
            b_to_a=q.route[t, 1] * 100,
            cost_loss=q.loss[t] * 100,
            output=q.data["output"][t] @ base().work / WORK * 100,
        )


def local_block(job):
    name, seed = job
    geo = GEOGRAPHIES[name]
    w = world(Config(case=geo.case, seed=seed, horizon=540))
    external = (geo.case, geo.side, geo.capacity, geo.loss, geo.closed, geo.flip, geo.migration)
    signature = hashlib.sha256((pair_stamp(w) + str(external)).encode() + POP.tobytes()).hexdigest()[:20]
    rows = []
    days = []
    for rule, (key, mode, _) in ROUTES.items():
        try:
            r = run(w, PLANS[key], (geo, mode))
            values = local_results(r)
        except Exception as exc:
            raise RuntimeError(f"Erro em {name}, {seed}, {rule}: {exc}") from exc
        heading = dict(geo=name, case=geo.case, seed=seed, rule=rule)
        rows.append({**heading, "source": key, "routing": mode, **values, "stamp": signature})
        if seed == SEEDS[0]:
            days.extend({**heading, **x} for x in daily_local(r))
    return rows, days


def calculate_local(output, jobs):
    todo = [(name, seed) for name in GEOGRAPHIES for seed in SEEDS]
    rows = []
    days = []

    def collect(it):
        for i, (r, d) in enumerate(it, 1):
            rows.extend(r)
            days.extend(d)
            if i % 10 == 0 or i == len(todo):
                print(f"bairros.csv: {i}/{len(todo)} blocos", flush=True)

    if jobs == 1:
        collect(map(local_block, todo))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(local_block, todo))
    write(output / "bairros.csv", rows)
    write(output / "rota_diaria.csv", days)
