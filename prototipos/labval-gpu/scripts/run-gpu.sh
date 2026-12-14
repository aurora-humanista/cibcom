#!/usr/bin/env bash
# After changing the kernels: redoes the checks that go through the GPU and the GPU measurements,
# keeping the other checks and the Java/original measurements as they are (scripts/merge_checks.py puts
# the new check lines in place of the old ones; a GPU check that prints no PASS or FAIL line gets a
# NOT-RUN line instead; scripts/measure.sh replaces the GPU timings it takes). Right above the last line
# come the lines of checks.txt that are not PASS, kept ones included, and the dropped ones.
# Usage: bash scripts/run-gpu.sh   (without 10⁷ sectors; the 10⁷ lines of checks.txt are kept as they are)
set -uo pipefail
. "$(dirname "$0")/env.sh"
R="$ROOT/results"
C="$R/checks.txt"
cd "$ROOT"
bash scripts/build.sh > /dev/null 2>&1 || { echo "build failed" >&2; exit 1; }
P="$DATA/checks-previous.tmp"
N="$DATA/checks-gpu.tmp"
D="$DATA/checks-dropped.tmp"
cp "$C" "$P" 2>/dev/null || : > "$P"
warn=""
: > "$N"
chk() { # criterion size [density]: the check's PASS/FAIL lines, or a NOT-RUN line if it printed none
  local before
  before=$(wc -l < "$N")
  bash scripts/check.sh "$@" 2>/dev/null | grep -E "PASS|FAIL" | tee -a "$N"
  [ "$(wc -l < "$N")" -gt "$before" ] \
    || echo "$1 n=${2:-0} NOT-RUN (printed nothing; bash scripts/check.sh $* shows why)" | tee -a "$N"
}

echo "== GPU re-check ($(date))"
# the checks that take no size get the size they print, so that a NOT-RUN line replaces their lines
for n in 512 1000 2048; do chk jacobi $n; done
for n in 512 1000 2048 4096 8192 16384; do chk E5 $n; done
for n in 512 2048 4096; do chk E2 $n; done
chk not-converge 512
chk nan 512
chk sparse-perf 1000000
chk E3 4096 dense
for n in 10000 100000 1000000; do chk E3 $n sparse; done
chk E4 512 dense
chk E4 4096 dense
for n in 10000 100000 1000000; do chk E4 $n sparse; done
chk residual 512 dense
for n in 10000 1000000; do chk residual $n sparse; done
chk uk 128

# checks.txt = the previous lines, with those of each criterion and size checked again replaced by the new ones
tally="$(python scripts/merge_checks.py "$P" "$N" "$C" --keep original E1 E1-bin memory warmup cpu-par \
  E3:10000000 E4:10000000 residual:10000000 2> "$D")" \
  || { cat "$D" >&2; rm -f "$D"; echo "merge_checks.py failed: checks.txt not changed; the checks of this run are in $N" >&2; exit 1; }
rm -f "$P" "$N"

echo "== GPU measurements ($(date))"
bash scripts/measure.sh gpu-dense
SIZES="10000 100000 1000000" bash scripts/measure.sh gpu-sparse   # the GPU side of the sparse and cibcom phases
python scripts/tables.py "$R/measurements.txt" "$C" > /dev/null || warn="$warn; tables.py failed: results/tables.md was not rewritten"
python scripts/charts.py > /dev/null || warn="$warn; charts.py failed: some charts were not redrawn"
bash scripts/check.sh docs   # the documents against the new results (not recorded in checks.txt)
look="$(grep -E " n=[0-9]+ (FAIL|NOT-RUN) " "$C"; cat "$D")"
rm -f "$D"
[ -z "$look" ] || printf '== not PASS in checks.txt, or dropped from it\n%s\n' "$look"
echo "== end ($(date)): $tally$warn"
