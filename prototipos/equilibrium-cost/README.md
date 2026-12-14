# equilibrium-cost

This single-good experiment isolates the daily shop signal defined in
[Algoritmos §4](../../Algoritmos.md#4-custos-sociais). It compares ways to observe
stockouts, issue alerts and manage inventory. The
[joint replanning model](../convergence-br/README.md) chooses a basket subject
to labour, material and capacity constraints. [plan-br](../plan-br/README.md)
uses this simulator's queue and inventory options to study a shared budget.

See [the results](RESULTS.md), the [plain-language guide](GUIDE.md),
[o guia em português](GUIA.md), and the setup guides in
[English](../HOW-TO-RUN.md) and [Portuguese](../COMO-RODAR.md).

## The daily shop

A unit of output is one day of reference demand. The plan cost is one. Each day,
latent demand is `level × lognormal noise × cost^(−ε)`. Noise has mean one and
a shared random path for paired runs. Deliveries follow orders with a specified lag.
People take the smaller of wanted units and available stock. Opening inventory
counts as delivered on the first day. Withdrawals follow FIFO. Items expire at
the end of the last eligible day if the class has a finite shelf life.

Under uniform arrivals, the simulation can infer the time in stock from actual
withdrawals divided by latent demand and round it up to one of 24 intervals.
Only the resulting clock observation and the quantity taken reach the timing
estimator. The single-good runs have no substitute withdrawals.

```text
D = withdrawals / fraction_of_day_in_stock
deviation = (D − deliveries) / deliveries
tomorrow_cost = cost × (1 + clip(g × deviation, −delta_max, delta_max))
```

Without deliveries or positive exposure, the shop keeps the cost unchanged
and excludes that day from its observations. A valid day with no customers
reports zero demand. The initial cost is one. The usual gain is 0.2 and the
daily cap is 0.1. The grid also tests resetting the cost at review dates.

## Experiments

| Variant | Information and response |
|---|---|
| `timed` | The project's shop signal above |
| `oracle` | Full latent demand, available only in the simulator |
| `stockout` | Withdrawals, with the maximum increase on a stockout day |
| `stock_target` | Withdrawals plus a correction toward a fixed inventory target |
| `proposed` | A partial waiting list and a safety-stock term, used to test inventory policies |

All variants compare the observed flow with actual deliveries. The store
records sales separately from unmet requests. A stockout means all available
units were taken, including an exact match at closing time.

**The single-good forecast.** To study production lags without a full input-output
model, each experiment can place an order every R days. Compute mean observed
quantity and mean posted cost over the same usable days of the trailing window.
Their product `mean_quantity × mean_cost^estimated_elasticity` estimates demand
at plan cost. Move a fraction λ of the distance in logs toward this forecast.
An empty window preserves the base order. With a settled cost and uncensored
demand the log error factor is 1 − λ·m where m is estimated over actual
elasticity. This calculation applies to the single-good forecast only.

**Stock policies.** The partial queue adds a fraction `queue_capture` of unmet
demand. The inventory term is κ times the relative safety-stock deficit.
With `stock_band=True`, the term is positive below the safety stock and zero
between that level and the upper limit. Above the limit, it is negative and
scaled by `clear_share` (0.25). The upper limit is `limit_days` days of planned
supply or the safety stock, whichever is larger. The resulting term is
κ·max(S_safe − S, 0)/S_safe − κ·clear_share·max(S − S_lim, 0)/S_safe.
With `clear_by = "plan"` (and `stock_band`), the rule is a buffer: δ = (1 − w)·δ_band + w·(−ln P),
with w (`buffer_weight`) rising from 0 at S_safe to 1 at min(2·S_safe, S_lim), so inside the band the
cost goes back to P* instead of following withdrawals; and at each replanning the new plan is cut by
the share that would remove the stock above the limit by the next replanning, at most `max_cut`
(0.5). The rule keeps the plan before the cut (`o_base`), from which the next replanning starts and
on which `q_errors`, the limit and the over- and under-planning truths are measured, so cuts do not
compound and a deliberate cut is not a plan error.

**A second monitor,** for comparison with the documents' diagnostic: it fires when there were at
least 3 stockout days in the last 7 and deliveries were on plan on all 7 ("on plan" = at least the
supply planned L days earlier, the plan those deliveries belong to, so a production lag after an
expansion is not read as a supply shortfall).


**Alerts.** Two stockout days in succession must also reach either the daily
increase cap or a specified cost level (1.5 in the experiment) on both days.
The records distinguish under-planning from delivery loss. No informal
transactions are simulated.

**Scenarios** (shocks start on day 180): `noise`; `demand_up` (latent demand +20%); `plan_short`
(initial plan 20% below demand); `supply_shock` (deliveries −30% for 60 days). Two gluts, used only by
the product-class grid: `demand_down` (latent demand −20%) and `plan_long` (initial plan 20% above
demand).

**Ground truth for the diagnostic:** under-planning, a day when planned supply is more than 1% below
latent demand at P* (without noise). A firing without under-planning is a false alarm. The level
reading of "at the cap" tests the cost set at the end of the day, before any replanning reset, as
the rate reading tests that day's Δ.

**Product classes** (illustrative values, `CLASSES` in `eqcost/report.py`): perishable (shelf life 7
days, safety stock 3, limit 5, lag 30), perishable_slow (the same, lag 120), semidurable (no shelf
life, safety stock 7, limit 90, lag 30), durable (no shelf life, safety stock 7, limit 365, lag 90).
The overproduction alarm fires when the closing stock exceeds k days of planned supply, for k = 3
(the documents' k_s) and k = the class limit; its ground truth is over-planning, planned supply more
than 1% above latent demand at P* (without noise). Each class runs with the
timing estimator and three queue policies (safety target, band and buffer),
starting at the safety stock, midway to the class limit or twice that limit.

## Usage (Git Bash)

Python 3.12 and numpy.

```bash
python -m unittest discover -s tests -t .   # includes tests that run the full grids
python scripts/run.py                       # results/runs.csv, proposed_sensitivity.csv, classes.csv, summary.md, charts/
```

The main grid has 8,640 runs. It combines five measurements, four elasticities,
three gains, nine scheduling choices, four scenarios, two starting stocks and
two noise levels. Without reviews the order is constant, so we run one lag and
reset setting. With annual or monthly reviews we cross both lags and both
reset choices. Every run lasts 3,650 days.

The queue sensitivity table contains 2,048 distinct configurations varying
capture, elasticity estimate, stock term, forecast step, interval and window.
The class table contains 4,608 inventory cases plus 256 annual and semiannual
forecast cases. Inspect `grid`, `sensitivity_grid` and `class_grid` in
[report.py](eqcost/report.py) for the exact cases.

**The documents' numbers.** `tests/test_docs.py` checks every number quoted in RESULTS.md, GUIA.md
and GUIDE.md: it must be in `results/`, follow from numbers that are (listed with the calculation), or
be listed as an exception with its reason (`tests/doccheck.py`); it must still be on the lines of
`results/` recorded in `tests/docs_numbers.json` when the documents were last checked, which catches
an old value that still appears elsewhere by chance; and the two guides must quote the same numbers.
After changing the results or a document, check the documents, then run
`python -m tests.doccheck --update`. It checks numbers, not the sentences around them.

## Layout

| Path | What it is |
|---|---|
| `eqcost/model.py` | `Config` and the batch simulator |
| `eqcost/metrics.py` | settle time, overshoot, sign reversals, diagnostic detection, plan-error ratios |
| `eqcost/analysis.py` | the linear predictions: 1 − g·ε (fast loop) and 1 − λ·m (slow loop) |
| `eqcost/report.py`, `scripts/run.py` | the grid, `results/runs.csv` and `results/summary.md` |
| `eqcost/charts.py` | the three charts, light and dark |
| `tests/doccheck.py`, `tests/docs_numbers.json` | the document checks |
| `tests/` | unit tests, the agreement with the linear analysis, time in stock, missing observations, waiting lists, shelf life, the band and the product classes (`test_classes.py`), and the grids |

## `results/runs.csv`

One row per run: the input fields in `RUN_FIELDS`, then `cost_end`; on noise-free runs `settle_days`,
`overshoot` and `reversals_per_year` for the first plan interval after the disturbance (blank on
noisy runs); for the plan error ln(planned supply / latent demand at P*) at each replanning,
`q_settle_replans` (the replanning from which it stays within 5% for at least the last two
replannings; blank = outside the horizon), `q_late_max` (largest |error| over the second half of the
replannings), `q_sign_changes` (ignoring errors below 1e-6) and `q_error_last`; `unmet_share`, `stockout_days`,
`rise_share` (share of stockout days on which the cost rose); `detect_rate`, `false_rate`,
`detect_level`, `false_level` for the two readings of the cap; `detect_persist`, `false_persist`
for the persistent-stockout monitor; `served_at_pstar` (total withdrawals over total latent demand at
the plan cost without noise), `stock_days_mean` (mean closing stock in days of planned supply), `cost_min` and `cost_max`
(the lowest and highest cost of the run, to see whether the trajectory stays bounded); `signal_right` (share of replannings
where the cost signal pointed the same way as the plan error, with a ±2% dead band; near
equilibrium it is dominated by noise and is not used in RESULTS); `collapsed`.

## `results/classes.csv`

One row per run: `group` (`classes` or `semester`), `product_class` and `rule` (blank in the
semester group), the class policy fields, the metrics of `runs.csv`, then `spoiled_share` (spoiled over
the initial stock plus all deliveries), `stock_days_max` and `stock_days_end` (closing stock in days
of planned supply), `detect_over_ks`, `false_over_ks`, `detect_over_limit`, `false_over_limit` (the
overproduction alarm with k_s 3 and with the class limit: share of over-planned days on which it
fired, days it fired without over-planning) and `clear_days` (for a run that starts above its limit,
the first day the stock is within 5% of the limit; blank = outside the horizon or not applicable),
`produced_share` (all deliveries over latent demand at P*), `plan_min` (the lowest planned supply over
latent demand at P*) and `stock_days_min`. Stock days are measured against the plan before the
buffer's deliberate cut (`o_base`, the planned supply for every other rule).
