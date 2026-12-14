#!/usr/bin/env bash
# Builds the Rust/CUDA side and the Java side. Usage: bash scripts/build.sh
set -euo pipefail
. "$(dirname "$0")/env.sh"
if [ ! -f "$ROOT/.deps/cuda-nvrtc/nvidia/cuda_nvrtc/bin/nvrtc64_120_0.dll" ]; then
  echo "installing NVRTC into .deps/cuda-nvrtc (pip, ~180 MB)"
  python -m pip install --quiet --disable-pip-version-check --target "$ROOT/.deps/cuda-nvrtc" "nvidia-cuda-nvrtc-cu12==12.9.86"
fi
(cd "$ROOT" && cargo build --release)
# Java side: needs the compiled original (CockshottReader uses his csvfilereader)
if [ -d "$ROOT/java/src" ]; then
  [ -f "$ORIG/planning/csvfilereader.class" ] || bash "$ROOT/scripts/fetch-original.sh"
  sources=$(find "$ROOT/java/src" "$ROOT/java/test" -name '*.java' 2>/dev/null | while read -r f; do cygpath -w "$f"; done)
  # shellcheck disable=SC2086
  javac -encoding UTF-8 -nowarn -cp "$CP_JAVA" -d "$(cygpath -w "$JBUILD")" $sources
fi
echo "ok: $EXE and $JBUILD"
