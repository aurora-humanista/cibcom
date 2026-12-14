"""Ensaio exploratório após o primeiro diagnóstico. Nenhuma encomenda vê a duração do corte."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import hashlib
import numpy as np
from convbr.scenarios import SHOCK_DAY
from convbr.brazil import WORK
from .design import base, Config, world, FOOD, pair_stamp
from .metrics import average, summary
from .study import PLANS, write
from .engine import run

NEW_SEEDS = tuple(range(4001, 4031))
DATE_SEEDS = tuple(range(5001, 5031))
DATE_ACTIONS = ("base", "both", "confirm")


@dataclass(frozen=True)
class Episode:
    label: str
    before: int = 1  # quantos dias o corte antecede a revisão do dia 180
    duration: int = 60
    delivery: float = 0.70

    @property
    def start(self):
        return SHOCK_DAY - self.before

    def calendar(self, w):
        x = np.ones_like(w.tastes)
        x[self.start : self.start + self.duration, np.isin(base().codes, FOOD[:7])] = self.delivery
        x.flags.writeable = False
        return x


EPISODES = {
    "same": Episode("Corte no dia da revisão", 0),
    "one": Episode("Um dia antes"),
    "seven": Episode("Sete dias antes", 7),
    "half": Episode("Quinze dias antes", 15),
    "late": Episode("Vinte e nove dias antes", 29),
    "brief": Episode("Interrupção de um dia", duration=1),
    "long": Episode("Interrupção de 90 dias", duration=90),
    "mild": Episode("Corte leve de 10%", delivery=0.90),
    "severe": Episode("Corte severo de 70%", delivery=0.30),
}
ACTIONS = {
    "base": (False, False, "Regra habitual"),
    "hold": (True, False, "Priorizar o piso no estoque"),
    "order": (False, True, "Repor a perda na encomenda"),
    "both": (True, True, "Combinar as duas medidas"),
    "confirm": (True, True, "Confirmar a perda em dois dias"),
}


def observed(t, d):
    """Taxa de chegada conhecida ontem. O calendário acima fica com o simulador."""
    if not t:
        return np.ones(base().n)
    due = d["due"][t - 1]
    return np.divide(d["arrivals"][t - 1], due, out=np.ones_like(due), where=due > 1e-10)


@dataclass(frozen=True)
class Trial:
    calendar: np.ndarray
    hold: bool
    insure: bool

    confirm: bool = False

    def protect(self, t, d, floor):
        if not self.hold:
            return None
        short = observed(t, d) < 0.95
        if self.confirm and t:
            short = short & (d["arrivals"][t - 1] < floor - 1e-8)
        return short

    def contract(self, t, d, minimum, floor):
        if not self.insure:
            return minimum
        rate = observed(t, d)
        # O limite por estabelecimento será aplicado pelo motor da produção.
        request = floor / np.maximum(0.01, rate)
        eligible = rate < 0.95
        if self.confirm:
            if t < 2:
                return minimum
            eligible = (
                eligible & (observed(t - 1, d) < 0.95) & (d["arrivals"][t - 2 : t] < floor - 1e-8).all(0)
            )
        return np.where(eligible, np.maximum(minimum, request), minimum)


def response_metrics(r, episode):
    s = r.store
    b = base()
    t = episode.start
    event = slice(t, t + episode.duration)
    first = slice(t, t + 60)
    next_120 = slice(t, t + 120)
    after = slice(t + episode.duration, t + episode.duration + 60)
    m = summary(r)
    return dict(
        d20=average(s.scored["d20"], first),
        event=average(s.scored["d20"], event),
        after=average(s.scored["d20"], after),
        service=average(s.scored["service"], next_120),
        service20=average(s.scored["service20"], next_120),
        spoil=average(s.scored["spoiled"], next_120),
        lost=average(s.scored["shipment_loss"], next_120),
        work=m["effort"],
        labor_per_service=m["labor_per_service"],
        unspent=average(s.scalars["unspent"] / s.vouchers, next_120),
        short_order=m["technical_unmet"],
        replaced=m["firms_replaced"],
        stock_end=m["delta_stock"],
        error=m["error"],
        cash_error=m["cash_error"],
        d20_long=average(s.scored["d20"], slice(t, None)),
        flexible=average(
            np.minimum(s.data["choice"], np.maximum(0.0, s.target - s.floor)) @ b.work / WORK, next_120
        ),
    )


def episode_block(job):
    key, seed = job
    calendar_test = isinstance(key, int)
    ep = Episode("Fase do mês", before=key) if calendar_test else EPISODES[key]
    w = world(Config(seed=seed, case="supply_cut", delivery=ep.delivery, horizon=540))
    calendar = ep.calendar(w)
    stamp = hashlib.sha256(pair_stamp(w).encode() + calendar.tobytes()).hexdigest()[:20]
    rows = []
    days = []
    for rule in ("cibcom30", "contract"):
        for action, (freeze, order, _) in ACTIONS.items():
            if calendar_test and action not in DATE_ACTIONS:
                continue
            trial = Trial(calendar, freeze, order, action == "confirm")
            try:
                r = run(w, PLANS[rule], trial=trial)
                outcome = response_metrics(r, ep)
            except Exception as exc:
                raise RuntimeError(f"Erro em {key}, {rule}, {action}, {seed}: {exc}") from exc
            heading = dict(episode=key, seed=seed, rule=rule, action=action)
            rows.append(
                dict(
                    **heading,
                    stamp=stamp,
                    start=ep.start,
                    duration=ep.duration,
                    delivery=ep.delivery,
                    **outcome,
                )
            )
            if seed == NEW_SEEDS[0]:
                q = r.store
                subset = np.isin(base().codes, FOOD[:7])
                for t in range(ep.start - 1, ep.start + 150):
                    days.append(
                        dict(
                            **heading,
                            day=t,
                            relative=t - ep.start,
                            d20=100 * q.scored["d20"][t],
                            service=100 * q.scored["service"][t],
                            spoiled=100 * q.scored["spoiled"][t],
                            quantity=q.data["output"][t, subset].mean(),
                            arrivals=q.data["arrivals"][t, subset].mean(),
                            stock=q.data["stock"][t, subset].mean(),
                        )
                    )
    return rows, days


def calculate_response(output, jobs, calendar_test=False):
    tasks = (
        [(i, s) for i in range(30) for s in DATE_SEEDS]
        if calendar_test
        else [(name, seed) for name in EPISODES for seed in NEW_SEEDS]
    )
    file = "calendario.csv" if calendar_test else "resposta.csv"
    rows = []
    days = []

    def collect(it):
        for i, (r, d) in enumerate(it, 1):
            rows.extend(r)
            days.extend(d)
            if i % 10 == 0 or i == len(tasks):
                print(f"{file}: {i}/{len(tasks)} blocos", flush=True)

    if jobs == 1:
        collect(map(episode_block, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(episode_block, tasks))
    write(output / file, rows)
    if days:
        write(output / "resposta_diaria.csv", days)
