# How the shop responds to stockouts

The [single-good simulator](README.md) follows one product for ten years.
The grid contains 8,640 runs, including 1,728 using the time in stock.
A further 2,048 test waiting lists and stock policies. The 4,864 runs in the
class table cover shelf life, production lags and the review interval.
The [tables](results/summary.md) and [individual records](results/runs.csv)
distinguish withdrawals, latent demand, unfilled requests and stocks.

The baseline uses a daily gain of 0.2, a 10% cap, three days of inventory,
a 30-day lag and an annual demand forecast without a cost reset. When specified,
noise has a log standard deviation of 5%. The [joint production model](../convergence-br/README.md)
decides which products compete for labour and materials.

## When the shelf empties

After a 30% delivery cut lasting 60 days, the timing estimator produces no
stockouts at elasticity 0.5 in the noisy baseline. At elasticity 0.2 it
produces 45 stockout days. The posted cost rises on 0.8444 of those days.
The unmet share at the posted cost is 0.0009 over the run. Withdrawals are
0.9950 of demand at plan cost. Timing is measured to the next twenty-fourth
of a trading day. A brief loss of availability can go unobserved.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/shortage-dark.svg">
  <img alt="Posted costs and unmet demand during a cut in deliveries for a product with low elasticity." src="results/charts/shortage-light.svg" width="900">
</picture>

A high posted cost can ration a product even with enough stock to serve
everyone who still wants it. In the same experiment with elasticity 0.5,
a plan starting 20% short records zero stockout days. Withdrawals over ten
years reach only 0.9582 of reference demand.

## Alerts for shortages

A delivery loss can occur while the order is sufficient. Under the cut at
elasticity 0.2, treating a level of 1.5 times plan cost as the cap gives
42 false alarm days. The monitor requiring persistent stockouts with
deliveries on schedule avoids those false alarms. When the initial order is
20% short with the same parameters, it detects only 0.0614 of under-planned
days. Neither monitor observes informal trade directly.

## Daily adjustment and the forecast

With fixed deliveries, no stockouts and small deviations, log cost error has
local factor 1 − g·ε. In the idealized demand step, g·ε of 0.5 gives a smooth
approach, 1.5 produces overshooting, and 2.5 produces continued oscillations.
These gains deliberately extend beyond the project's working range.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/fast-loop-dark.svg">
  <img alt="Daily cost after a rise in demand under three adjustment gains." src="results/charts/fast-loop-light.svg" width="900">
</picture>

The forecast estimates demand at plan cost and moves halfway to its target in
logs. If the shop has settled and all demand is observed, multiplying actual
elasticity by m gives an error factor of 1 − λ·m at smoothing step λ. At the
baseline step of 0.5 with correct elasticity, and after an initial order
20% short, the timing runs without noise pass the quantity test from the third
annual review for all four elasticities. This says nothing about the stability
of several goods sharing an input.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/slow-loop-dark.svg">
  <img alt="Annual order following a short initial plan under three elasticity estimates." src="results/charts/slow-loop-light.svg" width="900">
</picture>

The highest unmet share for the timing estimator in the main grid is 0.0432.
This run resets the cost at every annual review, starts with orders 20% below
demand and uses ε of 0.2, g of 0.1, no lag and no noise. Forecasts pass their
stability test from review five. The shop still records 3,636 days of
stockout. Resetting the cost is an experimental intervention. The project
retains the posted cost between reviews.

## A partial waiting list

The inventory experiment called `proposed` in the files records half of
unmet demand in a queue. A safety-stock term pushes the cost upward when
inventory is low. The highest unmet share under this option in the main
grid is 0.0031. In the separate sensitivity grid, the combination of monthly
reviews and an elasticity estimate three times the true value can raise the
share to 0.0308 with a 30-day observation window and a half step. The
[sensitivity records](results/proposed_sensitivity.csv) vary queue coverage,
stock targets and the forecast window independently.

## Stock by product class and semi-annual replanning

