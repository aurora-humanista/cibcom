"""Experiments on production feedback and feasible plans."""

import sys
from pathlib import Path

# planbr imports the other two sibling prototypes in turn.
_sibling = str(Path(__file__).resolve().parents[2] / "plan-br")
if _sibling not in sys.path:
    sys.path.insert(0, _sibling)

import planbr  # noqa: E402, F401  (register the other sibling packages)
