"""Ensaio, publicação, pagamento de licença e qualificação são eventos diferentes."""

from dataclasses import dataclass
import numpy as np
from convbr.brazil import WORK
from duelo.design import base


@dataclass(frozen=True)
class Spending:
    research: np.ndarray
    training: np.ndarray


class Lab:
    """Uma oportunidade por bem em cada ciclo de quatro chamadas, a cada 180 dias."""

    def __init__(self, p, seed):
        self.b = b = base()
        self.p = p
        self.seed = seed
        n = b.n
        self.row = np.arange(3)[:, None]
        self.batch = np.random.default_rng([seed, 17]).permutation(n) % 4
        self.born = np.full(n, -1)
        self.origin = np.zeros(n, dtype=int)
        self.opens = np.full((3, n), 10**8, dtype=int)
        self.known = np.zeros((3, n), dtype=bool)
        self.trained = np.zeros_like(self.known)
        self.finish = np.full_like(self.opens, -1)
        self.price = np.zeros((3, n))
        self.payee = np.zeros((3, n), int)
        self.expiry = np.full_like(self.opens, -1)
        self.units = np.ones((3, n))
        self.material = np.ones((2, 3, n))
        self.frontier = np.ones(n)
        self.recipe = np.ones((2, n))
        self.training = np.zeros((3, n))
        self.research = np.zeros_like(self.training)
        self.discoveries = 0
        self.adoptions = 0
        self.lag_sum = 0
        self.attempts = 0
        self.eligible180 = self.eligible360 = 0
        self.used180 = self.used360 = 0

    def trial(self, t, previous, liquid):
        wave = t // 180
        lead = np.random.default_rng([self.seed, 18, wave]).integers(0, 3, self.b.n)
        eligible = self.batch == wave % 4
        if self.p.endogenous:
            # Retorno esperado na própria linha ou no conjunto da rede.
            line = previous[lead, np.arange(self.b.n)]
            if self.p.coordination == "plano":
                expected = previous.sum(0) * 180 * 0.7 * 0.09
            else:
                # Só a própria produção é conhecida. Para prever receitas de licenças,
                # supor que ambas as outras linhas têm escala semelhante e aceitação de 50%.
                licence = 0.0
                if self.p.access == "licenca":
                    licence = self.p.royalty * min(180, max(0, 720 - self.p.exclusivity - self.p.adoption))
                expected = line * 0.7 * (180 * 0.09 * self.p.wage + licence)
            price = self.p.trial_cost
            eligible &= (expected > price) & (liquid[lead, np.arange(self.b.n)] >= self.b.work * price)
        self.tried = eligible
        self.lead = lead
        self.attempts += int(eligible.sum())
        self.research = (self.row == lead) * eligible * self.b.work * (self.p.trial_cost / 90)

    def publish(self, t, special):
        # O sorteio só entra na decisão após o teste já pago. Mesmo fluxo por setor e oportunidade.
        b = self.b
        rng = np.random.default_rng([self.seed, 19, t // 180])
        win = self.tried & (rng.random(b.n) < 0.72)
        sector = np.flatnonzero(win)
        self.research.fill(0.0)
        self.discoveries += len(sector)
        self.born[win] = t
        self.origin[win] = self.lead[win]
        self.frontier[win] *= 1 - rng.uniform(0.07, 0.15, b.n)[win]
        self.recipe[:, win] *= 0.97
        if special:
            # Em escassez mineral, parte dos processos poupa minério e usa mais água.
            use = win & (b.inputs[0] / 100 > b.work / WORK)
            self.recipe[:, use] *= np.array([[0.60], [1.10]])
        self.known[:, win] = False
        self.trained[:, win] = False
        self.training[:, win] = 0.0
        self.finish[:, win] = -1
        period = self.p.exclusivity
        if self.p.access == "segredo":
            delay = rng.integers(360, 721, (3, b.n))
        elif self.p.access == "licenca":
            delay = np.full((3, b.n), period, dtype=int)
        else:
            delay = np.zeros((3, b.n), int)
        delay[self.lead, np.arange(b.n)] = 0
        self.opens[:, win] = t + delay[:, win]

    def review(self, t, previous, special, liquid=None):
        p = self.p
        b = self.b
        if liquid is None:
            liquid = np.full_like(self.training, np.inf)
        if not p.research:
            return Spending(self.research.copy(), self.training.copy())
        if t % 180 == 0:
            self.trial(t, previous, liquid)
        elif t % 180 == 90:
            self.publish(t, special)
        self.price[self.expiry <= t] = 0.0
        self.known = t >= self.opens
        done = (self.finish >= 0) & (self.finish <= t)
        if done.any():
            firm, goods = np.where(done)
            self.units[done] = self.frontier[goods]
            self.material[:, firm, goods] = self.recipe[:, goods]
            self.adoptions += len(firm)
            self.lag_sum += int((t - self.born[goods]).sum())
            self.trained[done] = True
            self.training[done] = 0.0
            self.finish[done] = -1
            pay = (self.origin[goods] != firm) & (p.access == "licenca") & (t < self.born[goods] + 720)
            self.price[done] = np.where(pay, p.royalty * b.work[goods], 0.0)
            self.payee[done] = self.origin[goods]
            self.expiry[done] = self.born[goods] + 720
        if t % 180 == 90:
            for d in (180, 360):
                cohort = (self.born >= 0) & (t - self.born == d)
                denom = f"eligible{d}"
                count = f"used{d}"
                setattr(self, denom, getattr(self, denom) + int(3 * cohort.sum()))
                setattr(self, count, getattr(self, count) + int(self.trained[:, cohort].sum()))
        # A técnica pode ser conhecida e não compensar a implantação.
        licensed = (p.access == "licenca") & (self.row != self.origin) & (t < self.born + 720)
        fee = licensed * p.royalty
        saving = (self.units - self.frontier) * (1.0 if p.coordination == "plano" else p.wage)
        payback = 180 * previous * (saving - fee)
        cost = 0.55
        start = self.known & ~self.trained & (self.finish < 0) & (payback > cost) & (liquid >= cost * b.work)
        duration = ((p.adoption + p.review - 1) // p.review) * p.review
        self.finish[start] = t + duration
        self.training[start] = np.broadcast_to(b.work * cost / duration, self.units.shape)[start]
        return Spending(self.research.copy(), self.training.copy())

    def costs(self):
        return self.units * self.b.work, self.material * self.b.inputs[:, None, :]

    def pay(self, output):
        charge = self.price * output
        if not np.any(charge):
            return charge
        result = charge.copy()
        i, j = np.nonzero(charge)
        np.add.at(result, (self.payee[i, j], j), -charge[i, j])
        return result


class Capacity:
    """Instalação em 30 dias. A depreciação e a reposição também atingem o plano."""

    def __init__(self, p):
        self.p = p
        self.installed = np.full((3, base().n), 1.15 / 3)
        self.pending = {}
        self.bills = np.zeros_like(self.installed)

    def review(self, t, want, previous, margins, liquid):
        b = base()
        if t % 30:
            return self.bills.copy()
        if t:
            self.installed *= 0.998
            self.installed += self.pending.pop(t)
        after = self.installed
        # Somente projetos cujo retorno estimado paga o custo em até um ano.
        if self.p.coordination == "plano":
            incentive = want / np.maximum(after, 0.01) - 1.0
        else:
            incentive = margins
        tight = previous >= 0.91 * after
        room = np.maximum(0.0, 0.5 - after)
        add = np.where(tight, np.minimum(room, 0.06 * np.maximum(0.0, incentive - 30 / 360)), 0.0)
        add = np.minimum(add, 0.25 * liquid / (30 * b.work))
        factor = min(1.0, 0.025 * WORK / max((add * b.work).sum(), 1.0e-12))
        self.pending[t + 30] = factor * add
        self.bills = factor * add * b.work
        return self.bills.copy()
