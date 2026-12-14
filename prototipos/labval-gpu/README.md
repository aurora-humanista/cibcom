# labval-gpu

A prototype that measures Paul Cockshott's `LabVal.java` ([wc22m/ukgreen](https://github.com/wc22m/ukgreen),
`plancode/planning/LabVal.java`, commit `ec22404`) and redoes the same computation (labour values and
production prices from input-output tables) on the GPU. It also takes Cibcom's own computations
([Algoritmos.md](../../Algoritmos.md) §1 and §2) to the scale of millions of sectors.

The numbers are in [RESULTS.md](RESULTS.md) (raw tables in `results/`); what each computation and
each mode does, and how Cockshott's computation differs from Cibcom's, is in its section
[What is computed](RESULTS.md#what-is-computed).
A step-by-step guide for readers without a background in economics or computing, with every term
explained: [GUIDE.md](GUIDE.md) (English) and [GUIA.md](GUIA.md) (Português).
Setting up a computer from scratch to run the prototypes, step by step:
[HOW-TO-RUN.md](../HOW-TO-RUN.md) (English) and [COMO-RODAR.md](../COMO-RODAR.md) (Português).

It is a prototype: synthetic data (plus the UK table aligned by name), a single-core CPU as the
reference, and equivalence checks (E1–E5, `residual`) instead of a full test suite.

## Requirements (Windows, no WSL)

- An NVIDIA GPU with a recent driver (tested: RTX 3080, driver 610.88);
- Rust with the GNU toolchain: `rustup-init.exe -y --default-host x86_64-pc-windows-gnu --profile minimal`
  (no Visual Studio C++ needed). `Cargo.toml` pins `cudarc = 0.18.2` and `libloading = 0.8.6`
  because `libloading` 0.8.9 (the only newer version tested) needs MinGW's `dlltool` + `as`, which
  the rustup GNU toolchain does not fully ship;
- Python 3 (scripts, and to download NVRTC `nvidia-cuda-nvrtc-cu12==12.9.86`, ~180 MB in `.deps/`);
- JDK 17+; Git Bash.

Cockshott's code and data are not in the cibcom git: `bash scripts/fetch-original.sh` clones the
repository at commit `ec22404` into `.deps/` (with `core.autocrlf=false`: Git for Windows would turn
LF into CRLF and his CSV reader would break) and compiles, unchanged, the three files `LabVal.java`
uses. `.deps/`, `data/`, `target/` and `java/build/` stay out of git.

## Layout

| Path | What it is |
|---|---|
| `src/economy.rs`, `src/binary.rs`, `src/csv_cockshott.rs`, `src/bin/generate.rs` | synthetic economy generator with the layout of the UK table; writes `economy.bin` and the CSV files (`capital.csv`, `input_output.csv`) in the exact `LabVal.java` format |
| `src/gpu.rs`, `src/modes/`, `src/kernels/*.cu`, `src/main.rs` | `labval-gpu`: modes `dense-gs-blocks` (his same steps), `dense-jgs` and `sparse-jgs` (the same end point), `dense-jacobi`, `cibcom-h` and `cibcom-x` |
| `java/src/labval/LabValCopy.java` | his loop retyped (`gs`) and variants: `gs-transposed` (well-written CPU, same answer), `gs-sparse`, `jgs`, `jacobi-rows`; on every core: `gs-blocks-par` (his same steps, by blocks of columns) and `jgs-par` |
| `java/src/labval/Cibcom.java` | Algoritmos.md §1 (Gauss–Seidel) and §2 (Jacobi) as written there, and the direct solve; on every core: `h-par` (the same Jacobi, bit for bit) and `x-par` (Jacobi, as on the GPU) |
| `java/src/labval/Parallel.java` | the worker threads and contiguous ranges of the all-cores modes (`--threads`, default every logical core) |
| `java/src/labval/Residual.java` | checks whether an `H` or `x` satisfies its equation (`H = l + HA`, `x = Ax + y`) in one pass, without iterating and without using `Cibcom`; the `residual` criterion, for 10⁷ sectors, where the Java solve of E4 does not fit in RAM |
| `java/src/planning/` | our code in his package: reads the CSV files with Cockshott's reader (`CockshottReader`, `ReaderTimer`) |
| `java/src/labval/ToBinary.java` | CSV in his format → `economy.bin` (for the UK table) |
| `java/test/labval/Tests.java` | the Java-side tests (`bash scripts/java-tests.sh`) |
| `scripts/check.sh` | the criteria E1–E5, `residual`, `cpu-par` (the all-cores CPU gives the single-core answers) and the auxiliary ones; `scripts/run-all.sh` runs everything; `scripts/run-gpu.sh` redoes only what goes through the GPU; `scripts/run-final.sh` redoes the checks and the Java timings with warm-up; `scripts/merge_checks.py` puts the lines of the criteria a run checks again in place of the old ones and keeps the rest the run did not mean to check again (`run-all.sh`, `run-gpu.sh` and `run-final.sh` use it); a check that prints no PASS or FAIL line gets a NOT-RUN line, which replaces its old result; the run's last line counts its PASS, FAIL and NOT-RUN, the earlier lines kept (with their FAIL and NOT-RUN) and the old lines dropped because no run checks them any more, and the lines that are not PASS come right above it |
| `scripts/measure.sh`, `scripts/retire.py`, `scripts/tables.py` | measurements (`results/measurements.txt`) and tables (`results/tables.md`); measuring something again (the same run, side, mode and size) replaces its earlier lines, which `retire.py` moves to `data/measurements-previous.txt`, so no median mixes two runs; the `gpu-sparse` phase measures only the GPU (sparse and Cibcom), for 10⁷ by default, and `MODES=…` picks its modes; the `cpu-par` phase measures only the all-cores CPU modes |
| `scripts/charts.py` | the charts of RESULTS.md (`results/charts/*-light.svg` and `*-dark.svg`), drawn from `results/measurements.txt` and `results/host-prep-before.txt`, with every number in their text computed from them; without the GPU runs at 10⁷ (`run-all.sh large`) the host chart is not drawn; no dependencies |
| `scripts/check_docs.py`, `scripts/docs_numbers.json` | the `docs` criterion: every number quoted in RESULTS.md, GUIA.md and GUIDE.md is in `results/` (or follows from numbers that are, or is listed with its reason), is still on the lines recorded when the documents were last checked, and the two guides quote the same numbers; after changing the results or a document, check the documents and run `python scripts/check_docs.py --update`. The same code, with its tests, is in closure-br and equilibrium-cost |
| `scripts/align_uk.py` | copy of the UK table aligned by name (drops the sector the capital matrix lacks), in `data/uk-aligned/` |

## Usage (Git Bash)

```bash
bash scripts/build.sh                            # Rust, Java, NVRTC and the original
. scripts/env.sh
d=$(bash scripts/generate.sh 4096 dense --csv)   # data/dense-4096/{economy.bin,capital.csv,input_output.csv}
"$EXE" --mode dense-gs-blocks --input "$d/economy.bin" --reps 5           # timings on stderr
"$EXE" --mode dense-jgs --input "$d/economy.bin" --tol 1e-13 --dump g.txt
java -cp "$CP_JAVA" labval.LabValCopy --mode gs --input "$d/economy.bin" --dump j.txt
python scripts/compare.py j.txt g.txt --max 1e-9
bash scripts/check.sh E5 4096                    # one criterion; the list is in the script
bash scripts/check.sh docs                       # the documents' numbers against results/ (no build needed)
bash scripts/run-all.sh                          # every check, measurement and table (about an hour)
```

`labval-gpu` exit codes: 0 ok, 1 error, 2 `does_not_fit_gpu` (with the GB needed and free),
3 `not_converged`.

The Cibcom modes skip the capital matrix K when reading (they do not use it) and build the matrix
A on every core: the division `F_ij / out_j` by column ranges and, for `x`, the row-wise copy (CSR)
in three passes through cache-sized row buckets. The result is the same, bit for bit, as the
single-threaded construction, whatever the number of threads. `LABVAL_THREADS=<t>` sets the
number of threads (default: every logical core).

## Formats

**Indices.** Everything is zero-based, with the semantics of his loop: R = `lastcostrow − 1` summed
rows (products 1..R of the CSV), C = `exports` visited columns (columns 1..C of the CSV). Row i ↔
column i for i < R; "row already updated in this pass" is `i < j`; the export column is j = C − 1.

**`economy.bin`** (little-endian): `b"LVB1"`, `u32` version = 1, `u32` R, `u32` C, `u64` nnz,
`f64` profitrate, `f64` epsilon (= 0.1), `f64` e, `f64[C]` lab, `f64[C]` imp, `f64[C]` out,
`f64[R]` y, `u64[C+1]` colptr, `u32[nnz]` rowidx (increasing within each column), `f64[nnz]` F,
`f64[nnz]` K. Dense = CSC with every entry.

**Cibcom computation** (derived on load, the same formula on both sides, only the R × R block):
`a_ij = F_ij / out_j`, `l_j = lab_j / out_j + imp_j / out_j / e`, `y_i` from the file.

**Dump** (text, one number per line, the shortest representation that reads back as the same
double: `Double.toString` in Java, `{}` in Rust): for Cockshott's computation, C lines of values
(`finaloutputasval`) followed by C lines of production prices; for Cibcom, R lines (H or x).
**Per-pass dump:** a directory with `pass_01.txt` … `pass_11.txt` in the same format.

**Timing lines** (stderr, space-separated `key=value`, one per event):
`side=rust|java mode=<m> n=<n> density=<d> rep=<k> loop_ms=<x> passes=<p> sum_val=<s>` and, in
Rust, a line `side=rust mode=<m> n=<n> context_ms= read_ms= [prepare_ms=] nvrtc_ms= upload_ms=
download_ms= total_ms=` (`read_ms` = reading `economy.bin`; `prepare_ms` = the host-side
preparation before the upload, in the sparse and Cibcom modes).
`measure.sh` times every process from outside (`proc_ms= exit=<code>`) and prefixes each line with
`phase=<p> run=<loop|e2e|original>`.

**Command lines:**
- `generate --n N --density dense|sparse --seed S --out DIR [--csv]` → `DIR/economy.bin` and, with
  `--csv`, `DIR/capital.csv` and `DIR/input_output.csv`.
- `labval-gpu --mode M --input F [--reps 5] [--passes 11] [--tol X] [--max-passes 1000] [--dump F]
  [--dump-passes DIR]`; `--reps` at least 1; in the Cibcom modes `--max-passes` defaults to 10,000, the
  limit of `Cibcom.java`, the reference they are compared with (1000 elsewhere, as `LabValCopy`).
- `java -cp "$CP_JAVA" labval.LabValCopy --mode M (--input F | --csv CAP IO) [--passes 11] [--reps 1]
  [--warmup 0] [--tol X] [--max-passes 1000] [--dump F] [--dump-passes DIR] [--as-original]
  [--threads T]` (`--threads` for the `…-par` modes).
- `java -cp "$CP_JAVA" labval.Cibcom --quantity h|x|h-par|x-par|direct-h|direct-x --input F [--eps 1e-6]
  [--reps 1] [--warmup 0] [--dump F] [--threads T]`.
- `java -cp "$CP_JAVA" labval.Residual --quantity h|x --input F --values DUMP --max L`.
- `python scripts/compare.py A B [--max TOL]` → prints the largest relative difference; exits with 1
  above TOL, on a size mismatch or on any non-finite value.
- `bash scripts/check.sh <criterion> <n> [dense|sparse]` → prints
  `<criterion> n=<n> PASS|FAIL (max=<x>, limit=<y>)` and exits with 0 or 1. Each criterion deletes its
  output files before running, and a step that exits with an error is a FAIL
  (`max=a-step-exited-with-<code>`), so dumps from an earlier run are never compared.

## Synthetic economies

- SplitMix64 pseudo-random generator seeded with `--seed`; the same seed gives the same bytes.
- n products and n industries; R = n − 1 (product n is `Activities Of Membership Organisations NPISH`).
  The columns after the industries are `Total Intermediate Demand`, `Households`, `Central
  Government`, `Gross Fixed Capital Formation`, `Exports Of Goods`, `Exports Of Services` and
  `Total Exports`, so C = n + 7; the CSV also carries `Total Demand For Products At Basic Prices`.
- Industry j: F_ij an integer in [0, 1000) (dense) or, with probability min(1, (log₂ n + 5)/n), in
  [1, 1000) and otherwise 0 (sparse, sampled by geometric skips); K_ij an integer in [0, 3000) where
  F_ij ≠ 0. With TC_j = Σ_i F_ij (all n products): imports in [0, 0.2·TC_j], taxes on products in
  [0, 0.05·TC_j], on production in [0, 0.02·TC_j], compensation of employees in [0.3·TC_j, TC_j] + 1,
  surplus in [0, 0.5·TC_j], all integers; `Total Output` = the sum of all these rows.
- Final-demand columns: every product row filled, integers in [1, 5000); imports in
  [0, 0.1·TC_j]; taxes on products in [0, 0.05·TC_j]; everything else 0; K = 0.
- `Total Intermediate Demand` = the sum of the industries; `Total Exports` = the sum of the two
  export columns; `Total Demand…` = intermediate + the 5 final-demand columns. Capital: the same
  columns, `TOTAL` = the sums.
- profitrate = surplus in the `Total Demand…` column / capital `TOTAL` in the same column (as his
  code computes it); epsilon = 0.1; e = 2.0; y_i = the sum of the 5 final-demand columns in row i.
- out_j ≥ 1 for every j < C.
