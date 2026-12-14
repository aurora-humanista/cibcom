# Results: LabVal.java (Cockshott) and the Cibcom computations on the GPU

Date: 2026-11-27, the run of `bash scripts/run-all.sh large` (the all-cores CPU timings at 10⁷
sectors and the checks it does not redo, marked below, are from earlier runs). Machine: Ryzen 9
5900X (12 cores), 32 GB, RTX 3080 10 GB, Windows 11, driver 610.88. Every number comes from [results/measurements.txt](results/measurements.txt) and
[results/checks.txt](results/checks.txt); [results/tables.md](results/tables.md) and the charts are
generated from them (`scripts/tables.py`, `scripts/charts.py`).

## What the results mean

- **The GPU does exactly Cockshott's computation and gets his answer.** Run on the same economy
  with the same parameters (11 passes, the same normalization), the GPU version agrees with his
  loop to about 14 significant digits (every pass checked up to 4,096 sectors, the final pass up to
  16,384), and what his `LabVal.java` prints is what the GPU's result prints (checked on the UK
  table, 512 and 4,096 sectors).
- **Against his program, the GPU is 1.5× to 13× faster end to end** (512 to 8,192 sectors), and it
  runs at 16,384 sectors, where his program fails. Most of that gain is not the GPU, though: it
  comes from his program reading CSV files slowly and from the order in which his loop walks
  memory. Against a CPU core running his loop in the right order, the GPU is slower up to 512
  sectors and about even at 1,024 and 2,048 (1.1× and 1.3× faster on the passes, 0.8× and 1.0×
  counting the copy of the matrix to the GPU), and faster from 4,096 to 16,384: 2.4× to 7.4× on the
  passes alone, or 1.6× to 3.1× counting the copy. Using all 12 CPU cores helps far less than 12
  times, because the dense computation is limited by memory: all cores are 1.4× to 2.1× faster than
  one from 1,024 sectors and slower below, so against all cores the GPU is slower up to 2,048
  sectors and 1.5× to 3.5× faster on the passes from 4,096 (1.0× to 1.5× counting the copy). Which
  side wins near 1,024 and 2,048 sectors changes from run to run ([Caveats](#caveats)).
- **For Cibcom, which is why this prototype exists, the GPU makes millions of sectors routine,
  but only from about 100 thousand.** With 10 thousand sectors, copying the data to the GPU alone
  takes longer than the whole computation on a CPU core, so counting the copy the GPU loses (0.3×
  to 0.6×). From 100 thousand on it wins even counting the copy (2.6× to 11×). With 1 million
  sectors the Cibcom computations run 14× to 22× faster than on a CPU core on the passes (6.5× to
  11× with the copy), and still 4.6× to 4.9× faster than all 12 cores (2.1× to 2.4× with the copy).
  With 10 million, the GPU does the passes in about 1 second, 9.8× to 11× faster than all cores
  (7.0× to 7.9× with the copy), and the whole program takes 3 to 5 seconds.
- **The GPU version is a step toward several GPUs or machines; his program can only grow
  vertically.** It runs on one core, keeps both matrices whole and updates its vector in place,
  each column waiting for the ones before it: only a faster core and more memory take it further.
  Running on the GPU meant rewriting the pass so that every column depends only on the previous
  pass, and storing only the non-zeros. The same split that spreads the columns over the GPU's
  threads can spread them over several GPUs or machines, which would exchange one vector per pass.
  That is not built here; what it would take is in [Scaling past one GPU](#scaling-past-one-gpu).
- **The limits.** The CPU references are Java, on one core and on all 12 (24 threads), measured with
  other programs open (about 1.5 of the 24 logical cores busy when checked, on 2026-11-26); the
  economies are synthetic (plus
  the UK table); and 10 million sectors is close to what a 10 GB card holds;
  100 million would need about 45 GB of GPU memory for the Cibcom computations (by the program's
  own memory formula).

## What is computed

The prototype runs two different computations on the same input-output table: Cockshott's, from
`LabVal.java`, and Cibcom's two, from Algoritmos.md. Each one exists in several versions, the
*modes*: the same equations solved in a different order, on one CPU core, on every core or on the
GPU. The modes of one computation give the same answer, to the tolerance given for each below
(except a plain Jacobi of Cockshott's computation, kept only for a check). The tables and charts
never mix the two computations, and each column says which mode it is.

### Cockshott's computation

Notation, for the table as `LabVal.java` reads it: products i = 1…R (the rows it sums; n − 1 in
the synthetic economies) and columns j = 1…C (the industries, then `Total Intermediate Demand`, the
final-demand columns and the exports, up to `Total Exports`, written X; n + 7 columns in the
synthetic economies); F_ij the
input-output entry and K_ij the capital stock; w_j the compensation of employees, m_j the imports
and out_j the total output of column j; r the profit rate, gross operating surplus over the capital
stock, both taken from the `Total Demand…` column. Each pass goes through the columns in order and
computes (`LabVal.java:54–83` at `ec22404`):

```text
T_j = w_j + m_j·v_X + Σ_i v_i·F_ij               v_j = T_j / (out_j + 0.1)
P_j = w_j + m_j·p_X + Σ_i v_i·(F_ij + r·K_ij)    p_j = P_j / (out_j + 0.1)
```

After each of the first 10 passes it multiplies every v_j by Σ_j out_j / Σ_j T_j (sums over all C
columns), so that total value equals total output; p is never rescaled. It stops after 11 passes
and prints, for every column, T_j ("labour value of final output") and P_j ("production price of
final output"), cut to integers, plus r. When reading the results, keep in mind:

- **The unit is money, not hours.** The labour is the compensation of employees, and the rescaling
  expresses the values in units of the table's total output.
- **The values are updated in place.** When column j is computed, the rows i < j already hold this
  pass's v_i, while the rows i ≥ j and v_X still hold the previous pass's, rescaled. This is
  Gauss–Seidel ([below](#the-algorithms)), and together with the rescaling it decides where the
  iteration ends.
- **The production prices value inputs and capital at labour values.** The sum in P_j uses v_i,
  not p_i; the price vector comes back only through the imports, p_X. The prototype reproduces
  this as written.
- **11 passes do not always converge.** On the aligned UK table they stop 0.18% away from where the
  iteration ends ([Findings along the way](#findings-along-the-way)).

### Cibcom's computations

Algoritmos.md defines two, on the matrix of technical coefficients a_ij = F_ij / out_j, here the
R × R block of products (the final-demand columns are not part of A):

- **§2, embodied hours:** `H = l + HA`, that is, H_j = l_j + Σ_i H_i·a_ij, the hours one unit of
  product j contains, directly and through its inputs. H is a row vector: each H_j sums down column
  j of A.
- **§1, material balance:** `x = Ax + y`, that is, x_i = y_i + Σ_j a_ij·x_j, how much of each
  product has to be made, inputs included, to deliver the final demand y (here y_i is the sum of
  the five final-demand columns of row i). x is a column vector: each x_i sums along row i of A.

Algoritmos.md defines l as the direct hours per unit. The tables have no hours, so the prototype
uses the same row as Cockshott: l_j = w_j / out_j + m_j / (out_j·e), with the imports converted by a
fixed e = 2.0 stored in the file. That import term is this prototype's choice; Algoritmos.md does not
say how imports enter. Both iterations stop when the largest relative change in a pass falls below
ε: max_j |ΔH_j| / max(ε, H_j) for H, max_i |Δx_i| / max(1, x_i) for x, with ε = 10⁻⁶ in the
timings (the reference value Algoritmos.md gives for x) and 10⁻¹² in the checks.

### How the two differ

Written per unit, Cockshott's value and Cibcom's H have the same form:

```text
Cockshott:  v_j = (w_j + m_j·v_X + Σ_i v_i·F_ij) / (out_j + 0.1)
Cibcom:     H_j = (w_j + m_j/e   + Σ_i H_i·F_ij) / out_j
```

They are still different computations, and no check compares their numbers:

| | Cockshott (`LabVal.java`) | Cibcom (Algoritmos.md) |
|---|---|---|
| Result | T_j and P_j, totals per column, and r | H_j per unit of product, and x_i |
| Columns | the industries and the columns after them, up to the exports (C) | the products only (R) |
| Imports | at the value of exports, v_X, which the iteration computes | at a fixed rate, 1/e (the prototype's choice) |
| Denominator | out_j + 0.1 | out_j |
| Rescaling | v, after each of the first 10 passes | none |
| Stops | after 11 passes | when the change falls below ε |
| Capital and profit | P_j uses K and r | not used (the Cibcom modes do not even read K) |
| Quantities | – | x = Ax + y |
| Order inside a pass | in place; with the rescaling, the order changes the answer | does not change the answer: Gauss–Seidel and Jacobi reach the same solution |

### The algorithms

Every mode repeats a pass, until the change is small enough or for 11 passes. They differ in how a
pass is organized:

- **Gauss–Seidel** (Cockshott's loop, and §1 of Algoritmos.md) goes through the columns, or the
  rows, in order and overwrites each value as soon as it is computed, so the next ones in the same
  pass already use it. It needs fewer passes, but column j has to wait for columns 1…j − 1, so it
  is sequential.
- **Jacobi** (§2 of Algoritmos.md, and every Cibcom mode on all cores or on the GPU) computes every
  value of a pass from the previous pass only, so all of them can be computed at once. It usually
  needs more passes: for x, 20 against Gauss–Seidel's 13 at ε = 10⁻⁶.

Without a rescaling both reach the same solution: for x, they agree to 8.2×10⁻¹³ when both stop at
ε = 10⁻¹² (E4 and `cpu-par`), and at ε = 10⁻⁶ each is within 10⁻⁶ of that solution (E4). With
Cockshott's rescaling they end at different points: a plain Jacobi of his computation, the modes
`jacobi-rows` and `dense-jacobi`, gives another answer and is kept only for a check. So his
computation runs in parallel in two other ways:

- **His same steps, by blocks** (`dense-gs-blocks` on the GPU, `gs-blocks-par` on all cores) give
  the same sequence of values as his loop, pass by pass. The columns are split into blocks (64 on
  the GPU, 256 on the CPU); most of the work, the sums over rows whose values are already known,
  runs in parallel, and only inside a block are the columns finished one after the other. Same 11
  passes and same values to ~10⁻¹⁴; the terms are summed in a different order (E5, `cpu-par`).
- **`jgs`** (`jgs`, `jgs-par`, `dense-jgs`, `sparse-jgs`) is a Jacobi pass that feeds each row the
  way his sweep would have seen it: the rows i < j, which his sweep has already updated before the
  rescaling, enter divided by the previous pass's rescaling factor. All columns run at once, and it
  ends where his loop would end if it kept going (his loop with 200 passes; the test
  `jgs_reaches_the_gs_point`), not at his 11-pass values. It stops when T changes by less than
  10⁻¹³: 24–26 passes on the dense economies, 30–32 on the sparse ones, 51 on the UK table. Its
  distance from his answer is how far his 11 passes still are from that end point: at most
  1.7×10⁻¹⁰ on the synthetic dense economies (E2), 4.5×10⁻¹⁰ to 6.1×10⁻¹⁰ on the sparse ones (E3),
  and 1.8×10⁻³ on the UK table.

Two more differences between modes leave the computation untouched:

- **Memory order.** `gs` reads the matrix the way his code stores it, `F[row][col]` in Java, so
  going down a column touches a different row array at every step; `gs-transposed` keeps each
  column contiguous. It does the same sums in the same order and gives the same bits (test
  `gsTransposed_equals_gs`), 16× faster at 4,096 sectors (2,639 against 161.3 ms). This is most of
  the gap between his loop and the GPU's passes (40× at that size); for his whole program, reading
  the CSV files weighs even more.
- **Only the non-zeros.** The sparse and Cibcom modes store only the non-zero entries: by column
  (CSC) for Cockshott's computation and for H, by row (CSR) for x, which is why `x` first builds a
  row-wise copy of the matrix ([Faster host-side preparation](#faster-host-side-preparation)).
  `gs-sparse` gives exactly the numbers of `gs` (E3).

### Every mode

The tables describe each mode by what it does; this is the list, with the names used by the command
lines and by `results/measurements.txt`. There, `labval.Cibcom --quantity h` is recorded as
`mode=cibcom-h`, `h-par` as `cibcom-h-par`, and so on; `side=java` or `side=rust` tells them apart
from the GPU modes of the same name.

| Mode | Computation | How | Runs on | Stops | Passes | Where in the results |
|---|---|---|---|---|---|---|
| `planning.LabVal` (the original) | Cockshott | his program, unchanged, reading the CSV files | Java, 1 core | 11 passes | 11 | dense table, "Original"; dense chart, left |
| `gs` | Cockshott | his loop, retyped, reading `economy.bin` | Java, 1 core | 11 passes | 11 | "Loop copy"; dense chart, right, orange |
| `gs-transposed` | Cockshott | `gs` reading the matrix column by column | Java, 1 core | 11 passes | 11 | "Well-written CPU, 1 core"; green circles |
| `gs-blocks-par` | Cockshott | his same steps, blocks of 256 columns | Java, all cores | 11 passes | 11 | "Well-written CPU, all cores"; green squares |
| `dense-gs-blocks` | Cockshott | his same steps, blocks of 64 columns | GPU | 11 passes | 11 | dense table, "GPU"; blue and yellow lines |
| `dense-jgs` | Cockshott, end point | `jgs` | GPU | change < 10⁻¹³ | 24–26 (UK: 51) | note under the dense table; E2 |
| `gs-sparse` | Cockshott | `gs` over the non-zeros | Java, 1 core | 11 passes | 11 | sparse table, "CPU, 1 core"; sparse chart, Cockshott panel, circles |
| `jgs` | Cockshott, end point | `jgs` | Java, 1 core | change < 10⁻¹³ | – | checks only |
| `jgs-par` | Cockshott, end point | `jgs`, columns split among threads | Java, all cores | change < 10⁻¹³ | 30–32 | sparse table, "CPU, all cores"; squares |
| `sparse-jgs` | Cockshott, end point | `jgs` over the non-zeros | GPU | change < 10⁻¹³ | 30–32 | sparse table, "GPU"; blue and yellow lines |
| `jacobi-rows`, `dense-jacobi` | Cockshott, another answer | plain Jacobi with his rescaling | Java, 1 core; GPU | 11 passes | 11 | the `jacobi` check (`jacobi-rows` also in `results/tables.md`) |
| `h` | Cibcom H | Jacobi, §2 as written | Java, 1 core | ε | 20 | Cibcom table, "CPU, 1 core"; sparse chart, H panel, circles |
| `h-par` | Cibcom H | the same Jacobi, columns split; identical bit for bit | Java, all cores | ε | 20 | "CPU, all cores"; squares |
| `cibcom-h` | Cibcom H | Jacobi, by column | GPU | ε | 20 | "GPU"; blue and yellow lines |
| `x` | Cibcom x | Gauss–Seidel, §1 as written | Java, 1 core | ε | 13 | Cibcom table, "CPU, 1 core"; sparse chart, x panel, circles |
| `x-par` | Cibcom x | Jacobi, rows split | Java, all cores | ε | 20 | "CPU, all cores"; squares |
| `cibcom-x` | Cibcom x | Jacobi, by row | GPU | ε | 20 | "GPU"; blue and yellow lines |
| `direct-h`, `direct-x` | Cibcom H and x | dense Gaussian elimination | Java, 1 core | – | – | E4 only (up to 4,096 sectors) |

## Same computation, same answer: where the GPU wins

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/dense-dark.svg">
  <img alt="Two log-log charts of time against sectors. Left, whole program: Cockshott's LabVal.java is 13 times slower than the GPU at 8,192 sectors and fails at 16,384. Right, the 11 passes, and the passes plus copying the matrix to the GPU: at 16,384 sectors his loop as written takes 187 times the GPU's time (78 times counting the copy), and a CPU loop reading the matrix in order takes 7.4 times on one core (3.1 counting the copy) and 3.5 times on all cores (1.5 counting the copy); below 4,096 sectors that CPU loop on all cores is faster than the GPU, and on one core up to 512 sectors." src="results/charts/dense-light.svg" width="900">
</picture>

Both axes are logarithmic: each gridline is 10× the one below, so the vertical gap between two
lines is the ratio between them. On the left, his whole program against the GPU version doing the
same 11 passes: up to 256 sectors both take about 300 to 400 ms, almost all of it starting Java or CUDA.
On the right, the 11 passes: the orange line (his loop as he wrote it) climbs much faster than
the green one (the same loop reading the matrix in order, on one CPU core), which is why much of
the gain on the left comes from memory order; most of the rest is his slow CSV reading. The blue line is the GPU with the matrix already on
the card; it crosses the green line near 1,024 sectors and pulls ahead after it. The yellow line adds
copying the matrix to the card (the left panel already counts it): with the copy, the GPU passes
match the in-order CPU loop at 2,048 sectors and beat it from 4,096, by 1.6× to 3.1×. The green
squares are that loop on all 12 cores: they stay within about 2× of the one-core line, because
reading the matrix from memory, not arithmetic, sets the pace on the CPU (see [The CPU on every core](#the-cpu-on-every-core)). The
labels give each line's time as a multiple of the GPU's. The numbers are in
[Cockshott's computation, dense](#cockshotts-computation-dense-ms).

## At scale: millions of sectors

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/sparse-dark.svg">
  <img alt="Three log-log charts of time against sectors, 10 thousand to 10 million: the passes on one CPU core, on all CPU cores, on the GPU, and on the GPU plus copying the data to it. At 10 thousand sectors the copy alone takes longer than the whole CPU computation on one core, so counting it the GPU is slower. At 10 million sectors the CPU on all cores takes 13, 9.8 and 11 times the GPU's time for Cockshott's computation, Cibcom's H and x (8.0, 7.0 and 7.9 times counting the copy): 22.9, 9.7 and 10.7 seconds against 1.8, 1.0 and 1.0." src="results/charts/sparse-light.svg" width="900">
</picture>

Real input-output tables are sparse: each product uses a handful of inputs. The green circles are
the passes on one CPU core, the green squares on all 12 cores, the blue line the passes on the GPU
with the data already on the card, and the yellow line adds copying the data to the card. With 10
thousand sectors that copy alone takes longer than the whole computation on one CPU core, so the
GPU only pays off from about 100 thousand sectors; from there the gap widens with size, even
against all cores.
At 10 million sectors the GPU takes 1.0 to 1.8 seconds for the passes and 1.4 to 2.9 seconds with
the copy, while all CPU cores take 10 to 23 seconds (one core was not timed at that size). Starting the
program and reading the file are not counted here; the next chart shows them. In the panel of Cockshott's computation,
one core runs his Gauss–Seidel (11 passes) while all cores and the GPU run
[`jgs`](#the-algorithms) to the same end point (30 passes; see the footnote under the chart),
which is why all cores look slower there than
one core at 10 thousand sectors, and only 1.1× to 1.5× faster above it: per pass they are 1.6× to
4.0× faster. The numbers are in [sparse](#cockshotts-computation-sparse-ms) and
[Cibcom](#cibcom-computation-sparse-ms).

## Where the time goes at 10 million sectors

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/host-dark.svg">
  <img alt="Stacked bars of where the time goes at 10 million sectors. H took 5.6 seconds before and 3.0 after; x took 22.4 seconds before and 4.9 after, mostly because building the matrix A on the CPU went from 14.5 to 1.9 seconds. The GPU passes take about 1 second in every case." src="results/charts/host-light.svg" width="900">
</picture>

At this size the GPU is no longer the slow part: before the GPU starts, the program has to read
a 7.45 GB file and build the matrix A on the CPU. That used to run on one core and took most of the
time, especially for `x`, which needs a row-wise copy of the matrix. Spreading it over every core
cut `x` from 22.4 s to 4.9 s with bit-for-bit identical results; what is left is mostly reading
the file and the ~1 s of GPU passes. Details in
[Faster host-side preparation](#faster-host-side-preparation).

## How it was measured

The Java loop = median of 3 repetitions after 2 warm-up repetitions (JIT) outside the timer; the
GPU loop = median of 5 repetitions; the all-cores CPU modes = median of 5 after 2 warm-up
repetitions; the original = 1st run and median of runs 2–4, timed from
outside the process; GPU "end to end" = the whole process (reads `economy.bin`, starts the CUDA
context, compiles the kernels, uploads, computes, downloads). "Upload" in the tables is copying
the data to the GPU, the yellow lines of the charts: "loop + upload" = the passes plus that copy.
One process at a time, never two side by side.

## Equivalence criteria (results/checks.txt)

| Criterion | What it proves | Sizes | Largest difference | Limit |
|---|---|---|---|---|
| original | the unchanged `LabVal.java` runs on the synthetic economies | 129, 512, 4096 (8192 in the measurements); aligned UK | – | exit 0, 5 lines |
| E1 | the copy prints the same as the original | 129, 512, 4096; aligned UK | identical | identical |
| E1-bin | binary and CSV give the same numbers | 129, 512, 4096 | identical | identical |
| E5 | the GPU does the same steps: every pass up to 4096, the final one at 8192 and 16384 | 512, 1000, 2048, 4096, 8192, 16384; aligned UK | 1.1×10⁻¹⁴ per pass; 1.9×10⁻¹⁴ on the final one (UK: 1.3×10⁻¹⁵) | 10⁻¹¹ |
| E2 | `jgs` (GPU) reaches his answer | 512, 2048, 4096; aligned UK | 1.7×10⁻¹⁰ (UK: 1.8×10⁻³) | max(10⁻⁹, 10·d) |
| E3 | the sparse version is the same computation (CPU = dense; the GPU passes E2) | 4096 dense; 10⁴, 10⁵, 10⁶, 10⁷ sparse | 0 (CPU); 6.1×10⁻¹⁰ (GPU) | 10⁻¹²; τ of E2 |
| E4 | Cibcom: GPU = Algoritmos.md with ε = 10⁻¹²; with ε = 10⁻⁶ within ≤ 10⁻⁵; = direct solve | 512, 4096 dense; 10⁴ to 10⁶ sparse (x: 10⁷*) | 8.6×10⁻¹⁵ (H), 8.0×10⁻¹³ (x); direct 9.4×10⁻¹³ | 10⁻⁹; 10⁻⁵ |
| residual | Cibcom without a CPU solve: the GPU's `H` and `x` satisfy `H = l + HA` and `x = Ax + y` (one pass, code independent of `Cibcom`) | 512 dense; 10⁴, 10⁶ and 10⁷ sparse | 4.7×10⁻¹³ with ε = 10⁻¹²; 4.8×10⁻⁷ with ε = 10⁻⁶ | ε |
| cpu-par | the CPU on every core gives the single-core answers: his same steps by blocks = his loop on every pass; `jgs-par` = `jgs`; `h-par` = `h`; `x-par` (Jacobi) = `x` (Gauss–Seidel) | 512, 4096, 16384 dense; 10⁴, 10⁶, 10⁷ sparse | blocks 4.8×10⁻¹⁵ (final pass at 16384); jgs 3.9×10⁻¹⁴; H identical; x 8.2×10⁻¹³ | 10⁻¹¹; 10⁻¹²; 0; 10⁻⁹ |
| auxiliary | jacobi, memory, not-converge, nan (NaN never counts as "converged"), warmup, sparse-perf (3.2 ms/pass with 10⁶) | – | – | – |

d = how far his 11 passes still are from the end point (gs with 11 against 200 passes). On the
aligned UK table d = 1.8×10⁻³: the GPU (`jgs`, 51 passes) gives the end point. *10⁷ sectors: the `x` of E4
passed with the kernels from before the performance fix (below) and was not redone, and the `H` of
E4 did not run (the Java side ran out of RAM). With the current kernels, E3, `residual` and
`cpu-par` passed at 10⁷, and 10⁷ was timed on the GPU only (the `gpu-sparse` phase; the all-cores
CPU times at 10⁷ are from an earlier run). The `cpu-par` lines at 16384 are also from an earlier
run. `residual`
checks that the answer solves the equation with an error below ε; it does not compare it number by
number with Algoritmos.md.

## Cockshott's computation, dense (ms)

Every column here does his 11 passes and gets his answer ([The algorithms](#the-algorithms)):
"Original" = his program; "Loop copy" = `gs`; "Well-written CPU" = `gs-transposed` (his loop
reading the matrix in order, 1 core) and `gs-blocks-par` (all cores); "GPU" = `dense-gs-blocks`.
The modes are listed in [Every mode](#every-mode).

| Sectors | Original, end to end (median) | … without reading the CSV | Loop copy | Well-written CPU, 1 core | Well-written CPU, all cores | GPU: loop | + upload | end to end | 1 core ÷ GPU (loop) | … (loop + upload) | All cores ÷ GPU (loop) | … (loop + upload) | Original ÷ GPU (end to end) | … without the reading | Difference from his (E5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 128 (aligned UK) | 356 | 231 | 0.9 | 0.7 | 1.1 | 2.54 | 10.3 | 301 | 0.3× | 0.1× | 0.4× | 0.1× | 1.2× | 0.8× | 1.3×10⁻¹⁵ |
| 129 | 341 | 210 | 0.6 | 0.7 | 1.0 | 1.95 | 7.6 | 313 | 0.3× | 0.1× | 0.5× | 0.1× | 1.1× | 0.7× | – |
| 256 | 402 | 234 | 3.3 | 2.3 | 2.5 | 3.69 | 8.2 | 311 | 0.6× | 0.3× | 0.7× | 0.3× | 1.3× | 0.8× | – |
| 512 | 464 | 233 | 10.4 | 2.6 | 4.9 | 6.96 | 12.8 | 316 | 0.4× | 0.2× | 0.7× | 0.4× | 1.5× | 0.7× | 3.8×10⁻¹⁵ |
| 1024 | 737 | 299 | 60.7 | 18.1 | 10.1 | 16.57 | 23.4 | 363 | 1.1× | 0.8× | 0.6× | 0.4× | 2.0× | 0.8× | – |
| 2048 | 1,843 | 638 | 513.2 | 43.2 | 30.7 | 33.65 | 45.4 | 433 | 1.3× | 1.0× | 0.9× | 0.7× | 4.3× | 1.5× | 6.6×10⁻¹⁵ |
| 4096 | 6,395 | 2,518 | 2,639 | 161.3 | 101.2 | 66.70 | 103.4 | 747 | 2.4× | 1.6× | 1.5× | 1.0× | 8.6× | 3.4× | 1.1×10⁻¹⁴ |
| 8192 | 27,826 | 12,201 | 14,765 | 634.2 | 328.9 | 138.95 | 261.2 | 2,106 | 4.6× | 2.4× | 2.4× | 1.3× | 13× | 5.8× | 1.2×10⁻¹⁴ (final) |
| 16384 | does not run | – | 63,448 | 2,524 | 1,186 | 339.15 | 808.8 | 7,084 | 7.4× | 3.1× | 3.5× | 1.5× | – | – | 1.9×10⁻¹⁴ (final) |

- "Without the reading" = the original's median minus the time his CSV reader takes on its own
  (`ReaderTimer`, one run): 125, 132, 169, 231, 439, 1,205, 3,877 and 15,625 ms.
- First run of the original: 400, 369, 355, 511, 717, 1,959, 6,891 and 29,445 ms.
- The original runs with `-Xmx24g -Xss256m`. With the default JVM options it fails from 8192
  sectors on (exit 1; his CSV reader was seen overflowing the default stack at that size); with
  16384 it fails even with `-Xmx24g -Xss256m` (exit 1 after 175 s; the cause was not recorded).
- Loop copy ÷ GPU (loop): 40× (4096), 106× (8192), 187× (16384).
- What he prints against the GPU: the original's printed values and production prices (truncated
  to integers by his `printResult`) equal the GPU same-steps results truncated the same way, on the
  aligned UK table (141 columns), 512 and 4096 sectors. The only apparent mismatch, at 4096, is his:
  the `Total Intermediate Demand` column is worth ~1.3×10¹⁰, and Java's `(int)` cast saturates, so
  he prints 2,147,483,647 for it (the GPU and his loop copy agree on the real value to 4.8×10⁻¹⁵).
- The same end point, faster: `dense-jgs` (24–26 passes down to 10⁻¹³; 51 on the aligned UK table)
  takes 15.34, 47.71 and 183.33 ms with 4096, 8192 and 16384 sectors (E2 checked up to 4096).

## Cockshott's computation, sparse (ms)

"CPU, 1 core" = `gs-sparse`, his loop over the non-zeros (11 passes). "CPU, all cores" = `jgs-par`
and "GPU" = `sparse-jgs`: both run `jgs` down to 10⁻¹³, so they reach the point his loop tends to
in about 30 passes, not his 11 passes ([The algorithms](#the-algorithms)).

| Sectors | CPU, 1 core | CPU, all cores | GPU: loop | + upload | end to end | Passes (GPU / all cores) | 1 core ÷ GPU (loop) | … (loop + upload) | All cores ÷ GPU (loop) | … (loop + upload) | Difference from his (E3) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10⁴ | 5.6 | 9.9 | 4.58 | 10.9 | 299 | 32 / 32 | 1.2× | 0.5× | 2.2× | 0.9× | 4.5×10⁻¹⁰ |
| 10⁵ | 67.3 | 59.5 | 14.21 | 24.9 | 354 | 31 / 32 | 4.7× | 2.7× | 4.2× | 2.4× | 6.1×10⁻¹⁰ |
| 10⁶ | 1,070 | 737.5 | 105.69 | 181.9 | 675 | 30 / 30 | 10× | 5.9× | 7.0× | 4.1× | 5.2×10⁻¹⁰ |
| 10⁷* | – | 22,874 | 1,782 | 2,874 | 5,086 | 30 / 30 | – | – | 13× | 8.0× | 4.8×10⁻¹⁰ |

*10⁷: one core was not timed, and the all-cores time is from an earlier run (the GPU's are from
this one).

## Cibcom computation, sparse (ms)

"CPU, 1 core" = Algoritmos.md as written: `h` (§2, Jacobi) and `x` (§1, Gauss–Seidel). "CPU, all
cores" = `h-par` and `x-par`, and "GPU" = `cibcom-h` and `cibcom-x`, all in Jacobi. All of them
stop at ε = 10⁻⁶; for `x`, Gauss–Seidel gets there in 13 passes and Jacobi in 20
([The algorithms](#the-algorithms)).

| Sectors | Quantity | CPU, 1 core | Passes | CPU, all cores | Passes | GPU: loop | + upload | end to end | GPU passes | 1 core ÷ GPU (loop) | … (loop + upload) | All cores ÷ GPU (loop) | … (loop + upload) | GPU × CPU difference, ε = 10⁻¹² (E4) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10⁴ | H | 3.8 | 20 | 2.7 | 20 | 1.79 | 6.2 | 300 | 20 | 2.1× | 0.6× | 1.5× | 0.4× | 8.4×10⁻¹⁶ |
| 10⁴ | x | 2.1 | 13 | 2.9 | 20 | 1.98 | 6.6 | 315 | 20 | 1.1× | 0.3× | 1.5× | 0.4× | 7.5×10⁻¹³ |
| 10⁵ | H | 45.1 | 20 | 9.7 | 20 | 5.18 | 11.6 | 342 | 20 | 8.7× | 3.9× | 1.9× | 0.8× | 8.5×10⁻¹⁶ |
| 10⁵ | x | 31.6 | 13 | 10.0 | 20 | 5.00 | 12.1 | 349 | 20 | 6.3× | 2.6× | 2.0× | 0.8× | 7.4×10⁻¹³ |
| 10⁶ | H | 885.1 | 20 | 196.3 | 20 | 39.98 | 82.2 | 532 | 20 | 22× | 11× | 4.9× | 2.4× | 1.1×10⁻¹⁵ |
| 10⁶ | x | 557.8 | 13 | 185.4 | 20 | 40.39 | 86.4 | 682 | 20 | 14× | 6.5× | 4.6× | 2.1× | 8.0×10⁻¹³ |
| 10⁷ | H | – | – | 9,678 | 20 | 988.88 | 1,375 | 3,310 | 20 | – | – | 9.8× | 7.0× | – (residual 3.5×10⁻¹³) |
| 10⁷ | x | – | – | 10,737 | 20 | 982.08 | 1,368 | 5,188 | 20 | – | – | 11× | 7.9× | – (residual 4.5×10⁻¹³) |

The end to end of `x` is longer because the row-wise (CSR) copy of the matrix is built on the host.
With 10⁷ one core was not timed and the all-cores times are from an earlier run; the last column
gives, instead of E4, the equation residual with ε = 10⁻¹². The other columns come from one run,
after the host-side change below.

## Faster host-side preparation

Before the GPU starts, the Cibcom modes read `economy.bin` and build the matrix A on the host. At
10⁷ sectors that was most of the process, on one core. Three changes:

- **Read only what is used.** The Cibcom modes skip the capital matrix K (2.8 GB of the 7.45 GB file);
  the program now checks the file size up front, since it no longer reads to the end.
- **`a_ij = F_ij / out_j` on every core**, by ranges of columns with the same number of entries, and
  the CSC indices for `H` are used in place instead of copied.
- **The row-wise copy (CSR) for `x` in three passes through row buckets** of ~4 MB: count per
  bucket, copy each entry into its bucket in column order, then spread each bucket into its rows
  inside the cache. A first parallel attempt by ranges of rows only got to ~7 s: every thread
  re-read all the row indices, and its scattered writes did not fit in cache.

| | `H` before | `H` after | `x` before | `x` after |
|---|---|---|---|---|
| Reading `economy.bin` | 2.3 s | 0.9 s | 5.8 s | 0.9 s |
| Building A and the GPU chunks | 1.4 s | 0.4 s | 14.5 s | 1.9 s |
| Inside the program (`total_ms`) | 5.6 s | 3.0 s | 22.4 s | 4.9 s |
| Whole process, timed from outside (median of 5) | 9.7 s | 3.3 s | 23.8 s | 5.2 s |

"Before" for the first three rows is one instrumented run of the old code (its reading varied
from 2.3 to 5.8 s with the state of the OS file cache); "after" is the median of 5 runs. The output
is the same, bit for bit: the 16 dumps of `H` and `x` (ε = 10⁻¹² and 10⁻⁶; 512 dense, 10⁴, 10⁶ and
10⁷ sparse) are byte-identical to those of the old code, the parallel construction matches the
single-threaded one for 1 to 1000 threads in the unit tests, and the 45 E4, `residual` and `nan`
checks rerun gave exactly the lines already recorded. Every logical core is used by default
(`LABVAL_THREADS` changes it; 6, 12 and 24 threads gave 2.1, 2.0 and 1.7 s for the preparation of
`x`).

## The CPU on every core

The CPU references above that say "all cores" run in Java on the 12 cores of the Ryzen (24 threads,
`--threads` changes it), with the same steps or the same end point as the single-core and GPU
versions:

- **Dense, his same steps (`gs-blocks-par`).** His Gauss–Seidel is sequential column by column, so
  it is split into blocks of 256 columns: every column of a block is summed in parallel with the
  new values of the rows already done, then the block's columns are finished one after the other.
  The same sequence of values as his loop, to 4.8×10⁻¹⁵ (`cpu-par`).
- **Sparse, Cockshott's computation (`jgs-par`).** `jgs`, the GPU's algorithm, with the columns of
  a pass split among the threads: the same end point and the same 30 passes as the GPU.
- **Cibcom (`h-par`, `x-par`).** `H` in Jacobi, split by columns, identical bit for bit to the
  single-core version; `x` in Jacobi, split by rows, as on the GPU (the Gauss–Seidel of
  Algoritmos.md is sequential), reaching the single-core answer to 8.2×10⁻¹³.

What they show:

- **The dense computation scales poorly on the CPU: it is limited by memory.** One core already
  reads the matrix at ~19 GB/s; all cores reach ~40 GB/s, so they are only 1.9× faster than one core
  at 8,192 sectors and 2.1× at 16,384, and 1.4× to 1.8× from 1,024 to 4,096. Below that they are
  slower, since handing the work to the threads costs more than the passes. A first version, built
  like the GPU's (sum the whole matrix, then correct the later columns), read the matrix 1.5 times
  per pass and was slower than one core from 1,024 sectors up (2.5 s against 2.1 s for one core at
  16,384, in that session); it was replaced by the one above, which reads it once.
- **The sparse ones gain more, but random reads limit them.** At 1 million sectors all cores are
  4.5× faster than one core for `H`, and `jgs` runs 4.0× faster per pass; at 10 million the vectors
  no longer fit in the CPU caches, and each pass of `H` takes ~0.5 s against 0.05 s on the GPU.
- **The first round of these measurements was discarded:** it was taken with the first dense
  version and with something else competing for the machine (`jgs-par` at 10⁶ took 2.6 s there and
  0.7 to 0.9 s in every run since); the numbers above are from later runs, with 5 repetitions each.

## Scaling past one GPU

Nothing in this section was built or measured: it says why the GPU version is the step toward more
than one GPU or machine, and what would limit it.

- **His program can only grow vertically.** It runs on one core and keeps both matrices whole
  (`F` and `K`, every entry, in Java `double[][]`), so only a faster core and more memory take it
  further; at 1 million sectors the two matrices alone would take 16 TB. Its loop is also
  sequential inside each pass: column j waits for columns 1…j − 1.
- **His same steps parallelize only inside one machine.** By blocks (`gs-blocks-par`,
  `dense-gs-blocks`) they use every core or a GPU, but each block of columns still waits for the
  one before it: hundreds of waits per pass (256 at 16,384 sectors, with the GPU's blocks of 64
  columns). Across GPUs or machines, every wait would be a round trip.
- **The parallel pass splits.** In the Jacobi passes (`jgs` for his computation, which reaches
  the point his loop tends to, and Jacobi for Cibcom's), every column depends only on the previous
  pass, and the matrix keeps only its non-zeros. Each GPU could take a range of columns of A (of
  rows, for `x`); `economy.bin` is already stored column by column, so each would read only its
  range. At every pass the GPUs would exchange the slices of the vector they computed, plus one
  number for the stopping rule. At 10 million sectors the vector is 80 MB, and a pass of `H` takes
  ~49 ms on this card (988.88 ms for 20 passes).
- **The exchange sets the cost.** Rough estimates for moving 80 MB once per pass: ~3–7 ms over
  PCIe 4.0 inside one computer, ~7 ms over a 100 Gb/s network, ~70 ms over 10 Gb/s (more than a
  whole pass on one GPU) and ~700 ms over 1 Gb/s. Several GPUs in one computer, or machines on a
  fast network, would add memory (two 10 GB cards would hold about 2×10⁷ sectors) and some speed;
  an office network would not. The synthetic economies are the worst case here: their suppliers
  are drawn at random, so every slice needs almost the whole vector. A real table, where sectors
  trade mostly within groups, could be split so as to exchange less.
- **The same applies to Cibcom's own specification.** Algoritmos.md §1 gives Gauss–Seidel for
  `x`, which has the same chain inside each pass. The all-cores and GPU modes use Jacobi, which
  reaches the same `x` (to 8.2×10⁻¹³ at ε = 10⁻¹²) in 20 passes instead of 13 at ε = 10⁻⁶; that
  is the form that splits across machines.
- **One larger card is the other route.** 100 million sectors would need about 45 GB of GPU memory
  for the Cibcom computations (by the program's own memory formula), which one 80 GB card holds.

## Findings along the way

- The original does not run with the data its own repository publishes (next section).
- On the aligned UK table his 11 passes do not converge: they stop 0.18% away from the end point
  (d = 1.8×10⁻³ in E2).
- On small tables the GPU does not win: on the aligned UK table (128 sectors) his loop does the 11
  passes in 0.9 ms (0.7 ms reading the matrix in order), the GPU in 2.5 ms, and end to end his
  program takes 356 ms and the GPU version 301 ms.
- Gauss–Seidel and Jacobi only disagree because of the normalization he applies on every pass; in
  an earlier throwaway test (512 sectors, 300 passes, normalization turned off, not kept in the
  repository) both gave the same number, so the Cibcom computation does not need `jgs`.

## The original program and the published data

`LabVal.java` (commit `ec22404`, compiled unchanged) does not run with the two CSV files the
`plancode/LabValues` script points to: it uses the column index of the input-output table (145
columns) on the capital matrix (143 columns), giving `ArrayIndexOutOfBoundsException: Index 144 out
of bounds for length 143` (`LabVal.java:55`), and it looks for the rows `Compensation of employees`
and `Total Output`, which in the CSV are called `labour` and `Output`. The published history (7
commits) has no consistent pair of code and data.

It runs (E1 identical) on the **aligned UK table**, a copy aligned by name (`scripts/align_uk.py`):
without the `Owner-occupiers' housing` sector (row and column, which the capital matrix lacks),
without the `PublicSector` column and with the two labels renamed. On that table (128 sectors) the
profit rate it prints is 0.103.

## Fixes made during the measurements

- **Slow sparse version.** The first measurement showed the GPU slower than the CPU with 10⁶
  sectors (45 ms per pass). Causes: (1) every thread of the `rescale` and `scale_vs` kernels summed
  all the partial totals on its own (C × C/256 reads per pass); now `total_sum` does that sum once,
  in the same order; (2) one thread per column chunk read memory in an uncoalesced way; now a warp
  of 32 threads reads each chunk. Result: 3.3 ms per pass.
- **Undetected NaN.** The comparator would have accepted a result with NaN (NaN > x is false) and
  the GPU's tolerance stop would have treated it as converged. Now both reject non-finite values
  (the `nan` criterion).
- **Java measured without warm-up.** The first measurements took the median of 3 repetitions in a
  cold JVM; the well-written CPU seemed to lose to the GPU up to 1024 sectors. Now there are 2
  warm-up repetitions outside the timer.

After these fixes every check was redone (except 10⁷) and the CPU timings were measured again. On
2026-11-27, `run-all.sh large` redid every check except E4 at 10⁷ and `cpu-par` at 16384, and every
timing except the all-cores CPU at 10⁷.

## Caveats

- The CPU references are Java (the all-cores ones with 24 threads on 12 cores); a C or Rust version
  could be somewhat faster, but on the dense computation memory bandwidth, not the language, sets
  the limit. The machine had other programs open during every measurement (about 1.5 of the 24
  logical cores busy when checked, on 2026-11-26), which weighs more on the all-cores runs.
- The timings move from run to run. Between the run of 2026-11-26 (in the git history) and this
  one, at the larger sizes the one-core Java times rose by up to about half, the all-cores ones fell
  by up to about a third, and the GPU passes barely moved (the `jgs` modes by up to about a sixth); at
  the smallest sizes, where a run takes a few milliseconds, some moved several times over. The cause
  was not investigated. Conclusions that rest on small differences, such as who wins at 1,024 or
  2,048 dense sectors, can come out either way in another run.
- Synthetic data (plus the aligned UK table). The dense economies have every entry filled.
- Without warm-up, the Java timings varied up to ~2× between runs with 10⁶ sectors; the numbers
  above come from a single warm run.
- The GPU "end to end" includes reading `economy.bin`, starting the CUDA context (~115–190 ms) and
  compiling the kernels (~35–75 ms); it does not include generating the data. The original's
  includes starting the JVM and reading the CSV files with his reader.
- `economy.bin` is read from the OS file cache in the medians; when it had to come from disk, the
  first run at 10⁷ sectors spent 5–11 s reading it.
- "Same steps" is block Gauss–Seidel: the same 11 passes and the same sequence of values as his
  loop, with the terms summed in a different order (hence ~10⁻¹⁴ and not zero).
- The `jgs` versions do 24–51 passes (down to the tolerance), not 11: they give the end point, which
  differs from his 11 passes by how far those have yet to converge (d).
- The prototype was written and measured with Portuguese identifiers and translated to English
  afterwards, without changing any computation; the records in `results/` were converted to the new
  key names rather than measured again. After the translation every check except those of 10⁷ was
  run again and gave the same largest differences (only the `sparse-perf` timing moved, 3.3 → 3.5 ms
  per pass, limit 5).

## How to reproduce

```bash
bash scripts/build.sh
python scripts/charts.py      # the charts, from results/
bash scripts/run-all.sh       # checks + measurements (about an hour)
bash scripts/run-final.sh     # checks (without 10⁷) and the Java timings with warm-up
bash scripts/check.sh residual 10000000 sparse        # the GPU's H and x with 10⁷, via the equation
SIZES=10000000 bash scripts/measure.sh gpu-sparse     # GPU-only timings with 10⁷
bash scripts/check.sh cpu-par 4096 dense             # the all-cores CPU gives the single-core answers
bash scripts/measure.sh cpu-par                      # all-cores CPU timings (dense and sparse, up to 10⁷)
```
