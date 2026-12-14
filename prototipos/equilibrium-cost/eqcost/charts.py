"""Three trajectory charts, light and dark, as hand-written SVG (same palette and conventions as
labval-gpu's charts; the three hues passed the dataviz palette validator in both themes)."""
import math
from pathlib import Path

import numpy as np

from eqcost.model import SHOCK_DAY, SHOCK_DAYS, Config, simulate
from eqcost.report import BASELINE

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  band="#f3f3f3", c1="#257de0", c2="#f47230", c3="#00b894", c4="#f2a600"),
    "dark": dict(surface="#191919", ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                 band="#242424", c1="#338ced", c2="#e76624", c3="#00a888", c4="#d28e05"),
}
W = 900


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(x, y, s, t, size=11, fill="ink2", anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{t[fill]}" '
            f'text-anchor="{anchor}">{_esc(s)}</text>')


def _doc(h, title, desc, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'role="img" font-family="{FONT}">\n<title>{_esc(title)}</title>\n<desc>{_esc(desc)}</desc>\n'
            f'<rect width="{W}" height="{h}" rx="8" fill="{t["surface"]}"/>\n{body}\n</svg>\n')


def _legend(items, x, y, t):
    """items: (label, color) or (label, color, dashed)."""
    out = []
    for label, color, *rest in items:
        dash = ' stroke-dasharray="7 5"' if rest and rest[0] else ""
        out.append(f'<line x1="{x}" y1="{y - 4}" x2="{x + 18}" y2="{y - 4}" stroke="{color}" stroke-width="2"{dash} '
                   f'stroke-linecap="round"/>')
        out.append(_text(x + 24, y, label, t, 12, "ink"))
        x += 24 + len(label) * 12 * 0.56 + 22
    return "\n".join(out)


def _panel(t, x0, y0, w, h, title, series, xr, xticks, yr, yticks, log=False, xtitle=None, bands=(),
           marks=(), right=150):
    """A line panel. series: (xs, ys, color, end_label[, dashed]); xticks/yticks: (value, label);
    bands: (x_from, x_to, label); marks: (x, label) vertical guide lines."""
    px0, px1, py0, py1 = x0 + 56, x0 + w - right, y0 + 28, y0 + h - (40 if xtitle else 24)

    def X(v):
        return px0 + (v - xr[0]) / (xr[1] - xr[0]) * (px1 - px0)

    def Y(v):
        if log:
            v = min(max(v, yr[0]), yr[1])
            return py1 - (math.log10(v) - math.log10(yr[0])) / (math.log10(yr[1]) - math.log10(yr[0])) * (py1 - py0)
        v = min(max(v, yr[0]), yr[1])
        return py1 - (v - yr[0]) / (yr[1] - yr[0]) * (py1 - py0)

    out = [_text(x0 + 4, y0 + 14, title, t, 13, "ink", weight=600)]
    for a, b, label in bands:
        out.append(f'<rect x="{X(a):.1f}" y="{py0}" width="{X(b) - X(a):.1f}" height="{py1 - py0}" fill="{t["band"]}"/>')
        out.append(_text((X(a) + X(b)) / 2, py0 + 12, label, t, 10, anchor="middle"))
    for v, label in yticks:
        out.append(f'<line x1="{px0}" y1="{Y(v):.1f}" x2="{px1}" y2="{Y(v):.1f}" stroke="{t["grid"]}" stroke-width="1"/>')
        out.append(_text(px0 - 8, Y(v) + 4, label, t, 11, anchor="end"))
    for x, label in marks:
        out.append(f'<line x1="{X(x):.1f}" y1="{py0}" x2="{X(x):.1f}" y2="{py1}" stroke="{t["axis"]}" '
                   f'stroke-width="1" stroke-dasharray="3 3"/>')
        if label:
            out.append(_text(X(x) + 3, py1 - 4, label, t, 10))
    out.append(f'<line x1="{px0}" y1="{py1}" x2="{px1}" y2="{py1}" stroke="{t["axis"]}" stroke-width="1"/>')
    for v, label in xticks:
        out.append(_text(X(v), py1 + 16, label, t, 11, anchor="middle"))
    if xtitle:
        out.append(_text((px0 + px1) / 2, py1 + 32, xtitle, t, 11, anchor="middle"))
    ends = []
    for xs, ys, color, label, *rest in series:
        dashed = bool(rest and rest[0])
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in zip(xs, ys))
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"{dash} '
                   f'stroke-linejoin="round" stroke-linecap="round"/>')
        if label:
            ends.append([Y(ys[-1]), label])
    ends.sort()
    for i in range(1, len(ends)):  # keep end labels at least 14 px apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 14)
    overflow = (ends[-1][0] - (py1 - 4)) if ends else 0
    if overflow > 0:  # keep them inside the panel
        for e in ends:
            e[0] -= overflow
    for y, label in ends:
        out.append(_text(px1 + 8, y + 4, label, t, 11, "ink"))
    return "\n".join(out)


