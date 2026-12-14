"""Runs the scenario grid and writes the result tables.

Usage: python scripts/run.py [--out DIR]
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eqcost.charts import draw_all  # noqa: E402
from eqcost.report import run  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    run(args.out)
    charts = draw_all(args.out / "charts")
    print(f"wrote {args.out / 'runs.csv'}, {args.out / 'summary.md'} and {len(charts)} charts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
