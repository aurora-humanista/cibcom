# A plain-language guide: the planning computations on a graphics card

*Versão em português: [GUIA.md](GUIA.md).*

**Cibcom** is a proposal for a planned economy without money, described in the documents
of this repository (in Portuguese): the population votes on what to produce, a computer system works
out how, and people receive vouchers for the hours they work. Each **prototype** in `prototipos/` is
a small program that tests one claim of those documents with numbers.

This guide explains, without assuming any training in economics or computing, what the labval-gpu
prototype computes, how it measures time, what each term means and how to read the results. The
technical version is in [README.md](README.md), and the full numbers are in [RESULTS.md](RESULTS.md)
and the `results/` folder.

A few formulas appear in grey boxes, for readers who want to check them. The text in words next to
them is enough to follow.

## 1. The question

In Cibcom, a computer system, the SACCI (Sistema Automatizado de Coleta e Computação de Informação,
the automated system for collecting and computing information), does the plan's calculations. Two of
them are in [Algoritmos.md](../../Algoritmos.md) and must be redone whenever the plan changes:

- **How many hours of labour each product contains** (the letter **H**), counting the direct labour
  and that of all its inputs. It is the basis of each good's cost in labour vouchers.
- **How much of each product to make** (the letter **x**) to deliver what the population consumes,
  counting the inputs that production itself uses up along the way.

A real economy has millions of different products. The prototype's question is practical: **do
these calculations fit in a computer, and how long do they take, with millions of products?**
The test separates GPU computation time from the time it takes to transfer the data.

A warning from the start: the tables used carry wages, not hours of labour. So the prototype computes
with wages in place of hours. It measures whether the calculation is possible and fast, not how many
hours a real product contains; for timing the computation, that makes no difference.

There is a second part. **Paul Cockshott**, a British computer scientist who has argued for decades
that planning in labour time can be computed, published a program called `LabVal.java`. It does a
similar calculation with the United Kingdom's input-output table (the table of who buys from whom,
explained in section 3). The prototype measures that program, redoes the same calculation on the
graphics card and checks that the answer is the same.

## 2. A picture to start with: a few fast workers or thousands of simple ones

An ordinary computer does its calculations on the **processor** (the CPU). This machine's CPU has 12
**cores**: like 12 very fast, versatile workers who can do any task, one after another.

The **graphics card** (the GPU) was made to draw images in games, and today it is also used for
artificial intelligence. It has thousands of simpler workers, who are productive when they all do
the same kind of calculation at the same time, each with a piece of the data.

The GPU only helps when the work can be split into independent pieces. If each calculation has to
wait for the result of the previous one, the thousands of workers stand idle in a queue. Much of the
prototype is about this: reorganizing the calculations so they can be done at the same time, without
changing the answer.

There is also an entry cost: the data sits in the computer's memory and has to be **copied to the
card's memory** before the GPU can start. For small calculations, that copy takes longer than the
whole calculation done on the CPU.

## 3. What is computed

### Cibcom's calculation: H and x

Both calculations start from the **input-output matrix** (the letter **A**): a table that says how
much of each product is used to make one unit of every other product. An economy with n products has
a table of n rows by n columns.

- **Embodied hours, H** ([Algoritmos.md](../../Algoritmos.md), section 2). The hours in a loaf of
  bread are the baker's hours, plus the hours contained in the flour, the oven's gas and the wear of
  the machines; and the flour's hours include those of the wheat, of the mill, and so on. The
  calculation starts from each product's direct labour (the letter **l**, a lowercase L) and, at each
  round, adds the labour of the inputs using the values from the previous round. Each round goes one
  stage further back along the chain.
- **Required output, x** ([Algoritmos.md](../../Algoritmos.md), section 1). To deliver 100 loaves to
  the population (**final demand**, the letter **y**), the flour for those loaves must also be made,
  the wheat for that flour, the diesel for the tractor that harvested the wheat, and so on. x is the
  total to produce of each product, counting all of that.

```
H = l + H·A        a product's hours = its direct hours + the hours of its inputs
x = A·x + y        a product's output = what the others use of it + final demand
```

