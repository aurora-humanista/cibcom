# plan-br: summary

69 storable consumer goods of the 2015 input-output matrix, simulated day by day for 10 years and linked by a voucher budget; the activity plan, the occupations it needs and d recomputed at every replanning. With the 2015 plan, d (net, b 0.3) is 0.6444. We isolate the effect of a shared budget under two experimental inventory policies. One clears excess stock through the posted cost for every good. The other cuts production of nonperishables. For the joint production decision with resource constraints see [convergence-br](../../convergence-br/README.md). Budget modes: plan (d computed: the budget is the plan's value at plan cost), fixed (d fixed: the budget is 2015's and the plan is scaled to it), none (no budget, each good on its own: the control). Noisy runs have 5% demand noise, a path of its own for each good.

## Setup

Shares of the labour contained in household consumption, domestic labour only and with imports at the export labour that pays for them (e).

| part | domestic | with imports |
|---|---|---|
| goods (69 products, divisions 01-33) | 0.3105 | 0.3466 |
| trade margin (45801) | 0.2101 | 0.1946 |
| energy, water, sewage (35-39) | 0.0120 | 0.0150 |
| services (the rest) | 0.4674 | 0.4437 |

Product classes of the illustrative table (goods.csv): perishable_slow 15, perishable 15, semidurable 20, durable 19.

## Does the aggregate plan drift?

The plan's value at plan cost relative to 2015 (Σ P*·plan over Σ P*): final and largest deviation, and consumption against 2015's (d computed, elasticities as in goods.csv, noisy runs).

| rule | scenario | replanning (days) | drift (final) | largest drift | consumed vs 2015 |
|---|---|---|---|---|---|
| stock band | noise | 365 | 0.0016 | 0.0016 | 1.0007 |
| stock band | noise | 182 | 0.0014 | 0.0020 | 1.0008 |
| stock band | demand_shift | 365 | 0.0651 | 0.0651 | 1.0494 |
| stock band | demand_shift | 182 | 0.0636 | 0.0642 | 1.0517 |
| stock band | supply_cut | 365 | 0.0018 | 0.0018 | 0.9997 |
| stock band | supply_cut | 182 | 0.0017 | 0.0022 | 0.9997 |
| stock band | plan_mix | 365 | -0.0129 | 0.0140 | 0.9890 |
| stock band | plan_mix | 182 | -0.0130 | 0.0150 | 0.9877 |
| by product class | noise | 365 | 0.0015 | 0.0015 | 1.0006 |
| by product class | noise | 182 | 0.0014 | 0.0019 | 1.0007 |
| by product class | demand_shift | 365 | 0.0651 | 0.0651 | 1.0494 |
| by product class | demand_shift | 182 | 0.0636 | 0.0641 | 1.0516 |
| by product class | supply_cut | 365 | 0.0017 | 0.0017 | 0.9995 |
| by product class | supply_cut | 182 | 0.0015 | 0.0021 | 0.9995 |
| by product class | plan_mix | 365 | -0.0077 | 0.0092 | 0.9826 |
| by product class | plan_mix | 182 | -0.0082 | 0.0098 | 0.9871 |

## The deduction d plan by plan

d (net) of the plan at day 0 and of every new plan, and the domestic occupations the plans need over 2015's: the largest ratio and the number of plans needing more than 1% above them (d computed, yearly replanning, noisy runs). With d fixed, d stays at the 2015 value by construction; the last columns give its occupations.

| rule | scenario | lowest d (b 0.3) | highest d (b 0.3) | final d (b 0.3) | final d (b 0.5) | largest occupations ratio | plans over 1% above 2015's | largest ratio, d fixed |
|---|---|---|---|---|---|---|---|---|
| stock band | noise | 0.6443 | 0.6444 | 0.6443 | 0.7193 | 1.0005 | 0 | 1.0000 |
| stock band | demand_shift | 0.6396 | 0.6444 | 0.6396 | 0.7157 | 1.0224 | 9 | 1.0000 |
| stock band | supply_cut | 0.6442 | 0.6444 | 0.6442 | 0.7193 | 1.0006 | 0 | 1.0000 |
| stock band | plan_mix | 0.6441 | 0.6454 | 0.6453 | 0.7202 | 1.0012 | 0 | 1.0012 |
| by product class | noise | 0.6443 | 0.6444 | 0.6443 | 0.7194 | 1.0005 | 0 | 1.0000 |
| by product class | demand_shift | 0.6396 | 0.6444 | 0.6396 | 0.7157 | 1.0223 | 9 | 1.0000 |
| by product class | supply_cut | 0.6442 | 0.6444 | 0.6442 | 0.7193 | 1.0006 | 0 | 1.0000 |
| by product class | plan_mix | 0.6441 | 0.6451 | 0.6450 | 0.7199 | 1.0012 | 0 | 1.0012 |