def _cfg(**kw) -> Config:
    base = {**BASELINE, "scenario": "supply_shock", "noise": 0.05}
    return Config(**{**base, **kw})


def _rolling(x: np.ndarray, n: int = 30) -> np.ndarray:
    c = np.cumsum(np.insert(x, 0, 0.0))
    out = np.empty_like(x)
    for i in range(x.size):
        lo = max(0, i - n + 1)
        out[i] = (c[i + 1] - c[lo]) / (i + 1 - lo)
    return out


def _shortage(t, theme: str) -> tuple[str, str, str, int]:
    configs = [_cfg(variant=v, epsilon=0.2) for v in ("timed", "oracle", "stockout", "proposed")]
    names = ["time in stock", "full demand (oracle)", "cap on stockout", "queue and stock"]
    short = ["timing", "oracle", "cap", "queue"]
    dashed = [False, True, False, True]
    colors = [t["c2"], t["c1"], t["c3"], t["c4"]]
    tr = simulate(configs)
    days = np.arange(0, 1096)
    unmet = [_rolling(tr.unmet[k, days] / tr.latent[k, days]) for k in range(4)]
    marks = [(364, "replanning"), (729, "replanning")]
    bands = [(SHOCK_DAY, SHOCK_DAY + SHOCK_DAYS, "supply −30%")]
    xt = [(d, f"{d // 365} y" if d else "0") for d in (0, 365, 730, 1095)]
    top = _panel(t, 0, 50, W, 250, "Posted cost P/P* (log scale), demand elasticity 0.2",
                 [(days, tr.cost[k, days], colors[k], f"{short[k]} {tr.cost[k, days[-1]]:.2f}", dashed[k])
                  for k in range(4)],
                 (0, 1095), xt, (0.75, 7), [(0.8, "0.8"), (1, "1"), (2, "2"), (4, "4"), (6, "6")], log=True,
                 bands=bands, marks=marks)
    bottom = _panel(t, 0, 310, W, 230, "Unmet share of latent demand (30-day average)",
                    [(days, unmet[k], colors[k], f"{short[k]} {unmet[k][-1]:.0%}", dashed[k]) for k in range(4)],
                    (0, 1095), xt, (0, 0.12), [(0, "0%"), (0.04, "4%"), (0.08, "8%"), (0.12, "12%")], bands=bands, marks=marks,
                    xtitle="time")
    legend = _legend(list(zip(names, colors, dashed)), 20, 34, t)
    cut = slice(SHOCK_DAY, SHOCK_DAY + SHOCK_DAYS)
    unmet_all = max(tr.unmet[k, days].sum() / tr.latent[k, days].sum() for k in range(4))
    unmet_cut = max(tr.unmet[k, cut].sum() / tr.latent[k, cut].sum() for k in range(4))
    desc = (f"Deliveries fall by 30% for 60 days. With elasticity 0.2 and three days of stock, "
            f"the timing estimate records {tr.stockout[0, days].sum()} stockout days. Across the four "
            f"measurements, at most {unmet_all:.1%} of demand goes unmet over the three years "
            f"({unmet_cut:.1%} during the cut).")
    return legend + "\n" + top + "\n" + bottom, "Four ways to observe a supply cut", desc, 560


