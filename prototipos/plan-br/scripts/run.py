"""Runs the grid of economies and writes results/.

Usage: python scripts/run.py [--out DIR]   (needs closure-br's data/: run closure-br's scripts/fetch.py)
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from planbr.data import DATA_DIR  # noqa: E402
from planbr.report import grid, run  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if not (DATA_DIR / "mip2015_67.ods").exists():
        print(f"missing {DATA_DIR}: run python scripts/fetch.py in prototipos/closure-br first", file=sys.stderr)
        return 1
    start = time.time()
    run(args.out, DATA_DIR)
    print(f"wrote {args.out} ({len(grid())} economies) in {time.time() - start:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
