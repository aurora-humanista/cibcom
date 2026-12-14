"""plan-br: Cibcom's production plan with many goods on Brazil's 2015 input-output structure.

The prototype reuses the other two: closure-br (the IBGE readers, Leontief and the closure) and
equilibrium-cost (the day-by-day simulator of the equilibrium-cost rule). Both are put on sys.path here.
"""
import sys
from pathlib import Path

PROTOTYPES = Path(__file__).resolve().parents[2]
for _name in ("closure-br", "equilibrium-cost"):
    _path = str(PROTOTYPES / _name)
    if _path not in sys.path:
        sys.path.insert(0, _path)