Both calculations are done in **passes** (rounds): start with a guess, redo the calculation with the
result of the previous pass, and repeat. With each pass the result changes less. When it practically
stops changing, the calculation is said to have **converged**. It stops when the change from one pass
to the next falls below a **tolerance** (the letter **ε**, "epsilon"), measured as a proportion of
the value itself:

- in the timings, ε is one millionth: the calculation stops when no value changes by more than one
  part in a million (the reference value Algoritmos.md gives for x);
- in the checks, ε is one trillionth, so that the answers of two methods can be compared with room to
  spare.

**Direct labour, l.** Since the tables carry wages and not hours, a product's direct labour is the
wages paid per unit, plus the imports per unit. Imports enter at a fixed rate (**e** = 2.0, stored in
the data file): each unit of money spent on imports counts as half a unit of wages. That rate is the
prototype's choice; Algoritmos.md does not say how imports enter.

### Cockshott's calculation

Cockshott's program computes two things for each column of the table:

- the **labour value**: how much labour the output contains, measured in money starting from wages,
  with a **rescaling** at each pass: every value is multiplied by the same factor so that total value
  equals the table's total output, also in money;
- the **production price**: a concept from Marx, the price that would give every sector the same
  rate of profit on the capital it uses. For this the program also uses a capital table (the letter
  **K**: how much capital, in machines, buildings and stocks, each sector uses, in money) and the
  rate of profit (the letter **r**).

It stops after exactly 11 passes, whether the calculation has converged or not.

### Why the two calculations differ

The formulas look alike, but the results cannot be compared number for number, and the prototype
never compares them:

| | Cockshott (`LabVal.java`) | Cibcom (Algoritmos.md) |
|---|---|---|
| What comes out | Labour value and production price per column, and the rate of profit | Hours per unit of each product (H) and quantities to produce (x) |
| Unit | Money, rescaled at each pass | Hours (here, wages per unit, no rescaling) |
| Imports | At the value of exports, which the calculation itself computes | At the fixed rate e |
| Uses capital and profit | Yes | No |
| When it stops | After 11 passes | When the change falls below ε |

## 4. Two ways of doing a pass

**In a queue (Gauss–Seidel).** Products are computed one after another, and each already uses the
new values of those before it in the same pass. It is like filling in a spreadsheet where each row
looks up the rows above, already updated. It gets to the result in fewer passes, but each product
waits for the previous one: it is a queue, and a queue cannot be split among thousands of workers.
This is how Cockshott's program works, and also the calculation of x in Algoritmos.md.

