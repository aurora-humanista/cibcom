"""Controle suplementar de reposição, executado só em processos de trabalho isolados."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import product
from multiprocessing import parent_process
from pathlib import Path
import json
import numpy as np

from convbr.brazil import WORK
from duelo.design import base
from . import motor
from .tecnicas import Capacity
from .config import Policy
from .ensaios import Arm, Task, PRINCIPAL, CUTOFF
from .execucao import execute, write_rows, read_rows, simulator_stamp
from .ajuste import systems, choices, render, FILES
from .analise import Data, PRIMARY, OTHER
from .resultados import estimate
from .conferir import ensure, check_numbers, validate_row

OUTPUTS = ("conservacao.json", "conservacao.csv.gz", "reposicao.csv", "diferencas_reposicao.csv")
MODES = ("livre", "piso", "fixa")
STUDIES = {
    "curto": (900, True, PRINCIPAL, tuple(range(90301, 90313))),
    "longo_ref": (3600, False, ("combined", "repeated"), tuple(range(90401, 90411))),
    "longo_aj": (3600, True, ("combined", "repeated"), tuple(range(90401, 90411))),
}


@dataclass(frozen=True)
class FirmPolicy(Policy):
    replacement: str = "livre"

    def __post_init__(self):
        super().__post_init__()
        if self.replacement not in MODES:
            raise ValueError("Regra de manutenção inválida.")


class Renew(Capacity):
    def __init__(self, p):
        super().__init__(p)
        self.renew = 0.002 * self.installed

    def review(self, t, want, previous, margins, liquid):
        original = super().review(t, want, previous, margins, liquid)
        if self.p.replacement == "livre":
            return original
        if not t % 30:
            extra = np.maximum(0.0, self.pending[t + 30] - self.renew)
            if self.p.replacement == "fixa":
                extra.fill(0.0)
            work = base().work
            left = 0.025 * WORK - (self.renew * work).sum()
            extra *= min(1.0, left / max((extra * work).sum(), 1.0e-12))
            self.pending[t + 30] = self.renew + extra
            self.bills = self.pending[t + 30] * work
        ensure(self.installed.min() >= 1.15 / 3 - 1.0e-9, "Perda de capacidade inicial.")
        ensure(self.bills.sum() <= 0.025 * WORK + 1.0e-8, "Limite dos projetos violado.")
        return self.bills.copy()


def init_renew():
    # O processo da aplicação continua com o motor original, inclusive nas reproduções.
    if parent_process() is None:
        raise RuntimeError("O controle de reposição exige processo isolado.")
    motor.Capacity = Renew


def extra_tasks(decision):
    for code, (days, adjust, cases, seeds) in STUDIES.items():
        for (key, p), mode in product(systems().items(), MODES):
            selected = choices(p)[decision[key]] if adjust else p
            rule = FirmPolicy(**asdict(selected), replacement=mode)
            for case, seed in product(cases, seeds):
                yield Task(code, key + "-" + mode, Arm(rule), seed, CUTOFF, (case,), days, False)


def comparison(data):
    pairs = {}
    for k in systems():
        for mode in MODES:
            label = k + "-" + mode
            if mode != "livre":
                pairs[label + " vs livre"] = {label: 1.0, k + "-livre": -1.0}
            if k != "cibcom":
                pairs["cibcom vs " + label] = {"cibcom-" + mode: 1.0, label: -1.0}
    return [r for g in data.table for r in estimate(data, g, pairs, PRIMARY + OTHER + ("projects",))]


def signature(decision):
    return render(
        dict(
            model=simulator_stamp(),
            control=sha256(Path(__file__).read_text("utf8").encode()).hexdigest(),
            studies=STUDIES,
            modes=MODES,
            choices=decision,
            limit=CUTOFF,
        )
    )


def measure_renew(out, jobs):
    ensure(1 <= jobs <= 32, "Informe de 1 a 32 processos.")
    decisions = json.loads((out / FILES[3]).read_bytes())
    spec = out / OUTPUTS[0]
    blob = signature(decisions)
    ensure(not spec.exists() or spec.read_bytes() == blob, "Outro controle. Escolha uma pasta separada.")
    spec.write_bytes(blob)
    rows = []
    with ProcessPoolExecutor(jobs, initializer=init_renew) as pool:
        for result, _, _ in pool.map(execute, extra_tasks(decisions), chunksize=2):
            rows.extend(result)
            if len(rows) % 96 == 0:
                print(len(rows), rows[-1]["block"], flush=True)
    write_rows(out / OUTPUTS[1], rows)
    data = Data(rows)
    write_rows(out / OUTPUTS[2], list(data.averages()))
    write_rows(out / OUTPUTS[3], comparison(data))
    check_renew(out)


def check_renew(out, replay=False):
    decisions = json.loads((out / FILES[3]).read_bytes())
    ensure(
        signature(decisions) == (out / OUTPUTS[0]).read_bytes(), "Versão divergente do ensaio de reposição."
    )
    rows = read_rows(out / OUTPUTS[1])
    tasks = list(extra_tasks(decisions))
    ensure(len(rows) == len(tasks) == 1224, "Amostra de reposição divergente.")
    sample = []
    for i, (t, r) in enumerate(zip(tasks, rows, strict=True)):
        ensure(
            (r["block"], r["case"], r["key"], int(r["limit"]), int(r["seed"]), int(r["days"]))
            == (t.code, t.cases[0], t.key, t.limit, t.seed, t.days),
            "Identificação de trajetória incorreta.",
        )
        p = t.arm.policy
        validate_row(r, p)
        if p.replacement != "livre":
            ensure(
                float(r["capacity"]) >= 1.15 - 1e-8 and float(r["projects"]) >= 0.23 - 1.0e-8,
                "Piso descumprido.",
            )
        if p.replacement == "fixa":
            ensure(
                abs(float(r["capacity"]) - 1.15) < 1e-8 and abs(float(r["projects"]) - 0.23) < 1.0e-8,
                "Reposição fixa incorreta.",
            )
        if (t.code, t.key, t.cases[0], t.seed) in {
            ("curto", "cibcom-fixa", "combined", 90302),
            ("curto", "firmas-piso", "forecast", 90303),
            ("longo_ref", "leilao-livre", "repeated", 90401),
        }:
            sample.append(i)
    data = Data(rows)
    check_numbers(read_rows(out / OUTPUTS[2]), list(data.averages()), OUTPUTS[2])
    check_numbers(read_rows(out / OUTPUTS[3]), comparison(data), OUTPUTS[3])
    if replay:
        with ProcessPoolExecutor(2, initializer=init_renew) as pool:
            for i, result in zip(sample, pool.map(execute, [tasks[j] for j in sample]), strict=True):
                check_numbers([rows[i]], result[0], "Reposição")
    print(f"{len(rows)} trajetórias e as três regras de reposição conferidas.")
