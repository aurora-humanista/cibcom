"""Conferir tabelas, sinais e painel offline, só com a biblioteca padrão do Python."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import argparse
import csv
import math

HERE = Path(__file__).resolve().parent
BLOCKS = dict(principal=18720, datas=2400, resistencia=480, preferencias=2880, ajuste=8400, mercados=2640)
SUMMARY = dict(dias=43200, medias=1656, pares=41360, decisao=1424)
CSV = tuple("dados/" + name + ".csv" for name in (*BLOCKS, *SUMMARY))
FILES = (*CSV, "PROTOCOLO.md", "ADENDO.md", "CONTRAPROVA.md", "painel.html")
TOL = 1.0e-7
KEY = ("block", "case", "cap", "profile", "start")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def close(x, y, reason):
    require(math.isclose(float(x), float(y), abs_tol=1.0e-6, rel_tol=2.0e-9), f"{reason} ({x} e {y})")


def manifest(root, names):
    return "".join(f"{sha256((root / name).read_bytes()).hexdigest()}  {name}\n" for name in names)


def identifier(root):
    return sha256(manifest(root, FILES[:-1]).encode()).hexdigest()


def sign(root):
    (root / "SHA256SUMS").write_text(manifest(root, FILES), encoding="utf8", newline="\n")


def verify(root):
    require((root / "SHA256SUMS").read_bytes() == manifest(root, FILES).encode(), "Assinaturas divergentes.")


def rows(root, name):
    with (root / "dados" / (name + ".csv")).open(encoding="utf8", newline="") as src:
        reader = csv.DictReader(src)
        n = 0
        for r in reader:
            n += 1
            require(None not in r and None not in r.values(), "Registro truncado ou com campos extras.")
            yield r
        require(n == {**BLOCKS, **SUMMARY}[name], f"Quantidade de registros inesperada em {name}.")


def key(row):
    return tuple(row[k] for k in KEY)


def check_day(r, t):
    require(int(r["day"]) == t, "Faltam dias ou estão fora de ordem.")
    d = t - int(r["start"])
    m = float(r["fraction"])
    close(r["moved"], 0.12 * m, "Transferência líquida")
    close(r["share1"], 12 + 0.08 * m, "Parcela do primeiro quinto")
    scale = min(1.0, (360 - d) / 120) if 0 <= d < 360 else 0.0
    require(10 * scale - TOL <= m <= 20 * scale + TOL, "Parcela fora da faixa ou do prazo.")
    if d < 0:
        for arm in ("reserva", "protegida", "continua"):
            close(r[arm], r["atual"], "Compras antes da troca")
        close(r["food_protegida"], r["food_atual"], "Falta antes da troca")
    if d >= 360:
        close(r["protegida"], r["reserva"], "Parcela depois da retirada")
    if d < 240:
        close(r["protegida"], r["continua"], "Divergência antes da retirada")


def check_curves(root, means):
    daily = defaultdict(list)
    for r in rows(root, "dias"):
        k = ("principal", r["case"], r["cap"], "comum", r["start"])
        check_day(r, len(daily[k]))
        daily[k].append(r)
    require(len(daily) == 48, "Número de calendários incorreto.")
    for k, v in daily.items():
        require(len(v) == 900, "Trajetória incompleta.")
        start = int(k[-1])
        for a in ("atual", "reserva", "protegida", "continua"):
            m = means[k, a]
            z = [float(r[a]) for r in v]
            close(m["day1"], z[start], "Primeiro dia")
            close(m["service20_60"], fmean(z[start : start + 60]), "Janela de abertura")
            close(m["shock20"], fmean(z[180:240]), "Corte logístico")
            close(m["service20"], fmean(z), "Cesta ao longo do calendário")
            close(m["after"], fmean(z[start + 360 :]), "Cauda da série")
            if a in ("atual", "protegida"):
                close(
                    m["d20_60"], fmean(float(r["food_" + a]) for r in v[180:240]), "Falta nos dias 180 a 239"
                )
        close(means[k, "protegida"]["moved"], fmean(float(r["moved"]) for r in v), "Verba transferida")


def check_decision(row, series, left, right):
    def diff(k):
        return float(left[k]) - float(right[k])

    def safe(k):
        return sum(float(s[k]) == 0 for s in series)

    n = len(series)
    early = safe("bad60")
    for k in (
        "day1",
        "service20_60",
        "food_open",
        "d20_60",
        "shock20",
        "service20",
        "service",
        "labor_per_service",
        "after",
        "after60",
    ):
        close(row[k], diff(k), "Diferença na decisão")
    for key, name in (
        ("bad60", "daily60"),
        ("bad240", "daily240"),
        ("bad_all", "all_daily"),
        ("bad_late", "late_daily"),
    ):
        close(row[name], safe(key), "Contagem de trajetórias sem perdas")
    close(row["worst_day60"], min(float(s["min60"]) for s in series), "Dia mais desfavorável")
    close(row["safe_sum"], sum(float(s["minimum_sum"]) >= -TOL for s in series), "Saldo acumulado")

    # Conferir com as diferenças antes de arredondar as médias impressas.
    def gain(name):
        return float(row[name]) > TOL

    transition = early == n and gain("day1") and gain("service20_60") and float(row["food_open"]) <= TOL
    window = gain("shock20") and float(row["d20_60"]) <= TOL
    long_run = (
        gain("service")
        and gain("service20")
        and float(row["labor_per_service"]) < -TOL
        and float(row["d20_60"]) <= TOL
    )
    require(
        [int(row[k]) for k in ("transition", "window", "long_run")] == [transition, window, long_run],
        "O resultado anunciado não segue o critério.",
    )


def audit(root):
    means = {(key(r), r["arm"]): r for r in rows(root, "medias")}
    decisions = {(key(r), r["arm"]): r for r in rows(root, "decisao")}
    require(len(means) == SUMMARY["medias"] and len(decisions) == SUMMARY["decisao"], "Chaves repetidas.")
    checked = set()
    for block in BLOCKS:
        data = defaultdict(dict)
        for r in rows(root, block):
            k = key(r), r["arm"]
            seed = r["seed"]
            require(r["block"] == block and seed not in data[k], "Registro duplicado ou no bloco errado.")
            require(max(float(r["error"]), float(r["cash_error"])) < 1.0e-5, "Erro de contabilidade.")
            data[k][seed] = r
        for (k, arm), by_seed in data.items():
            ref = data[k, "atual"]
            n = 30 if block in ("principal", "mercados") else 15
            require(len(by_seed) == n and by_seed.keys() == ref.keys(), "Sequências desemparelhadas.")
            require(all(s["stamp"] == ref[i]["stamp"] for i, s in by_seed.items()), "Ambiente alterado.")
            m = means[k, arm]
            require(int(m["n"]) == n, "Tamanho da amostra incorreto.")
            for field, value in m.items():
                if field not in (*KEY, "arm", "n"):
                    close(value, fmean(float(r[field]) for r in by_seed.values()), "Média de " + field)
            if arm != "atual":
                check_decision(decisions[k, arm], by_seed.values(), m, means[k, "atual"])
            checked.add((k, arm))
    require(checked == set(means), "Há médias sem amostra.")
    seen = set()
    for r in rows(root, "pares"):
        k, a, b, field = key(r), r["left"], r["right"], r["metric"]
        require((k, a, b, field) not in seen, "Comparação repetida.")
        seen.add((k, a, b, field))
        x, y = means[k, a][field], means[k, b][field]
        sign = -1 if field in ("d20_60", "d20_full", "food_open", "labor_per_service") else 1
        close(r["gain"], sign * (float(x) - float(y)), "Sinal da vantagem")
        close(r["left_mean"], x, "Média à esquerda")
        close(r["right_mean"], y, "Média à direita")
        require(
            float(r["minimum"]) - TOL <= float(r["low"]) <= float(r["high"]) <= float(r["maximum"]) + TOL,
            "Intervalo incompatível com a amostra.",
        )
        require(
            sum(int(r[i]) for i in ("worse", "better", "tie")) == int(r["n"]) == int(means[k, a]["n"]),
            "Tamanho do par incorreto.",
        )
    check_curves(root, means)
    require(
        identifier(root) in (root / "painel.html").read_text("utf8"),
        "Painel sem a identificação das tabelas.",
    )
    return sum(
        int(r["transition"]) for (k, a), r in decisions.items() if k[0] == "principal" and a == "protegida"
    )


def check(root):
    verify(root)
    hits = audit(root)
    print(
        f"{sum(BLOCKS.values())} registros de comparação e {SUMMARY['dias']} médias diárias conferidos. "
        f"Proteção inicial em {hits} de 48 combinações."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    check(parser.parse_args().out)