**All at once (Jacobi).** Each product is computed only from the values of the previous pass. Nobody
waits for anybody, and all of them can be computed at the same time. It usually needs more passes
(for x, 20 against the queue's 13), but each pass can be split among thousands of workers. This is
how the versions that use every core and the GPU work.

For Cibcom's calculation the two ways reach the same result. For Cockshott's, they do not. In the
queue, some of the values a product uses are already from the new pass and some are still from the
previous one, and the rescaling is applied only at the end of the pass; that mix depends on the order
and changes the end point. So the prototype redoes his calculation in two ways:

- **The same steps, in blocks:** the columns are split into blocks. Most of a column's sums use values
  from blocks already finished, and those sums can all be done at the same time; only inside each
  block do the columns wait for one another. It gives the same sequence of values as his program,
  pass by pass, with the same 11 passes.
- **The same end point (`jgs`, from Jacobi and Gauss–Seidel):** an "all at once" pass in which the
  values his queue would already have updated enter corrected for the rescaling. It gets to where his
  program would get if it kept running, instead of stopping at 11 passes.

Each of these versions is a **mode** of the prototype. [RESULTS.md](RESULTS.md) has the full list of
modes, and the tables and charts never mix Cockshott's calculation with Cibcom's.

## 5. The data

In the tables, each row and each column is a **sector**, which here plays the role of a product: "10
million sectors" is a table of 10 million rows and 10 million columns.

There is no real input-output table with millions of sectors. So the prototype **generates
synthetic economies**: made-up tables, with drawn numbers, in the same format as the UK table
Cockshott uses. The draw is always the same for the same size, so the measurements can be repeated.

- **Dense:** every sector buys from every other; the table is completely filled. From 128 to 16,384
  sectors.
- **Sparse:** each sector buys from a few others, as in real tables: on average 18 in the smaller
  tables and 28 in the larger ones. From 10 thousand to 10 million sectors. Here the program stores
  only the non-zero cells, which saves memory and time.

Besides the synthetic ones, there is the **real UK table** Cockshott uses, with 128 sectors. His
program does not run with the files published in his own repository: the capital table has two
columns fewer than the input-output table, and two rows have names other than those the code looks
for. The prototype uses a corrected copy: it removes the sector and the column that only one of the
tables has and fixes the two names.

## 6. How it is measured

The machine has a Ryzen 9 5900X processor (12 cores), 32 GB of memory and an RTX 3080 card with
10 GB. The prototype measures three times:

- **The passes:** only the time of the calculations, with the data already in place. The part of the
  program that repeats the calculations of each pass is called the **loop**.
- **The passes plus the copy to the GPU:** the time to bring the data into the card's memory, added
  to the passes.
- **End to end:** the whole program, from start to finish: starting the program, reading the file,
  preparing the data, copying, computing and returning the result.

The comparisons with the CPU use one core or all 12 cores at once. Results are stated as "X times
faster": 3× means one side takes a third of the other's time; 0.5× means it takes twice as long, that
is, it is slower.

## 7. The checks: is it the same answer?

Being fast is no use if the answer is different. The prototype checks:

- **The GPU does exactly Cockshott's calculation.** On the same economy, with the same parameters,
  the GPU version agrees with his program to about 14 significant digits: the numbers only differ
  around the fourteenth digit, because of the order in which the terms are added. This was checked at
  every pass up to 4,096 sectors and at the final pass up to 16,384. And what his program prints is
  what the GPU's result prints, on the UK table and on the 512- and 4,096-sector economies.
- **Cibcom's calculations on the GPU give what Algoritmos.md prescribes.** They were compared with
  the calculation done the way the document writes it and, up to 4,096 sectors, with a **direct
  solve**: a method that solves the equation at once, without passes, but only fits in memory for
  small tables. With 10 million sectors, where the comparison calculation does not fit in the
  computer's memory, the prototype checks that the GPU's answer satisfies the equation, with an error
  below the tolerance.
- **The versions that use every core give the same answers as the single-core ones.**

## 8. Glossary of terms

| Term | In plain words |
|---|---|
| CPU (processor) | The part of the computer that does the calculations; here, with 12 cores |
| Core | Each of the CPU's "workers", doing one task after another |
| GPU (graphics card) | Thousands of simple workers, productive when they all do the same kind of calculation at the same time |
| Copy to the GPU | Bringing the data from the computer's memory into the card's memory, before computing |
| Loop | The part of the program that repeats the calculations of each pass |
| End to end | The time of the whole program, from start to finish |
| Sector | A row and a column of the table; here it plays the role of a product |
| Input-output matrix (A) | Table that says how much of each product goes into one unit of every other |
| l (lowercase L) | Direct labour per unit of each product (here, wages and imports per unit) |
| H | Embodied hours: direct labour plus that of all inputs, per unit |
| y | Final demand: what the population receives of each product |
| x | Required output of each product to deliver y, counting the inputs |
| Pass | One round of the calculation, improving on the previous round's result |
| Converge | Reach the point where new passes hardly change the result |
| ε (tolerance) | The change, as a proportion of the value, below which the calculation stops; one millionth in the timings |
| Gauss–Seidel ("in a queue") | A pass in which each product uses the already updated values of the earlier ones; cannot be split |
| Jacobi ("all at once") | A pass in which each product uses only the previous pass; can be split among thousands of workers |
| `jgs` | An "all at once" pass corrected to reach the end point of Cockshott's calculation |
| Direct solve | A method that solves the equation at once, without passes; only fits in memory for small tables |
| Mode | Each version of the calculation in the prototype (in a queue, in blocks, all at once; on one core, on all, on the GPU) |
| Dense / sparse | A completely filled table / a table with few non-zero cells, like real ones |
| Synthetic economy | A made-up table, with drawn numbers, in the format of the UK table |
| Labour value (Cockshott) | The labour contained in the output, measured in money and rescaled at each pass |
| Production price | The price that would give every sector the same rate of profit on capital (a concept from Marx) |
| K, r | The capital table and the rate of profit, used only in Cockshott's calculation |
| Rescaling | The factor Cockshott applies at each pass so that total value equals total output |
| e | Fixed rate (2.0) that converts imports into wage equivalent, in this prototype's Cibcom calculation |
| Significant digits | The digits that count in a number; agreeing to 14 means differing only around the fourteenth |

## 9. What the results say

**How to read the charts.** Both axes are logarithmic: each gridline is worth 10 times the one below,
so the vertical distance between two curves shows how many times slower one is than the other.
Higher curves are slower. The colours are:

- **orange:** Cockshott's code as he wrote it (in the dense chart, on the left, the whole program; on
  the right, only the loop);
