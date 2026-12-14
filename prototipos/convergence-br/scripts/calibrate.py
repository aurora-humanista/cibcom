"""Rebuild base.json from the local IBGE files used by plan-br."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from convbr.brazil import BASE, calibrate
from planbr.data import load_economy


if __name__ == "__main__":
    calibrate(load_economy())
    print(f"Wrote {BASE}")
