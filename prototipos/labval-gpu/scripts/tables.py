"""Reads results/measurements.txt ("key=value" lines) and writes results/tables.md.

Usage: python scripts/tables.py results/measurements.txt [results/checks.txt]
Medians: Java over 3 loop repetitions, GPU over 5; the original shows its 1st run and the median of
the others. "loop + upload" = loop median + the upload of the same run.
"""
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def read(path):
    lines = []
    for l in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        kv = dict(p.split("=", 1) for p in l.split() if "=" in p)
        # Java warm-up repetitions (--warmup) do not enter the medians
        if "side" in kv and "warmup" not in kv:
            lines.append(kv)
    return lines


def med(xs):
    return statistics.median(xs) if xs else None


def fmt(x, digits=1):
    if x is None:
        return "–"
    if x >= 1000:
        return f"{x:,.0f}"
    return f"{x:.{digits}f}"


def ratio(a, b):
    if a is None or b is None or b == 0:
        return "–"
    r = a / b
    return (f"{r:.1f}" if r < 10 else f"{r:.0f}") + "×"


def collect(lines):
    """loop[(mode, n)] = [ms…]; upload[(mode, n)]; e2e[(mode, n)] = [proc_ms…]; passes; original."""
    loop, upload, e2e, passes = defaultdict(list), {}, defaultdict(list), {}
    orig, orig_default, read_ms = defaultdict(list), {}, {}
    for kv in lines:
        mode, n, run = kv.get("mode"), kv.get("n"), kv.get("run")
        if n is None:
            continue
        n = int(n)
        if run == "loop" and "loop_ms" in kv:
            loop[(mode, n)].append(float(kv["loop_ms"]))
            passes[(mode, n)] = int(kv.get("passes", 0))
        if run == "loop" and "upload_ms" in kv:
            upload[(mode, n)] = float(kv["upload_ms"])
        if run == "e2e" and "proc_ms" in kv and kv.get("exit") == "0":
            e2e[(mode, n)].append(float(kv["proc_ms"]))
        if run == "original" and "proc_ms" in kv:
            if mode == "original" and kv.get("exit") == "0":
                orig[n].append((int(kv["rep"]), float(kv["proc_ms"])))
            elif mode == "original-default":
                orig_default[n] = kv.get("exit")
        if mode == "read" and "read_ms" in kv:
            read_ms[n] = float(kv["read_ms"])
    return loop, upload, e2e, passes, orig, orig_default, read_ms


def checks(path):
    """Largest difference per (criterion, n), from results/checks.txt."""
    c = {}
    if path and Path(path).exists():
        for l in Path(path).read_text(encoding="utf-8").splitlines():
            m = re.match(r"(\S+?)(?:\(.*?\))? n=(\d+) (PASS|FAIL) \(max=([^,]*),", l)
            if m:
                c[(m.group(1), int(m.group(2)))] = (m.group(3), m.group(4))
    return c


