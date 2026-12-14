# equilibrium-cost: summary

We isolate the shop signal for one good. The baseline uses time in stock and deliveries, ε 0.5, g 0.2, Δ_max 0.10, a 30-day lag, annual reviews, no reset and three days of stock. Noisy runs have 5% demand noise and share a random sequence. The forecasts below estimate one good at a time. The [joint production model](../../convergence-br/README.md) handles shared constraints.

## Does the cost rise during a shortage?

Share of stockout days on which the cost rose, unmet share of latent demand, stockout days and the final cost (noisy runs).

ε = 0.5:

| scenario | variant | rose on stockout days | unmet share | stockout days | final cost |
|---|---|---|---|---|---|
| plan_short | timed |  | 0.0000 | 0 | 0.9769 |
| plan_short | stockout |  | 0.0000 | 0 | 0.9769 |
| plan_short | stock_target |  | 0.0000 | 0 | 0.9793 |
| plan_short | oracle |  | 0.0000 | 0 | 0.9769 |
| plan_short | proposed |  | 0.0000 | 0 | 0.9782 |
| supply_shock | timed |  | 0.0000 | 0 | 0.9760 |
| supply_shock | stockout |  | 0.0000 | 0 | 0.9760 |
| supply_shock | stock_target |  | 0.0000 | 0 | 0.9784 |
| supply_shock | oracle |  | 0.0000 | 0 | 0.9760 |
| supply_shock | proposed |  | 0.0000 | 0 | 0.9773 |
| demand_up | timed |  | 0.0000 | 0 | 0.9767 |
| demand_up | stockout |  | 0.0000 | 0 | 0.9767 |
| demand_up | stock_target |  | 0.0000 | 0 | 0.9791 |
| demand_up | oracle |  | 0.0000 | 0 | 0.9767 |
| demand_up | proposed |  | 0.0000 | 0 | 0.9780 |

ε = 0.2:

| scenario | variant | rose on stockout days | unmet share | stockout days | final cost |
|---|---|---|---|---|---|
| plan_short | timed | 0.7473 | 0.0010 | 91 | 0.9420 |
| plan_short | stockout | 1.0000 | 0.0001 | 7 | 0.9420 |
| plan_short | stock_target | 1.0000 | 0.0001 | 8 | 0.9557 |
| plan_short | oracle | 1.0000 | 0.0007 | 57 | 0.9420 |
| plan_short | proposed | 1.0000 | 0.0000 | 4 | 0.9433 |
| supply_shock | timed | 0.8444 | 0.0009 | 45 | 0.9400 |
| supply_shock | stockout | 1.0000 | 0.0002 | 11 | 0.9400 |
| supply_shock | stock_target | 1.0000 | 0.0007 | 37 | 0.9536 |
| supply_shock | oracle | 1.0000 | 0.0008 | 42 | 0.9400 |
| supply_shock | proposed |  | 0.0000 | 0 | 0.9413 |
| demand_up | timed | 0.6375 | 0.0008 | 80 | 0.9417 |
| demand_up | stockout | 1.0000 | 0.0000 | 5 | 0.9416 |
| demand_up | stock_target |  | 0.0000 | 0 | 0.9553 |
| demand_up | oracle | 1.0000 | 0.0004 | 56 | 0.9416 |
| demand_up | proposed |  | 0.0000 | 0 | 0.9430 |

## Informal-market diagnostic

Share of under-planned days on which it fired, and days it fired without under-planning (false alarms), for the two readings of "at the cap" (noisy runs).

ε = 0.5:

| scenario | variant | detected (rate cap) | false alarms (rate cap) | detected (level cap) | false alarms (level cap) | detected (persistent stockouts) | false alarms (persistent stockouts) |
|---|---|---|---|---|---|---|---|
| plan_short | timed | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| plan_short | stockout | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| plan_short | stock_target | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| plan_short | oracle | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| plan_short | proposed | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| supply_shock | timed |  | 0 |  | 0 |  | 0 |
| supply_shock | stockout |  | 0 |  | 0 |  | 0 |
| supply_shock | stock_target |  | 0 |  | 0 |  | 0 |
| supply_shock | oracle |  | 0 |  | 0 |  | 0 |
| supply_shock | proposed |  | 0 |  | 0 |  | 0 |
| demand_up | timed | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| demand_up | stockout | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| demand_up | stock_target | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| demand_up | oracle | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| demand_up | proposed | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| noise | timed |  | 0 |  | 0 |  | 0 |
| noise | stockout |  | 0 |  | 0 |  | 0 |
| noise | stock_target |  | 0 |  | 0 |  | 0 |
| noise | oracle |  | 0 |  | 0 |  | 0 |
| noise | proposed |  | 0 |  | 0 |  | 0 |

ε = 0.2:

| scenario | variant | detected (rate cap) | false alarms (rate cap) | detected (level cap) | false alarms (level cap) | detected (persistent stockouts) | false alarms (persistent stockouts) |
|---|---|---|---|---|---|---|---|
| plan_short | timed | 0.0000 | 0 | 0.0323 | 0 | 0.0614 | 0 |
| plan_short | stockout | 0.0027 | 0 | 0.0027 | 0 | 0.0049 | 0 |
| plan_short | stock_target | 0.0000 | 0 | 0.0027 | 0 | 0.0066 | 0 |
| plan_short | oracle | 0.0000 | 0 | 0.0186 | 0 | 0.0362 | 0 |
| plan_short | proposed | 0.0000 | 0 | 0.0011 | 0 | 0.0027 | 0 |
| supply_shock | timed |  | 0 |  | 42 |  | 0 |
| supply_shock | stockout |  | 8 |  | 8 |  | 0 |
| supply_shock | stock_target |  | 0 |  | 34 |  | 0 |
| supply_shock | oracle |  | 0 |  | 37 |  | 0 |
| supply_shock | proposed |  | 0 |  | 0 |  | 0 |
| demand_up | timed | 0.0000 | 0 | 0.0286 | 0 | 0.0608 | 0 |
| demand_up | stockout | 0.0012 | 0 | 0.0012 | 0 | 0.0036 | 0 |
| demand_up | stock_target | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| demand_up | oracle | 0.0000 | 0 | 0.0170 | 0 | 0.0456 | 0 |
| demand_up | proposed | 0.0000 | 0 | 0.0000 | 0 | 0.0000 | 0 |
| noise | timed |  | 0 |  | 0 |  | 0 |
| noise | stockout |  | 0 |  | 0 |  | 0 |
| noise | stock_target |  | 0 |  | 0 |  | 0 |
| noise | oracle |  | 0 |  | 0 |  | 0 |
| noise | proposed |  | 0 |  | 0 |  | 0 |

## Fast loop

The cost after the +20% demand step, no replanning, no lag (noise-free): days to settle within 5% of the equilibrium (blank = outside the test horizon), overshoot, and the linear factor 1 − g·ε.

Variant timed:

| g | ε | settle days | overshoot | reversals per year | lowest cost | highest cost | 1 − g·ε |
|---|---|---|---|---|---|---|---|
| 0.1 | 0.2 |  | 0.0000 | 0.0000 | 1.0000 | 2.0139 | 0.9800 |
| 0.1 | 0.5 |  | 0.0000 | 0.0000 | 1.0000 | 1.3475 | 0.9500 |
| 0.1 | 1.0 | 12 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.9000 |
| 0.1 | 2.0 | 3 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.8000 |
| 0.2 | 0.2 |  | 0.0000 | 0.0000 | 1.0000 | 2.0231 | 0.9600 |
| 0.2 | 0.5 | 18 | 0.0000 | 0.0000 | 1.0000 | 1.4400 | 0.9000 |
| 0.2 | 1.0 | 6 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.8000 |
| 0.2 | 2.0 | 2 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.6000 |
| 0.3 | 0.2 | 46 | 0.0000 | 0.0000 | 1.0000 | 2.4263 | 0.9400 |
| 0.3 | 0.5 | 12 | 0.0000 | 0.0000 | 1.0000 | 1.4400 | 0.8500 |
| 0.3 | 1.0 | 4 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.7000 |
| 0.3 | 2.0 | 1 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.4000 |

Variant oracle:

| g | ε | settle days | overshoot | reversals per year | lowest cost | highest cost | 1 − g·ε |
|---|---|---|---|---|---|---|---|
| 0.1 | 0.2 | 139 | 0.0000 | 0.0000 | 1.0000 | 2.4883 | 0.9800 |
| 0.1 | 0.5 | 37 | 0.0000 | 0.0000 | 1.0000 | 1.4400 | 0.9500 |
| 0.1 | 1.0 | 12 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.9000 |
| 0.1 | 2.0 | 3 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.8000 |
| 0.2 | 0.2 | 69 | 0.0000 | 0.0000 | 1.0000 | 2.4883 | 0.9600 |
| 0.2 | 0.5 | 18 | 0.0000 | 0.0000 | 1.0000 | 1.4400 | 0.9000 |
| 0.2 | 1.0 | 6 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.8000 |
| 0.2 | 2.0 | 2 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.6000 |
| 0.3 | 0.2 | 46 | 0.0000 | 0.0000 | 1.0000 | 2.4883 | 0.9400 |
| 0.3 | 0.5 | 12 | 0.0000 | 0.0000 | 1.0000 | 1.4400 | 0.8500 |
| 0.3 | 1.0 | 4 | 0.0000 | 0.0000 | 1.0000 | 1.2000 | 0.7000 |
| 0.3 | 2.0 | 1 | 0.0000 | 0.0000 | 1.0000 | 1.0954 | 0.4000 |

Variant proposed:

| g | ε | settle days | overshoot | reversals per year | lowest cost | highest cost | 1 − g·ε |
|---|---|---|---|---|---|---|---|
| 0.1 | 0.2 | 254 | 0.2474 | 1.4726 | 1.0000 | 3.1039 | 0.9800 |
| 0.1 | 0.5 | 97 | 0.0579 | 0.4207 | 1.0000 | 1.5234 | 0.9500 |
| 0.1 | 1.0 | 10 | 0.0192 | 0.1052 | 1.0000 | 1.2230 | 0.9000 |
| 0.1 | 2.0 | 3 | 0.0065 | 0.1052 | 1.0000 | 1.1025 | 0.8000 |
| 0.2 | 0.2 | 175 | 0.1729 | 0.7363 | 1.0000 | 2.9185 | 0.9600 |
| 0.2 | 0.5 | 14 | 0.0389 | 0.1052 | 1.0000 | 1.4960 | 0.9000 |
| 0.2 | 1.0 | 5 | 0.0130 | 0.3156 | 1.0000 | 1.2156 | 0.8000 |
| 0.2 | 2.0 | 1 | 0.0046 | 2.7349 | 1.0000 | 1.1005 | 0.6000 |
| 0.3 | 0.2 | 138 | 0.1371 | 0.1052 | 1.0000 | 2.8295 | 0.9400 |
| 0.3 | 0.5 | 10 | 0.0309 | 0.1052 | 1.0000 | 1.4845 | 0.8500 |
| 0.3 | 1.0 | 4 | 0.0106 | 1.9986 | 1.0000 | 1.2127 | 0.7000 |
| 0.3 | 2.0 | 1 | 0.0039 | 4.8386 | 1.0000 | 1.0998 | 0.4000 |

## Slow loop

The plan error ln(planned supply / latent demand at P*) at each replanning, after an initial plan 20% short (noise-free, baseline otherwise): the replanning from which it stays within 5% (blank = outside the test horizon), the largest |error| over the second half of the replannings, the last error and its sign changes. The factor 1 − λ·m assumes the cost settles before each review with full observations. λ is the smoothing step and m is estimated over actual elasticity.

| ε | replanning (days) | rule | settles at replanning | largest late |error| | last error | sign changes | 1 − λ·m | collapsed |
|---|---|---|---|---|---|---|---|---|
| 0.2 | 365 | timed | 3 | 0.0083 | -0.0005 | 0 | 0.5000 | False |
| 0.2 | 365 | stockout | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.2 | 365 | stock_target | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.2 | 365 | oracle | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.2 | 365 | proposed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.2 | 30 | timed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.2 | 30 | stockout | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.2 | 30 | stock_target | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.2 | 30 | oracle | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.2 | 30 | proposed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.5 | 365 | timed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.5 | 365 | stockout | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.5 | 365 | stock_target | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.5 | 365 | oracle | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.5 | 365 | proposed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 0.5 | 30 | timed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.5 | 30 | stockout | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.5 | 30 | stock_target | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.5 | 30 | oracle | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 0.5 | 30 | proposed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 1.0 | 365 | timed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 1.0 | 365 | stockout | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 1.0 | 365 | stock_target | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 1.0 | 365 | oracle | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 1.0 | 365 | proposed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 1.0 | 30 | timed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 1.0 | 30 | stockout | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 1.0 | 30 | stock_target | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 1.0 | 30 | oracle | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 1.0 | 30 | proposed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 2.0 | 365 | timed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 2.0 | 365 | stockout | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 2.0 | 365 | stock_target | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 2.0 | 365 | oracle | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 2.0 | 365 | proposed | 3 | 0.0070 | -0.0004 | 0 | 0.5000 | False |
| 2.0 | 30 | timed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 2.0 | 30 | stockout | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 2.0 | 30 | stock_target | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 2.0 | 30 | oracle | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |
| 2.0 | 30 | proposed | 3 | 0.0000 | 0.0000 | 0 | 0.5000 | False |

## Sensitivities

Around the baseline, one change at a time (noisy runs): unmet share and the share of stockout days on which the cost rose.

| change | variant | unmet (plan short) | rose (plan short) | unmet (supply shock) | rose (supply shock) |
|---|---|---|---|---|---|
| baseline | timed | 0.0000 |  | 0.0000 |  |
| baseline | stock_target | 0.0000 |  | 0.0000 |  |
| no lag | timed | 0.0000 |  | 0.0000 |  |
| no lag | stock_target | 0.0000 |  | 0.0000 |  |
| stock 7 days | timed | 0.0000 |  | 0.0000 |  |
| stock 7 days | stock_target | 0.0000 |  | 0.0000 |  |
| ε 0.2 | timed | 0.0010 | 0.7473 | 0.0009 | 0.8444 |
| ε 0.2 | stock_target | 0.0001 | 1.0000 | 0.0007 | 1.0000 |

