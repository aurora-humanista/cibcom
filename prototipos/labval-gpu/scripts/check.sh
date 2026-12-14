#!/usr/bin/env bash
# Checks the equivalence criteria (E1–E5, residual and the auxiliary ones; see RESULTS.md).
# Usage: bash scripts/check.sh <criterion> <n> [dense|sparse]
# Prints "<criterion> n=<n> PASS|FAIL (max=<x>, limit=<y>)" and exits with 0 or 1.
# Criteria: original E1 E1-bin jacobi E5 E2 E3 E4 residual cpu-par uk sparse-perf warmup nan not-converge memory
# docs (the numbers RESULTS.md, GUIA.md and GUIDE.md quote, against results/; no data or build needed)
set -uo pipefail
. "$(dirname "$0")/env.sh"
crit=${1:?criterion}
n=${2:-0}
dens=${3:-dense}

result() { # criterion n PASS|FAIL max limit
  echo "$1 n=$2 $3 (max=$4, limit=$5)"
  [ "$3" = PASS ]
}
data_dir() { # n density [--csv] -> directory
  bash "$ROOT/scripts/generate.sh" "$1" "$2" ${3:-}
}
copy() { # LabValCopy with the same JVM options as the original
  java -Xmx24g -Xss256m -cp "$CP_JAVA" labval.LabValCopy "$@"
}
gpu() { # labval-gpu
  "$EXE" "$@"
}
compare() { # criterion n file_a file_b limit: compare.py --max and print the result
  local out st
  if [ ! -s "$3" ] || [ ! -s "$4" ]; then result "$1" "$2" FAIL "no-output" "$5"; return 1; fi
  out=$(python "$ROOT/scripts/compare.py" "$3" "$4" --max "$5")
  if [ $? -eq 0 ]; then st=PASS; else st=FAIL; fi
  result "$1" "$2" "$st" "$(echo "$out" | grep -o 'max_rel_diff=[^ ]*' | cut -d= -f2)" "$5"
}
fresh() { # dir file...: deletes a criterion's outputs before it runs, so that a step that does not run
  # leaves nothing behind to compare (dumps from an earlier run would otherwise pass for new ones)
  local d=$1 f
  shift
  for f in "$@"; do rm -rf "${d:?}/$f"; done
}
produced() { # exit_code criterion n limit: a step that exited with an error is a FAIL, whatever it wrote
  [ "$1" -eq 0 ] && return 0
  result "$2" "$3" FAIL "a-step-exited-with-$1" "$4"
  return 1
}
tau_of() { # d -> τ = max(1e-9, 10·d), d = distance between gs with 11 and with 200 passes; fails without d
  # (compare.py prints no distance when a file has a NaN or Inf, or the sizes differ: no tolerance then)
  [ -n "$1" ] || return 1
  python -c "print(max(1e-9, 10*float('$1')))"
}
max_rel_diff() { # file_a file_b -> the largest relative difference
  python "$ROOT/scripts/compare.py" "$1" "$2" | grep -o 'max_rel_diff=[^ ]*' | cut -d= -f2
}
run_original() { # dir: runs the original LabVal.java, unchanged, on the CSV files of the directory
  (cd "$1" && timeout 900 java -Xmx24g -Xss256m -cp "$(cygpath -w "$ORIG")" planning.LabVal \
    capital.csv input_output.csv > original.out 2> original.err)
}

