# Environment to build and run the prototype in Git Bash (Windows). Usage: . scripts/env.sh
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export ROOT
# cargo/rustc (rustup, x86_64-pc-windows-gnu toolchain)
export PATH="$HOME/.cargo/bin:$PATH"
# NVRTC (compiles the CUDA kernels at run time): installed by pip into .deps/cuda-nvrtc
export PATH="$ROOT/.deps/cuda-nvrtc/nvidia/cuda_nvrtc/bin:$PATH"
EXE="$ROOT/target/release/labval-gpu.exe"
BIN_GENERATE="$ROOT/target/release/generate.exe"
JBUILD="$ROOT/java/build"
# the original LabVal.java, compiled unchanged by scripts/fetch-original.sh
ORIG="$ROOT/.deps/original"
# the generated economies, the measurement archives and the temporary files of the runs (git-ignored)
DATA="$ROOT/data"
mkdir -p "$JBUILD" "$ORIG" "$DATA"
# Java classpath: Windows paths separated by ';' (java.exe does not understand /c/...)
CP_JAVA="$(cygpath -w "$JBUILD");$(cygpath -w "$ORIG")"