## Waiting list and inventory

The proposed variant (demand measured with a waiting list that records half of the unmet demand, compared with what arrived, plus a 7-day safety-stock term; replanning half-way to the estimated demand at P*), next to the oracle and the timing estimate, at the baseline for every ε and scenario (noisy runs): unmet share, stockout days, the share of latent demand at the plan cost actually withdrawn over the 10 years (lower means rationing by a higher cost), and the mean stock in days of planned supply.

| ε | scenario | unmet (proposed) | stockout days (proposed) | served at P* (proposed) | served at P* (oracle) | stock days (proposed) | stock days (oracle) | unmet (timed) |
|---|---|---|---|---|---|---|---|---|
| 0.2 | noise | 0.0000 | 0 | 0.9999 | 1.0012 | 6.9111 | 2.5738 | 0.0000 |
| 0.2 | demand_up | 0.0000 | 0 | 0.9721 | 0.9730 | 6.8766 | 3.3277 | 0.0008 |
| 0.2 | plan_short | 0.0000 | 4 | 0.9567 | 0.9573 | 6.8687 | 3.8936 | 0.0010 |
| 0.2 | supply_shock | 0.0000 | 0 | 0.9950 | 0.9949 | 6.9223 | 6.9764 | 0.0009 |
| 0.5 | noise | 0.0000 | 0 | 1.0000 | 1.0013 | 6.9061 | 2.5353 | 0.0000 |
| 0.5 | demand_up | 0.0000 | 0 | 0.9722 | 0.9736 | 6.8721 | 2.0172 | 0.0000 |
| 0.5 | plan_short | 0.0000 | 0 | 0.9568 | 0.9582 | 6.8641 | 1.8354 | 0.0000 |
| 0.5 | supply_shock | 0.0000 | 0 | 0.9951 | 0.9961 | 6.8891 | 3.3248 | 0.0000 |
| 1.0 | noise | 0.0000 | 0 | 1.0001 | 1.0014 | 6.9037 | 2.5001 | 0.0000 |
| 1.0 | demand_up | 0.0000 | 0 | 0.9723 | 0.9737 | 6.8698 | 2.0504 | 0.0000 |
| 1.0 | plan_short | 0.0000 | 0 | 0.9568 | 0.9583 | 6.8621 | 1.9204 | 0.0000 |
| 1.0 | supply_shock | 0.0000 | 0 | 0.9951 | 0.9964 | 6.8774 | 2.8836 | 0.0000 |
| 2.0 | noise | 0.0000 | 0 | 1.0002 | 1.0016 | 6.9006 | 2.4322 | 0.0000 |
| 2.0 | demand_up | 0.0000 | 0 | 0.9724 | 0.9740 | 6.8667 | 2.0199 | 0.0000 |
| 2.0 | plan_short | 0.0000 | 0 | 0.9570 | 0.9585 | 6.8592 | 1.9157 | 0.0000 |
| 2.0 | supply_shock | 0.0000 | 0 | 0.9953 | 0.9967 | 6.8698 | 2.6090 | 0.0000 |

Sensitivity to the elasticity-estimate error m (estimated ε / true ε) and the replanning interval: worst unmet share over the four waiting-list captures q and the four scenarios (noisy), and the replanning at which the plan settles after a plan 20% short (q 0.5, noise-free; blank = outside the test horizon).

| m | replanning (days) | worst unmet ε 0.2 | settles ε 0.2 | worst unmet ε 0.5 | settles ε 0.5 | worst unmet ε 1 | settles ε 1 |
|---|---|---|---|---|---|---|---|
| 0.5 | 365 | 0.0000 | 6 | 0.0000 | 6 | 0.0000 | 6 |
| 0.5 | 30 | 0.0000 | 9 | 0.0000 | 9 | 0.0000 | 9 |
| 1.0 | 365 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 1.0 | 30 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 2.0 | 365 | 0.0000 | 1 | 0.0000 | 1 | 0.0000 | 1 |
| 2.0 | 30 | 0.0000 | 8 | 0.0000 | 7 | 0.0000 | 4 |
| 3.0 | 365 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 3.0 | 30 | 0.0308 |  | 0.0000 |  | 0.0000 | 55 |

Ablation (yearly replanning, m 1): the full proposal, without its stock term, with a 3-day safety stock, each for three waiting-list captures q. Worst unmet share and total stockout days over the four scenarios (noisy), and the replanning at which the plan settles after a plan 20% short (noise-free).

| variant of the proposal | q | worst unmet ε 0.2 | stockout days ε 0.2 | settles ε 0.2 | worst unmet ε 0.5 | stockout days ε 0.5 | settles ε 0.5 |
|---|---|---|---|---|---|---|---|
| full proposal | 0.0 | 0.0000 | 5 | 3 | 0.0000 | 0 | 3 |
| full proposal | 0.5 | 0.0000 | 4 | 3 | 0.0000 | 0 | 3 |
| full proposal | 1.0 | 0.0000 | 4 | 3 | 0.0000 | 0 | 3 |
| no stock term | 0.0 | 0.0134 | 967 | 4 | 0.0000 | 0 | 3 |
| no stock term | 0.5 | 0.0013 | 234 | 3 | 0.0000 | 0 | 3 |
| no stock term | 1.0 | 0.0008 | 155 | 3 | 0.0000 | 0 | 3 |
| 3-day safety stock | 0.0 | 0.0008 | 46 | 3 | 0.0000 | 0 | 3 |
| 3-day safety stock | 0.5 | 0.0005 | 37 | 3 | 0.0000 | 0 | 3 |
| 3-day safety stock | 1.0 | 0.0004 | 27 | 3 | 0.0000 | 0 | 3 |

Replanning step λ and averaging window (days), for a right (m 1) and a doubled (m 2) elasticity estimate, yearly and monthly replanning: worst unmet share over the four scenarios (noisy, ε 0.2 to 2), and the replanning at which the plan settles after a plan 20% short at ε 0.2 and ε 1 (noise-free; blank = outside the test horizon). With yearly replanning the plan error is multiplied by 1 − λ·m.

