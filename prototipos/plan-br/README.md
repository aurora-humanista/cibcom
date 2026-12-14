# plan-br

How does a shared voucher budget change the forecasts for 69 storable goods?
This experiment uses Brazil's 2015 input-output structure to recompute the
labour requirements and deduction d for each plan. It compares two inventory
policies under the [production plan's closure](../../Planos%20de%20Producao.md).
See [convergence-br](../convergence-br/README.md) for the joint decision under
labour, input and capacity constraints.

The results are in [RESULTS.md](RESULTS.md) (tables and the chart in `results/`). A step-by-step guide for
readers without a background in economics: [GUIDE.md](GUIDE.md) (English) and [GUIA.md](GUIA.md)
(Português). Setting up a computer from scratch: [HOW-TO-RUN.md](../HOW-TO-RUN.md) and
[COMO-RODAR.md](../COMO-RODAR.md).

It reuses the other two prototypes, put on `sys.path` by `planbr/__init__.py`: the IBGE readers,
Leontief and the closure of [closure-br](../closure-br/README.md), and the day-by-day simulator of
[equilibrium-cost](../equilibrium-cost/README.md), extended with per-run noise and the budget (fields
`noise_stream`, `budget_group`, `budget_weight`, `budget_mode` of its `Config`).

## Data

closure-br's `data/` (`python scripts/fetch.py` in `prototipos/closure-br`): the 2015 MIP (67 activities ×
127 products), the TRU's occupations, SIDRA's population and employed persons.

## Requirements and usage (Git Bash)

Python 3.12 and numpy.

```bash
python -m unittest discover -s tests -t .   # data tests skip without data/
python scripts/run.py                       # results/: economies.csv, goods_detail.csv, summary.md, charts/
python scripts/claims.py                    # key measurements with source rows
python scripts/make_goods.py                # rebuilds goods.csv from the division rule (it is committed)
```

## Model

**Goods.** Products of the MIP with IBGE division up to 33 and household consumption: 69. The unit of a good
is one day of its 2015 household consumption, domestic and imported, at basic prices, so latent demand at the
plan cost is 1 a day. The household trade margin (product 45801) is spread over the goods by the value of
their consumption and moves with them. Imports cost the export labour that pays for them (e, as in
closure-br). The plan cost P* of a good is the occupation-years in one unit: domestic labour, imports at e and
its margin share (FAA = 1). Services, energy, water and every other final use stay at 2015's.

**Classes and elasticities** (`goods.csv`, illustrative): divisions 01–03 perishable_slow (elasticity 0.5),
10–11 perishable (0.5), 12–21 semidurable (1.0), 22–33 durable (1.5); shelf life, safety stock, limit and lag
from equilibrium-cost's `CLASSES`.

**Budget.** The 69 runs of an economy form one group of the simulator. Each day,
λ = B / Σ_j w_j·level_j·noise_j·P_j^(1−ε_j) with w_j = P*_j, and latent demand is λ·level·noise·P^(−ε), so the
group spends exactly B. `plan` mode (d computed): B = Σ w_j·O_j, the plan's value at plan cost (O the base
plan). `fixed` mode (d fixed): B = Σ w_j, 2015's, and at each replanning the plan is scaled to it. `none`: no
budget, each good on its own. The demand of reference at the plan cost (for plan errors and the
under/over-planning truths) is λ*·level with λ* = B / Σ w·level. Each good has a noise path of its own.

**Inventory policies.** Both use a partial queue and an estimate of demand at
plan cost. `band` uses stock bands for every good. `per_class` uses the band for
perishables and a production buffer for semidurables and durables.

**Scenarios of the economy** (shocks from day 180): `noise`; `demand_shift` (perishables −20%, durables +20%);
`supply_cut` (products 1091x and 01922, meat and dairy, deliveries −30% for 60 days); `plan_mix` (even goods
planned 20% short, odd goods 20% long).

**The plan's closure** (`planbr/closure.py`), for the base plan at day 0 and after each replanning: household
final demand from the plan, Leontief for the domestic occupations needed, with the exports that pay for any
extra imports (the external balance keeps its 2015 size; against 2015's occupations: the labour constraint,
reported), and d by closure-br's formula over the plan's own labour (net reading, b 0.3 and 0.5,
reserve 4%, N/E of 2015, common uses at 2015 size). With the 2015 plan it reproduces closure-br's baseline d.

**Grid.** 2 inventory policies × 3 budget modes × 4 scenarios × replanning every 365 or 182 days × elasticities ×1, ×0.5,
×2 × noise 5% or none: 288 economies (19,872 runs of the simulator).

## `results/economies.csv`

One row per economy: `rule`, `budget_mode`, `scenario`, `replan`, `elasticity_scale`, `noise`, then
`drift_final` and `drift_max` (the plan's value at plan cost over 2015's, minus 1: final and largest
deviation), `d03_min`, `d03_max`, `d03_final`, `d05_final` (d of the plans, net, b 0.3 and 0.5),
`ratio_max` (domestic occupations needed, extra export labour included, over 2015's), `ratio_over_1pct` (plans needing more than 1% above
2015's), `unmet_share` (unmet over latent demand, weighted by P*), `stockout_days`, `worst_good_stockout_days`,
`spoiled_share`, `served_at_pstar` (withdrawn over the demand of reference: level·noise of the day, scaled to
the budget at plan costs), `shortfall_at_pstar` (the demand of reference not withdrawn, good by good and day by
day), `consumed_vs_2015` (withdrawn over 2015's
consumption), `reserve_year_max` (the largest yearly |Σ w·(P − 1)·withdrawn| over 2015's occupations),
`unspent_share` (vouchers left unspent by stockouts over vouchers meant for goods), `settled_share` (goods
whose plan error stays within 5%), `worst_late_error`.

`results/goods_detail.csv`: per good, for the per-class rule with d computed, yearly, noisy, in each scenario.

## Layout

| Path | What it is |
|---|---|
| `planbr/data.py` | the 69 goods, units, margin, imports, P* (`load_economy`), the goods table |
| `planbr/closure.py` | the plan's closure: occupations needed and d (`plan_closure`) |
| `planbr/economy.py` | an economy's configs, batches, metrics, the per-plan path and per-good rows |
| `planbr/report.py`, `scripts/run.py` | the grid and the outputs |
| `planbr/charts.py` | the chart of d plan by plan, light and dark |
| `scripts/claims.py` | the numbers the documents quote, with their rows |
| `tests/` | data, closure, economies, report, and the documents' numbers (`doccheck.py`, as in the other prototypes) |

**The documents' numbers.** `tests/test_docs.py` checks every number quoted in RESULTS.md, GUIA.md and
GUIDE.md against `results/`, as in the other prototypes; after changing results or documents, check the
documents, then run `python -m tests.doccheck --update`.