The inventory experiment varies the stock limits, the way stock is cleared and
the review interval (182 or 365 days). With the **band**, the stock does not push the cost
between the safety stock and the limit, and above the limit it is cleared slowly through the cost.
With the **buffer**, once the stock is inside the band the cost goes back to the plan cost instead
of following withdrawals, so the stock absorbs gluts and shortfalls, and above the limit the stock
is cleared by producing less: at each replanning the plan is cut by what would remove the excess by
the next one, but never by more than half. The four classes are illustrative, not data: perishable
(shelf life 7 days, safety stock 3, limit 5, lag 30), perishable_slow (the same with a 120-day lag,
like a harvest), semidurable (no shelf life, safety stock 7, limit 90, lag 30) and durable (no shelf
life, safety stock 7, limit 365, lag 90). Each ran with the timing estimator and
three queue policies (target, band, buffer), in the four scenarios above plus
two gluts (demand 20% lower from day 180, or a plan 20% too large), starting at the safety stock,
half-way between it and the limit, or with an inherited stock of twice the limit: 4,608 runs, plus
256 of the queue policy with yearly or semi-annual replanning (`results/classes.csv`, the last five
sections of `results/summary.md`). Stock is counted in days of planned supply, as the documents
count k_s.

- **For semidurables and durables, the class limit ends the false alarms, and it also never hears a
  real glut.** With the queue policy's 7-day safety stock, the documents' 3-day alarm is on during
  every one of the 21,900 days of the six scenarios, 16,970 of them with nothing over-planned. With
  the class limit it never fires falsely (0), but it does not fire when the plan really is too large
  either (0.0000 of the over-planned days): under this rule a glut does not pile up in the stock.
  The cost falls until people take what arrives (to 0.6147 of the plan cost after the drop in
  demand, durable, ε 0.5) and the stock peaks at 8.8 days. Over-production shows in P/P* below 1,
  not in the stock. For perishables the 5-day limit silences the plain queue policy's false alarms
  (7,985 to 0) while the band leaves 321.
- **The band changes little.** After a glut it leaves a little more stock (durable, ε 0.5: 9.1 days
  at the end instead of 7.0, at most 10.3 instead of 8.8) and the cost falls a little less (0.6400
  instead of 0.6147). Under the queue policy, with or without the band, no simulated shock takes
  the stock above about 14 days, far from a 90- or 365-day limit. The buffer lets
  the stock absorb a glut before the cost moves.
- **An inherited stock is cleared slowly, but through the cost.** With the band, a durable that
  starts with 730 days of stock comes within 5% of its 365-day limit after 828 days (ε 0.5): the
  excess falls by about two thirds every 280 days (7 days of safety stock over a quarter of κ 0.1).
  It goes because people take more at a lower cost, down to 0.2005 of the plan cost at first (0.0212
  at ε 0.2); the planned supply stays at demand, so production is not cut. Without the band the
  stock comes within 5% of the limit in 76 days and goes on down to the 7-day safety stock, with the
  cost down to 0.0108. A semidurable with 180 days takes 821 days to come within 5% of its limit,
  with the cost down to 0.5935. A smaller discount would mean a slower clearance.
- **The buffer clears the same stock by producing less, at the plan cost.** The durable that starts
  with 730 days keeps its cost at the plan cost (1.0000), has its production cut to half (lowest
  plan 0.5000) and, over the 10 years, produces 0.8877 of the demand at the plan cost, while the
  band keeps producing and hands the extra goods to consumers at a lower cost (down to 0.2005 of the
  plan cost with ε 0.5, and 0.0212 with ε 0.2). For the durable it is slower: it comes within 5% of
  the limit after 1,148 days with yearly replanning (965 with semi-annual), against 828 with the
  band; and, because the cut takes 90 days to reach deliveries, the stock goes on down to 320 days,
  below the limit but far from the safety stock. For the semidurable it is faster: 741 days (384
  with semi-annual replanning) against 821 with the band, with its plan down to 0.7534 of demand.
