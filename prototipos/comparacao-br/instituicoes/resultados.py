"""Deltas em unidades originais, separação dos mecanismos e limites de viabilidade."""

from itertools import product
from functools import lru_cache
from collections import defaultdict
import math
import numpy as np

from .analise import Data, PRIMARY, OTHER, factors, intervals, common_band, frontier, interpolate
from .ensaios import blocks, protocol
from .execucao import read_rows, write_rows, GZFILES

TABLES = (
    "medias.csv",
    "pares.csv",
    "fatorial.csv",
    "contrastes.csv.gz",
    "fronteira.csv",
    "horas_comuns.csv",
    "maioria.csv",
    "tempos.csv",
)
MARKETS = ("leilao", "firmas", "precos", "precos_piso", "hibrido")
COMMON = ("base_h", "base_l", "base_f")
OFFICIAL = [("cibcom", m) for m in MARKETS] + [("base_c", m) for m in COMMON]


@lru_cache
def contrasts(code):
    if code == "principal":
        both = OFFICIAL + [
            ("hibrido", "leilao"),
            ("precos", "firmas"),
            ("precos_piso", "leilao"),
        ]
    elif code == "mecanismos":
        both = [
            ("c", "c_rede5"),
            ("c", "c_rede15"),
            ("c", "c_licenca"),
            ("c", "c_segredo"),
            ("c", "c_local"),
            ("c", "c_preco"),
            ("l_preco0", "l_preco15"),
            ("l_preco5", "m000"),
            ("l_preco15", "l_preco_segredo"),
            ("m000", "l_segredo"),
            ("m001", "l_livre_hoje"),
            ("l_livre_hoje", "m000"),
            ("m111", "m000"),
            ("m100", "m000"),
            ("m110", "m100"),
            ("m111", "m110"),
            *[(key, "f") for key in ("f_local0", "f_rede0", "f_aberto", "f_segredo", "f_preco", "f_hibrido")],
        ]
    else:
        defaults = {
            "propriedade": "base",
            "direitos": "fixa",
            "custos": "base",
            "calendario": "10",
            "longo": "fixa",
        }
        names = next(b.arms for b in blocks() if b.code == code)
        both = []
        for key in names:
            pref, suffix = key.split("_", 1)
            ref = pref + "_" + defaults[code]
            if code == "direitos" and suffix in ("pof", "igual_renda", "comum", "alimentos"):
                ref = pref + "_alimentos"
            if key != ref:
                both.append((key, ref))
            if pref == "c":
                both.extend(
                    (key, v + "_" + suffix) for v in ("l", "h", "f", "p") if v + "_" + suffix in names
                )
        if code == "custos":
            for pref in ("c", "h"):
                both.extend((pref + "_" + k, pref + "_fila_custo") for k in ("reserva", "fila"))
            both.extend(("c_" + k, "l_base") for k in ("alto", "caro", "exagero", "subregistro", "lento"))
    return {a + "-" + b: {a: 1.0, b: -1.0} for a, b in both}


def estimate(data, group, design, metrics):
    code, case, level = group
    matrix = data.table[group]
    x = np.column_stack([data.pair(matrix, w, metrics) for w in design.values()])
    lo, mid, hi = intervals(x)
    nonzero = (x > 1.0e-9).sum(axis=0)
    neg = (x < -1.0e-9).sum(axis=0)
    for i, (name, metric) in enumerate(product(design, metrics)):
        yield dict(
            block=code,
            case=case,
            limit=level,
            comparison=name,
            metric=metric,
            n=len(x),
            difference=mid[i],
            low=lo[i],
            high=hi[i],
            positive=int(nonzero[i]),
            negative=int(neg[i]),
        )


def compare(data):
    # Uma única distribuição do máximo para todas as seis medidas, cinco mercados e quatro tetos.
    tests = {}
    for (b, case, level), m in data.table.items():
        if b == "principal" and case == "media":
            for market in MARKETS:
                for k in PRIMARY:
                    tests[level, "cibcom-" + market, k] = data.pair(m, {"cibcom": 1.0, market: -1.0}, (k,))
    lo, _, hi = common_band(np.column_stack(list(tests.values())))
    joint = {key: (lo[i], hi[i]) for i, key in enumerate(tests)}
    for g in data.table:
        if g[0] != "principal":
            continue
        for row in estimate(data, g, contrasts(g[0]), PRIMARY + OTHER):
            k = (g[2], row["comparison"], row["metric"])
            row["joint_low"], row["joint_high"] = joint.get(k, ("", "")) if g[1] == "media" else ("", "")
            yield row