case "$crit" in
  docs)
    # every number the documents quote is in results/ (or listed with its reason) and still on the lines
    # recorded in scripts/docs_numbers.json; see scripts/check_docs.py
    out=$(python "$ROOT/scripts/check_docs.py")
    rc=$?
    [ "$rc" -eq 0 ] || echo "$out" >&2
    if [ "$rc" -eq 0 ]; then st=PASS; else st=FAIL; fi
    result docs "$n" "$st" "$([ "$rc" -eq 0 ] && echo 0 || echo "$out" | grep -c .)" 0
    ;;
  original)
    d=$(data_dir "$n" "$dens" --csv)
    run_original "$d"
    rc=$?
    l=$(wc -l < "$d/original.out")
    if [ "$rc" -eq 0 ] && [ "$l" -eq 5 ]; then st=PASS; else st=FAIL; fi
    result original "$n" "$st" "exit=$rc,lines=$l" "exit=0,lines=5"
    ;;
  E1)
    # the copy reading the same CSV files prints exactly what the original prints
    d=$(data_dir "$n" dense --csv)
    run_original "$d" || { result E1 "$n" FAIL "original-failed" "identical"; exit 1; }
    (cd "$d" && copy --mode gs --csv capital.csv input_output.csv --as-original > copy.out 2> copy.err)
    if cmp -s "$d/original.out" "$d/copy.out"; then
      result E1 "$n" PASS "identical" "identical"
    else
      result E1 "$n" FAIL "$(cmp "$d/original.out" "$d/copy.out" | head -1)" "identical"
    fi
    ;;
  E1-bin)
    # the copy reading economy.bin gives the same doubles as reading the CSV files
    d=$(data_dir "$n" dense --csv)
    fresh "$d" gs_bin.txt gs_csv.txt
    (cd "$d" && copy --mode gs --input economy.bin --dump gs_bin.txt 2>/dev/null \
      && copy --mode gs --csv capital.csv input_output.csv --dump gs_csv.txt 2>/dev/null)
    produced $? E1-bin "$n" identical || exit 1
    if cmp -s "$d/gs_bin.txt" "$d/gs_csv.txt"; then st=PASS; m=identical; else st=FAIL; m=differs; fi
    result E1-bin "$n" "$st" "$m" "identical"
    ;;
  jacobi)
    # GPU dense-jacobi = Java jacobi-rows (the same Jacobi computation)
    d=$(data_dir "$n" dense)
    fresh "$d" java_jacobi_rows.txt gpu_jacobi.txt
    (cd "$d" && copy --mode jacobi-rows --input economy.bin --dump java_jacobi_rows.txt 2>/dev/null \
      && gpu --mode dense-jacobi --input economy.bin --reps 1 --dump gpu_jacobi.txt 2>/dev/null)
    produced $? jacobi "$n" 1e-12 || exit 1
    compare jacobi "$n" "$d/java_jacobi_rows.txt" "$d/gpu_jacobi.txt" 1e-12
    ;;
  E5)
    # the GPU does his same steps: each of the 11 passes equals the Java gs (≤ 1e-11);
    # above 4096 sectors, only the final pass
    d=$(data_dir "$n" dense)
    lim=1e-11
    if [ "$n" -le 4096 ]; then
      rm -rf "$d/e5_java" "$d/e5_gpu"
      (cd "$d" && copy --mode gs --input economy.bin --dump-passes e5_java 2>/dev/null \
        && gpu --mode dense-gs-blocks --input economy.bin --reps 1 --dump-passes e5_gpu 2>/dev/null)
      produced $? E5 "$n" $lim || exit 1
      worst=0; st=PASS
      for k in 01 02 03 04 05 06 07 08 09 10 11; do
        out=$(python "$ROOT/scripts/compare.py" "$d/e5_java/pass_$k.txt" "$d/e5_gpu/pass_$k.txt" --max $lim) || st=FAIL
        m=$(echo "$out" | grep -o 'max_rel_diff=[^ ]*' | cut -d= -f2)
        worst=$(python -c "print(max(float('$worst'), float('${m:-inf}')))")
      done
      result E5 "$n" "$st" "$worst" "$lim"
    else
      fresh "$d" e5_java_final.txt e5_gpu_final.txt
      (cd "$d" && copy --mode gs --input economy.bin --dump e5_java_final.txt 2>/dev/null \
        && gpu --mode dense-gs-blocks --input economy.bin --reps 1 --dump e5_gpu_final.txt 2>/dev/null)
      produced $? E5-final "$n" $lim || exit 1
      compare E5-final "$n" "$d/e5_java_final.txt" "$d/e5_gpu_final.txt" $lim
    fi
    ;;
  E2)
    # the GPU (jgs, by tolerance) reaches his answer: τ = max(1e-9, 10·d), d = distance between
    # gs with 11 and with 200 passes
    d=$(data_dir "$n" dense)
    fresh "$d" e2_gs11.txt e2_gs200.txt e2_gpu.txt e2_gpu.err
    (cd "$d" && copy --mode gs --input economy.bin --dump e2_gs11.txt 2>/dev/null \
      && copy --mode gs --input economy.bin --passes 200 --dump e2_gs200.txt 2>/dev/null \
      && gpu --mode dense-jgs --input economy.bin --reps 1 --tol 1e-13 --dump e2_gpu.txt 2> e2_gpu.err)
    produced $? E2 "$n" tau || exit 1
    dd=$(max_rel_diff "$d/e2_gs11.txt" "$d/e2_gs200.txt")
    tau=$(tau_of "$dd") || { result E2 "$n" FAIL no-distance-11-vs-200-passes tau; exit 1; }
    passes=$(grep -o 'passes=[0-9]*' "$d/e2_gpu.err" | head -1 | cut -d= -f2)
    compare "E2(passes=${passes:-?},d=$dd)" "$n" "$d/e2_gs11.txt" "$d/e2_gpu.txt" "$tau"
    ;;
  E3)
    # (i) n ≤ 4096: gs-sparse = dense gs (≤ 1e-12); (ii) GPU sparse-jgs passes E2 against
    # gs-sparse (11 passes), with τ computed from gs-sparse with 11 and 200 passes
    d=$(data_dir "$n" "$dens")
    ok=0
    if [ "$n" -le 4096 ]; then
      fresh "$d" e3_gs.txt e3_gss.txt
      (cd "$d" && copy --mode gs --input economy.bin --dump e3_gs.txt 2>/dev/null \
        && copy --mode gs-sparse --input economy.bin --dump e3_gss.txt 2>/dev/null)
      produced $? E3-i "$n" 1e-12 && compare "E3-i" "$n" "$d/e3_gs.txt" "$d/e3_gss.txt" 1e-12 || ok=1
    fi
    fresh "$d" e3_gss11.txt e3_gss200.txt e3_gpu.txt e3_gpu.err
    (cd "$d" && copy --mode gs-sparse --input economy.bin --dump e3_gss11.txt 2>/dev/null \
      && copy --mode gs-sparse --input economy.bin --passes 200 --dump e3_gss200.txt 2>/dev/null \
      && gpu --mode sparse-jgs --input economy.bin --reps 1 --tol 1e-13 --dump e3_gpu.txt 2> e3_gpu.err)
    if produced $? "E3-ii($dens)" "$n" tau; then
      dd=$(max_rel_diff "$d/e3_gss11.txt" "$d/e3_gss200.txt")
      if tau=$(tau_of "$dd"); then
        passes=$(grep -o 'passes=[0-9]*' "$d/e3_gpu.err" | head -1 | cut -d= -f2)
        compare "E3-ii(passes=${passes:-?},d=$dd,$dens)" "$n" "$d/e3_gss11.txt" "$d/e3_gpu.txt" "$tau" || ok=1
      else
        result "E3-ii($dens)" "$n" FAIL no-distance-11-vs-200-passes tau; ok=1
      fi
    else
      ok=1
    fi
    exit $ok
    ;;
  E4)
    # cibcom computation, H (§2) and x (§1): GPU and CPU with ε = 1e-12 (≤ 1e-9); each with ε = 1e-6
    # within ≤ 1e-5 of the CPU's 1e-12 solution; up to 4096, the CPU at 1e-12 against the direct solve
    d=$(data_dir "$n" "$dens")
    ok=0
    for q in h x; do
      fresh "$d" e4_cpu_${q}_12.txt e4_cpu_${q}_6.txt e4_gpu_${q}_12.txt e4_gpu_${q}_6.txt e4_direct_${q}.txt
      (cd "$d" && java -Xmx24g -cp "$CP_JAVA" labval.Cibcom --quantity $q --input economy.bin --eps 1e-12 --dump e4_cpu_${q}_12.txt 2>/dev/null \
        && java -Xmx24g -cp "$CP_JAVA" labval.Cibcom --quantity $q --input economy.bin --eps 1e-6 --dump e4_cpu_${q}_6.txt 2>/dev/null \
        && gpu --mode cibcom-$q --input economy.bin --reps 1 --tol 1e-12 --dump e4_gpu_${q}_12.txt 2>/dev/null \
        && gpu --mode cibcom-$q --input economy.bin --reps 1 --tol 1e-6 --dump e4_gpu_${q}_6.txt 2>/dev/null)
      if produced $? "E4-$q" "$n" 1e-9; then
        compare "E4-$q-gpu12" "$n" "$d/e4_cpu_${q}_12.txt" "$d/e4_gpu_${q}_12.txt" 1e-9 || ok=1
        compare "E4-$q-gpu6" "$n" "$d/e4_cpu_${q}_12.txt" "$d/e4_gpu_${q}_6.txt" 1e-5 || ok=1
        compare "E4-$q-cpu6" "$n" "$d/e4_cpu_${q}_12.txt" "$d/e4_cpu_${q}_6.txt" 1e-5 || ok=1
      else
        ok=1
      fi
      if [ "$n" -le 4096 ]; then
        (cd "$d" && java -Xmx24g -cp "$CP_JAVA" labval.Cibcom --quantity direct-$q --input economy.bin --dump e4_direct_${q}.txt 2>/dev/null)
        produced $? "E4-$q-direct" "$n" 1e-9 \
          && compare "E4-$q-direct" "$n" "$d/e4_direct_${q}.txt" "$d/e4_cpu_${q}_12.txt" 1e-9 || ok=1
      fi
    done
    exit $ok
    ;;
  cpu-par)
    # the CPU on every core gives the single-core answers: dense, his same steps by blocks against his
    # loop on every pass (≤ 1e-11; the final pass above 4096); jgs-par against jgs (≤ 1e-12); cibcom
    # h-par identical to h and x-par (Jacobi) within 1e-9 of x (Gauss–Seidel), with ε = 1e-12
    d=$(data_dir "$n" "$dens")
    ok=0
    if [ "$dens" = dense ]; then
      if [ "$n" -le 4096 ]; then
        rm -rf "$d/par_java" "$d/par_blocks"
        (cd "$d" && copy --mode gs --input economy.bin --dump-passes par_java 2>/dev/null \
          && copy --mode gs-blocks-par --input economy.bin --dump-passes par_blocks 2>/dev/null)
        produced $? cpu-par-blocks "$n" 1e-11 || exit 1
        worst=0; st=PASS
        for k in 01 02 03 04 05 06 07 08 09 10 11; do
          out=$(python "$ROOT/scripts/compare.py" "$d/par_java/pass_$k.txt" "$d/par_blocks/pass_$k.txt" --max 1e-11) || st=FAIL
          m=$(echo "$out" | grep -o 'max_rel_diff=[^ ]*' | cut -d= -f2)
          worst=$(python -c "print(max(float('$worst'), float('${m:-inf}')))")
        done
        result cpu-par-blocks "$n" "$st" "$worst" 1e-11 || ok=1
      else
        fresh "$d" par_gs_final.txt par_blocks_final.txt
        (cd "$d" && copy --mode gs --input economy.bin --dump par_gs_final.txt 2>/dev/null \
          && copy --mode gs-blocks-par --input economy.bin --dump par_blocks_final.txt 2>/dev/null)
        produced $? cpu-par-blocks-final "$n" 1e-11 \
          && compare cpu-par-blocks-final "$n" "$d/par_gs_final.txt" "$d/par_blocks_final.txt" 1e-11 || ok=1
      fi
    fi
    fresh "$d" par_jgs1.txt par_jgs.txt
    (cd "$d" && copy --mode jgs --input economy.bin --tol 1e-13 --dump par_jgs1.txt 2>/dev/null \
      && copy --mode jgs-par --input economy.bin --tol 1e-13 --dump par_jgs.txt 2>/dev/null)
    produced $? cpu-par-jgs "$n" 1e-12 && compare cpu-par-jgs "$n" "$d/par_jgs1.txt" "$d/par_jgs.txt" 1e-12 || ok=1
    for q in h x; do
      lim=1e-9; [ "$q" = h ] && lim=0
      fresh "$d" par_${q}1.txt par_$q.txt
      (cd "$d" && java -Xmx24g -cp "$CP_JAVA" labval.Cibcom --quantity $q --input economy.bin --eps 1e-12 --dump par_${q}1.txt 2>/dev/null \
        && java -Xmx24g -cp "$CP_JAVA" labval.Cibcom --quantity $q-par --input economy.bin --eps 1e-12 --dump par_$q.txt 2>/dev/null)
      produced $? "cpu-par-$q" "$n" $lim && compare "cpu-par-$q" "$n" "$d/par_${q}1.txt" "$d/par_$q.txt" $lim || ok=1
    done
    exit $ok
    ;;
  residual)
    # cibcom computation without a CPU solve: the GPU's H (§2) and x (§1) satisfy their equation,
    # H = l + H A and x = A x + y, to within ε (one pass of labval.Residual, independent of Cibcom);
    # for sizes where the Java solve of E4 does not fit in RAM (10⁷)
    d=$(data_dir "$n" "$dens")
    ok=0
    for q in h x; do
      for e in 1e-12 1e-6; do
        tag=${e#1e-}
        fresh "$d" "res_gpu_${q}_$tag.txt"
        gpu --mode cibcom-$q --input "$d/economy.bin" --reps 1 --tol $e --dump "$d/res_gpu_${q}_$tag.txt" 2>/dev/null
        produced $? "residual-$q-$tag" "$n" "$e" || { ok=1; continue; }
        out=$(java -Xmx12g -cp "$CP_JAVA" labval.Residual --quantity $q --input "$(cygpath -w "$d/economy.bin")" \
          --values "$(cygpath -w "$d/res_gpu_${q}_$tag.txt")" --max $e 2>&1)
        rc=$?
        m=$(echo "$out" | grep -o 'max_rel_residual=[^ ]*' | cut -d= -f2)
        if [ "$rc" -eq 0 ]; then st=PASS; else st=FAIL; ok=1; fi
        result "residual-$q-$tag" "$n" "$st" "${m:-no-output}" "$e"
      done
    done
    exit $ok
    ;;
  uk)
    # ALIGNED UK table (aligned by name, scripts/align_uk.py): the original runs; E1 (identical
    # output); same steps on the GPU (≤ 1e-11); jgs against the 11-pass gs (τ of E2)
    d="$DATA/uk-aligned"
    if [ ! -f "$d/economy.bin" ]; then
      python "$ROOT/scripts/align_uk.py" "$(cygpath -w "$ROOT/.deps/ukgreen/iouk")" "$(cygpath -w "$d")" > /dev/null || {
        result UK-alignment 128 FAIL "names-do-not-align" "aligned"; exit 1; }
      (cd "$d" && java -Xss256m -cp "$CP_JAVA" labval.ToBinary capital.csv input_output.csv economy.bin 2>/dev/null)
    fi
    ok=0
    run_original "$d"
    rc=$?
    l=$(wc -l < "$d/original.out")
    if [ "$rc" -eq 0 ] && [ "$l" -eq 5 ]; then st=PASS; else st=FAIL; ok=1; fi
    result UK-original 128 "$st" "exit=$rc,lines=$l" "exit=0,lines=5"
    (cd "$d" && copy --mode gs --csv capital.csv input_output.csv --as-original > copy.out 2>/dev/null)
    if cmp -s "$d/original.out" "$d/copy.out"; then result UK-E1 128 PASS identical identical; else result UK-E1 128 FAIL differs identical; ok=1; fi
    fresh "$d" uk_gs11.txt uk_gs200.txt uk_blocks.txt uk_jgs.txt uk_jgs.err
    (cd "$d" && copy --mode gs --input economy.bin --dump uk_gs11.txt 2>/dev/null \
      && copy --mode gs --input economy.bin --passes 200 --dump uk_gs200.txt 2>/dev/null \
      && gpu --mode dense-gs-blocks --input economy.bin --reps 1 --dump uk_blocks.txt 2>/dev/null \
      && gpu --mode dense-jgs --input economy.bin --reps 1 --tol 1e-13 --dump uk_jgs.txt 2> uk_jgs.err)
    if produced $? UK-E5 128 1e-11; then
      compare UK-E5-final 128 "$d/uk_gs11.txt" "$d/uk_blocks.txt" 1e-11 || ok=1
      dd=$(max_rel_diff "$d/uk_gs11.txt" "$d/uk_gs200.txt")
      if tau=$(tau_of "$dd"); then
        passes=$(grep -o 'passes=[0-9]*' "$d/uk_jgs.err" | head -1 | cut -d= -f2)
        compare "UK-E2(passes=${passes:-?},d=$dd)" 128 "$d/uk_gs11.txt" "$d/uk_jgs.txt" "$tau" || ok=1
      else
        result UK-E2 128 FAIL no-distance-11-vs-200-passes tau; ok=1
      fi
    else
      ok=1
    fi
    exit $ok
    ;;
  sparse-perf)
    # performance regression: on the sparse economy of 10⁶ sectors a jgs pass reads ~0.7 GB and
    # should cost a few ms on the RTX 3080; loose limit of 5 ms per pass (30 fixed passes)
    d=$(data_dir 1000000 sparse)
    ms=$(gpu --mode sparse-jgs --input "$d/economy.bin" --reps 3 --passes 30 2>&1 | grep -o 'rep=3 loop_ms=[0-9.]*' | cut -d= -f3)
    per=$(python -c "print(float('${ms:-inf}')/30)")
    if python -c "import sys; sys.exit(0 if float('$per') < 5 else 1)"; then st=PASS; else st=FAIL; fi
    result sparse-perf 1000000 "$st" "${per}ms/pass" "5ms/pass"
    ;;
  warmup)
    # Java times the loop after warm-up repetitions outside the timer (JIT), like the GPU (whose
    # median of 5 drops the 1st): --warmup 2 --reps 3 = 2 warm-up lines + 3 timed lines
    d=$(data_dir 512 dense)
    (cd "$d" && copy --mode gs-transposed --input economy.bin --warmup 2 --reps 3 2> warmup.err > /dev/null)
    w=$(grep -c "warmup=" "$d/warmup.err"); m=$(grep "loop_ms=" "$d/warmup.err" | grep -vc "warmup=")
    if [ "$w" -eq 2 ] && [ "$m" -eq 3 ]; then st=PASS; else st=FAIL; fi
    result warmup 512 "$st" "warmup=$w,timed=$m" "warmup=2,timed=3"
    ;;
  nan)
    # a NaN in the matrix (the 1st entry of F) must not become "converged": jgs (dense and sparse)
    # and cibcom exit with 3
    d=$(data_dir 512 dense)
    dn="$DATA/nan-512"
    mkdir -p "$dn"
    python - "$(cygpath -w "$d/economy.bin")" "$(cygpath -w "$dn/economy.bin")" <<'PY'
