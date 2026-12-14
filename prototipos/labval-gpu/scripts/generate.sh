#!/usr/bin/env bash
# Generates data/<density>-<n>/economy.bin (seed 1) and, with --csv, the CSV files in LabVal's format.
# Does not redo what already exists. Prints the directory. Usage: bash scripts/generate.sh <n> <dense|sparse> [--csv]
set -euo pipefail
. "$(dirname "$0")/env.sh"
n=$1
density=$2
csv=${3:-}
dir="$DATA/$density-$n"
if [ -f "$dir/economy.bin" ] && { [ -z "$csv" ] || [ -f "$dir/input_output.csv" ]; }; then
  echo "$dir"
  exit 0
fi
[ -x "$BIN_GENERATE" ] || (cd "$ROOT" && cargo build --release --bin generate >&2)
# shellcheck disable=SC2086
"$BIN_GENERATE" --n "$n" --density "$density" --seed 1 --out "$dir" $csv >&2
echo "$dir"
