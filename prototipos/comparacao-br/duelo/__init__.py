"""Experimento de produção no mesmo ambiente físico do convergence-br."""

import os
import sys
from pathlib import Path

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"
ROOT = Path(__file__).resolve().parents[1]
SIBLING = ROOT.parent / "convergence-br"
if (SIBLING / "convbr").is_dir():
    sys.path.insert(0, str(SIBLING))