import struct, sys
b = bytearray(open(sys.argv[1], "rb").read())
r, c, nnz = struct.unpack_from("<IIQ", b, 8)
start_f = 4 + 4 + 4 + 4 + 8 + 24 + 8 * (3 * c + r) + 8 * (c + 1) + 4 * nnz
struct.pack_into("<d", b, start_f, float("nan"))
open(sys.argv[2], "wb").write(b)
PY
    ok=0
    for m in dense-jgs sparse-jgs cibcom-h; do
      gpu --mode "$m" --input "$dn/economy.bin" --reps 1 --tol 1e-13 --max-passes 40 > /dev/null 2> "$dn/$m.err"
      rc=$?
      if [ "$rc" -eq 3 ]; then st=PASS; else st=FAIL; ok=1; fi
      result "nan-$m" 512 "$st" "exit=$rc" "exit=3"
    done
    exit $ok
    ;;
  not-converge)
    # unreachable tolerance: stops at --max-passes, says so and exits with 3
    d=$(data_dir 512 dense)
    gpu --mode dense-jgs --input "$d/economy.bin" --reps 1 --tol 1e-30 --max-passes 30 > /dev/null 2> "$d/nc.err"
    rc=$?
    if [ "$rc" -eq 3 ] && grep -q not_converged "$d/nc.err"; then st=PASS; else st=FAIL; fi
    result not-converge 512 "$st" "exit=$rc" "exit=3"
    ;;
  memory)
    # an economy that does not fit in the GPU: only the header of a dense economy of 40000 sectors (~25 GB)
    d="$DATA/memory-40000"
    mkdir -p "$d"
    python -c "import struct,sys; r,c=39999,40007; open(sys.argv[1],'wb').write(b'LVB1'+struct.pack('<IIIQddd',1,r,c,r*c,0.1,0.1,2.0))" \
      "$(cygpath -w "$d/economy.bin")"
    t0=$(date +%s)
    gpu --mode dense-jacobi --input "$d/economy.bin" > /dev/null 2> "$d/gpu.err"
    rc=$?
    dt=$(( $(date +%s) - t0 ))
    if [ "$rc" -eq 2 ] && grep -q does_not_fit_gpu "$d/gpu.err" && [ "$dt" -lt 120 ]; then st=PASS; else st=FAIL; fi
    result memory 40000 "$st" "exit=$rc,s=$dt,$(grep -o 'needs_gb=[0-9.]*' "$d/gpu.err")" "exit=2,s<120"
    ;;
  *)
    echo "unknown criterion: $crit" >&2
    exit 2
    ;;
esac