| m | replanning (days) | step λ | window (days) | worst unmet | settles ε 0.2 | settles ε 1 | 1 − λ·m |
|---|---|---|---|---|---|---|---|
| 1.0 | 365 | 0.25 | 7 | 0.0000 | 6 | 6 | 0.7500 |
| 1.0 | 365 | 0.25 | 30 | 0.0000 | 6 | 6 | 0.7500 |
| 1.0 | 365 | 0.25 | 90 | 0.0000 | 6 | 6 | 0.7500 |
| 1.0 | 365 | 0.5 | 7 | 0.0000 | 3 | 3 | 0.5000 |
| 1.0 | 365 | 0.5 | 30 | 0.0000 | 3 | 3 | 0.5000 |
| 1.0 | 365 | 0.5 | 90 | 0.0000 | 3 | 3 | 0.5000 |
| 1.0 | 365 | 1.0 | 7 | 0.0000 | 1 | 1 | 0.0000 |
| 1.0 | 365 | 1.0 | 30 | 0.0000 | 1 | 1 | 0.0000 |
| 1.0 | 365 | 1.0 | 90 | 0.0000 | 1 | 1 | 0.0000 |
| 1.0 | 30 | 0.25 | 7 | 0.0000 | 6 | 6 | 0.7500 |
| 1.0 | 30 | 0.25 | 30 | 0.0000 | 6 | 6 | 0.7500 |
| 1.0 | 30 | 0.5 | 7 | 0.0000 | 3 | 3 | 0.5000 |
| 1.0 | 30 | 0.5 | 30 | 0.0000 | 3 | 3 | 0.5000 |
| 1.0 | 30 | 1.0 | 7 | 0.0000 | 1 | 1 | 0.0000 |
| 1.0 | 30 | 1.0 | 30 | 0.0000 | 1 | 1 | 0.0000 |
| 2.0 | 365 | 0.25 | 7 | 0.0000 | 3 | 3 | 0.5000 |
| 2.0 | 365 | 0.25 | 30 | 0.0000 | 3 | 3 | 0.5000 |
| 2.0 | 365 | 0.25 | 90 | 0.0000 | 3 | 3 | 0.5000 |
| 2.0 | 365 | 0.5 | 7 | 0.0000 | 1 | 1 | 0.0000 |
| 2.0 | 365 | 0.5 | 30 | 0.0000 | 1 | 1 | 0.0000 |
| 2.0 | 365 | 0.5 | 90 | 0.0000 | 1 | 1 | 0.0000 |
| 2.0 | 365 | 1.0 | 7 | 0.0002 |  |  | -1.0000 |
| 2.0 | 365 | 1.0 | 30 | 0.0010 |  |  | -1.0000 |
| 2.0 | 365 | 1.0 | 90 | 0.0001 |  |  | -1.0000 |
| 2.0 | 30 | 0.25 | 7 | 0.0000 | 5 | 2 | 0.5000 |
| 2.0 | 30 | 0.25 | 30 | 0.0000 | 6 | 2 | 0.5000 |
| 2.0 | 30 | 0.5 | 7 | 0.0000 | 7 | 4 | 0.0000 |
| 2.0 | 30 | 0.5 | 30 | 0.0000 | 8 | 4 | 0.0000 |
| 2.0 | 30 | 1.0 | 7 | 0.0000 | 15 |  | -1.0000 |
| 2.0 | 30 | 1.0 | 30 | 0.0000 | 20 | 22 | -1.0000 |

## Overproduction alarm by product class

Product classes (illustrative values): perishable, shelf life 7 days, safety stock 3, limit 5, lag 30; perishable_slow, the same with a 120-day lag; semidurable, no shelf life, safety stock 7, limit 90, lag 30; durable, no shelf life, safety stock 7, limit 365, lag 90. Stock in days of planned supply. The alarm fires when the closing stock exceeds the documents' k_s of 3 days or the class limit. Days it fired without over-planning (false alarms), summed over the six scenarios, and the share of over-planned days on which it fired, averaged over demand_down and plan_long (ε 0.5, yearly replanning, initial stock = the safety stock, noisy runs). The buffer is left out: once its plan is corrected, stock above the limit is what the alarm should report, and the over-planning truth would count those days as false.

| class | rule | false alarms (k_s 3) | false alarms (class limit) | detected (k_s 3) | detected (class limit) |
|---|---|---|---|---|---|
| perishable | timed | 6811 | 0 | 0.9699 | 0.0687 |
| perishable | proposed | 7985 | 0 | 0.4770 | 0.0000 |
| perishable | proposed with band | 15743 | 321 | 0.9849 | 0.0620 |
| perishable_slow | timed | 6790 | 0 | 0.9578 | 0.1158 |
| perishable_slow | proposed | 7812 | 0 | 0.5582 | 0.0000 |
| perishable_slow | proposed with band | 15405 | 329 | 0.9806 | 0.1014 |
| semidurable | timed | 16970 | 0 | 1.0000 | 0.0000 |
| semidurable | proposed | 16970 | 0 | 1.0000 | 0.0000 |
| semidurable | proposed with band | 16970 | 0 | 1.0000 | 0.0000 |
| durable | timed | 16970 | 0 | 1.0000 | 0.0000 |
| durable | proposed | 16970 | 0 | 1.0000 | 0.0000 |
| durable | proposed with band | 16970 | 0 | 1.0000 | 0.0000 |

## Shortages by product class

Unmet share of latent demand, stockout days, the share of the supply that spoiled, the share of latent demand at the plan cost withdrawn (below 1 means rationing by a higher cost) and the highest cost (yearly replanning, initial stock = the safety stock, noisy runs).

ε = 0.5:

| class | scenario | rule | unmet share | stockout days | spoiled share | served at P* | highest cost |
|---|---|---|---|---|---|---|---|
| perishable | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9582 | 1.6194 |
| perishable | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9579 | 1.7180 |
| perishable | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9576 | 1.7180 |
| perishable | plan_short | proposed with buffer | 0.0000 | 0 | 0.0012 | 0.9556 | 1.7180 |
| perishable | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9961 | 2.0010 |
| perishable | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9962 | 2.2139 |
| perishable | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9958 | 2.2017 |
| perishable | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0015 | 0.9934 | 2.2012 |
| perishable | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9736 | 1.4925 |
| perishable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9733 | 1.5485 |
| perishable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9731 | 1.5440 |
| perishable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0013 | 0.9710 | 1.5312 |
| perishable_slow | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9531 | 1.6581 |
| perishable_slow | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9528 | 1.7180 |
| perishable_slow | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9525 | 1.7180 |
| perishable_slow | plan_short | proposed with buffer | 0.0000 | 0 | 0.0011 | 0.9507 | 1.7180 |
| perishable_slow | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9960 | 2.0010 |
| perishable_slow | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9960 | 2.2139 |
| perishable_slow | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9957 | 2.2017 |
| perishable_slow | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0015 | 0.9933 | 2.2012 |
| perishable_slow | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9693 | 1.5281 |
| perishable_slow | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9690 | 1.5485 |
| perishable_slow | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9688 | 1.5440 |
| perishable_slow | demand_up | proposed with buffer | 0.0000 | 0 | 0.0012 | 0.9669 | 1.5450 |
| semidurable | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9582 | 1.6194 |
| semidurable | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9576 | 1.6563 |
| semidurable | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9576 | 1.6563 |
| semidurable | plan_short | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9570 | 1.6563 |
| semidurable | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9961 | 2.0010 |
| semidurable | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9961 | 2.0319 |
| semidurable | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9960 | 2.0223 |
| semidurable | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9949 | 2.0492 |
| semidurable | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9736 | 1.4925 |
| semidurable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9731 | 1.5024 |
| semidurable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9731 | 1.5023 |
| semidurable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9724 | 1.5022 |
| durable | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9548 | 1.6328 |
| durable | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9543 | 1.6563 |
| durable | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9542 | 1.6563 |
| durable | plan_short | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9537 | 1.6563 |
| durable | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9960 | 2.0010 |
| durable | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9960 | 2.0319 |
| durable | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9959 | 2.0223 |
| durable | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9949 | 2.0492 |
| durable | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9707 | 1.5048 |
| durable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9702 | 1.5103 |
| durable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9702 | 1.5103 |
| durable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9696 | 1.5103 |

