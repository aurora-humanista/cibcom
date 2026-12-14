"""Rebuild all study files from the local synthetic assumptions."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ferrovia.experiments import build  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    data = build(args.out)
    print(f"{data['grid']['count']} cenários, {data['summaries'][0]['count']} corredores por regra")
    print(args.out / "painel.html")
