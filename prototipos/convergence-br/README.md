# convergence-br

This is the reference experiment for Cibcom's [joint consumption update](../../Replanejamento%20do%20Consumo.md).
It separates the daily shop signal from the periodic production decision. The model
tests whether quantities, certificate requests and stocks settle **and** whether the
observed bids would still support a feasible improvement.

- [Guia em português](GUIA.md) explains how the shop and the planner use the data and how to read the results.
- [Offline explorer](results/painel.html) runs from a local checkout in a browser.
- [Generated tables](results/summary.md) include all paired comparisons.
- [The two-use calculation](PILOTO.md) derives a local stability threshold under
  fixed expenditure shares and instantaneous clearing.

## Run from this directory

Use Python 3.12. The experiment used NumPy 2.3.5 and SciPy 1.16.3 with the
HiGHS solver that ships with SciPy. The commands below assume an activated
virtual environment. On Windows, see the [PowerShell instructions](GUIA.md#como-reproduzir).

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -t .
python scripts/run.py
python scripts/run.py --suite custom --rule curves --shop timed --scenario combined --noise .05 --seed 101
python scripts/run.py --suite all --jobs 4 --out scratch/replay
```

The default runs the six current scenarios in `scratch/project/`. Use
`--suite reference` for the five methods at a common 30-day window, or
`--suite pilot` for the small example. Custom options appear in `scripts/run.py --help`.
A single run can use a different seed, daily noise, time horizon, review interval,
observation window, production gain, estimated elasticity multiplier, delay multiplier,
floor, budget mode, substitution fraction, delivery share or reserve size.

Only the full suite defaults to writing `results/`. It regenerates all CSVs,
`summary.md` and `painel.html`. To rebuild just the tables and dashboard from a
complete CSV set, run `python scripts/report.py --directory results`.
For a small reproducibility check compare a single run against its corresponding
row in [economies.csv](results/economies.csv). The full run takes several minutes
on a multicore machine. Separate worker processes preserve the order of cases.

## Inputs and units

[base.json](base.json) is a portable snapshot derived from the public IBGE inputs
of [closure-br](../closure-br/README.md). No network access is needed to run the
model once dependencies are installed. To rebuild the snapshot, fetch the source
files as documented by closure-br, then run `python scripts/calibrate.py`.
The tests that rebuild the snapshot and compare the closure skip if those files
are absent. [plan-br](../plan-br/README.md) supplies the goods table, baseline
labour accounting and classification. [equilibrium-cost](../equilibrium-cost/README.md)
supplies the class parameters, shock dates and the stock-band and target functions.

One unit of good j is one day of household consumption of j in 2015, including
imports and its share of the trade margin. The baseline production vector is
all ones. Labour includes upstream domestic inputs and export labour for
imports. The work index w is 1,000 times the good's share of the basket's
occupation-years. A high value of w reflects the size of the reference unit.
All non-basket final uses and the external balance stay fixed. The closure
adds actual technique labour to the other uses and recomputes the occupation
ratio and the net deduction at b = 0.3. The same 4% accounting reserve as in
plan-br applies. The physical ore ledger below is separate.

For each good we form a domestic final-demand column F with the domestic good
and the allocated domestic trade margin. Gross domestic activity is
`X = solve(I − A, D @ F)`. Rows 07911 and 36801 of `(Bn + Bm) @ X` give exposures
to iron ore and to the combined water, sewerage, recycling and waste services
category. They cover intermediate inputs, including imported inputs to domestic
activities. They omit foreign production chains for imported final goods.
Each row is scaled to 100 for the baseline basket. **The input-output matrix
records monetary flows.** These exposure indices cannot establish physical
availability or validate a particular scarcity assumption.

## Two independent decisions

The callable functions for the adopted rule are
[`shop_update`](convbr/shop.py) and [`update_basket`](convbr/simulation.py).
They take observed records and public coefficients. Latent demand is a simulation
variable used to generate arrivals and score service. The adopted planner has
no access to it.

**Daily shop.** The first-choice vector is proportional to
`level × lognormal noise × (posted / w)^(−elasticity)`. A common multiplier
makes the intended expenditure exactly the daily budget. In plan mode the
budget is the current order's labour cost. In fixed mode it remains 1,000,
even if the feasible plan is smaller. This is an issuance control. The
reported deduction always corresponds to the feasible production schedule.
Unspent daily balances are measured without carrying them forward.

First choices use available inventory. Half of the remaining certificate
budget for unmet requests can switch once within each disjoint group of meat
and fish, starchy foods, or fuels. The spare stock's certificate value determines
the split. Initial stock equals the class safety target and is treated as
yesterday's delivery. Withdrawals follow FIFO. Perishables expire after seven
days including arrival. Other goods keep. A lagged order is charged its inputs
at production and may be lost in transit before reaching the shop.

The shop uses gain 0.2 and a ±10% daily cap. Initial posted values equal w.
Replanning preserves them. The timing estimate assumes uniform arrivals and
rounds exposure up to one of 24 intervals. It extrapolates first-choice
withdrawals and counts actual substitute withdrawals once. The independently
callable shop interface holds the posted cost and flags missing deliveries
or missing exposure. Only actual withdrawals cancel certificates.

| `--shop` | Reading | Compared with |
|---|---|---|
| `arrivals` | Actual units taken | Actual deliveries |
| `timed` | Timing estimate | Actual deliveries |
| `band` | Withdrawals plus 50% of unmet first choices | Deliveries, plus stock-band feedback |

**Regular review.** Every 180 days by default, use the last 90 days of actual
payments divided by actual units for each good. A longer requested window is
capped at the review interval. Hold the feasible starting
volume if no withdrawal is observed. Apply the current normalized impact factor
once in forming each bid. The experiment uses neutral factors. A separate test
checks the interface with non-neutral factors. The posted cost is never
increased by a shadow value from either optimization.

| `--rule` | Production proposal | Default shop |
|---|---|---|
| `curves` | Multiple simultaneous changes with declining marginal bids | `timed` |
| `band` | Move toward estimated demand at plan cost using the partial queue | `band` |
| `hours` | Relative bids normalized by work alone | `timed` |
| `limits` | Relative bids normalized by costs including joint LP rents | `timed` |
| `transfer` | One direction toward the maximizer of current linear bids | `timed` |

For `hours` and `limits`, divide unit bids by the aggregate ratio of payments to the cost
of **withdrawn** quantities and by the corresponding unit cost. Raise that
signal to the production gain times estimated elasticity. With slack labour,
`limits` holds the plan and reports the missing conversion. Capacity rents at
the flexible optimum can offset a signal before actual output reaches capacity.
This is one source of misleading stationary paths.

**Joint update.** The additional bid of good j at output z is its observed unit
bid times `(z / current)^(−1 / estimated elasticity)`. Use a piecewise-linear
approximation with segment midpoints. Breakpoints are the current output times
one plus or minus 0.002, 0.005, 0.01, 0.02, 0.05 and 0.1 through 1 in increments
of 0.1, clipped to the floor and capacity. Include the anchor and both bounds.
The LP jointly chooses segment quantities and feasible techniques. Along the
direction toward its solution, find where the continuous estimated marginal
gain reaches zero by bisection. Stop at the endpoint if the gain stays positive.
Apply a fraction of that distance, initially 0.5. `transfer` uses the same
line search with just one linear-bid direction.

**Physical dispatch.** Every treatment faces simultaneous labour, input and
capacity limits. When a request is infeasible, the illustrative rationing
policy first protects a floor of 0.2 per good, caps the request, maximizes the
common fill fraction above the floor and then allocates slack by baseline
work weights. The final LP minimizes actual work at fixed quantities. It
reports infeasibility if the protected basket itself is impossible. This
floor is a modelling assumption, separate from statutory public-service
minimums. The separate budget experiment in plan-br reports required work
without enforcing this limit.

## Scenarios

The starting ceilings are 1,000 work units, 105 of each resource and 1.5
reference units of each good per day. Class lags are 30, 90 or 120 days.
The day count starts at zero.

| Scenario | Change |
|---|---|
| `steady` | No structural change |
| `demand_shift` | From day 180, perishable demand levels fall 20% and durables rise 20%, before budget scaling |
| `supply_cut` | Days 180–239, lose 30% of deliveries of 01922 and codes starting with 1091 |
| `scarcity` | From day 180, ore 78, water services 93, vehicle capacity 0.8 for product 29911 |
| `innovation` | Persistent scarcity, with a new technique from day 270 |
| `combined` | Demand shift and delivery loss, both resource cuts and the capacity cut on days 180–359, new technique on day 270 and reserve refill on days 360–479 |

Goods whose ore share exceeds their work share can adopt a technique using
40% less ore, 10% more water services and 6% more work. The ore stock starts
at ten reference days with 20% protected. Only a temporary shock authorizes
release. Divide available stock over the remaining expected shortage and
draw only realized excess use. Restock from fresh inflows, reducing the
quantity available to current production. Extraction labour is already in
the baseline coefficients. No extra saving is credited for a draw. The model
does not price the decision to use the reserve or reproduce all SACCI reserve
conditions. A change in resources can split a review period for dispatch
without restarting the regular review clock.

## Experimental design and diagnostics

[experiments.py](convbr/experiments.py) lists the exact cases. The full set
has 2,010 economies of 69 goods plus a separate P/Q pilot.

| CSV section | Cases | Purpose |
|---|---:|---|
| `project` | 6 | Current 90-day observation rule, no noise |
| `reference` | 30 | Six scenarios and five rules with 30 days of observations |
| `stress` | 675 | Combined shock, 5% lognormal noise, five seeds, three gains, three lag multipliers and three estimation errors |
| `window` | 540 | Reuse identical stressed paths for band and curves with 90 and 180 days of history |
| `cross_reference`, `cross_stress` | 24, 540 | Add missing shop/production pairings without duplicating default pairs |
| `sensitivity` | 45 | Change one assumption at a time about reserve, switching, floor, budget or review interval |
| `annual`, `long` | 10, 5 | Annual reviews with two single shocks, and a 100-review combined shock |
| `holdout` | 120 | Six pairings on 20 fresh seeds, fixed reference parameters |
| `shortage` | 15 | Three shop rules on five seeds with only 30% of affected deliveries arriving |

Stress runs vary gain (0.25, 0.5, 1), lag multiplier (0, 1, 2), and estimated
over actual elasticity (0.5, 1, 2).
The five seeds are 1, 7, 19, 43 and 89. The extra validation uses seeds 101 to
120. These are simulated scenarios, not independent observations of Brazil.

The explorer groups consumption by the outcome of the stability test. It
reports a median across per-run means over the full horizon, while the
stability test looks at a suffix of full review periods. The two statistics
can diverge. The simulation has no competitive-market treatment.

For the **feasible improvement gap**, maximize the last 30 days' observed
bids over the same feasible set and divide the difference from the current
plan by that maximum. This is a linear, fixed-bid opportunity test. The
actual demand response can change the bids. It is neither a welfare measure
nor a proof of equilibrium. Product and resource duals depend on the objective
and can be non-unique at a kink.

At least four full reviews must pass through the end, after all external
changes and the longest lag. Require maximum absolute log output change ≤ 0.05,
baseline-work-weighted RMS log bid change ≤ 0.05, absolute inventory changes
weighted by work ≤ 1% of the baseline basket per day, and a feasible gap
≤ 1%. The observation window of this diagnostic is always 30 days, or the
review interval if shorter. Unobserved items cannot certify stability.
See [metrics.py](convbr/metrics.py) for exact definitions and
[tests/test_report.py](tests/test_report.py) for the main numerical checks.

- [economies.csv](results/economies.csv) records specifications, statuses,
  final and late gaps, service, labour, reserves, and audit residuals.
  `consumed` weights withdrawals by baseline work. `first_unmet` retains the
  first choice even after substitution. `unspent` nets out switches.
  `certificate_gap_year` is the maximum absolute net certificate gap over
  complete 365-day years divided by 2015 occupations. It is not an ore draw.
- [periods.csv](results/periods.csv) records dispatch periods in the project,
  reference and long sections. Resource prices are in certificates per index
  unit of the flexible LP. `ratio` converts the withdrawn basket using full
  unit costs. Empty values indicate an unavailable labour conversion.
- [goods.csv](results/goods.csv) gives 69 product rows per detailed case.
  Preserve the five-digit product codes when importing.
- [pilot.csv](results/pilot.csv) and [pilot_paths.csv](results/pilot_paths.csv)
  separate the analytically tractable two-use calculation from the daily grid.
