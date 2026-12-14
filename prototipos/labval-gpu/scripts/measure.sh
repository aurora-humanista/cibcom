#!/usr/bin/env bash
# Measures times and writes the "key=value" lines to results/measurements.txt. Measuring something again
# replaces its earlier lines (the same run, side, mode and size, whatever phase measured them), which go
# to data/measurements-previous.txt, outside git: the medians never mix two runs, and what this call does
# not measure stays as it was.
# Usage: bash scripts/measure.sh <cockshott-dense|java|cpu-par|gpu-dense|gpu-sparse|uk|sparse|cibcom> [sizes in SIZES="…"]
# Every line gets the prefix "phase=<p> run=<loop|e2e|original>" so tables.py can separate the
# loop repetitions (median of 3 in Java, of 5 on the GPU) from the end-to-end runs.
set -uo pipefail
. "$(dirname "$0")/env.sh"
phase=${1:?phase}
M="$ROOT/results/measurements.txt"
mkdir -p "$ROOT/results"
TMP="$DATA/measure.tmp"
ARCHIVE="$DATA/measurements-previous.txt"
now() { date +%s%N; }
declare -A retired=()

# runs a command (cwd = $d), keeps its stderr with the prefix plus a proc_ms line timed from outside
record() { # run side mode n rep -- command...
  local run=$1 side=$2 mode=$3 n=$4 rep=$5
  shift 6
  local t0 t1 rc
  # the first time this call measures (run, side, mode, n), the earlier lines of it leave the file
  if [ -z "${retired["$run $side $mode $n"]:-}" ]; then
    python "$ROOT/scripts/retire.py" "$(cygpath -w "$M")" "$(cygpath -w "$ARCHIVE")" "$run" "$side" "$mode" "$n"
    retired["$run $side $mode $n"]=1
  fi
  t0=$(now)
  (cd "$d" && "$@") > /dev/null 2> "$TMP"
  rc=$?
  t1=$(now)
  sed "s/^/phase=$phase run=$run /" "$TMP" | grep "side=" >> "$M"
  echo "phase=$phase run=$run side=$side mode=$mode n=$n rep=$rep proc_ms=$(( (t1 - t0) / 1000000 )) exit=$rc" >> "$M"
  return $rc
}
java_cp() { java -Xmx24g -Xss256m -cp "$CP_JAVA" "$@"; }

measure_dense() { # n (uses $d): original, loop copy, well-written CPU and the two GPU versions
      local n=$1 rep m tol
      # the original: 1st run + 3, and one with the default JVM options
      for rep in 1 2 3 4; do
        record original original original "$n" "$rep" -- timeout 900 java -Xmx24g -Xss256m \
          -cp "$(cygpath -w "$ORIG")" planning.LabVal capital.csv input_output.csv || break
      done
      record original original original-default "$n" 1 -- timeout 900 java \
        -cp "$(cygpath -w "$ORIG")" planning.LabVal capital.csv input_output.csv
      record original original read "$n" 1 -- java_cp planning.ReaderTimer capital.csv input_output.csv
      for m in gs gs-transposed jacobi-rows; do
        record loop java "$m" "$n" 0 -- java_cp labval.LabValCopy --mode "$m" --input economy.bin --warmup 2 --reps 3
      done
      for m in dense-gs-blocks dense-jgs; do
        tol=""; [ "$m" = dense-jgs ] && tol="--tol 1e-13"
        # shellcheck disable=SC2086
        record loop rust "$m" "$n" 0 -- "$EXE" --mode "$m" --input economy.bin --reps 5 $tol
        for rep in 1 2 3 4 5; do
          # shellcheck disable=SC2086
          record e2e rust "$m" "$n" "$rep" -- "$EXE" --mode "$m" --input economy.bin --reps 1 $tol
        done
      done
}

