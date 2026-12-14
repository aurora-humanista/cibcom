"""Moves the earlier lines of one measurement out of results/measurements.txt, so that measuring it again
replaces them instead of mixing two runs in the same medians (scripts/measure.sh calls it once per
measurement it takes).

Usage: python scripts/retire.py MEASUREMENTS ARCHIVE RUN SIDE MODE N

A measurement is (run, side, mode, n): "run=loop side=rust mode=cibcom-h n=10000" is the GPU loop timing of
the H computation at 10⁴ sectors, whatever phase measured it; the Java one (side=java) is another. The lines
moved are appended to ARCHIVE (in data/, outside git).
"""
import sys
from pathlib import Path


def fields(line: str) -> dict[str, str]:
    return dict(p.split("=", 1) for p in line.split() if "=" in p)


def retire(measurements: Path, archive: Path, run: str, side: str, mode: str, n: str) -> int:
    """Moves the lines of (run, side, mode, n) from `measurements` to the end of `archive`; returns how many."""
    if not measurements.exists():
        return 0
    want = {"run": run, "side": side, "mode": mode, "n": n}
    lines = measurements.read_text(encoding="utf-8").splitlines()
    old = [line for line in lines if all(fields(line).get(k) == v for k, v in want.items())]
    if old:
        with open(archive, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(line + "\n" for line in old))
        keep = [line for line in lines if not all(fields(line).get(k) == v for k, v in want.items())]
        with open(measurements, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(line + "\n" for line in keep))
    return len(old)


def main() -> int:
    m, archive, run, side, mode, n = sys.argv[1:7]
    retire(Path(m), Path(archive), run, side, mode, n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