- **With the buffer, a stock inside the band absorbs a shock without moving the cost.** Starting
  half-way between the safety stock and the limit, the supply cut leaves the cost of a semidurable
  or a durable at the plan cost (at most 1.0000, against 2.0010 with the band and ε 0.5, and 4.8536
  with ε 0.2), and the durable meets the demand rise from its stock too (1.0000 against 1.5048).
  Starting from the safety stock there is nothing to absorb, and the buffer's cost rises as much as
  the band's (2.0492 against 2.0223 in the supply cut, ε 0.5). For perishables, whose band is
  narrow, the buffer's cost peaks a little higher even from inside the band (2.1523 against 2.0770),
  and with ε 0.2 it leaves a little more demand unmet in the supply cut (0.0004 against 0.0002).
- **The price of the buffer is stock that stays, more of it the less often the plan is revised.**
  After a glut that starts at the safety stock, the cost still dips at first (to 0.7874, durable, ε
  0.5), because near the safety stock the buffer still follows withdrawals; then the stock takes the
  rest. The durable ends with 157.6 days of stock with yearly replanning, and about 112 with
  semi-annual replanning, inside its band, where the band rule ends with 9.1: goods made and kept,
  which are then the stock that absorbs the next shock. The semidurable reaches its 90-day limit
  with yearly replanning (at most 116.4 days) and has its plan cut. The replanning step was not
  varied.
- **Perishables: the buffer is the wrong choice.** Their band, 3 to 5 days, has little room. A glut
  held at the plan cost spoils 3.3% to 4.1% of what arrives, where the band rule spoils at most
  0.0006 of it (with ε 0.2; nothing with ε 0.5). And because the buffer's cuts are small, its stock
  stays a little above the 5-day limit most of the time, so it spoils a little even in the shortage
  scenarios (0.0011 to 0.0015 of what arrives, against at most 0.0010 with the band).
- **No back-and-forth at the safety stock.** In the shortage scenarios the blend between the two
  regimes does not make the cost flip back and forth: for goods that keep, the buffer reverses the
  cost no more often than the band. After a demand rise, with stock above the safety stock, its plan
  sometimes settles one replanning later (the 3rd against the 2nd).
- **Which signal shows a glut.** Under the buffer, once the stock is inside the band the cost stays
  at the plan cost almost all the time, so the P/P* ratio no longer
  warns of a glut. The plan learns from what people withdraw instead, which the queue policy's
  replanning already measures, and it settles as soon as under the band. A semidurable's glut
  reaches its 90-day limit and sets off the overproduction alarm; a durable's stays well inside its
  365-day limit, so for durables only the withdrawals show it. The band is the other way round: a
  glut shows in the cost and hardly in the stock.
- **Read as alternatives:** the buffer suits goods that keep (semidurables and durables) that hold
  stock inside their band: it spares consumers the swings of the cost when a shock comes and clears
  an excess by freeing labour, at the price of parked stock and, for durables, slower clearance; the
  band, or the queue policy without it, suits perishables. One of the two can be chosen for each
  product class.
- **Perishables.** Under the queue policy little spoils. After a glut its stock peaks at 4.5 days
  at ε 0.5 (5.7 with the band), below the 6 days of deliveries that a 7-day shelf life lets the
  stock hold; at ε 0.2 it reaches that ceiling and a little spoils, at most 0.0010 of the supply.
  With the queue, the 120-day lag still leaves
  at most 0.0005 of demand unserved at ε 0.2, and with the band 0.9525 of the demand at the plan cost is withdrawn after a
  plan 20% short, against 0.9576 with a 30-day lag; the rest is rationed by a higher cost, which
  peaks at 1.7180 in both.
- **Semi-annual replanning works for the queue policy.** The plan settles at the same replanning as
  with yearly replanning, the 3rd with a right elasticity estimate, so in a year and a half instead
  of three, and in the baseline runs no demand goes unmet in any case. Only an estimate three times
  too high at ε 0.2 needs the 5th replanning instead of the 3rd. The band and the buffer leave the
  same shortages with yearly and semi-annual replanning in this comparison.

## Limits

The simulated clock assumes uniform arrivals. Peak hours and unrecorded substitutions
can bias it. Demand, product classes and disruptions are synthetic. To interpret
market evidence and compare stability with availability, see the
[guide to the basket simulation](../convergence-br/GUIA.md#um-mercado-sempre-chega-ao-equilíbrio).

## How to reproduce

```bash
python -m unittest discover -s tests -t .
python scripts/run.py
```
