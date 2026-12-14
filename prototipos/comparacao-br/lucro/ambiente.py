"""Ensaio independente de decisão por lucro. Reutiliza os bens e a avaliação do duelo."""

import os
import sys
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

# A inicialização de duelo também registra o projeto vizinho convergence-br.
# Deve acontecer antes de qualquer importação de convbr, inclusive pela CLI.
import duelo  # noqa: E402, F401
