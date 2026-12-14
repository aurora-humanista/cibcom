"""Draws the result charts as SVG, in a light and a dark version, from results/measurements.txt and
results/host-prep-before.txt, into results/charts/. Usage: python scripts/charts.py

Charts:
  dense  - the same computation as Cockshott (11 passes), whole program and passes only
  sparse - CPU against GPU at scale (10⁴ to 10⁷ sectors), one panel per computation
  host   - where the time goes at 10⁷ sectors, before and after the host-side change
Colors come from the validated default palette of the dataviz method (slots in palette order).
"""
import math
import statistics
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables  # noqa: E402  (read() and med() of the same records the tables use)

ROOT = Path(__file__).resolve().parent.parent
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  gpu="#257de0", cockshott="#f47230", cpu="#00b894", gpu_copy="#f2a600",
                  read="#f2a600", build="#00b894", setup="#f47230", passes="#257de0", other="#c2c2c2",
                  on_read="#0b0b0b", on_fill="#ffffff"),
    "dark": dict(surface="#191919", ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                 gpu="#338ced", cockshott="#e76624", cpu="#00a888", gpu_copy="#d28e05",
                 read="#d28e05", build="#00a888", setup="#e76624", passes="#338ced", other="#5c5c5c",
                 on_read="#0b0b0b", on_fill="#ffffff"),
}


# --- data ------------------------------------------------------------------------------------

def load():
    lines = tables.read(ROOT / "results" / "measurements.txt")

    def pick(**kv):
        return [l for l in lines if all(l.get(k) == v for k, v in kv.items())]

    def loop(mode, n, side=None):
        sel = [l for l in pick(run="loop", mode=mode, n=str(n)) if "loop_ms" in l and (side is None or l["side"] == side)]
        return tables.med([float(l["loop_ms"]) for l in sel])

    def e2e(mode, n):
        return tables.med([float(l["proc_ms"]) for l in pick(run="e2e", mode=mode, n=str(n)) if l.get("exit") == "0" and "proc_ms" in l])

    def original(n):
        sel = pick(run="original", mode="original", n=str(n))
        return tables.med([float(l["proc_ms"]) for l in sel if l.get("exit") == "0" and int(l["rep"]) > 1])

    upload = tables.collect(lines)[1]

    def with_copy(mode, n, side=None):
        """Passes + the upload of the same run, as the "+upload" column of tables.md."""
        v, u = loop(mode, n, side), upload.get((mode, n))
        return v + u if v is not None and u is not None else None

    dense_n = [129, 256, 512, 1024, 2048, 4096, 8192, 16384]
    sparse_n = [10000, 100000, 1000000, 10000000]
    d = {
        "dense_n": dense_n,
        "original": {n: original(n) for n in dense_n},
        "gpu_e2e": {n: e2e("dense-gs-blocks", n) for n in dense_n},
        "his_loop": {n: loop("gs", n) for n in dense_n},
        "cpu_loop": {n: loop("gs-transposed", n) for n in dense_n},
        "cpu_par": {n: loop("gs-blocks-par", n) for n in dense_n},
        "gpu_loop": {n: loop("dense-gs-blocks", n) for n in dense_n},
        "gpu_copy": {n: with_copy("dense-gs-blocks", n) for n in dense_n},
        "sparse_n": sparse_n,
        "sparse": {
            # (CPU 1 core, GPU passes, GPU passes + copy, CPU all cores)
            key: ({n: loop(cmode, n, cside) for n in sparse_n}, {n: loop(gmode, n, "rust") for n in sparse_n},
                  {n: with_copy(gmode, n, "rust") for n in sparse_n}, {n: loop(pmode, n, "java") for n in sparse_n})
            for key, cmode, cside, gmode, pmode in (("jgs", "gs-sparse", None, "sparse-jgs", "jgs-par"),
                                                    ("h", "cibcom-h", "java", "cibcom-h", "cibcom-h-par"),
                                                    ("x", "cibcom-x", "java", "cibcom-x", "cibcom-x-par"))
        },
    }

    # where the time goes at 10⁷: after = medians of the e2e runs; before = the instrumented run
    def phases(rows):
        def m(key):
            return statistics.median([float(r[key]) for r in rows if key in r])
        read, prep, total = m("read_ms"), m("prepare_ms"), m("total_ms")
        setup = m("context_ms") + m("nvrtc_ms") + m("upload_ms")
        passes = m("loop_ms")
        return dict(read=read, build=prep, setup=setup, passes=passes, other=total - read - prep - setup - passes, total=total)

    before = {}
    for raw in (ROOT / "results" / "host-prep-before.txt").read_text(encoding="utf-8").splitlines():
        if raw.strip() and not raw.startswith("#"):
            kv = dict(p.split("=", 1) for p in raw.split() if "=" in p)
            before[kv["mode"]] = phases([kv])
    after = {}
    for q in ("cibcom-h", "cibcom-x"):
        rows = [l for l in pick(phase="gpu-sparse", run="e2e", mode=q, n="10000000")]
        if rows:
            after[q] = phases(rows)
    # without the end-to-end GPU runs at 10⁷ (bash scripts/run-all.sh large), there is no host chart
    d["host"] = {"before": before, "after": after} if len(after) == 2 else None
    return d


