"""The chart of d plan by plan, light and dark, as hand-written SVG with equilibrium-cost's helpers and palette
(whose hues passed the dataviz palette validator in both themes)."""
from pathlib import Path

import planbr  # noqa: F401
from eqcost.charts import THEMES, W, _doc, _legend, _panel
from planbr.data import DAYS
from planbr.economy import EconomySpec, plan_path

CHART_SPEC = dict(budget_mode="plan", scenario="plan_mix", replan=365, elasticity_scale=1.0, noise=0.05)
RULES = (("band", "stock band", "c1"), ("per_class", "by product class", "c3"))


def _d_path(paths: dict, d2015: float, t: dict) -> tuple[str, str, str, int]:
    values = [v for p in paths.values() for v in p["d03"]] + [d2015]
    lo, hi = min(values), max(values)
    step = 0.005 if hi - lo < 0.03 else 0.02 if hi - lo < 0.12 else 0.05
    y0, y1 = step * (int(lo / step) - 1), step * (int(hi / step) + 2)
    yt = [(y0 + k * step, f"{y0 + k * step:.3f}") for k in range(int(round((y1 - y0) / step)) + 1)]
    years = [d / DAYS for d in next(iter(paths.values()))["days"]]
    xt = [(y, f"{y:g} y") for y in range(0, 11, 2)]
    series = [(years, paths[key]["d03"], t[color], f"{label}: {paths[key]['d03'][-1]:.3f}")
              for key, label, color in RULES]
    body = _panel(t, 0, 50, W, 340, "d (net, b 0.3) after a 20% initial error in alternating directions",
                  series, (0, 10), xt, (y0, y1), yt, xtitle="time (a new plan every year; d computed)",
                  marks=[(0.0, f"2015: {d2015:.3f}")], right=210)
    legend = _legend([(label, t[color]) for _key, label, color in RULES], 60, 34, t)
    finals = ", ".join(f"{label} {paths[key]['d03'][-1]:.3f}" for key, label, _c in RULES)
    desc = (f"The deduction d (net reading, b 0.3) of each new plan over 10 years of yearly replanning, with d computed "
            f"by the closure, in an economy where half the 69 goods start planned 20% short and half 20% long. "
            f"With the 2015 plan d is {d2015:.3f}; after the last plan it is {finals}.")
    return legend + "\n" + body, "d plan by plan", desc, 410


def draw_all(out_dir: Path, econ, table, d2015: float) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {key: plan_path(econ, table, EconomySpec(key, **CHART_SPEC)) for key, _l, _c in RULES}
    paths_out = []
    for theme, t in THEMES.items():
        body, title, desc, h = _d_path(paths, d2015, t)
        p = out_dir / f"d-path-{theme}.svg"
        p.write_text(_doc(h, title, desc, body, t), encoding="utf-8", newline="\n")
        paths_out.append(p)
    return paths_out
