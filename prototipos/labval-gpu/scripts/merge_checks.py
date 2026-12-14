"""Rebuilds results/checks.txt after some criteria were checked again (scripts/run-all.sh, run-final.sh and
run-gpu.sh).

Usage: python scripts/merge_checks.py PREVIOUS NEW OUT [--keep KEY ...]

A line belongs to a criterion and a size: "E4-h-gpu12 n=512 ..." to (E4, 512), "E3-ii(passes=24,…) n=4096
..." to (E3, 4096), "uk n=128 ..." to (UK, 128). Every (criterion, size) in NEW replaces all of its lines in
PREVIOUS, at the place of the first one; every other line of PREVIOUS stays as it is, and the (criterion,
size) pairs that PREVIOUS did not have go at the end. A criterion whose step failed prints one line with a
shorter name ("E4-h n=512 FAIL"), and the run scripts write "<criterion> n=<size> NOT-RUN (printed
nothing; ...)" for a check that printed no line at all; either still replaces the detailed lines of the
earlier run, so an old result never passes for a new one.

With --keep, the only checks of PREVIOUS that stay are the ones the run does not check again: KEY is a
criterion and a size ("E4:10000000") or a criterion at every size ("original"). Any other check line of
PREVIOUS that NEW does not replace is dropped and printed on stderr (a check the script no longer runs);
lines that are not checks stay.

OUT is written to OUT.tmp first and then put in place, so a failed write leaves it as it was. The line on
stdout counts this run's checks (PASS, FAIL, NOT-RUN), the earlier lines kept, with their FAIL and NOT-RUN,
and, with --keep, the lines dropped.
"""
import os
import re
import sys
from pathlib import Path

# the criteria of scripts/check.sh, as the lines they print start
CRITERIA = ("original", "E1-bin", "E1", "jacobi", "memory", "E5", "E2", "not-converge", "nan", "warmup",
            "sparse-perf", "E3", "E4", "residual", "cpu-par", "UK")


def key(line: str) -> tuple[str, str] | None:
    m = re.match(r"(\S+?)(?:\(.*?\))? n=(\d+) ", line)
    if not m:
        return None
    name, n = m.groups()
    low = name.lower()  # "uk" is how check.sh is called, "UK-E1" what it prints
    for c in sorted(CRITERIA, key=len, reverse=True):
        cl = c.lower()
        if low == cl or low.startswith(cl + "-") or low.startswith(cl + "("):
            return c, n
    return name, n


def status(line: str) -> str | None:
    m = re.search(r" n=\d+ (PASS|FAIL|NOT-RUN)\b", line)
    return m.group(1) if m else None


def merge(previous: list[str], new: list[str], keep: list[str] | None = None) \
        -> tuple[list[str], list[str], list[str]]:
    """The merged lines, the lines of PREVIOUS kept in them, and those dropped because KEEP does not list them."""
    fresh: dict[tuple[str, str] | None, list[str]] = {}
    for line in new:
        fresh.setdefault(key(line), []).append(line)

    def kept(k: tuple[str, str] | None) -> bool:
        return keep is None or k is None or k[0] in keep or f"{k[0]}:{k[1]}" in keep

    out, placed, old, dropped = [], set(), [], []
    for line in previous:
        k = key(line)
        if k not in fresh and kept(k):
            out.append(line)
            old.append(line)
        elif k not in fresh:
            dropped.append(line)
        elif k not in placed:
            out += fresh[k]
            placed.add(k)
    out += [line for k, lines in fresh.items() if k not in placed for line in lines]
    return out, old, dropped


def summary(new: list[str], old: list[str], dropped: list[str], with_keep: bool) -> str:
    def count(lines, *which):
        return ", ".join(f"{sum(status(l) == w for l in lines)} {w}" for w in which)
    s = f"{count(new, 'PASS', 'FAIL', 'NOT-RUN')}; {len(old)} earlier lines kept ({count(old, 'FAIL', 'NOT-RUN')})"
    return s + (f", {len(dropped)} dropped" if with_keep else "")


def main() -> int:
    args = sys.argv[1:]
    keep = args[args.index("--keep") + 1:] if "--keep" in args else None
    previous, new = (Path(p).read_text(encoding="utf-8").splitlines() for p in args[:2])
    out, old, dropped = merge(previous, new, keep)
    tmp = Path(args[2] + ".tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(line + "\n" for line in out))
        os.replace(tmp, args[2])
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    for line in dropped:
        print(f"dropped, not checked in this run: {line}", file=sys.stderr)
    print(summary(new, old, dropped, keep is not None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
