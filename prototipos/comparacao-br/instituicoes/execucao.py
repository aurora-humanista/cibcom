"""Execução isolada por regime. O pareamento é feito após as decisões, inclusive na auditoria diária."""

from concurrent.futures import ProcessPoolExecutor
from itertools import batched
from pathlib import Path
import gzip
import csv
import io
import hashlib
import json
import math
import time
import numpy as np
from duelo.design import Config, world, pair_stamp, base
from .config import POP
from .motor import run
from .ensaios import protocol, experiments

ROOT = Path(__file__).resolve().parent
GZFILES = ("trajetorias.csv.gz", "relogio.csv", "diario.csv.gz")
MODEL = (
    "__init__",
    "config",
    "contas",
    "loja",
    "sinais",
    "tecnicas",
    "producao",
    "motor",
    "ensaios",
    "execucao",
)


def simulator_stamp():
    h = hashlib.sha256()
    for name in MODEL:
        h.update((ROOT / (name + ".py")).read_text("utf8").encode())
    # Congelar a cadeia lida pela simulação, independentemente da ordem dos testes.
    sources = {
        "closure-br/closure": "__init__ categories closure ibge model ods report sources",
        "equilibrium-cost/eqcost": "__init__ analysis metrics model report",
        "plan-br/planbr": "__init__ closure data",
        "convergence-br/convbr": "__init__ brazil planner scenarios shop",
        "comparacao-br/duelo": "__init__ design market retail",
    }
    paths = {
        ROOT.parents[1] / folder / (name + ".py")
        for folder, names in sources.items()
        for name in names.split()
    }
    paths.update([ROOT.parents[1] / "convergence-br/base.json", ROOT.parents[1] / "plan-br/goods.csv"])
    for f in sorted(paths, key=lambda p: p.as_posix()):
        h.update(f.read_text("utf-8").encode())
    return h.hexdigest()


def protocol_bytes():
    return (
        json.dumps(
            dict(simulator=simulator_stamp(), **protocol()),
            ensure_ascii=False,
            sort_keys=True,
            indent=1,
            allow_nan=False,
        )
        + "\n"
    ).encode()


def encode(rows):
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    for row in rows:
        if len(row) != len(w.fieldnames):
            raise ValueError("Colunas incompletas.")
        w.writerow(row)
    return f.getvalue().encode("utf-8")


def write_rows(path, rows):
    data = encode(rows)
    path.write_bytes(gzip.compress(data, compresslevel=6, mtime=0) if path.suffix == ".gz" else data)


def read_rows(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf8", newline="") as inp:
        return list(csv.DictReader(inp))


def when(affected):
    day = np.flatnonzero(affected)
    return int(day[0]) if len(day) else -1


def trace(task, w, results):
    # A contrafactual sem interrupção só é lida depois do término das duas trajetórias.
    normal = results["steady"].daily
    cut = results["supply_cut"]
    data = cut.daily
    stats = cut.stats
    t = int(stats["first_loss"])
    if t < 0:
        raise ArithmeticError("Interrupção ausente na auditoria.")
    goods = w.months[t // 30].yield_ < 1.0
    delta = {k: (data[k] - normal[k])[:, goods] for k in ("orders", "due", "arrived", "price")}
    for k in ("orders", "coverage", "due", "price", "income", "tech", "want", "balance"):
        if not np.array_equal(data[k][:t], normal[k][:t]):
            raise ArithmeticError(f"Decisão antecipada em {k}")
    changed = when((np.abs(delta["orders"]) > 1.0e-8).any(axis=1))
    arrival = when((np.abs(delta["due"]) > 1.0e-8).any(axis=1))
    if arrival != -1 and (changed < 0 or arrival < changed + w.lag[goods].min()):
        raise ArithmeticError("A encomenda chegou antes de vencer.")
    e = dict(
        key=task.key,
        seed=task.seed,
        limit=task.limit,
        shock=t,
        message=int(stats["first_message"]),
        review=int(stats["first_update"]),
        changed=changed,
        arrival=arrival,
        min_lag=int(w.lag[goods].min()),
        max_lag=int(w.lag[goods].max()),
    )
    daily = []
    if task.audit:
        fields = "hours floor_gap paid_total paid_passive wages property received passive_gross passive_net wallet_passive wallet_total equity partial wealth firm_cash failures index tech training research projects knowledge active adopted updates royalty output public lost spoil search known calls recap fiscal".split()
        service = data["coverage"] @ POP
        volume = data["volume"] @ POP
        weights = base().work[goods]
        for day in range(task.days):
            record = dict(
                key=task.key,
                seed=task.seed,
                limit=task.limit,
                day=day,
                service=float(service[day]),
                service20=float(data["coverage"][day, 0]),
                volume=float(volume[day]),
                physical_passive=float(data["physical_passive"][day]),
                issued_change=float(delta["orders"][day] @ weights),
                due_change=float(delta["due"][day] @ weights),
                received_change=float(delta["arrived"][day] @ weights),
            )
            record.update({k: float(data[k][day]) for k in fields})
            daily.append(record)
    return [e], daily


def execute(task):
    rows = []
    results = {}
    for case in task.cases:
        w = world(Config(case=case, seed=task.seed, horizon=task.days))
        stamp = pair_stamp(w)
        a = run(w, task.arm.policy, task.limit, task.arm.profile, detail=len(task.cases) > 1)
        if not all(math.isfinite(v) for v in a.stats.values()) or pair_stamp(w) != stamp:
            raise ArithmeticError("Estatística não finita ou ambiente alterado.")
        meta = dict(
            block=task.code,
            case=case,
            limit=task.limit,
            seed=task.seed,
            key=task.key,
            world=stamp,
            days=task.days,
        )
        rows.append(dict(**meta, **{k: float(v) for k, v in a.stats.items()}))
        results[case] = a
    events, daily = trace(task, w, results) if len(results) > 1 else ([], [])
    return rows, events, daily


def measure(out, jobs=1, scratch=None):
    if jobs < 1 or jobs > 32:
        raise ValueError("Use de um a 32 processos.")
    out.mkdir(exist_ok=True, parents=True)
    raw = protocol_bytes()
    protofile = out / "protocolo.json"
    if protofile.exists() and protofile.read_bytes() != raw:
        raise ValueError("O diretório contém outro protocolo. Escolha uma pasta nova.")
    protofile.write_bytes(raw)
    if scratch:
        scratch = scratch / hashlib.sha256(raw).hexdigest()
        scratch.mkdir(exist_ok=True, parents=True)
    started = time.monotonic()
    records = ([], [], [])
    total = protocol()["trajectories"]
    with ProcessPoolExecutor(jobs) as pool:
        for i, group in enumerate(batched(experiments(), 192)):
            path = (scratch / f"lote-{i:03d}.json.gz") if scratch else None
            if path and path.exists():
                batch = json.loads(gzip.decompress(path.read_bytes()))
            else:
                batch = list(pool.map(execute, group, chunksize=2))
                if path:
                    tmp = path.with_suffix(".part")
                    tmp.write_bytes(
                        gzip.compress(json.dumps(batch, allow_nan=False).encode(), compresslevel=3, mtime=0)
                    )
                    tmp.replace(path)
            for part in batch:
                for dest, items in zip(records, part, strict=True):
                    dest.extend(items)
            print(
                f"{len(records[0])}/{total} · {group[-1].code} · {time.monotonic() - started:.0f} s",
                flush=True,
            )
    if len(records[0]) != total:
        raise ArithmeticError("Faltam trajetórias.")
    for filename, rows in zip(GZFILES, records, strict=True):
        write_rows(out / filename, rows)
