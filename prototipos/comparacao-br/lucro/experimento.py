"""Mundos pareados com o experimento anterior. Nenhum cenário escolhe o vencedor."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from itertools import product

import ambiente  # noqa: F401
from duelo.design import CASES, FOOD, Config, world
from duelo.metrics import monthly
from duelo.study import SEEDS, write
from simular import Spec, simulate, metrics

# Sem meta obrigatória em todos os tratamentos. Verba por origem é o caso sem
# redistribuição. Verba fixa permite comparações com as demais regras da etapa 2.
CORE = {
    "income": Spec(incomes="cash"),
    "free": Spec(),
    "equal": Spec(incomes="equal"),
    "buyer": Spec(buyer=True),
    "buyer_income": Spec(buyer=True, incomes="cash"),
    "buyer_equal": Spec(buyer=True, incomes="equal"),
    "refund": Spec(buyer=True, refund=True),
}
CHECKS = {
    "loyal": ("Menos troca de marca", dict(eta=4.0)),
    "mobile": ("Mais troca de marca", dict(eta=16.0)),
    "weekly": ("Preço a cada 5 dias", dict(price_days=5)),
    "cautious": ("Passos menores de preço", dict(flexibility=0.30)),
    "once": ("1 rodada para insumos", dict(rounds=1)),
    "twelve": ("12 rodadas para insumos", dict(rounds=12)),
    "thin": ("Caixa de 5 dias mais prazo", dict(cash_days=5.0)),
    "costly": ("Custo financeiro de 1,5% ao mês", dict(credit_rate=0.015)),
}
PROFILES = {
    **CORE,
    **{
        f"{key}_{test}": replace(CORE[key], **changes)
        for key in ("free", "buyer")
        for test, (_, changes) in CHECKS.items()
    },
}
DETAILS = ("combined", "supply_cut")


def block(task):
    case, seed, profiles = task
    w = world(Config(case=case, seed=seed))
    full = []
    months = []
    firms = []
    for label in profiles:
        spec = PROFILES[label]
        sample = seed == SEEDS[0] and label in CORE
        detail = sample and case in DETAILS and label in ("free", "buyer")
        out = simulate(w, spec, detail)
        tag = dict(case=case, seed=seed, rule=label)
        full.append(dict(**tag, **asdict(spec), **metrics(out)))
        if sample:
            months.extend({**tag, **row} for row in monthly(out.run))
        if detail:
            firms.extend(
                {**tag, **row}
                for row in out.firms
                if row["code"] in FOOD or (case == "combined" and row["day"] in (180, 210))
            )
    return full, months, firms


def calculate(folder, jobs, quick=False):
    work = (
        [("supply_cut", SEEDS[0], tuple(CORE))]
        if quick
        else [(case, seed, tuple(PROFILES)) for case, seed in product(CASES, SEEDS)]
    )
    rows = []
    months = []
    firms = []

    def collect(iterator):
        for n, (r, m, f) in enumerate(iterator, 1):
            rows.extend(r)
            months.extend(m)
            firms.extend(f)
            if n % 10 == 0 or n == len(work):
                print("mercados", n, len(work), len(rows), "trajetórias", flush=True)

    if jobs == 1 or quick:
        collect(map(block, work))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            collect(pool.map(block, work))
    for filename, table in [("mercados", rows), ("meses", months), ("firmas", firms)]:
        write(folder / (("rapido_" if quick else "") + filename + ".csv"), table)
    if quick:
        for row in rows:
            print(row["rule"], f"falta {row['d20_60']:.2f}%  cesta {row['service']:.2f}%")