case "$phase" in
  cockshott-dense)
    for n in ${SIZES:-129 256 512 1024 2048 4096 8192 16384}; do
      echo "measure: dense $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" dense --csv)
      measure_dense "$n"
    done
    ;;
  java)
    # only the Java references (loop copy, well-written CPU, sparse and cibcom), with warm-up
    for n in ${SIZES:-128 129 256 512 1024 2048 4096 8192 16384}; do
      echo "measure: java dense $n" >&2
      if [ "$n" = 128 ]; then d="$DATA/uk-aligned"; else d=$(bash "$ROOT/scripts/generate.sh" "$n" dense); fi
      for m in gs gs-transposed jacobi-rows; do
        record loop java "$m" "$n" 0 -- java_cp labval.LabValCopy --mode "$m" --input economy.bin --warmup 2 --reps 3
      done
    done
    for n in ${SPARSE_SIZES:-10000 100000 1000000}; do
      echo "measure: java sparse $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" sparse)
      record loop java gs-sparse "$n" 0 -- java_cp labval.LabValCopy --mode gs-sparse --input economy.bin --warmup 2 --reps 3
      for q in h x; do
        record loop java "cibcom-$q" "$n" 0 -- java_cp labval.Cibcom --quantity "$q" --input economy.bin --eps 1e-6 --warmup 2 --reps 3
      done
    done
    ;;
  gpu-dense)
    # only the GPU versions of the dense series and of the UK table (to measure again after changing
    # the kernels, without redoing the original and Java, which take hours)
    for n in ${SIZES:-128 129 256 512 1024 2048 4096 8192 16384}; do
      echo "measure: gpu dense $n" >&2
      if [ "$n" = 128 ]; then d="$DATA/uk-aligned"; else d=$(bash "$ROOT/scripts/generate.sh" "$n" dense); fi
      for m in dense-gs-blocks dense-jgs; do
        tol=""; [ "$m" = dense-jgs ] && tol="--tol 1e-13"
        # shellcheck disable=SC2086
        record loop rust "$m" "$n" 0 -- "$EXE" --mode "$m" --input economy.bin --reps 5 $tol
        for rep in 1 2 3 4 5; do
          # shellcheck disable=SC2086
          record e2e rust "$m" "$n" "$rep" -- "$EXE" --mode "$m" --input economy.bin --reps 1 $tol
        done
      done
    done
    ;;
  cpu-par)
    # only the CPU on every core (Java, --threads default = every logical core, 2 warm-up runs and
    # median of 5): his
    # same steps by blocks on the dense series and the UK table; jgs-par (the GPU's end point and
    # tolerance) and the cibcom computations on the sparse series
    for n in ${SIZES:-128 129 256 512 1024 2048 4096 8192 16384}; do
      echo "measure: cpu-par dense $n" >&2
      if [ "$n" = 128 ]; then d="$DATA/uk-aligned"; else d=$(bash "$ROOT/scripts/generate.sh" "$n" dense); fi
      record loop java gs-blocks-par "$n" 0 -- java_cp labval.LabValCopy --mode gs-blocks-par --input economy.bin --warmup 2 --reps 5
    done
    for n in ${SPARSE_SIZES:-10000 100000 1000000 10000000}; do
      echo "measure: cpu-par sparse $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" sparse)
      record loop java jgs-par "$n" 0 -- java_cp labval.LabValCopy --mode jgs-par --input economy.bin --tol 1e-13 --warmup 2 --reps 5
      for q in h-par x-par; do
        record loop java "cibcom-$q" "$n" 0 -- java_cp labval.Cibcom --quantity "$q" --input economy.bin --eps 1e-6 --warmup 2 --reps 5
      done
    done
    ;;
  gpu-sparse)
    # only the GPU versions of the sparse and cibcom phases (for sizes where the Java references
    # do not fit in RAM, such as 10⁷, or to measure a GPU change again); MODES picks the modes
    for n in ${SIZES:-10000000}; do
      echo "measure: gpu sparse $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" sparse)
      for m in ${MODES:-sparse-jgs cibcom-h cibcom-x}; do
        tol="--tol 1e-6"; [ "$m" = sparse-jgs ] && tol="--tol 1e-13"
        # shellcheck disable=SC2086
        record loop rust "$m" "$n" 0 -- "$EXE" --mode "$m" --input economy.bin --reps 5 $tol
        for rep in 1 2 3 4 5; do
          # shellcheck disable=SC2086
          record e2e rust "$m" "$n" "$rep" -- "$EXE" --mode "$m" --input economy.bin --reps 1 $tol
        done
      done
    done
    ;;
  uk)
    # the aligned UK table (prepared by: bash scripts/check.sh uk); n = 128
    d="$DATA/uk-aligned"
    [ -f "$d/economy.bin" ] || { echo "run first: bash scripts/check.sh uk" >&2; exit 1; }
    echo "measure: aligned UK" >&2
    measure_dense 128
    ;;
  sparse)
    for n in ${SIZES:-10000 100000 1000000}; do
      echo "measure: sparse $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" sparse)
      record loop java gs-sparse "$n" 0 -- java_cp labval.LabValCopy --mode gs-sparse --input economy.bin --warmup 2 --reps 3
      record loop rust sparse-jgs "$n" 0 -- "$EXE" --mode sparse-jgs --input economy.bin --reps 5 --tol 1e-13
      for rep in 1 2 3 4 5; do
        record e2e rust sparse-jgs "$n" "$rep" -- "$EXE" --mode sparse-jgs --input economy.bin --reps 1 --tol 1e-13
      done
    done
    ;;
  cibcom)
    for n in ${SIZES:-10000 100000 1000000}; do
      echo "measure: cibcom $n" >&2
      d=$(bash "$ROOT/scripts/generate.sh" "$n" sparse)
      for q in h x; do
        record loop java "cibcom-$q" "$n" 0 -- java_cp labval.Cibcom --quantity "$q" --input economy.bin --eps 1e-6 --warmup 2 --reps 3
        record loop rust "cibcom-$q" "$n" 0 -- "$EXE" --mode "cibcom-$q" --input economy.bin --reps 5 --tol 1e-6
        for rep in 1 2 3 4 5; do
          record e2e rust "cibcom-$q" "$n" "$rep" -- "$EXE" --mode "cibcom-$q" --input economy.bin --reps 1 --tol 1e-6
        done
      done
    done
    ;;
  *)
    echo "unknown phase: $phase" >&2
    exit 2
    ;;
esac
rm -f "$TMP"
