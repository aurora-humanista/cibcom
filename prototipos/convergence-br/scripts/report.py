"""Build the offline explorer and tables from a full results directory."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from convbr.report import write_report  # noqa: E402


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    write_report(args.directory)
    print(f"Wrote {args.directory / 'summary.md'} and {args.directory / 'painel.html'}")
