"""Conferências independentes das identidades, dos pares, da cronologia e das tabelas."""

from collections import defaultdict
from hashlib import sha256
import math

from convbr.brazil import WORK
from .analise import Data, METADATA
from .ensaios import experiments, protocol, blocks, CUTOFF, METHODS
from .execucao import ROOT, execute, protocol_bytes, read_rows, GZFILES
from .resultados import summaries, TABLES


def ensure(ok, why):
    if not ok:
        raise ValueError(why)


def same(a, b, message):
    ensure(math.isclose(float(a), float(b), abs_tol=2.0e-7, rel_tol=2.0e-9), f"{message} · {a} ≠ {b}")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_numbers(actual, expected, label):
    ensure(len(actual) == len(expected), f"Contagem divergente em {label}.")
    for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
        ensure(a.keys() == b.keys(), f"Colunas divergentes em {label}.")
        for k, v in a.items():
            match = b[k]
            if str(v) == str(match):
                continue
            if isinstance(match, str) or k in ("case", "world", "key", "block"):
                raise ValueError(f"{label} · registro {i} · {k} mudou.")
            same(v, match, f"{label} · registro {i} · {k}")


def require_complete(rows):
    ensure(len(rows) == protocol()["trajectories"], "Contagem do protocolo divergente.")
    expected = {(t.code, case, t.limit, t.seed, t.key, t.days) for t in experiments() for case in t.cases}
    found = {(r["block"], r["case"], int(r["limit"]), int(r["seed"]), r["key"], int(r["days"])) for r in rows}
    ensure(len(found) == len(rows) and expected == found, "Economias ausentes ou repetidas.")


def validate_row(record, p):
    x = {k: float(v) for k, v in record.items() if k not in METADATA}
    ensure(all(math.isfinite(v) for v in x.values()), "Estatística não finita.")
    days = int(record["days"])
    for k in (
        "service",
        "service20",
        "worst60",
        "d20_60",
        "physical20",
        "physical_passive",
        "physical_workers",
        "property_share",
        "gross_passive",
        "partial_wealth",
        "equity_end",
        "diffusion180",
        "diffusion360",
    ):
        ensure(-1e-6 <= x[k] <= 100.0 + 1e-6, "Percentual inválido em " + k)
    ensure(
        x["effort"] <= float(record["limit"]) + 1e-6 and x["error"] <= 1e-5, "Recursos ou saldos inválidos."
    )
    same(x["service20"], x["group1"], "Primeiro quinto")
    same(x["service"], sum(x[f"group{i}"] for i in range(1, 6)) / 5, "Cobertura por quinto")
    same(x["service"], 0.99 * x["working_coverage"] + 0.01 * x["passive_coverage"], "Cobertura por atividade")
    same(x["service20"], x["food20"] + x["nonfood20"], "Cesta não alimentar")
    same(x["physical_workers"] + x["physical_passive"], 100.0, "Partilha do consumo")
    same(
        x["physical_passive"] * x["volume"],
        x["gross_output_passive"] * x["output"],
        "Retiradas dos proprietários",
    )
    same(x["net_hours"], x["effort"] - 100 * x["inventory_days"] / days, "Estoque em trânsito")
    same(x["output"], x["active_hours"] + x["tech"], "Economia de trabalho")
    same(
        x["net_hours"],
        x["volume"]
        - x["tech"]
        + sum(x[k] for k in ("governance", "projects", "training", "research", "spoil", "lost")),
        "Balanço real",
    )
    same(x["full_cost"] * x["service"], x["net_hours"] + x["search"], "Custo da cesta")
    same(x["property"], x["interest"] + x["rents"] + x["dividends"], "Propriedade")
    same(x["wallet_days"], x["personal_saving"], "Depósitos")
    same(x["public"] + x["paid_total"], x["sales_total"], "Pagamento")
    same(x["backstop_days"], 0.0, "Sem socorro externo à firma")
    for day in (180, 360):
        eligible = x[f"eligible{day}"]
        used = x[f"used{day}"]
        ensure(0 <= used <= eligible <= 3 * x["discoveries"], "Difusão sem descoberta.")
        same(100 * used, x[f"diffusion{day}"] * eligible, "Denominador da difusão")
    ensure(x["adoptions"] <= 3 * x["discoveries"] <= 3 * x["attempts"], "Invenções sem tentativa.")
    if p.coordination != "plano":
        if not p.buy:
            same(x["gross_passive"], p.passive * x["property_share"], "Renda sem salário")
            same(x["equity_begin"], x["equity_end"], "Mudança sem troca acionária")
        same(
            x["firm_balance"] * days / WORK + x["total_wallet_days"] + x["treasury_days"],
            0.0,
            "Circuito monetário",
        )
    else:
        same(x["gross_passive"] + x["property"], 0.0, "Renda privada no plano")


def check_trace(row, event, days, p):
    ensure(len(days) == int(row["days"]), "Diário incompleto.")
    for t, x in enumerate(days):
        ensure(int(x["day"]) == t, "Data fora de ordem.")
        same(x["known"], max(-1, t - p.delay), "Data do sinal")
        if t < int(event["shock"]):
            for k in ("issued_change", "due_change", "received_change"):
                same(x[k], 0, "Mudança antes da interrupção")
    for k in (
        "service",
        "service20",
        "volume",
        "output",
        "tech",
        "paid_total",
        "property",
        "wages",
        "training",
    ):
        same(sum(float(x[k]) for x in days) / len(days), row[k], "Diário de " + k)
    same(sum(float(x["failures"]) for x in days), row["failures"], "Insolvências")
    same(sum(float(x["floor_gap"]) for x in days[180:240]) / 60, row["d20_60"], "Falta durante o choque")
    same(
        sum(float(x["physical_passive"]) for x in days) * 100 / sum(float(x["volume"]) for x in days),
        row["physical_passive"],
        "Parcela dos bens",
    )
    same(days[-1]["partial"], row["partial_wealth"], "Patrimônio parcial")
    check_event(event, p)


