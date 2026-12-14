# Stock policies and the shared budget

69 storable consumer goods of IBGE's 2015 input-output matrix, simulated day by day for 10 years and linked
by a voucher budget, with the activity plan, the occupations it needs and the deduction d recomputed at
every replanning: 288 economies of 69 goods. Every number below is in
[results/summary.md](results/summary.md), [results/economies.csv](results/economies.csv) or the chart
description; `scripts/claims.py` prints most of them with their rows. Model and definitions:
[README.md](README.md). Unless said otherwise: yearly replanning, the elasticities of the illustrative
`goods.csv`, 5% demand noise, d at the net reading with b 0.3 (it is 0.6444 with the 2015 plan).

Two inventory experiments compare a common stock band with an alternative that
reduces production to clear excess stocks of goods that keep. We run both with
a budget tied to the plan, a budget fixed at the 2015 value, and each good in
isolation. The model reports the labour each plan requires. For the simulation
that enforces resource limits when choosing a basket, see
[convergence-br](../convergence-br/README.md).

## Stability of individual forecasts

Every good met the local tolerance in every run. At the reported precision,
the unmet share of demand at the posted cost was 0.0000. Relative to what
people would have taken at plan costs, the largest shortfall in the grid was
0.0268. The distinction matters when rising costs ration consumption.

## When a stable plan exceeds available labour

After the demand shift with the common band and computed d, final orders valued
at plan cost were 6.5% above 2015 (0.0651). Average consumption exceeded the
reference by 4.9% (1.0494) and peak labour requirements by 2.24% (1.0224),
including the exports needed to finance imports. Final d was 0.6396, or 0.7157
at b 0.5. The largest departure from baseline across plans with computed d
was 0.0721. With fixed d, scaling keeps the labour ratio at 1.0000.

## Voucher accounting

With a shared budget the largest absolute yearly gap between vouchers spent
and the plan value of withdrawals, relative to 2015 occupations, was 0.0042
under the common band and 0.0222 under class-specific treatment. In the
independent-good controls, the corresponding values were 0.0563 and 0.0804.
The gap alone cannot determine the size or composition of a physical reserve.

The deduction for b 0.3 ranged from 0.6391 to 0.6482. The chart shows the
initial quantity error scenario under both stock policies.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/d-path-dark.svg">
  <img alt="Annual deductions remain near the 2015 value after initial order errors of alternating signs." src="results/charts/d-path-light.svg" width="900">
</picture>

## Scope

The demand shifts and class parameters are synthetic. The structure is from
a single year. Services, energy, water and public uses stay fixed. Goods
interact through vouchers alone. The model estimates elasticity correctly,
keeps the population to employment ratio fixed, and measures labour requirements
without limiting output or simulating the allocation of scarce inputs.

## How to reproduce

```bash
cd ../closure-br && python scripts/fetch.py && cd ../plan-br
python -m unittest discover -s tests -t .
python scripts/run.py
python scripts/claims.py
```