def factor_rows(data):
    for group in data.table:
        if group[0] == "mecanismos":
            yield from estimate(data, group, factors(), PRIMARY + OTHER)


def secondary_rows(data):
    for group in data.table:
        if group[0] != "principal":
            yield from estimate(data, group, contrasts(group[0]), PRIMARY + OTHER)


def baskets(data):
    rules = protocol()["evaluation"]["thresholds"]
    curves = defaultdict(list)
    for (code, case, level), m in data.table.items():
        if code == "principal" and case == "media":
            for key in m:
                curves[key].append(data.row(code, case, level, key))
    limits = []
    keys = "limit hours_search net_search service service20 d20_60 capacity".split()
    for (key, curve), goal, floor, cap in product(
        curves.items(), rules["coverage"], rules["floor_max"], rules["capacity_min"]
    ):
        row = frontier(curve, goal, floor, cap)
        limits.append(
            dict(
                goal=goal, floor=floor, min_capacity=cap, key=key, **{k: row[k] if row else "" for k in keys}
            )
        )
    matched = []
    for a, b in OFFICIAL:
        low = math.ceil(max(min(v["hours_search"] for v in curves[x]) for x in (a, b)))
        high = math.floor(min(max(v["hours_search"] for v in curves[x]) for x in (a, b)))
        for h in range(low, high + 1):
            va, vb = interpolate(curves[a], h), interpolate(curves[b], h)
            if va is None or vb is None:
                continue
            r = dict(comparison=a + "-" + b, hours=h)
            for k in PRIMARY:
                r["a_" + k], r["b_" + k], r["gap_" + k] = va[k], vb[k], va[k] - vb[k]
            matched.append(r)
    return limits, matched


def greater_half(data):
    pairs = {"equity_end": "equity_begin", "partial_wealth": "wealth_begin"}
    result = []
    for (code, case, level), matrix in data.table.items():
        if code not in ("principal", "propriedade", "longo") or case == "media":
            continue
        for key, x in matrix.items():
            if key in ("cibcom", "base_c") or key.startswith("c_"):
                continue
            for metric in (
                "gross_passive",
                "net_passive",
                "physical_passive",
                "cash_passive",
                "gross_output_passive",
                "equity_end",
                "partial_wealth",
            ):
                if metric not in data.cols:
                    continue
                col = x[:, data.cols[metric]]
                majority = col > 50.0
                before = crossed = ""
                if metric in pairs:
                    start = x[:, data.cols[pairs[metric]]]
                    before = start.mean()
                    crossed = int((majority & (start <= 50.0)).sum())
                result.append(
                    dict(
                        block=code,
                        case=case,
                        limit=level,
                        key=key,
                        metric=metric,
                        n=len(col),
                        initial=before,
                        final=col.mean(),
                        minimum=col.min(),
                        maximum=col.max(),
                        over=int(majority.sum()),
                        crossed=crossed,
                    )
                )
    return result


def timing(events):
    groups = defaultdict(list)
    for r in events:
        groups[r["key"]].append(r)
    result = []
    for key, group in groups.items():
        r = dict(key=key, n=len(group))
        for k in ("shock", "message", "review", "changed", "arrival"):
            v = [int(q[k]) for q in group if int(q[k]) >= 0]
            r[k + "_n"] = len(v)
            r[k + "_min"] = min(v) if v else ""
            r[k] = float(np.median(v)) if v else ""
            r[k + "_max"] = max(v) if v else ""
        result.append(r)
    return result


def summaries(data, events):
    limits, matched = baskets(data)
    yield TABLES[0], list(data.averages())
    yield TABLES[1], list(compare(data))
    yield TABLES[2], list(factor_rows(data))
    yield TABLES[3], list(secondary_rows(data))
    yield TABLES[4], limits
    yield TABLES[5], matched
    yield TABLES[6], greater_half(data)
    yield TABLES[7], timing(events)


def summarize(out):
    data = Data(read_rows(out / GZFILES[0]))
    for filename, rows in summaries(data, read_rows(out / GZFILES[1])):
        write_rows(out / filename, rows)
        print(f"{filename} · {len(rows)} linhas")