- **green circles:** the CPU on one core (in the dense chart, his loop rewritten to read the table in
  order);
- **green squares:** the CPU on all 12 cores;
- **blue:** the passes on the GPU, with the data already on the card;
- **yellow:** the passes on the GPU plus copying the data to the card.

**The GPU does exactly Cockshott's calculation and gets his answer** (section 7).

**Against his program, the GPU is 1.5 to 13 times faster end to end**: the advantage grows with size,
from 1.5 times at 512 sectors to 13 times at 8,192. And the GPU runs at 16,384 sectors, where his
program ends with an error after about 3 minutes (the cause was not recorded).

**But most of that gain does not come from the GPU.** It comes from two things in his program:

- **It reads the data files slowly.** Reading the files alone takes over 15 seconds at 8,192 sectors.
- **It walks through memory in a bad order.** The table is stored row by row, and his loop reads it
  column by column, jumping from one place in memory to another at every number. It is like reading a
  book by taking the first word of every page, then the second word of every page, and so on. The
  prototype rewrote that loop to read the table in the order it is stored, without changing any
  calculation: it became 16 times faster on a single core at 4,096 sectors.

Against that well-written loop, the GPU is slower up to 512 sectors, about even at 1,024 and 2,048,
and only wins from 4,096 to 16,384: 2.4 to 7.4 times on the passes, or 1.6 to 3.1 times counting the
copy to the card (the advantage again grows with size).

**Using all 12 cores helps little on the dense table.** What limits the calculation is the speed of
reading the table from memory, not the amount of arithmetic: one core already reads about 19 GB a
second, and all 12 together reach about 40. So the 12 cores are only 1.9 times faster than one at
8,192 sectors, and 2.1 times at 16,384.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/dense-dark.svg">
  <img alt="Two log-log charts of time against sectors. Left, whole program: Cockshott's LabVal.java is 13 times slower than the GPU at 8,192 sectors and fails at 16,384. Right, the 11 passes only: at 16,384 sectors his loop as written takes 187 times the GPU's time on the passes, and the loop reading the table in order takes 7.4 times on one core and 3.5 times on all cores; below 4,096 sectors that loop is faster than the GPU on all cores, and on one core up to 512 sectors." src="results/charts/dense-light.svg" width="900">
</picture>

**For Cibcom, which is why this prototype exists, the GPU makes the calculation with millions of
sectors a matter of seconds, but it only pays off from about 100 thousand.** In the numbers below,
where there are two, the first is for one of the calculations (H or x) and the second for the other.

- **10 thousand sectors:** copying the data to the card alone takes longer than the whole calculation
  on one CPU core. Counting the copy, the GPU loses.
- **100 thousand sectors:** counting the copy, the GPU beats one core (2.6 times for x and 3.9 for H)
  and loses a little to the 12 cores (0.8 times for both).
- **1 million sectors:** on the passes, the GPU is 14 times faster than one core for x and 22 times for
  H, and 4.6 to 4.9 times faster than the 12 cores. Counting the copy, it is still 2.1 to 2.4 times
  faster than the 12 cores.
- **10 million sectors:** the GPU does the 20 passes in about 1 second, 9.8 times faster than the 12
  cores for H and 11 times for x. The whole program takes 3.3 seconds for H and 5.2 for x.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/sparse-dark.svg">
  <img alt="Three log-log charts of time against sectors, 10 thousand to 10 million, one for Cockshott's calculation and one for each of Cibcom's (H and x): the passes on one CPU core, on all CPU cores, on the GPU, and on the GPU plus copying the data to it. At 10 thousand sectors the copy alone takes longer than the whole computation on one CPU core. At 10 million sectors all cores take 9.8 to 13 times the GPU's time: 9.7 to 22.9 seconds against 1.0 to 1.8." src="results/charts/sparse-light.svg" width="900">
