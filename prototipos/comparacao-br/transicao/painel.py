"""Um caderno HTML portátil com dados, navegação e gráficos locais."""

from pathlib import Path
from collections import defaultdict
import json
from duelo.design import CASES
from .conferir import HERE, identifier, rows

SERIES = (
    "atual",
    "reserva",
    "protegida",
    "continua",
    "food_atual",
    "food_protegida",
    "fraction",
    "share1",
    "moved",
)
DETAIL = (
    "n",
    "day1",
    "service20_60",
    "food_open",
    "shock20",
    "d20_60",
    "service20_240",
    "service20",
    "service",
    "service_60",
    "effort",
    "volume",
    "labor_per_service",
    "after60",
    "after",
    "moved",
    "moved60",
    "peak",
    "bad60",
    "bad_late",
)
HOUSEHOLDS = tuple(f"{name}{i}" for name in ("group", "early", "volume", "raw60_") for i in range(1, 6))
CHECK = (
    "n",
    "transition",
    "window",
    "long_run",
    "daily60",
    "daily240",
    "all_daily",
    "late_daily",
    "safe_sum",
    "worst_day60",
    "worst_day240",
    "losses_late",
    "worst_rolling",
)
INTERVALS = ("service20_60", "day1", "shock20", "service20", "after", "d20_60")
COMPARE = (
    "atual",
    "mensal_comum",
    "reserva",
    "protegida",
    "mensal15",
    "quinze",
    "cinco",
    "vinte",
    "continua",
    "leilao",
    "leilao_comum",
    "leilao15",
    "voluntario",
    "voluntario_comum",
    "voluntario15",
    "mesmas_horas",
    "gradual",
    "rapida",
)


def script_data(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )


def main_key(r):
    return f"{r['case']}|{r['cap']}|{r['start']}"


def extra_key(r):
    return f"{r['case']}|{r['profile']}|{r['start']}"


def select(r, keys):
    return {k: float(r[k]) for k in keys}


def compare(left, right):
    tol = 1.0e-7
    return int(
        left["service20"] > right["service20"] + tol
        and left["service"] > right["service"] + tol
        and left["d20_60"] <= right["d20_60"] + tol
        and left["labor_per_service"] < right["labor_per_service"] - tol
    )


def model(root):
    main = {}
    extra = {}
    contest = {}
    for r in rows(root, "medias"):
        arm = r["arm"]
        if r["block"] == "principal" and arm in COMPARE:
            item = main.setdefault(main_key(r), dict(stats={}, ci={}, daily={k: [] for k in SERIES}))
            keys = DETAIL + HOUSEHOLDS if arm in ("atual", "reserva", "protegida", "continua") else DETAIL
            item["stats"][arm] = select(r, keys)
        elif r["block"] == "mercados":
            contest.setdefault(r["case"], {})[arm] = select(r, DETAIL)
        elif r["block"] == "ajuste":
            a = extra.setdefault(extra_key(r), {})
            a[arm] = select(r, DETAIL + ("early4", "early5", "group4", "group5"))
    counts = defaultdict(int)
    for r in rows(root, "decisao"):
        arm = r["arm"]
        if r["block"] == "principal" and arm == "protegida":
            main[main_key(r)]["checks"] = select(r, CHECK)
            for k in (
                "transition",
                "window",
                "long_run",
                "daily60",
                "daily240",
                "safe_sum",
                "all_daily",
                "n",
                "losses_late",
            ):
                counts[k] += int(r[k])
            counts["below"] += int(float(r["after"]) < -1.0e-7)
        if r["block"] == "principal" and arm == "continua":
            main[main_key(r)]["continuous"] = select(r, CHECK)
            counts["permanent"] += int(r["all_daily"])
        if r["block"] == "ajuste":
            extra[extra_key(r)][arm].update(select(r, CHECK))
        if r["block"] in ("preferencias", "datas", "resistencia") and arm == "protegida":
            counts[r["block"]] += int(r["transition"])
            counts[r["block"] + "_total"] += 1
    for r in rows(root, "pares"):
        if (
            r["block"] == "principal"
            and r["left"] == "protegida"
            and r["right"] == "atual"
            and r["metric"] in INTERVALS
        ):
            main[main_key(r)]["ci"][r["metric"]] = [float(r["low"]), float(r["high"])]
    for r in rows(root, "dias"):
        s = main[main_key(r)]["daily"]
        for k in SERIES:
            s[k].append(round(float(r[k]) * 1000))
    for item in main.values():
        a = item["stats"]
        counts["monthly"] += compare(a["protegida"], a["mensal_comum"])
        if "leilao" in a:
            for left, suffix in (("protegida", "_comum"), ("quinze", "15"), ("reserva", "")):
                for bench in ("leilao", "voluntario"):
                    counts[bench + suffix] += compare(a[left], a[bench + suffix])
    for a in contest.values():
        for left, suffix in (("reforco", "_reforco"), ("protegida", "_comum"), ("plano35", "35")):
            for bench in ("leilao", "voluntario"):
                counts["food_" + bench + suffix] += compare(a[left], a[bench + suffix])
    return dict(cases=CASES, main=main, extra=extra, contest=contest, counts=dict(counts))


def build(root, dest=None):
    data = model(root)
    web = HERE / "web"

    def source(name):
        return (web / name).read_text("utf8").strip()

    template = source("modelo.html")
    for key, value in (
        ("ID", identifier(root)),
        ("CSS", source("papel.css")),
        ("JS", source("leitura.js")),
        ("JSON", script_data(data)),
    ):
        marker = "{{" + key + "}}"
        if template.count(marker) != 1:
            raise ValueError("Elemento ausente ou repetido no modelo.")
        template = template.replace(marker, value)
    Path(dest or root / "painel.html").write_text(template + "\n", encoding="utf8", newline="\n")
