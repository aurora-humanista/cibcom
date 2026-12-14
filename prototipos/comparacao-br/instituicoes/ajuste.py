"""Ensaio suplementar de busca com orçamento igual e teste em novas sequências."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from hashlib import sha256
from pathlib import Path
import json

from .analise import Data, PRIMARY, OTHER
from .conferir import ensure, check_numbers, validate_row
from .ensaios import Arm, Task, CUTOFF, PRINCIPAL, blocks
from .execucao import execute, simulator_stamp, write_rows, read_rows
from .resultados import estimate

FILES = (
    "busca.json",
    "treino.csv.gz",
    "candidatas.csv",
    "escolhas.json",
    "teste.csv.gz",
    "avaliacao.csv",
    "ganhos.csv",
)
TRAIN = tuple(range(90101, 90105))
TEST = tuple(range(90201, 90217))
GRID = ((0.35, 0.65, 1.0), (0.5, 0.25), (0.001, 0.003))


def systems():
    arms = blocks()[0].arms
    return {k: arms[k].policy for k in ("cibcom", "leilao", "firmas")}


def choices(policy):
    return {
        f"p{i}{j}{k}": replace(policy, public=GRID[0][i], learning=GRID[1][j], speed=GRID[2][k])
        for i, j, k in product(range(3), range(2), range(2))
    }


def design():
    return dict(
        model=simulator_stamp(),
        search=sha256(Path(__file__).read_text("utf8").encode()).hexdigest(),
        public=GRID[0],
        learning=GRID[1],
        speed=GRID[2],
        train=TRAIN,
        test=TEST,
        systems=list(systems()),
        cases=PRINCIPAL,
        limit=CUTOFF,
        days=900,
        constraints={"d20_60_max": 3.0, "capacity_min": 1.05, "treasury_days_min": -1.0e-7},
    )


def plans(decision=None):
    train = decision is None
    for key, rule in systems().items():
        grid = choices(rule)
        use = grid if train else {"partida": rule, "ajuste": grid[decision[key]]}
        for (name, config), case, seed in product(use.items(), PRINCIPAL, TRAIN if train else TEST):
            yield Task(
                "treino" if train else "teste",
                key + "-" + name,
                Arm(config),
                seed,
                CUTOFF,
                (case,),
                900,
                False,
            )


def rank(r):
    ok = r["d20_60"] <= 3.0 and r["capacity"] >= 1.05 and r["treasury_days"] >= -1.0e-7
    return ok, r["service"], r["service20"], -r["full_cost"]


def pick(options):
    if len({r["system"] for r in options}) != 1:
        raise ValueError("A escolha deve usar uma única instituição.")
    return max(sorted(options, key=lambda r: r["code"]), key=rank)


def select(data):
    candidates = []
    decision = {}
    for key, p in systems().items():
        options = []
        for label, policy in choices(p).items():
            r = data.row("treino", "media", CUTOFF, key + "-" + label)
            r.update(
                system=key,
                code=label,
                public_rate=policy.public,
                learning=policy.learning,
                speed=policy.speed,
            )
            r["ok"] = int(rank(r)[0])
            options.append(r)
        choice = pick(options)
        decision[key] = choice["code"]
        for r in options:
            r["chosen"] = int(r["code"] == choice["code"])
        candidates.extend(options)
    return candidates, decision


def evaluate(data):
    pairs = {key: {key + "-ajuste": 1.0, key + "-partida": -1.0} for key in systems()}
    for k in systems():
        if k != "cibcom":
            pairs["cibcom-" + k] = {"cibcom-ajuste": 1.0, k + "-ajuste": -1.0}
    return [row for group in data.table for row in estimate(data, group, pairs, PRIMARY + OTHER)]


def render(x):
    return (json.dumps(x, sort_keys=True, ensure_ascii=False, indent=1, allow_nan=False) + "\n").encode()


def compute(jobs, tasks):
    records = []
    with ProcessPoolExecutor(jobs) as pool:
        for result in pool.map(execute, tasks, chunksize=2):
            records.extend(result[0])
            if len(records) % 128 == 0:
                print(f"{len(records)} · {records[-1]['block']}", flush=True)
    return records


def measure_search(out, jobs=1):
    if jobs < 1 or jobs > 32:
        raise ValueError("Use de um a 32 processos.")
    out.mkdir(parents=True, exist_ok=True)
    spec = out / FILES[0]
    raw = render(design())
    ensure(not spec.exists() or spec.read_bytes() == raw, "Outra versão da busca. Use uma pasta separada.")
    spec.write_bytes(raw)
    rows = compute(jobs, plans())
    write_rows(out / FILES[1], rows)
    candidates, decision = select(Data(rows))
    write_rows(out / FILES[2], candidates)
    locked = out / FILES[3]
    locked.write_bytes(render(decision))
    print("Políticas fixadas", decision, flush=True)
    frozen = json.loads(locked.read_bytes())
    rows = compute(jobs, plans(frozen))
    write_rows(out / FILES[4], rows)
    data = Data(rows)
    write_rows(out / FILES[5], list(data.averages()))
    write_rows(out / FILES[6], evaluate(data))
    check_search(out)


def check_search(out, recheck=False):
    ensure((out / FILES[0]).read_bytes() == render(design()), "Protocolo de busca divergente.")

    def check_grid(filename, decision=None):
        records = read_rows(out / filename)
        tasks = list(plans(decision))
        ensure(len(tasks) == len(records), "Grade incompleta.")
        for t, row in zip(tasks, records, strict=True):
            ensure(
                (row["block"], row["key"], row["case"], int(row["seed"]), int(row["limit"]), int(row["days"]))
                == (t.code, t.key, t.cases[0], t.seed, t.limit, t.days),
                "Política divergente em " + filename,
            )
            validate_row(row, t.arm.policy)
        if recheck:
            for i in (0, -1):
                check_numbers([records[i]], execute(tasks[i])[0], filename)
        return Data(records)

    training = check_grid(FILES[1])
    candidates, decision = select(training)
    check_numbers(read_rows(out / FILES[2]), candidates, FILES[2])
    ensure(render(decision) == (out / FILES[3]).read_bytes(), "A escolha não veio do treino.")
    evaluation = check_grid(FILES[4], decision)
    check_numbers(read_rows(out / FILES[5]), list(evaluation.averages()), FILES[5])
    check_numbers(read_rows(out / FILES[6]), evaluate(evaluation), FILES[6])
    print(
        f"{len(candidates)} candidatas, {len(decision)} escolhas e {len(TEST)} sequências inéditas conferidas."
    )