## Shortages and rationing

Unmet share of latent demand (weighted by plan cost), stockout days (all goods, and the worst good), the share of the supply that spoiled, the demand at the plan cost, with the day's noise, not withdrawn (good by good, day by day: stockouts and rationing by a higher cost; unlike the unmet share it is not inflated where a cost falls near zero), the latent demand at the plan cost withdrawn, and consumption against 2015's (yearly replanning, noisy runs).

| rule | scenario | budget | unmet share | stockout days | worst good | spoiled share | shortfall at P* | served at P* | consumed vs 2015 |
|---|---|---|---|---|---|---|---|---|---|
| stock band | noise | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0063 | 0.9999 | 1.0007 |
| stock band | noise | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0063 | 1.0000 | 1.0000 |
| stock band | noise | none | 0.0000 | 0 | 0 | 0.0000 | 0.0069 | 0.9991 | 0.9992 |
| stock band | demand_shift | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0164 | 0.9985 | 1.0494 |
| stock band | demand_shift | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0161 | 0.9995 | 0.9995 |
| stock band | demand_shift | none | 0.0000 | 0 | 0 | 0.0000 | 0.0119 | 1.0089 | 0.9484 |
| stock band | supply_cut | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0074 | 0.9988 | 0.9997 |
| stock band | supply_cut | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0074 | 0.9989 | 0.9989 |
| stock band | supply_cut | none | 0.0000 | 0 | 0 | 0.0000 | 0.0080 | 0.9980 | 0.9981 |
| stock band | plan_mix | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0244 | 1.0003 | 0.9890 |
| stock band | plan_mix | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0242 | 1.0004 | 1.0004 |
| stock band | plan_mix | none | 0.0000 | 0 | 0 | 0.0000 | 0.0252 | 0.9986 | 0.9987 |
| by product class | noise | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0062 | 0.9999 | 1.0006 |
| by product class | noise | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0062 | 0.9999 | 0.9999 |
| by product class | noise | none | 0.0000 | 0 | 0 | 0.0000 | 0.0068 | 0.9990 | 0.9991 |
| by product class | demand_shift | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0164 | 0.9985 | 1.0494 |
| by product class | demand_shift | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0161 | 0.9994 | 0.9994 |
| by product class | demand_shift | none | 0.0000 | 0 | 0 | 0.0000 | 0.0118 | 1.0088 | 0.9483 |
| by product class | supply_cut | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0072 | 0.9987 | 0.9995 |
| by product class | supply_cut | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0072 | 0.9987 | 0.9987 |
| by product class | supply_cut | none | 0.0000 | 0 | 0 | 0.0000 | 0.0079 | 0.9979 | 0.9980 |
| by product class | plan_mix | plan | 0.0000 | 0 | 0 | 0.0000 | 0.0240 | 0.9896 | 0.9826 |
| by product class | plan_mix | fixed | 0.0000 | 0 | 0 | 0.0000 | 0.0238 | 0.9899 | 0.9899 |
| by product class | plan_mix | none | 0.0000 | 0 | 0 | 0.0000 | 0.0243 | 0.9889 | 0.9890 |

## The reserve fund and unspent vouchers

The largest absolute annual difference between vouchers spent and the plan value of withdrawals, divided by 2015's total occupations, and the share of the vouchers meant for goods that stockouts left unspent (yearly replanning, noisy runs).