# --- drawing helpers -------------------------------------------------------------------------

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, t, size=11, fill="ink2", anchor="start", weight=400, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{t[fill]}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def text_width(s, size):
    return len(s) * size * 0.56


def fmt_ms(v):
    if v >= 1000:
        s = f"{v / 1000:g}"
        return f"{s} s"
    return f"{v:g} ms"


def svg_doc(w, h, title, desc, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" font-family="{FONT}">\n<title>{esc(title)}</title>\n<desc>{esc(desc)}</desc>\n'
            f'<rect width="{w}" height="{h}" rx="8" fill="{t["surface"]}"/>\n{body}\n</svg>\n')


def marker(cx, cy, color, kind, t):
    """A data marker with a 2px surface ring: a circle, or a square (the second encoding when two
    series share a hue)."""
    if kind == "square":
        return (f'<rect x="{cx - 4.5:.1f}" y="{cy - 4.5:.1f}" width="9" height="9" rx="1.5" fill="{color}" '
                f'stroke="{t["surface"]}" stroke-width="2"/>')
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{color}" stroke="{t["surface"]}" stroke-width="2"/>'


def legend(items, x, y, t, gap=22):
    """items: (label, color, kind) with kind 'line', 'square' (line with square markers) or 'box'."""
    out = []
    for label, color, kind in items:
        if kind in ("line", "square"):
            out.append(f'<line x1="{x}" y1="{y - 4}" x2="{x + 18}" y2="{y - 4}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')
            out.append(marker(x + 9, y - 4, color, kind, t))
            x += 24
        else:
            out.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="3" fill="{color}"/>')
            x += 18
        out.append(text(x, y, label, t, 12, "ink"))
        x += text_width(label, 12) + gap
    return "\n".join(out)