def _slow_loop(t, theme: str) -> tuple[str, str, str, int]:
    factors = (0.5, 1.0, 3.0)
    colors = [t["c2"], t["c1"], t["c3"]]
    configs = [_cfg(variant="timed", epsilon=0.5, g=0.3, lag=0, replan=365, elasticity_error=m,
                    scenario="plan_short", stock_days=1000.0, noise=0.0) for m in factors]
    tr = simulate(configs)
    years = np.arange(11)
    days = np.minimum(years * 365, tr.o_planned.shape[1] - 1)
    series = [(np.repeat(years, 2)[1:], np.repeat(tr.o_planned[k, days], 2)[:-1], colors[k],
               f"m {m:g}, factor {1 - 0.5*m:+.2f}", m == 1.0) for k,m in enumerate(factors)]
    xt = [(y, f"{y} y") for y in range(0, 11, 2)]
    yt = [(v, f"{v:g}×") for v in (0.8, 0.9, 1.0, 1.1)]
    body = _panel(t, 0, 50, W, 340, "Orders relative to demand at plan cost, annual forecast, no lag, ample stock",
                  series, (0, 10), xt, (0.78, 1.15), yt, xtitle="years")
    legend = _legend([(f"elasticity estimate ×{m:g}", c, m == 1.0) for m,c in zip(factors, colors)], 60, 34, t)
    desc = ("A good starts 20% below reference demand. With ample stock, no lag and a half step, the ideal "
            "forecast error in logs shrinks by a factor of 0.75, 0.5 or −0.5 each year when estimated "
            "elasticity is half, equal to, or three times actual elasticity.")
    return legend + "\n" + body, "Sensitivity of a single-good forecast", desc, 410


def _fast_loop(t, theme: str) -> tuple[str, str, str, int]:
    gains = (0.5, 1.5, 2.5)
    colors = [t["c1"], t["c2"], t["c3"]]
    configs = [Config(variant="timed", epsilon=1.0, g=g, lag=0, replan=0, reset=False,
                      scenario="demand_up", stock_days=1000.0, noise=0.0, delta_max=0.9) for g in gains]
    tr = simulate(configs)
    days = np.arange(170, 241)
    series = [(days, tr.cost[k, days], colors[k], f"g·ε {g}") for k, g in enumerate(gains)]
    series.append((days, np.full(days.size, 1.2), t["axis"], "equilibrium 1.2", True))
    xt = [(d, f"day {d}") for d in (180, 200, 220, 240)]
    yt = [(v, f"{v:g}") for v in (0.5, 1.0, 1.5, 2.0)]
    body = _panel(t, 0, 50, W, 320, "Equilibrium cost P/P* after demand rises 20% (ε 1, no stockout)",
                  series, (170, 240), xt, (0.4, 2.2), yt, xtitle="time")
    legend = _legend([(f"g·ε {g}", c) for g, c in zip(gains, colors)], 60, 34, t)
    desc = ("With the gain times the demand elasticity at 0.5 the cost climbs to the new equilibrium without "
            "overshooting. At 1.5 it overshoots and settles. At 2.5 it still oscillates at the end. The reference gains "
            "(0.1–0.3) keep g·ε at or below 0.6 for the elasticities simulated.")
    return legend + "\n" + body, "The cost after a demand step", desc, 390


def draw_all(out_dir: Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, build in (("shortage", _shortage), ("slow-loop", _slow_loop), ("fast-loop", _fast_loop)):
        for theme, t in THEMES.items():
            body, title, desc, h = build(t, theme)
            p = out_dir / f"{name}-{theme}.svg"
            p.write_text(_doc(h, title, desc, body, t), encoding="utf-8", newline="\n")
            paths.append(p)
    return paths