def main():
    lines = read(sys.argv[1])
    chk = checks(sys.argv[2] if len(sys.argv) > 2 else "results/checks.txt")
    loop, upload, e2e, passes, orig, orig_default, read_ms = collect(lines)
    out = []

    ns = sorted({n for (m, n) in loop if m == "gs"})
    if ns:
        out.append("## Cockshott's computation, dense (ms)\n")
        out.append("| n | original 1st | original median | read | default options | gs (copy) | gs-transposed "
                   "| gs-blocks-par (all cores) | jacobi-rows (other answer) | GPU same steps: loop | +upload "
                   "| end to end | GPU jgs: loop | +upload | end to end | jgs passes | gs ÷ same steps "
                   "| gs-transposed ÷ same steps | gs-transposed ÷ (same steps+upload) | all cores ÷ same steps "
                   "| all cores ÷ (same steps+upload) | gs-transposed ÷ all cores "
                   "| original ÷ GPU same steps (end to end) | E5 | E2 |")
        out.append("|" + "---|" * 25)
        for n in ns:
            o = sorted(orig.get(n, []))
            o1 = o[0][1] if o and o[0][0] == 1 else None
            om = med([t for r, t in o if r > 1])
            gs, gst, jr = med(loop[("gs", n)]), med(loop[("gs-transposed", n)]), med(loop[("jacobi-rows", n)])
            gbp = med(loop[("gs-blocks-par", n)])
            gb, gj = med(loop[("dense-gs-blocks", n)]), med(loop[("dense-jgs", n)])
            gbu = gb + upload[("dense-gs-blocks", n)] if gb is not None and ("dense-gs-blocks", n) in upload else None
            gju = gj + upload[("dense-jgs", n)] if gj is not None and ("dense-jgs", n) in upload else None
            gb2, gj2 = med(e2e[("dense-gs-blocks", n)]), med(e2e[("dense-jgs", n)])
            e5 = chk.get(("E5", n)) or chk.get(("E5-final", n))
            e2 = chk.get(("E2", n))
            out.append(f"| {n} | {fmt(o1)} | {fmt(om)} | {fmt(read_ms.get(n))} | {orig_default.get(n, '–')} "
                       f"| {fmt(gs)} | {fmt(gst)} | {fmt(gbp)} | {fmt(jr)} | {fmt(gb, 2)} | {fmt(gbu)} | {fmt(gb2)} "
                       f"| {fmt(gj, 2)} | {fmt(gju)} | {fmt(gj2)} | {passes.get(('dense-jgs', n), '–')} "
                       f"| {ratio(gs, gb)} | {ratio(gst, gb)} | {ratio(gst, gbu)} | {ratio(gbp, gb)} | {ratio(gbp, gbu)} "
                       f"| {ratio(gst, gbp)} | {ratio(om or o1, gb2)} "
                       f"| {e5[1] if e5 else '–'} | {e2[1] if e2 else '–'} |")
        out.append("")

    ns = sorted({n for (m, n) in loop if m in ("gs-sparse", "sparse-jgs")})
    if ns:
        out.append("## Cockshott's computation, sparse (ms)\n")
        out.append("| n | gs-sparse (CPU, 11 passes) | jgs-par (all cores) | GPU jgs: loop | +upload | end to end "
                   "| jgs passes (GPU / all cores) | gs-sparse ÷ loop | gs-sparse ÷ (loop+upload) | all cores ÷ loop "
                   "| all cores ÷ (loop+upload) | E3 |")
        out.append("|" + "---|" * 12)
        for n in ns:
            c, g = med(loop[("gs-sparse", n)]), med(loop[("sparse-jgs", n)])
            cp = med(loop[("jgs-par", n)])
            gu = g + upload[("sparse-jgs", n)] if g is not None and ("sparse-jgs", n) in upload else None
            e3 = chk.get(("E3-ii", n))
            out.append(f"| {n} | {fmt(c)} | {fmt(cp)} | {fmt(g, 2)} | {fmt(gu)} | {fmt(med(e2e[('sparse-jgs', n)]))} "
                       f"| {passes.get(('sparse-jgs', n), '–')} / {passes.get(('jgs-par', n), '–')} "
                       f"| {ratio(c, g)} | {ratio(c, gu)} | {ratio(cp, g)} | {ratio(cp, gu)} | {e3[1] if e3 else '–'} |")
        out.append("")

    ns = sorted({n for (m, n) in loop if m in ("cibcom-h", "cibcom-x")})
    if ns:
        out.append("## Cibcom computation, sparse, down to ε = 10⁻⁶ (ms)\n")
        out.append("| n | quantity | CPU (Algoritmos.md) | CPU passes | CPU all cores (Jacobi) | all cores passes "
                   "| GPU: loop | +upload | end to end | GPU passes | CPU ÷ loop | CPU ÷ (loop+upload) "
                   "| all cores ÷ loop | all cores ÷ (loop+upload) |")
        out.append("|" + "---|" * 14)
        for n in ns:
            for q in ("h", "x"):
                m = f"cibcom-{q}"
                # Java and the GPU use the same mode name; split by side
                cpu = med([float(kv["loop_ms"]) for kv in lines if kv.get("mode") == m and kv.get("n") == str(n)
                           and kv.get("side") == "java" and kv.get("run") == "loop" and "loop_ms" in kv])
                pc = next((kv.get("passes") for kv in lines if kv.get("mode") == m and kv.get("n") == str(n)
                           and kv.get("side") == "java" and "loop_ms" in kv), "–")
                gpu = med([float(kv["loop_ms"]) for kv in lines if kv.get("mode") == m and kv.get("n") == str(n)
                           and kv.get("side") == "rust" and kv.get("run") == "loop" and "loop_ms" in kv])
                pg = next((kv.get("passes") for kv in lines if kv.get("mode") == m and kv.get("n") == str(n)
                           and kv.get("side") == "rust" and "loop_ms" in kv), "–")
                gu = gpu + upload[(m, n)] if gpu is not None and (m, n) in upload else None
                par = med(loop[(f"{m}-par", n)])
                pp = passes.get((f"{m}-par", n), "–")
                out.append(f"| {n} | {'H' if q == 'h' else 'x'} | {fmt(cpu)} | {pc} | {fmt(par)} | {pp} | {fmt(gpu, 2)} "
                           f"| {fmt(gu)} | {fmt(med(e2e[(m, n)]))} | {pg} | {ratio(cpu, gpu)} | {ratio(cpu, gu)} "
                           f"| {ratio(par, gpu)} | {ratio(par, gu)} |")
        out.append("")

    dest = Path(sys.argv[1]).with_name("tables.md")
    table = "\n".join(out).rstrip("\n")
    dest.write_text(table + "\n", encoding="utf-8", newline="\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