def check_event(e, p):
    t = int(e["shock"])
    msg = t + p.delay
    same(t, 180, "Perda")
    same(e["message"], msg, "Comunicação")
    same(e["review"], ((msg + p.review - 1) // p.review) * p.review, "Primeira revisão elegível")
    changed, arrival = int(e["changed"]), int(e["arrival"])
    ensure(changed == -1 or changed >= t, "Antecipação nas encomendas.")
    ensure(
        arrival == -1 or (changed >= t and arrival >= changed + int(e["min_lag"])),
        "Prazo de entrega impossível.",
    )


def audit_raw(out):
    ensure((out / "protocolo.json").read_bytes() == protocol_bytes(), "Modelo ou protocolo divergente.")
    rows, events, diary = [read_rows(out / filename) for filename in GZFILES]
    require_complete(rows)
    rules = {b.code: b.arms for b in blocks()}
    main = blocks()[0]
    eligible = {(k, s) for k in main.arms for s in main.seeds}
    matched = {}
    for row in rows:
        arm = rules[row["block"]][row["key"]]
        validate_row(row, arm.policy)
        if row["block"] == "principal" and int(row["limit"]) == CUTOFF and row["case"] == "supply_cut":
            matched[row["key"], int(row["seed"])] = row
    clocks = {}
    for e in events:
        k, s = e["key"], int(e["seed"])
        check_event(e, main.arms[k].policy)
        clocks[k, s] = e
        for name, stat in (("shock", "first_loss"), ("message", "first_message"), ("review", "first_update")):
            same(e[name], matched[k, s][stat], name)
    ensure(len(events) == len(eligible) and set(clocks) == eligible, "Pareamento de datas incompleto.")
    daily = defaultdict(list)
    for r in diary:
        daily[r["key"], int(r["seed"])].append(r)
    ensure(set(daily) == {(k, main.seeds[0]) for k in METHODS}, "Amostra do diário alterada.")
    for pair, series in daily.items():
        check_trace(matched[pair], clocks[pair], series, main.arms[pair[0]].policy)
    return rows, events


def replay(rows, events, out):
    # Ordem invertida em relação à execução integral, incluindo horizontes e tratamentos distintos.
    sample = []
    first = {b.code: min(b.seeds) for b in blocks()}
    for t in experiments():
        if t.seed != first[t.code]:
            continue
        if t.audit or (
            t.code == "principal" and t.key == "base_h" and t.limit == 100 and t.cases == ("forecast",)
        ):
            sample.append(t)
        elif (t.code, t.key, t.cases[0]) in {
            ("mecanismos", "m111", "innovation"),
            ("propriedade", "l_compra_quarto", "combined"),
            ("direitos", "c_trinta", "supply_cut"),
            ("custos", "c_fila", "combined"),
            ("calendario", "f_1", "supply_cut"),
            ("longo", "l_medio", "repeated"),
        }:
            sample.append(t)
    index = {(r["block"], r["case"], int(r["limit"]), int(r["seed"]), r["key"]): r for r in rows}
    daily = read_rows(out / GZFILES[2])
    count = 0
    for t in reversed(sample):
        trial, clock, series = execute(t)
        old = [index[t.code, c, t.limit, t.seed, t.key] for c in t.cases]
        check_numbers(old, trial, t.key)
        if t.audit:
            check_numbers(
                [r for r in events if r["key"] == t.key and int(r["seed"]) == t.seed], clock, "relógio"
            )
            check_numbers([r for r in daily if r["key"] == t.key], series, "diário")
        count += len(trial)
    print(f"{count} trajetórias repetidas em ordem inversa, com os seis diários.")


def signed_paths():
    from .ajuste import FILES
    from .reposicao import OUTPUTS

    files = [
        *ROOT.glob("*.py"),
        *(ROOT / "tests").glob("*.py"),
        *ROOT.glob("*.md"),
        *ROOT.glob("*.html"),
        ROOT / "modelo.html.in",
        *ROOT.glob("*.css"),
        *ROOT.glob("*.js"),
        ROOT / "dados" / "protocolo.json",
        *[ROOT / "dados" / n for n in GZFILES + TABLES + FILES + OUTPUTS],
    ]
    return sorted(set(files))


def checksum_list():
    return "".join(f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in signed_paths())


def verify(out, recheck=False):
    if out.resolve() == ROOT / "dados":
        ensure(
            (ROOT / "SHA256SUMS").read_text("utf8") == checksum_list(),
            "A impressão de pelo menos um arquivo mudou.",
        )
    from .ajuste import check_search

    from .reposicao import check_renew

    check_search(out, recheck)
    check_renew(out, recheck)
    rows, events = audit_raw(out)
    for name, calculated in summaries(Data(rows), events):
        check_numbers(read_rows(out / name), calculated, name)
    print(
        f"{len(rows)} trajetórias, {len(events)} pares de relógios, {len(TABLES)} tabelas e seis diários conferidos."
    )
    if recheck:
        replay(rows, events, out)
