#!/usr/bin/env bash
# Redoes every check except 10⁷ and measures the Java references again with warm-up. A check that
# prints no PASS or FAIL line gets a NOT-RUN line instead. The checks it does not redo (10⁷, cpu-par
# at 16384) keep their lines in checks.txt: scripts/merge_checks.py puts the new lines in place of the
# old ones and drops any other old check line. Right above the last line come the lines of checks.txt
# that are not PASS and the dropped ones; the last line counts this run's checks, the lines kept and
# the lines dropped.
# Usage: bash scripts/run-final.sh
set -uo pipefail
. "$(dirname "$0")/env.sh"
R="$ROOT/results"
C="$R/checks.txt"
cd "$ROOT"
bash scripts/build.sh > /dev/null 2>&1 || { echo "build failed" >&2; exit 1; }
P="$DATA/checks-previous.tmp"
N="$DATA/checks-final.tmp"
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
chk residual 512 dense
for n in 10000 1000000; do chk residual $n sparse; done
chk cpu-par 512 dense
chk cpu-par 4096 dense
for n in 10000 1000000; do chk cpu-par $n sparse; done
chk uk 128
tally="$(python scripts/merge_checks.py "$P" "$N" "$C" --keep E3:10000000 E4:10000000 residual:10000000 cpu-par:10000000 cpu-par:16384 2> "$D")" \
  || { cat "$D" >&2; rm -f "$D"; echo "merge_checks.py failed: checks.txt not changed; the checks of this run are in $N" >&2; exit 1; }
rm -f "$P" "$N"

echo "== Java with warm-up ($(date))"
# measure.sh replaces the Java lines it measures again (the old ones go to data/), so the medians do
# not mix the two runs; the all-cores CPU lines (phase=cpu-par) stay, since it does not measure them
bash scripts/measure.sh java
python scripts/tables.py "$R/measurements.txt" "$C" > /dev/null || warn="$warn; tables.py failed: results/tables.md was not rewritten"
python scripts/charts.py > /dev/null || warn="$warn; charts.py failed: some charts were not redrawn"
bash scripts/check.sh docs   # the documents against the new results (not recorded in checks.txt)
look="$(grep -E " n=[0-9]+ (FAIL|NOT-RUN) " "$C"; cat "$D")"
rm -f "$D"
[ -z "$look" ] || printf '== not PASS in checks.txt, or dropped from it\n%s\n' "$look"
echo "== end ($(date)): $tally$warn"
