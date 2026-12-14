#!/usr/bin/env bash
# The full run: every check (results/checks.txt), the measurements (results/measurements.txt) and
# the tables (results/tables.md). Slow: the original and the loop copy take minutes at the large
# sizes. Usage: bash scripts/run-all.sh [large]
#   large = also 10⁷ sparse sectors: E3, the equation check (residual) and GPU-only timings; the
#   Java solve of E4 does not fit in 32 GB of RAM at that size (records does_not_fit_gpu if the GPU is full)
# A check that prints no PASS or FAIL line (for example, when its economy could not be generated) gets
# a NOT-RUN line instead. The checks it does not redo keep their lines in checks.txt: E4 at 10⁷ and
# cpu-par at 16384, and without large also E3, residual and cpu-par at 10⁷. scripts/merge_checks.py puts
# the new lines in place of the old ones and drops any other old check line. Right above the last line
# come the lines of checks.txt that are not PASS and the dropped ones; the last line counts this run's
# checks, the lines kept and the lines dropped.
set -uo pipefail
. "$(dirname "$0")/env.sh"
R="$ROOT/results"
C="$R/checks.txt"
large=${1:-}
keep="E4:10000000 cpu-par:16384"
[ -n "$large" ] || keep="$keep E3:10000000 residual:10000000 cpu-par:10000000"
warn=""
cd "$ROOT"
bash scripts/build.sh > /dev/null 2>&1 || { echo "build failed" >&2; exit 1; }
P="$DATA/checks-previous.tmp"
N="$DATA/checks-all.tmp"
D="$DATA/checks-dropped.tmp"
cp "$C" "$P" 2>/dev/null || : > "$P"
: > "$N"
chk() { # criterion size [density]: the check's PASS/FAIL lines, or a NOT-RUN line if it printed none
  local before
  before=$(wc -l < "$N")
  bash scripts/check.sh "$@" 2>/dev/null | grep -E "PASS|FAIL" | tee -a "$N"
  [ "$(wc -l < "$N")" -gt "$before" ] \
    || echo "$1 n=${2:-0} NOT-RUN (printed nothing; bash scripts/check.sh $* shows why)" | tee -a "$N"
}

echo "== checks ($(date))"
# the checks that take no size get the size they print, so that a NOT-RUN line replaces their lines
for n in 129 512 4096; do chk original $n; chk E1 $n; chk E1-bin $n; done
for n in 512 1000 2048; do chk jacobi $n; done
chk memory 40000
for n in 512 1000 2048 4096 8192 16384; do chk E5 $n; done
for n in 512 2048 4096; do chk E2 $n; done
chk not-converge 512
chk nan 512
chk warmup 512
chk sparse-perf 1000000
chk E3 4096 dense
for n in 10000 100000 1000000; do chk E3 $n sparse; done
chk E4 512 dense
chk E4 4096 dense
for n in 10000 100000 1000000; do chk E4 $n sparse; done
for n in 10000 1000000; do chk residual $n sparse; done
chk residual 512 dense
chk cpu-par 512 dense
chk cpu-par 4096 dense
for n in 10000 1000000; do chk cpu-par $n sparse; done
chk uk 128
if [ -n "$large" ]; then chk E3 10000000 sparse; chk residual 10000000 sparse; chk cpu-par 10000000 sparse; fi
# shellcheck disable=SC2086
tally="$(python scripts/merge_checks.py "$P" "$N" "$C" --keep $keep 2> "$D")" \
  || { cat "$D" >&2; rm -f "$D"; echo "merge_checks.py failed: checks.txt not changed; the checks of this run are in $N" >&2; exit 1; }
rm -f "$P" "$N"

echo "== measurements ($(date))"
bash scripts/measure.sh uk
bash scripts/measure.sh cockshott-dense
bash scripts/measure.sh sparse
bash scripts/measure.sh cibcom
SPARSE_SIZES="10000 100000 1000000" bash scripts/measure.sh cpu-par
if [ -n "$large" ]; then
  SIZES=10000000 bash scripts/measure.sh gpu-sparse
fi
python scripts/tables.py "$R/measurements.txt" "$C" > /dev/null || warn="$warn; tables.py failed: results/tables.md was not rewritten"
python scripts/charts.py > /dev/null || warn="$warn; charts.py failed: some charts were not redrawn"
bash scripts/check.sh docs   # the documents against the new results (not recorded in checks.txt)
look="$(grep -E " n=[0-9]+ (FAIL|NOT-RUN) " "$C"; cat "$D")"
rm -f "$D"
[ -z "$look" ] || printf '== not PASS in checks.txt, or dropped from it\n%s\n' "$look"
echo "== end ($(date)): $tally$warn"