| rule | scenario | budget | largest yearly gap / 2015 occupations | unspent share |
|---|---|---|---|---|
| stock band | noise | plan | 0.0001 | 0.0000 |
| stock band | noise | fixed | 0.0001 | 0.0000 |
| stock band | demand_shift | plan | 0.0023 | 0.0000 |
| stock band | demand_shift | fixed | 0.0008 | 0.0000 |
| stock band | supply_cut | plan | 0.0040 | 0.0000 |
| stock band | supply_cut | fixed | 0.0040 | 0.0000 |
| stock band | plan_mix | plan | 0.0010 | 0.0000 |
| stock band | plan_mix | fixed | 0.0005 | 0.0000 |
| by product class | noise | plan | 0.0001 | 0.0000 |
| by product class | noise | fixed | 0.0001 | 0.0000 |
| by product class | demand_shift | plan | 0.0023 | 0.0000 |
| by product class | demand_shift | fixed | 0.0008 | 0.0000 |
| by product class | supply_cut | plan | 0.0041 | 0.0000 |
| by product class | supply_cut | fixed | 0.0041 | 0.0000 |
| by product class | plan_mix | plan | 0.0153 | 0.0000 |
| by product class | plan_mix | fixed | 0.0143 | 0.0000 |

## Do the goods' plans settle?

The share of goods whose plan error stays within 5% for at least the last two replannings, and the largest late plan error of any good (d computed, noise-free).

| rule | scenario | replanning (days) | goods settled | largest late error |
|---|---|---|---|---|
| stock band | noise | 365 | 1.0000 | 0.0000 |
| stock band | noise | 182 | 1.0000 | 0.0000 |
| stock band | demand_shift | 365 | 1.0000 | 0.0073 |
| stock band | demand_shift | 182 | 1.0000 | 0.0002 |
| stock band | supply_cut | 365 | 1.0000 | 0.0000 |
| stock band | supply_cut | 182 | 1.0000 | 0.0000 |
| stock band | plan_mix | 365 | 1.0000 | 0.0065 |
| stock band | plan_mix | 182 | 1.0000 | 0.0001 |
| by product class | noise | 365 | 1.0000 | 0.0000 |
| by product class | noise | 182 | 1.0000 | 0.0000 |
| by product class | demand_shift | 365 | 1.0000 | 0.0073 |
| by product class | demand_shift | 182 | 1.0000 | 0.0002 |
| by product class | supply_cut | 365 | 1.0000 | 0.0000 |
| by product class | supply_cut | 182 | 1.0000 | 0.0000 |
| by product class | plan_mix | 365 | 1.0000 | 0.0065 |
| by product class | plan_mix | 182 | 1.0000 | 0.0001 |

## Sensitivity to the elasticities

Every elasticity of goods.csv times 0.5 and times 2: the worst unmet share and the lowest consumption against 2015's over the four scenarios, the largest drift and the lowest share of goods settled (d computed, yearly replanning, noisy runs).

| rule | elasticity ×  | worst unmet | lowest consumed vs 2015 | largest drift | fewest goods settled |
|---|---|---|---|---|---|
| stock band | 1 | 0.0000 | 0.9890 | 0.0651 | 1.0000 |
| stock band | 0.5 | 0.0000 | 0.9697 | 0.0549 | 1.0000 |
| stock band | 2 | 0.0000 | 0.9993 | 0.0709 | 1.0000 |
| by product class | 1 | 0.0000 | 0.9826 | 0.0651 | 1.0000 |
| by product class | 0.5 | 0.0000 | 0.9473 | 0.0547 | 1.0000 |
| by product class | 2 | 0.0000 | 1.0004 | 0.0709 | 1.0000 |

## Without the budget

Each good on its own (no budget) against the budget with d computed: unmet share, stockout days and the share of goods settled (yearly replanning, noisy runs). The difference is what the budget's cross effects add.

| rule | scenario | unmet, no budget | unmet, budget | stockout days, no budget | stockout days, budget | settled, no budget | settled, budget |
|---|---|---|---|---|---|---|---|
| stock band | noise | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| stock band | demand_shift | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| stock band | supply_cut | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| stock band | plan_mix | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| by product class | noise | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| by product class | demand_shift | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| by product class | supply_cut | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
| by product class | plan_mix | 0.0000 | 0.0000 | 0 | 0 | 1.0000 | 1.0000 |