def log_panel(t, x0, y0, w, h, title, series, xticks, xlabel, ylim, ylabels, notes=(), right=84, xtitle=None):
    """A log-log line panel. series: dicts(name, color, pts={x: y}, end=label|None, end_at=x|None).
    notes: (x, y, text, anchor, dy) in data coordinates."""
    px0, px1 = x0 + 56, x0 + w - right
    py0, py1 = y0 + 30, y0 + h - (44 if xtitle else 26)
    lx0, lx1 = math.log10(xticks[0]), math.log10(xticks[-1])
    ly0, ly1 = math.log10(ylim[0]), math.log10(ylim[1])

    def X(v):
        return px0 + (math.log10(v) - lx0) / (lx1 - lx0) * (px1 - px0)

    def Y(v):
        return py1 - (math.log10(v) - ly0) / (ly1 - ly0) * (py1 - py0)

    out = [text(x0 + 4, y0 + 14, title, t, 13, "ink", weight=600)]
    for v in ylabels:
        out.append(f'<line x1="{px0}" y1="{Y(v):.1f}" x2="{px1}" y2="{Y(v):.1f}" stroke="{t["grid"]}" stroke-width="1"/>')
        out.append(text(px0 - 8, Y(v) + 4, fmt_ms(v), t, 11, anchor="end", extra='font-variant-numeric="tabular-nums"'))
    out.append(f'<line x1="{px0}" y1="{py1}" x2="{px1}" y2="{py1}" stroke="{t["axis"]}" stroke-width="1"/>')
    for v in xticks:
        out.append(text(X(v), py1 + 16, xlabel(v), t, 11, anchor="middle", extra='font-variant-numeric="tabular-nums"'))
    if xtitle:
        out.append(text((px0 + px1) / 2, py1 + 34, xtitle, t, 11, anchor="middle"))
    for s in series:
        pts = [(X(x), Y(y)) for x, y in sorted(s["pts"].items()) if y]
        path = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        out.append(f'<polyline points="{path}" fill="none" stroke="{s["color"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        for px, py in pts:
            out.append(marker(px, py, s["color"], s.get("marker", "circle"), t))
        if s.get("end") and pts:
            ex = s.get("end_at") or max(x for x, y in s["pts"].items() if y)  # the last size measured
            lines = s["end"] if isinstance(s["end"], list) else [s["end"]]
            for i, line in enumerate(lines):
                out.append(text(X(ex) + 9, Y(s["pts"][ex]) + 4 + s.get("end_dy", 0) + 13 * i, line, t, 11,
                                "ink" if i == 0 else "ink2"))
    for x, y, s, anchor, dy in notes:
        lines = s if isinstance(s, list) else [s]
        for i, line in enumerate(lines):
            out.append(text(X(x), Y(y) + dy + 13 * i, line, t, 11, anchor=anchor))
    return "\n".join(out)


def k(v):
    return {10000: "10K", 100000: "100K", 1000000: "1M", 10000000: "10M"}.get(v, f"{v:,}")


def ratio(a, b):
    if a is None or not b:
        return "–"
    r = a / b
    return f"{r:.1f}×" if r < 10 else f"{r:.0f}×"


# --- charts ----------------------------------------------------------------------------------

def chart_dense(d, t):
    n = d["dense_n"]
    W, H = 900, 440
    ylim, ylab = (0.1, 100000), [0.1, 1, 10, 100, 1000, 10000, 100000]
    orig = {x: v for x, v in d["original"].items() if v}
    last_orig = max(orig)
    fails = [x for x in n if x > last_orig]  # the sizes where his program did not finish
    gl, gc = d["gpu_loop"], d["gpu_copy"]
    his, cpu, cpar = d["his_loop"], d["cpu_loop"], d["cpu_par"]
    # the right panel's labels and the description compare at the largest size with both GPU timings
    big = max((x for x in n if gl[x] and gc[x]), default=n[-1])
    gpu_at_big = bool(gl[big] and gc[big])

    def end(c, first):
        """The end label of the CPU line c: its times over the GPU's at `big`, only if the line ends there."""
        if not (gpu_at_big and c[big]) or max(x for x in n if c[x]) != big:
            return None
        return [f"{first} {ratio(c[big], gl[big])}", f"with copy {ratio(c[big], gc[big])}"]

    def beats(c, who):
        """From which size on the GPU passes beat the CPU loop c at every larger size (only sizes where both
        were timed); if the GPU loses at the largest, the sizes where it wins."""
        sizes = [x for x in n if gl[x] and c[x]]
        if not sizes:
            return f"{who} (not measured)"
        v = min((x for x in sizes if all(gl[m] < c[m] for m in sizes if m >= x)), default=None)
        if v is not None:
            return f"{who} from {v:,} sectors"
        wins = [f"{x:,}" for x in sizes if gl[x] < c[x]]
        if not wins:
            return f"{who} at no size measured"
        listed = wins[0] if len(wins) == 1 else ", ".join(wins[:-1]) + " and " + wins[-1]
        return f"{who} at {listed} sectors but not at {sizes[-1]:,}"
    # up to which size the CPU loop on one core still beats the GPU passes plus the copy
    cpu_beats_copy = max((x for x in n if cpu[x] and gc[x] and cpu[x] < gc[x]), default=None)
    slower = f'{ratio(orig[last_orig], d["gpu_e2e"][last_orig])} slower'
    a = log_panel(t, 0, 40, 450, H - 40, "Whole program: read the data and do the 11 passes", [
        dict(name="his", color=t["cockshott"], pts=orig, end=slower, end_at=last_orig),
        dict(name="gpu", color=t["gpu"], pts=d["gpu_e2e"]),
    ], n, lambda v: f"{v:,}", ylim, ylab,
        notes=[(fails[0], 75000, f"his program fails at {fails[0]:,}", "end", 0)] if fails else [], right=40,
        xtitle="sectors (dense)")
    b = log_panel(t, 450, 40, 450, H - 40, "The 11 passes (× = times the GPU's time)", [
        dict(name="his", color=t["cockshott"], pts=his, end_at=big, end=end(his, "his loop")),
        dict(name="cpu", color=t["cpu"], pts=cpu, end_dy=-17, end_at=big, end=end(cpu, "1 core")),
        dict(name="cpu_par", color=t["cpu"], pts=cpar, marker="square", end_dy=15, end_at=big, end=end(cpar, "all cores")),
        dict(name="gpu", color=t["gpu"], pts=gl),
        dict(name="gpu_copy", color=t["gpu_copy"], pts=gc),
    ], n, lambda v: f"{v:,}", ylim, ylab,
        notes=[(cpu_beats_copy, 12, f"even at {cpu_beats_copy:,}", "start", 0)] if cpu_beats_copy else [],
        xtitle="sectors (dense)", right=112)
    lg = legend([("Cockshott's code", t["cockshott"], "line"),
                 ("CPU, his loop in order: 1 core", t["cpu"], "line"),
                 ("all cores", t["cpu"], "square"),
                 ("GPU, same 11 passes", t["gpu"], "line"),
                 ("+ copy to the GPU", t["gpu_copy"], "line")], 14, 22, t, 18)
    # the comparisons at `big`, each only where both times exist
    at_big = [f"his loop as written takes {ratio(his[big], gl[big])} the GPU's time "
              f"({ratio(his[big], gc[big])} counting the copy)"] if gpu_at_big and his[big] else []
    cpus = [f"{ratio(c[big], gl[big])} on {who} ({ratio(c[big], gc[big])} with the copy)"
            for c, who in ((cpu, "one core"), (cpar, "all cores")) if gpu_at_big and c[big]]
    if cpus:
        at_big.append("a CPU loop reading the matrix in order takes " + " and ".join(cpus))
    desc = ("Time against number of sectors, both on log scales. Left: whole program, Cockshott's LabVal.java "
            f"against the GPU version doing the same 11 passes; his program is {slower} at {last_orig:,} sectors"
            + (f" and does not run at {fails[0]:,}" if fails else "")
            + ". Right: the 11 passes, and the passes plus copying the matrix to the GPU. "
            + (f"At {big:,} sectors " + "; ".join(at_big) + ". " if at_big else "")
            + f"The GPU passes are faster than the CPU loop {beats(cpu, 'on one core')} and "
            + f"{beats(cpar, 'than all cores')}.")
    return svg_doc(W, H, "Same computation as Cockshott: time by size", desc, "\n".join([lg, a, b]), t)


def chart_sparse(d, t):
    n = d["sparse_n"]
    W, H = 900, 400
    ylim, ylab = (1, 100000), [1, 10, 100, 1000, 10000, 100000]
    titles = {"jgs": "Cockshott's computation*", "h": "Cibcom: embodied hours H", "x": "Cibcom: material balance x"}
    panels = []
    for i, key in enumerate(("jgs", "h", "x")):
        cpu, gpu, copy, cpar = d["sparse"][key]
        cpu = {x: v for x, v in cpu.items() if v}
        cpar = {x: v for x, v in cpar.items() if v}
        p_last = max(x for x in cpar if gpu.get(x))  # the largest size measured on all cores and on the GPU
        g_last = max(x for x, v in gpu.items() if v)
        panels.append(log_panel(t, i * 300, 40, 300, H - 70, titles[key], [
            dict(name="cpu", color=t["cpu"], pts=cpu),
            dict(name="cpu_par", color=t["cpu"], pts=cpar, marker="square", end=f"{cpar[p_last] / 1000:.1f} s"),
            dict(name="gpu", color=t["gpu"], pts=gpu, end=f"{gpu[g_last] / 1000:.1f} s", end_dy=8),
            dict(name="gpu_copy", color=t["gpu_copy"], pts=copy, end=f"{copy[g_last] / 1000:.1f} s", end_dy=-4),
        ], n, k, ylim, ylab,
            notes=[(p_last, cpar[p_last], [f"all cores {ratio(cpar[p_last], gpu[p_last])}",
                                          f"with copy {ratio(cpar[p_last], copy[p_last])}"], "end", -22)],
            right=46, xtitle="sectors (sparse)"))
    lg = legend([("CPU, 1 core (to 1M)", t["cpu"], "line"), ("CPU, all cores", t["cpu"], "square"),
                 ("GPU, passes", t["gpu"], "line"), ("GPU, passes + copy to the GPU", t["gpu_copy"], "line")], 14, 22, t)
    foot = text(14, H - 10, "*CPU 1 core: his loop over the non-zeros, 11 passes; CPU all cores and GPU: the same end point, "
                "30 passes. Cibcom: ε = 10⁻⁶. × = times the GPU's time.", t, 11)
    j, h, x = (d["sparse"][q] for q in ("jgs", "h", "x"))
    words = {10000: "10 thousand", 100000: "100 thousand", 1000000: "1 million", 10000000: "10 million"}
    # the largest size with every timing (10⁷ only after bash scripts/run-all.sh large), then 1 million
    b = max(s for s in n if all(q[i].get(s) for q in (j, h, x) for i in (1, 2, 3)))
    m = 1000000
    # at the smallest size: is the copy alone (passes + copy, less the passes) longer than the CPU computation,
    # on one core (index 0) and on all cores (index 3), in all three panels?
    s = n[0]

    def copy_longer(i):
        return all(q[i].get(s) and q[2].get(s) and q[1].get(s) and q[2][s] - q[1][s] > q[i][s] for q in (j, h, x))
    on = {(True, True): ", on one core or on all cores", (True, False): " on one core",
          (False, True): " on all cores"}.get((copy_longer(0), copy_longer(3)))
    copy = (f"At {words[s]} sectors the copy alone takes longer than the whole CPU computation{on}. "
            if on else "")
    desc = ("Time of the passes against number of sectors, log scales, three panels: the CPU on one core and on all "
            f"cores, the GPU, and the GPU plus copying the data to it. {copy}At {words[b]} sectors the CPU on all cores takes "
            f"{ratio(j[3][b], j[1][b])}, {ratio(h[3][b], h[1][b])} and {ratio(x[3][b], x[1][b])} the GPU's time for "
            f"Cockshott's computation, H and x ({ratio(j[3][b], j[2][b])}, {ratio(h[3][b], h[2][b])} and "
            f"{ratio(x[3][b], x[2][b])} counting the copy)"
            + (f"; at 1 million, {ratio(j[3][m], j[1][m])}, {ratio(h[3][m], h[1][m])} and {ratio(x[3][m], x[1][m])}."
               if b > m else "."))
    return svg_doc(W, H, "CPU against GPU at scale", desc, "\n".join([lg] + panels + [foot]), t)


def chart_host(d, t):
    W, H = 900, 270
    rows = [("H, before", d["host"]["before"]["cibcom-h"]), ("H, after", d["host"]["after"]["cibcom-h"]),
            ("x, before", d["host"]["before"]["cibcom-x"]), ("x, after", d["host"]["after"]["cibcom-x"])]
    keys = [("read", "Reading economy.bin"), ("build", "Building A (CPU)"),
            ("setup", "GPU setup: context, compile, upload"), ("passes", "GPU passes"), ("other", "Other")]
    px0, px1, xmax = 92, 840, 25000
    out = [legend([(lab, t[key], "box") for key, lab in keys], 14, 24, t, 16)]
    top, bh, step = 58, 22, 36
    ys = [top, top + step, top + 2 * step + 14, top + 3 * step + 14]
    axis_y = ys[-1] + bh + 14

    def X(v):
        return px0 + v / xmax * (px1 - px0)

    for s in range(0, 25001, 5000):
        out.append(f'<line x1="{X(s):.1f}" y1="{top - 8}" x2="{X(s):.1f}" y2="{axis_y}" stroke="{t["grid"]}" stroke-width="1"/>')
        out.append(text(X(s), axis_y + 16, f"{s // 1000} s", t, 11, anchor="middle", extra='font-variant-numeric="tabular-nums"'))
    for (label, ph), y in zip(rows, ys):
        out.append(text(px0 - 10, y + bh / 2 + 4, label, t, 12, "ink", anchor="end"))
        x = 0.0
        segs = [(key, ph[key]) for key, _ in keys if ph[key] > 0]
        for j, (key, v) in enumerate(segs):
            x0, x1 = X(x), X(x + v)
            last = j == len(segs) - 1
            w = max(0.0, x1 - x0 - (0 if last else 2))
            if last and w > 4:
                out.append(f'<path d="M{x0:.1f},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v{bh - 8} a4,4 0 0 1 -4,4 h{-(w - 4):.1f} z" fill="{t[key]}"/>')
            else:
                out.append(f'<rect x="{x0:.1f}" y="{y}" width="{w:.1f}" height="{bh}" fill="{t[key]}"/>')
            lab = f"{v / 1000:.1f} s"
            if w >= text_width(lab, 11) + 10 and key != "other":
                ink = t["on_read"] if key == "read" else t["on_fill"]
                out.append(f'<text x="{x0 + 5:.1f}" y="{y + bh / 2 + 4}" font-size="11" fill="{ink}" font-variant-numeric="tabular-nums">{lab}</text>')
            x += v
        out.append(text(X(ph["total"]) + 8, y + bh / 2 + 4, f'{ph["total"] / 1000:.1f} s', t, 12, "ink"))
    out.append(text(14, H - 10, "10 million sectors, time inside the program. Before: one instrumented run of the old code. "
                    "After: median of 5 runs.", t, 11))
    hb, ha = d["host"]["before"], d["host"]["after"]
    desc = (f'Stacked bars of where the time goes at 10 million sectors. H: {hb["cibcom-h"]["total"] / 1000:.1f} s before, '
            f'{ha["cibcom-h"]["total"] / 1000:.1f} s after. x: {hb["cibcom-x"]["total"] / 1000:.1f} s before, '
            f'{ha["cibcom-x"]["total"] / 1000:.1f} s after; building A for x went from '
            f'{hb["cibcom-x"]["build"] / 1000:.1f} s to {ha["cibcom-x"]["build"] / 1000:.1f} s. The GPU passes take about '
            f'1 second in every case.')
    return svg_doc(W, H, "Where the time goes at 10 million sectors", desc, "\n".join(out), t)


def main():
    """Draws every chart it can. Returns 1 if one failed (an earlier file of it stays, or there is none), or if
    the host chart, which needs the 10⁷ runs, was skipped while an earlier file of it stays."""
    d = load()
    out = ROOT / "results" / "charts"
    out.mkdir(parents=True, exist_ok=True)
    status = 0
    for name, fn in (("dense", chart_dense), ("sparse", chart_sparse), ("host", chart_host)):
        if name == "host" and d["host"] is None:
            print("host chart not drawn: measurements.txt has no end-to-end GPU runs at 10^7 sectors "
                  "(bash scripts/run-all.sh large measures them)", file=sys.stderr)
            for p in (out / f"host-{theme}.svg" for theme in THEMES):
                if p.exists():
                    print(f"{p.relative_to(ROOT).as_posix()} not redrawn: the file is from an earlier run", file=sys.stderr)
                    status = 1
            continue
        for theme, t in THEMES.items():
            p = out / f"{name}-{theme}.svg"
            try:
                svg = fn(d, t)  # drawn before the file is opened, so a failure leaves the old chart in place
            except Exception:
                traceback.print_exc()
                print(f"{p.relative_to(ROOT).as_posix()} " + ("not redrawn: the file is from an earlier run" if p.exists()
                                                             else "not drawn (no earlier file)"), file=sys.stderr)
                status = 1
                continue
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(svg)
            print(p.relative_to(ROOT).as_posix())
    return status


if __name__ == "__main__":
    sys.exit(main())