</picture>

**What is "fast enough"?** The prototype sets no standard, and the documents give no deadline either.
They speak of recomputing the plan in response to shocks. A few seconds for 10 million sectors allows
both calculations to be redone many times a day, on a single machine.

**At 10 million sectors, the slow part becomes the preparation.** Before the GPU starts, the program
reads a 7.45 GB file and builds the table on the CPU. Done on a single core, that preparation kept the
calculation of x at 22.4 seconds, measured inside the program; split among all cores, with exactly the
same result, it takes 4.9 seconds.

**Findings along the way.**

- Cockshott's program does not run with the data published in his own repository (section 5).
- On the UK table, his 11 passes do not quite converge: they stop 0.18% away from where the
  calculation would end.
- On small tables the GPU does not pay off: with the UK's 128 sectors, his loop does the 11 passes on the
  CPU in 0.9 thousandths of a second (0.7 reading the matrix in order) and the GPU in 2.5. End to end,
  his program takes 0.4 seconds and the GPU version 0.3, almost all of it starting the program.

## 10. Several cards or several machines

Nothing in this section was built or measured. It explains why the GPU version is a step towards
using more than one card or more than one machine.

- **Cockshott's program can only grow "upwards".** It runs on a single core, keeps both tables whole,
  zeros included, and does the calculation in a queue. Only a faster core and more memory take it
  further. At 1 million sectors, the two tables alone would take 16 TB (terabytes).
- **The "all at once" pass can be split.** Each card or machine could take a range of the table's
  columns. At each pass, they would exchange the pieces of the result they computed. At 10 million
  sectors, that means exchanging 80 MB per pass, and a pass of H takes about 49 thousandths of a
  second on this card (the 20 passes add up to the roughly 1 second of section 9).
- **The cost is the exchange.** By the rough estimates in RESULTS, moving 80 MB from one card to
  another inside the same computer takes 3 to 7 thousandths of a second; over a 100-gigabit-per-second
  network, about 7; over a 10-gigabit one, about 70, more than a whole pass; over an ordinary office
  network, of 1 gigabit, about 700. Several cards in one computer, or machines on a very fast network,
  would be worth it: two 10 GB cards, for example, would hold about 20 million sectors. On an office
  network, they would not.
- **A bigger card is the other route.** 100 million sectors would need about 45 GB of card memory for
  Cibcom's calculations, which fits in an 80 GB card.

## 11. What the prototype does not say

- **The data is synthetic,** except for the UK table. In the synthetic economies each sector's
  suppliers are drawn at random, and every piece of the calculation needs almost all of the previous
  pass's result: the worst case for splitting among several cards. In a real table, sectors buy mostly
  within their own group (the food industry buys from agriculture, for example), and the split could
  follow the groups, exchanging less data.
- **The CPU references are Java programs,** measured with other programs open, which took a small part
  of the processor. That may have made the CPU times slightly worse, especially on 12 cores, which
  slightly favours the GPU in that comparison. A program written in another language could be a little
  faster, but on the dense table memory, not the language, sets the limit.
- **The times change from one run to the next.** Between two runs a day apart, on the large tables the
  CPU times moved by up to about half while the GPU's barely moved; on the small ones both moved, the
  CPU's by up to several times over. Where the CPU and the GPU are close, around 1,024 and 2,048
  sectors on the dense table, the winner can change from one run to another.
- **Ten million sectors is close to what a 10 GB card holds.**
- **Cibcom's calculation here uses wages in place of hours** and a fixed rate for imports (section 3).

## 12. How to run it (only for readers who want to reproduce the numbers)

This section can be skipped. It needs an NVIDIA card, Rust, Python 3, Java 17 or newer and Git Bash,
on Windows. The step-by-step setup is in
[HOW-TO-RUN.md](../HOW-TO-RUN.md#4-labval-gpu-optional-and-heavy), and the technical details in
[README.md](README.md). Then:

```bash
bash scripts/build.sh        # builds everything and downloads Cockshott's original program
bash scripts/run-all.sh      # runs every check and measurement (about an hour)
```

The measurements are in `results/measurements.txt`, the checks in `results/checks.txt`, and the
tables in `results/tables.md`.