ε = 0.2:

| class | scenario | rule | unmet share | stockout days | spoiled share | served at P* | highest cost |
|---|---|---|---|---|---|---|---|
| perishable | plan_short | timed | 0.0010 | 91 | 0.0000 | 0.9573 | 3.1267 |
| perishable | plan_short | proposed | 0.0001 | 8 | 0.0000 | 0.9578 | 3.9558 |
| perishable | plan_short | proposed with band | 0.0001 | 8 | 0.0000 | 0.9573 | 3.9558 |
| perishable | plan_short | proposed with buffer | 0.0001 | 8 | 0.0014 | 0.9554 | 3.9558 |
| perishable | supply_shock | timed | 0.0009 | 45 | 0.0005 | 0.9950 | 4.4400 |
| perishable | supply_shock | proposed | 0.0005 | 29 | 0.0004 | 0.9958 | 6.8897 |
| perishable | supply_shock | proposed with band | 0.0004 | 26 | 0.0010 | 0.9947 | 6.9107 |
| perishable | supply_shock | proposed with buffer | 0.0004 | 26 | 0.0015 | 0.9932 | 6.8587 |
| perishable | demand_up | timed | 0.0008 | 80 | 0.0000 | 0.9728 | 2.4977 |
| perishable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9733 | 3.0189 |
| perishable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9727 | 2.9908 |
| perishable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0014 | 0.9708 | 2.9255 |
| perishable_slow | plan_short | timed | 0.0011 | 100 | 0.0000 | 0.9522 | 3.2275 |
| perishable_slow | plan_short | proposed | 0.0001 | 8 | 0.0000 | 0.9527 | 3.9558 |
| perishable_slow | plan_short | proposed with band | 0.0001 | 8 | 0.0000 | 0.9522 | 3.9558 |
| perishable_slow | plan_short | proposed with buffer | 0.0001 | 8 | 0.0013 | 0.9505 | 3.9558 |
| perishable_slow | supply_shock | timed | 0.0009 | 45 | 0.0005 | 0.9949 | 4.4400 |
| perishable_slow | supply_shock | proposed | 0.0005 | 29 | 0.0004 | 0.9956 | 6.8897 |
| perishable_slow | supply_shock | proposed with band | 0.0004 | 26 | 0.0010 | 0.9945 | 6.9107 |
| perishable_slow | supply_shock | proposed with buffer | 0.0004 | 26 | 0.0015 | 0.9931 | 6.8587 |
| perishable_slow | demand_up | timed | 0.0009 | 92 | 0.0000 | 0.9684 | 2.6269 |
| perishable_slow | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9690 | 3.0189 |
| perishable_slow | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9684 | 2.9908 |
| perishable_slow | demand_up | proposed with buffer | 0.0000 | 0 | 0.0013 | 0.9667 | 2.9255 |
| semidurable | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9579 | 3.1556 |
| semidurable | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9576 | 3.6832 |
| semidurable | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9567 | 3.6832 |
| semidurable | plan_short | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9558 | 3.6832 |
| semidurable | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9957 | 4.8536 |
| semidurable | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9961 | 6.1540 |
| semidurable | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9950 | 6.0875 |
| semidurable | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9939 | 6.1507 |
| semidurable | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9734 | 2.5726 |
| semidurable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9730 | 2.8042 |
| semidurable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9723 | 2.7983 |
| semidurable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9712 | 2.7931 |
| durable | plan_short | timed | 0.0000 | 0 | 0.0000 | 0.9545 | 3.2227 |
| durable | plan_short | proposed | 0.0000 | 0 | 0.0000 | 0.9542 | 3.6832 |
| durable | plan_short | proposed with band | 0.0000 | 0 | 0.0000 | 0.9533 | 3.6832 |
| durable | plan_short | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9525 | 3.6832 |
| durable | supply_shock | timed | 0.0000 | 0 | 0.0000 | 0.9956 | 4.8536 |
| durable | supply_shock | proposed | 0.0000 | 0 | 0.0000 | 0.9960 | 6.1540 |
| durable | supply_shock | proposed with band | 0.0000 | 0 | 0.0000 | 0.9949 | 6.0875 |
| durable | supply_shock | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9939 | 6.1507 |
| durable | demand_up | timed | 0.0000 | 0 | 0.0000 | 0.9705 | 2.6277 |
| durable | demand_up | proposed | 0.0000 | 0 | 0.0000 | 0.9702 | 2.8042 |
| durable | demand_up | proposed with band | 0.0000 | 0 | 0.0000 | 0.9694 | 2.7983 |
| durable | demand_up | proposed with buffer | 0.0000 | 0 | 0.0000 | 0.9684 | 2.7931 |

## Clearing excess stock: through the cost or by producing less

The proposed rule without the band, with the band (excess above the limit cleared through the cost) and with the buffer (the cost goes back to P* inside the band, excess above the limit cleared by cutting the plan), after a glut (demand_down, plan_long, starting at the safety stock) and with an inherited stock of twice the class limit (no shock): the highest, final and lowest stock in days of planned supply, the lowest cost, the lowest planned supply and the total production, both over latent demand at P*, the day the stock came within 5% of the limit (inherited stock only; blank = outside the test horizon or not applicable), the share of the supply that spoiled, and the share of latent demand at the plan cost withdrawn (above 1 means a glut drawn down). Yearly replanning, noise-free.

ε = 0.5:

| class | case | rule | highest stock days | final stock days | lowest stock days | lowest cost | lowest plan | produced | days to clear | spoiled share | served at P* |
|---|---|---|---|---|---|---|---|---|---|---|---|
| perishable | demand_down | proposed | 4.5441 | 3.0000 | 2.4462 | 0.5957 | 1.0000 | 1.0374 |  | 0.0000 | 1.0376 |
| perishable | demand_down | proposed with band | 5.6537 | 3.7275 | 3.0000 | 0.6347 | 1.0000 | 1.0374 |  | 0.0000 | 1.0374 |
| perishable | demand_down | proposed with buffer | 6.7082 | 5.1436 | 3.0000 | 0.8921 | 0.9990 | 1.0348 |  | 0.0331 | 1.0002 |
| perishable | plan_long | proposed | 4.2663 | 3.0000 | 2.5465 | 0.6547 | 1.0004 | 1.0404 |  | 0.0000 | 1.0406 |
| perishable | plan_long | proposed with band | 5.2655 | 3.7577 | 3.1667 | 0.6920 | 1.0004 | 1.0404 |  | 0.0000 | 1.0404 |
| perishable | plan_long | proposed with buffer | 6.5727 | 5.1148 | 3.1667 | 0.8976 | 0.9987 | 1.0379 |  | 0.0359 | 1.0002 |
| perishable | inherited stock | proposed | 10.0000 | 3.0000 | 2.9924 | 0.8067 | 1.0000 | 1.0000 | 14 | 0.0010 | 1.0009 |
| perishable | inherited stock | proposed with band | 10.0000 | 5.0000 | 5.0000 | 0.9619 | 1.0000 | 1.0000 | 145 | 0.0011 | 1.0003 |
| perishable | inherited stock | proposed with buffer | 10.0000 | 4.9187 | 4.9186 | 1.0000 | 0.9973 | 0.9997 | 668 | 0.0011 | 1.0000 |
| perishable_slow | demand_down | proposed | 4.5441 | 3.0000 | 2.4462 | 0.5957 | 1.0000 | 1.0435 |  | 0.0000 | 1.0437 |
| perishable_slow | demand_down | proposed with band | 5.6537 | 3.4232 | 3.0000 | 0.6347 | 1.0000 | 1.0435 |  | 0.0000 | 1.0436 |
| perishable_slow | demand_down | proposed with buffer | 6.7082 | 5.0770 | 3.0000 | 0.8921 | 0.9988 | 1.0409 |  | 0.0387 | 1.0002 |
| perishable_slow | plan_long | proposed | 4.2663 | 3.0000 | 2.5465 | 0.6547 | 1.0004 | 1.0453 |  | 0.0000 | 1.0455 |
| perishable_slow | plan_long | proposed with band | 5.2655 | 3.6335 | 3.1667 | 0.6920 | 1.0004 | 1.0453 |  | 0.0000 | 1.0453 |
| perishable_slow | plan_long | proposed with buffer | 6.5727 | 5.0298 | 3.1667 | 0.8976 | 0.9987 | 1.0428 |  | 0.0405 | 1.0002 |
| perishable_slow | inherited stock | proposed | 10.0000 | 3.0000 | 2.9924 | 0.8067 | 1.0000 | 1.0000 | 14 | 0.0010 | 1.0009 |
| perishable_slow | inherited stock | proposed with band | 10.0000 | 5.0000 | 5.0000 | 0.9619 | 1.0000 | 1.0000 | 145 | 0.0011 | 1.0003 |
| perishable_slow | inherited stock | proposed with buffer | 10.0000 | 4.6852 | 4.6848 | 1.0000 | 0.9973 | 0.9996 | 758 | 0.0011 | 1.0000 |
| semidurable | demand_down | proposed | 8.7672 | 7.0000 | 6.7753 | 0.6147 | 1.0000 | 1.0374 |  | 0.0000 | 1.0379 |
| semidurable | demand_down | proposed with band | 10.2939 | 9.0937 | 7.0000 | 0.6400 | 1.0000 | 1.0374 |  | 0.0000 | 1.0373 |
| semidurable | demand_down | proposed with buffer | 116.3538 | 90.1434 | 7.0000 | 0.7874 | 0.9582 | 1.0232 |  | 0.0000 | 1.0011 |
| semidurable | plan_long | proposed | 8.4481 | 7.0000 | 6.7711 | 0.6718 | 1.0004 | 1.0404 |  | 0.0000 | 1.0408 |
| semidurable | plan_long | proposed with band | 9.6473 | 8.6236 | 7.1667 | 0.6944 | 1.0004 | 1.0404 |  | 0.0000 | 1.0403 |
| semidurable | plan_long | proposed with buffer | 112.4409 | 90.1174 | 7.1667 | 0.8079 | 0.9619 | 1.0236 |  | 0.0000 | 1.0012 |
| semidurable | inherited stock | proposed | 180.0000 | 7.0000 | 7.0000 | 0.1032 | 1.0000 | 1.0000 | 60 | 0.0000 | 1.0474 |
| semidurable | inherited stock | proposed with band | 180.0000 | 90.0001 | 90.0001 | 0.5935 | 1.0000 | 1.0000 | 821 | 0.0000 | 1.0247 |
| semidurable | inherited stock | proposed with buffer | 180.0000 | 82.6027 | 82.6027 | 1.0000 | 0.7534 | 0.9733 | 741 | 0.0000 | 1.0000 |
| durable | demand_down | proposed | 8.7672 | 7.0000 | 6.7417 | 0.6147 | 1.0000 | 1.0414 |  | 0.0000 | 1.0419 |
| durable | demand_down | proposed with band | 10.2939 | 9.0937 | 7.0000 | 0.6400 | 1.0000 | 1.0414 |  | 0.0000 | 1.0413 |
| durable | demand_down | proposed with buffer | 157.5949 | 157.5949 | 7.0000 | 0.7874 | 1.0000 | 1.0414 |  | 0.0000 | 1.0011 |
| durable | plan_long | proposed | 8.4481 | 7.0000 | 6.7698 | 0.6718 | 1.0004 | 1.0437 |  | 0.0000 | 1.0441 |
| durable | plan_long | proposed with band | 9.6473 | 8.6236 | 7.1667 | 0.6944 | 1.0004 | 1.0437 |  | 0.0000 | 1.0436 |
| durable | plan_long | proposed with buffer | 163.2503 | 163.2503 | 7.1667 | 0.8079 | 1.0004 | 1.0437 |  | 0.0000 | 1.0012 |
| durable | inherited stock | proposed | 730.0000 | 7.0000 | 6.9999 | 0.0108 | 1.0000 | 1.0000 | 76 | 0.0000 | 1.1981 |
| durable | inherited stock | proposed with band | 730.0000 | 365.0006 | 365.0006 | 0.2005 | 1.0000 | 1.0000 | 828 | 0.0000 | 1.1000 |
| durable | inherited stock | proposed with buffer | 730.0000 | 320.0000 | 320.0000 | 1.0000 | 0.5000 | 0.8877 | 1148 | 0.0000 | 1.0000 |

ε = 0.2:

| class | case | rule | highest stock days | final stock days | lowest stock days | lowest cost | lowest plan | produced | days to clear | spoiled share | served at P* |
|---|---|---|---|---|---|---|---|---|---|---|---|
| perishable | demand_down | proposed | 6.0000 | 3.0000 | 1.6151 | 0.2469 | 1.0000 | 1.0374 |  | 0.0000 | 1.0375 |
| perishable | demand_down | proposed with band | 6.1214 | 3.0010 | 2.2980 | 0.3168 | 1.0000 | 1.0374 |  | 0.0006 | 1.0369 |
| perishable | demand_down | proposed with buffer | 6.7082 | 5.1436 | 3.0000 | 0.8888 | 0.9990 | 1.0348 |  | 0.0332 | 1.0001 |
| perishable | plan_long | proposed | 5.5673 | 3.0000 | 1.8351 | 0.3153 | 1.0004 | 1.0404 |  | 0.0000 | 1.0406 |
| perishable | plan_long | proposed with band | 6.0000 | 3.0008 | 2.4843 | 0.3894 | 1.0004 | 1.0404 |  | 0.0003 | 1.0402 |
| perishable | plan_long | proposed with buffer | 6.5727 | 5.1148 | 3.1667 | 0.8933 | 0.9987 | 1.0379 |  | 0.0360 | 1.0001 |
| perishable | inherited stock | proposed | 10.0000 | 3.0000 | 2.5863 | 0.7207 | 1.0000 | 1.0000 | 19 | 0.0010 | 1.0009 |
| perishable | inherited stock | proposed with band | 10.0000 | 5.0000 | 5.0000 | 0.9557 | 1.0000 | 1.0000 | 136 | 0.0011 | 1.0003 |
| perishable | inherited stock | proposed with buffer | 10.0000 | 4.9182 | 4.9181 | 1.0000 | 0.9973 | 0.9997 | 668 | 0.0011 | 1.0000 |
| perishable_slow | demand_down | proposed | 6.0000 | 2.9999 | 1.5666 | 0.2469 | 1.0000 | 1.0435 |  | 0.0000 | 1.0436 |
| perishable_slow | demand_down | proposed with band | 6.1214 | 3.0009 | 2.3322 | 0.3168 | 1.0000 | 1.0435 |  | 0.0006 | 1.0430 |
| perishable_slow | demand_down | proposed with buffer | 6.7082 | 5.0770 | 3.0000 | 0.8888 | 0.9988 | 1.0409 |  | 0.0388 | 1.0001 |
| perishable_slow | plan_long | proposed | 5.5673 | 2.9999 | 1.8346 | 0.3153 | 1.0004 | 1.0453 |  | 0.0000 | 1.0455 |
| perishable_slow | plan_long | proposed with band | 6.0000 | 3.0008 | 2.4320 | 0.3894 | 1.0004 | 1.0453 |  | 0.0003 | 1.0452 |
| perishable_slow | plan_long | proposed with buffer | 6.5727 | 5.0298 | 3.1667 | 0.8933 | 0.9987 | 1.0428 |  | 0.0406 | 1.0001 |
| perishable_slow | inherited stock | proposed | 10.0000 | 3.0000 | 2.5863 | 0.7207 | 1.0000 | 1.0000 | 19 | 0.0010 | 1.0009 |
| perishable_slow | inherited stock | proposed with band | 10.0000 | 5.0000 | 5.0000 | 0.9557 | 1.0000 | 1.0000 | 136 | 0.0011 | 1.0003 |
| perishable_slow | inherited stock | proposed with buffer | 10.0000 | 4.6771 | 4.6769 | 1.0000 | 0.9973 | 0.9996 | 758 | 0.0011 | 1.0000 |
| semidurable | demand_down | proposed | 10.7883 | 7.0000 | 5.5838 | 0.2723 | 1.0000 | 1.0374 |  | 0.0000 | 1.0379 |
| semidurable | demand_down | proposed with band | 13.9961 | 9.6177 | 7.0000 | 0.3277 | 1.0000 | 1.0374 |  | 0.0000 | 1.0372 |
| semidurable | demand_down | proposed with buffer | 116.3538 | 90.1435 | 7.0000 | 0.7583 | 0.9575 | 1.0224 |  | 0.0000 | 1.0004 |
| semidurable | plan_long | proposed | 10.1065 | 7.0000 | 5.8499 | 0.3452 | 1.0004 | 1.0404 |  | 0.0000 | 1.0408 |
| semidurable | plan_long | proposed with band | 12.6174 | 8.9655 | 7.1667 | 0.4019 | 1.0004 | 1.0404 |  | 0.0000 | 1.0403 |
| semidurable | plan_long | proposed with buffer | 115.2747 | 90.1175 | 7.1667 | 0.7751 | 0.9613 | 1.0228 |  | 0.0000 | 1.0004 |
| semidurable | inherited stock | proposed | 180.0000 | 7.0000 | 6.8626 | 0.0058 | 1.0000 | 1.0000 | 78 | 0.0000 | 1.0474 |
| semidurable | inherited stock | proposed with band | 180.0000 | 90.0001 | 90.0001 | 0.2934 | 1.0000 | 1.0000 | 790 | 0.0000 | 1.0247 |
| semidurable | inherited stock | proposed with buffer | 180.0000 | 82.6027 | 82.6027 | 1.0000 | 0.7534 | 0.9733 | 741 | 0.0000 | 1.0000 |
| durable | demand_down | proposed | 10.7883 | 7.0000 | 5.5759 | 0.2723 | 1.0000 | 1.0414 |  | 0.0000 | 1.0419 |
| durable | demand_down | proposed with band | 13.9970 | 9.6178 | 7.0000 | 0.3277 | 1.0000 | 1.0414 |  | 0.0000 | 1.0412 |
| durable | demand_down | proposed with buffer | 160.3267 | 160.3267 | 7.0000 | 0.7583 | 1.0000 | 1.0414 |  | 0.0000 | 1.0004 |
| durable | plan_long | proposed | 10.1065 | 7.0000 | 5.8511 | 0.3452 | 1.0004 | 1.0437 |  | 0.0000 | 1.0441 |
| durable | plan_long | proposed with band | 12.6174 | 8.9655 | 7.1667 | 0.4019 | 1.0004 | 1.0437 |  | 0.0000 | 1.0435 |
| durable | plan_long | proposed with buffer | 166.2152 | 166.2152 | 7.1667 | 0.7751 | 1.0004 | 1.0437 |  | 0.0000 | 1.0004 |
| durable | inherited stock | proposed | 730.0000 | 7.0000 | 6.8705 | 0.0000 | 1.0000 | 1.0001 | 116 | 0.0000 | 1.1982 |
| durable | inherited stock | proposed with band | 730.0000 | 365.0003 | 365.0003 | 0.0212 | 1.0000 | 1.0000 | 808 | 0.0000 | 1.1000 |
| durable | inherited stock | proposed with buffer | 730.0000 | 320.0000 | 320.0000 | 1.0000 | 0.5000 | 0.8877 | 1148 | 0.0000 | 1.0000 |

## A supply cut absorbed by the stock

Starting with a stock inside the band, half-way between the safety stock and the limit: the band rule against the buffer after the supply cut and the demand rise (yearly replanning, noisy runs): unmet share, stockout days, the highest cost and the final stock in days of planned supply.

ε = 0.5:

| class | scenario | rule | unmet share | stockout days | highest cost | final stock days |
|---|---|---|---|---|---|---|
| perishable | supply_shock | proposed with band | 0.0000 | 0 | 2.0770 | 3.9946 |
| perishable | supply_shock | proposed with buffer | 0.0000 | 0 | 2.1523 | 5.7675 |
| perishable | demand_up | proposed with band | 0.0000 | 0 | 1.4991 | 3.3232 |
| perishable | demand_up | proposed with buffer | 0.0000 | 0 | 1.5061 | 5.7665 |
| perishable_slow | supply_shock | proposed with band | 0.0000 | 0 | 2.0770 | 3.9900 |
| perishable_slow | supply_shock | proposed with buffer | 0.0000 | 0 | 2.1523 | 5.7672 |
| perishable_slow | demand_up | proposed with band | 0.0000 | 0 | 1.5389 | 3.4352 |
| perishable_slow | demand_up | proposed with buffer | 0.0000 | 0 | 1.5450 | 5.7666 |
| semidurable | supply_shock | proposed with band | 0.0000 | 0 | 2.0010 | 48.0788 |
| semidurable | supply_shock | proposed with buffer | 0.0000 | 0 | 1.0000 | 34.5578 |
| semidurable | demand_up | proposed with band | 0.0000 | 0 | 1.4925 | 39.3712 |
| semidurable | demand_up | proposed with buffer | 0.0000 | 0 | 1.2691 | 9.2482 |
| durable | supply_shock | proposed with band | 0.0000 | 0 | 2.0010 | 184.7318 |
| durable | supply_shock | proposed with buffer | 0.0000 | 0 | 1.0000 | 170.8704 |
| durable | demand_up | proposed with band | 0.0000 | 0 | 1.5048 | 153.2924 |
| durable | demand_up | proposed with buffer | 0.0000 | 0 | 1.0000 | 48.4062 |

ε = 0.2:

| class | scenario | rule | unmet share | stockout days | highest cost | final stock days |
|---|---|---|---|---|---|---|
| perishable | supply_shock | proposed with band | 0.0002 | 19 | 6.9691 | 4.1592 |
| perishable | supply_shock | proposed with buffer | 0.0004 | 24 | 6.6513 | 5.7675 |
| perishable | demand_up | proposed with band | 0.0000 | 0 | 2.8231 | 4.6036 |
| perishable | demand_up | proposed with buffer | 0.0000 | 0 | 2.8314 | 5.7667 |
| perishable_slow | supply_shock | proposed with band | 0.0002 | 19 | 6.9691 | 4.1334 |
| perishable_slow | supply_shock | proposed with buffer | 0.0004 | 24 | 6.6513 | 5.7672 |
| perishable_slow | demand_up | proposed with band | 0.0000 | 0 | 2.8231 | 4.6119 |
| perishable_slow | demand_up | proposed with buffer | 0.0000 | 0 | 2.8314 | 5.7665 |
| semidurable | supply_shock | proposed with band | 0.0000 | 0 | 4.8536 | 49.4916 |
| semidurable | supply_shock | proposed with buffer | 0.0000 | 0 | 1.0000 | 34.5578 |
| semidurable | demand_up | proposed with band | 0.0000 | 0 | 2.5726 | 39.8547 |
| semidurable | demand_up | proposed with buffer | 0.0000 | 0 | 1.7846 | 13.3733 |
| durable | supply_shock | proposed with band | 0.0000 | 0 | 4.8536 | 186.1498 |
| durable | supply_shock | proposed with buffer | 0.0000 | 0 | 1.0000 | 170.8704 |
| durable | demand_up | proposed with band | 0.0000 | 0 | 2.6277 | 153.7814 |
| durable | demand_up | proposed with buffer | 0.0000 | 0 | 1.0000 | 48.4062 |

## Semi-annual replanning

The proposed rule at the baseline (lag 30, no shelf life, 7-day safety stock), yearly against semi-annual replanning, by the elasticity-estimate error m: worst unmet share over the four scenarios (noisy) and the replanning at which a plan 20% short settles (noise-free; blank = outside the test horizon).

| m | replanning (days) | worst unmet ε 0.2 | settles ε 0.2 | worst unmet ε 0.5 | settles ε 0.5 | worst unmet ε 1 | settles ε 1 |
|---|---|---|---|---|---|---|---|
| 0.5 | 365 | 0.0000 | 6 | 0.0000 | 6 | 0.0000 | 6 |
| 0.5 | 182 | 0.0000 | 6 | 0.0000 | 6 | 0.0000 | 6 |
| 1.0 | 365 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 1.0 | 182 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 2.0 | 365 | 0.0000 | 1 | 0.0000 | 1 | 0.0000 | 1 |
| 2.0 | 182 | 0.0000 | 1 | 0.0000 | 1 | 0.0000 | 1 |
| 3.0 | 365 | 0.0000 | 3 | 0.0000 | 3 | 0.0000 | 3 |
| 3.0 | 182 | 0.0000 | 5 | 0.0000 | 3 | 0.0000 | 3 |

By product class: worst unmet share over the six scenarios (initial stock = the safety stock, noisy runs).

| class | rule | replanning (days) | worst unmet ε 0.2 | worst unmet ε 0.5 |
|---|---|---|---|---|
| perishable | timed | 365 | 0.0010 | 0.0000 |
| perishable | timed | 182 | 0.0010 | 0.0000 |
| perishable | proposed | 365 | 0.0005 | 0.0000 |
| perishable | proposed | 182 | 0.0005 | 0.0000 |
| perishable | proposed with band | 365 | 0.0004 | 0.0000 |
| perishable | proposed with band | 182 | 0.0004 | 0.0000 |
| perishable | proposed with buffer | 365 | 0.0004 | 0.0000 |
| perishable | proposed with buffer | 182 | 0.0004 | 0.0000 |
| perishable_slow | timed | 365 | 0.0011 | 0.0000 |
| perishable_slow | timed | 182 | 0.0010 | 0.0000 |
| perishable_slow | proposed | 365 | 0.0005 | 0.0000 |
| perishable_slow | proposed | 182 | 0.0005 | 0.0000 |
| perishable_slow | proposed with band | 365 | 0.0004 | 0.0000 |
| perishable_slow | proposed with band | 182 | 0.0004 | 0.0000 |
| perishable_slow | proposed with buffer | 365 | 0.0004 | 0.0000 |
| perishable_slow | proposed with buffer | 182 | 0.0004 | 0.0000 |
| semidurable | timed | 365 | 0.0000 | 0.0000 |
| semidurable | timed | 182 | 0.0000 | 0.0000 |
| semidurable | proposed | 365 | 0.0000 | 0.0000 |
| semidurable | proposed | 182 | 0.0000 | 0.0000 |
| semidurable | proposed with band | 365 | 0.0000 | 0.0000 |
| semidurable | proposed with band | 182 | 0.0000 | 0.0000 |
| semidurable | proposed with buffer | 365 | 0.0000 | 0.0000 |
| semidurable | proposed with buffer | 182 | 0.0000 | 0.0000 |
| durable | timed | 365 | 0.0000 | 0.0000 |
| durable | timed | 182 | 0.0000 | 0.0000 |
| durable | proposed | 365 | 0.0000 | 0.0000 |
| durable | proposed | 182 | 0.0000 | 0.0000 |
| durable | proposed with band | 365 | 0.0000 | 0.0000 |
| durable | proposed with band | 182 | 0.0000 | 0.0000 |
| durable | proposed with buffer | 365 | 0.0000 | 0.0000 |
| durable | proposed with buffer | 182 | 0.0000 | 0.0000 |
