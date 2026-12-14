"""Computes the closure and writes the result tables.

Usage: python scripts/run.py [--data DIR] [--out DIR] [--hours-per-year H]
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from closure.report import run  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    parser.add_argument("--hours-per-year", type=float, default=None,
                        help="also show total labour in hours (display only; changes no result)")
    args = parser.parse_args()
    try:
        run(args.data, args.out, args.hours_per_year)
    except (FileNotFoundError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    print(f"wrote {args.out / 'structure.md'}, {args.out / 'closure.md'}, {args.out / 'closure.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
