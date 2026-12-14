# How much bread would people have bought if the shelf had stayed full?

This guide explains how to estimate demand at a shop. Following a single
product lets us study the time it sells out, the delivery lag and its shelf
life. A [separate experiment](../convergence-br/README.md) chooses a basket
of 69 goods that draw on common resources.

## What the shop can observe

A bakery receives 70 loaves and sells them halfway through its trading day.
At that rate, if it stayed stocked, it would sell 140. This estimate assumes
uniform arrivals. It overstates demand when most customers shop early.
The record of actual consumption still contains only the 70 loaves taken.

The shop compares its estimate with the 70 units delivered. With a gain of
0.2, the posted cost would rise 20%. The daily cap limits the increase to
10%. Without deliveries or time in stock, the shop holds its cost and reports
the interruption. A full day in stock with no customers gives a valid
observation of zero demand.

## Simulating a stockout

In the simulation we know how much people tried to take. We can determine the
time of a stockout and round it up to one of 24 intervals. The shop uses
withdrawals and the share of the day in stock. The model keeps total demand
separate to measure estimation error.

We also try four other measurements. One shop sees all demand, including
that of customers who went home empty-handed. Another raises the cost by
the daily maximum when the good runs out. A third targets a fixed inventory.
The last uses a queue that records half of unfilled requests in the baseline.
The queue is used to test safety stocks.

| Scenario | What happens |
|---|---|
| Variations only (`noise`) | No shock, just the random variations of demand |
| Demand rise (`demand_up`) | Demand rises 20% and stays there |
| Short plan (`plan_short`) | The plan starts 20% below demand |
| Supply cut (`supply_shock`) | Deliveries fall 30% for 60 days, then return to normal |

The main grid contains 8,640 simulations of 3,650 days each. Of these,
1,728 use time in stock. A further 2,048 test assumptions about the waiting
list and 4,864 study product classes and review intervals. We run the
scenarios with and without random changes in demand, using the same random
path for each shop.

## What the cost and the quantity tell us

Consider the delivery cut with three days of initial stock, a 30-day lag,
a daily gain of 0.2, demand noise of 5% and annual forecast reviews.
Elasticity measures the response of demand to a change in posted cost.
The smaller the elasticity, the less people reduce their requests when
the product becomes more expensive.

At elasticity 0.5 the stock was sufficient. At 0.2 there were 45 stockout
days. Cost rose on 38 of them. An alert requiring two successive days of
empty shelves and increases at the daily cap did not fire. Using an experimental
level of 1.5 times plan cost instead gave 42 alarm days even though orders
were sufficient. Deliveries were interrupted.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/shortage-dark.svg">
  <img alt="Posted cost and unmet demand when deliveries fall under four shop measurements." src="results/charts/shortage-light.svg" width="900">
</picture>

**The store can fill orders at its posted cost while people take home less.**
In the scenario starting 20% short, with elasticity 0.5, there were no
stockouts. Withdrawals reached 95.82% of the amount people would have taken
at plan cost. Higher costs can ration consumption.

## What it means to settle

With fixed deliveries and stock available, near equilibrium the log cost
error is multiplied approximately by 1 − g·ε each day. The gain g controls
the speed of adjustment. The elasticity is ε. With g·ε equal to 0.5, the
cost approaches the target smoothly. At 1.5 it overshoots and returns.
At 2.5 it continues to oscillate through the end of the test.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/fast-loop-dark.svg">
  <img alt="Daily cost adjustment after demand rises." src="results/charts/fast-loop-light.svg" width="900">
</picture>

To study delivery lags, we simulate a single-good forecast. Each review uses
the average observed demand and average posted cost over the same days to
estimate demand at plan cost. Orders move halfway in logs toward that estimate.
A window without observations leaves orders unchanged. With accurate elasticity,
no noise and an order starting 20% short, the test passes from the third annual
review for all four elasticities.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/slow-loop-dark.svg">
  <img alt="Effect of underestimating and overestimating elasticity in a single-good annual forecast." src="results/charts/slow-loop-light.svg" width="900">
</picture>

The worst timing run left 4.32% of demand unmet. This experiment reset the cost
every year with ε of 0.2, gain of 0.1, an initial order 20% short, no delays and
no noise. The forecast passed the stability test from the fifth review. Cibcom
retains the posted cost between reviews. The example shows why we also measure
the share of demand served.

## Stocks and shelf life

The waiting list is called `proposed` in the files. Inventory below the safety
target puts upward pressure on cost. We test two ways of handling surplus
stock. With a **band**, inventory between the safety level and limit has no
direct effect on cost. A discount helps clear excess stocks. With a **buffer**,
inventory inside the band absorbs the shock. The next order is reduced to
clear any excess over the limit, by at most half the order.

| Class | Shelf life | Safety stock | Limit | Time to produce more |
|---|---|---|---|---|
| perishable | 7 days | 3 days | 5 days | 30 days |
| slow-to-replace perishable (like a harvest) | 7 days | 3 days | 5 days | 120 days |
| semidurable | none | 7 days | 90 days | 30 days |
| durable | none | 7 days | 365 days | 90 days |

The classes and lags are illustrative. In the queue experiment, a single
three-day overproduction alarm flags even the normal seven-day safety stock
of a durable. A very high limit can miss excess output if the cost has already
fallen enough to clear it.

### How surplus stock is absorbed

These examples compare the band and the buffer with annual reviews,
opening stock at the safety level and ε of 0.5 unless otherwise specified.

- **An inherited stock is cleared slowly, but through the cost.** With the band, a durable that
  starts with 730 days of stock comes within 5% of its 365-day limit after 828 days (ε = 0.5): the
  excess falls by about two thirds every 280 days. It goes because people take more at a lower cost,
  down to 0.2005 of the plan cost at first; the plan stays the size of demand, so production is not
  cut. Without the band the stock comes within 5% of the limit in 76 days and goes on down to the
  7-day safety stock, with the cost at 0.0108. A smaller discount would clear it more slowly.
- **The buffer clears the same stock by producing less, at the plan cost.** The durable that starts
  with 730 days keeps its cost at the plan cost (1.0000), has its production cut to half (lowest
  plan 0.5000) and, over the 10 years, produces 0.8877 of the demand at the plan cost, while the
  band keeps producing and hands the extra goods to people at a lower cost (down to 0.2005 of the
  plan cost with ε = 0.5, and 0.0212 with ε = 0.2). For the durable it is slower: it comes within 5%
  of the limit after 1,148 days with yearly replanning (965 with semi-annual), against 828 with the
  band; and, because the cut takes 90 days to reach deliveries, the stock goes on down to 320 days,
  below the limit but far from the safety stock. For the semidurable it is faster: 741 days (384
  with semi-annual replanning) against 821 with the band, with its plan down to 0.7534 of demand.
- **With the buffer, a stock inside the band absorbs a shock without moving the cost.** Starting
  half-way between the safety stock and the limit, the supply cut leaves the cost of a semidurable
  or a durable at the plan cost (at most 1.0000, against 2.0010 with the band and ε = 0.5, and
  4.8536 with ε = 0.2), and the durable meets the demand rise from its stock too (1.0000 against
  1.5048). Starting from the safety stock there is nothing to absorb, and the buffer's cost rises as
  much as the band's (2.0492 against 2.0223 in the supply cut, ε = 0.5). For perishables, whose band
  is narrow, the buffer's cost peaks a little higher even from inside the band (2.1523 against
  2.0770), and with ε = 0.2 it leaves a little more demand unmet in the supply cut (0.0004 against
  0.0002).
- **The price of the buffer is stock that stays, more of it the less often the plan is revised.**
  After a glut that starts at the safety stock, the cost still dips at first (to 0.7874, durable, ε
  = 0.5), because near the safety stock the buffer still follows withdrawals; then the stock takes
  the rest. The durable ends with 157.6 days of stock with yearly replanning, and about 112 with
  semi-annual replanning, inside its band, where the band rule ends with 9.1: goods made and kept,
  which are then the stock that absorbs the next shock. The semidurable reaches its 90-day limit
  with yearly replanning (at most 116.4 days) and has its plan cut. The replanning step was not
  varied.
- **Perishables: the buffer is the wrong choice.** Their band, 3 to 5 days, has little room. A glut
  held at the plan cost spoils 3.3% to 4.1% of what arrives, where the band rule spoils at most
  0.0006 of it (with ε = 0.2; nothing with ε = 0.5). And because the buffer's cuts are small, its
  stock stays a little above the 5-day limit most of the time, so it spoils a little even in the
  shortage scenarios (0.0011 to 0.0015 of what arrives, against at most 0.0010 with the band).
- **No back-and-forth at the safety stock.** In the shortage scenarios the blend between the two
  regimes does not make the cost flip back and forth: for goods that keep, the buffer reverses the
  cost no more often than the band. After a demand rise, with stock above the safety stock, its plan
  sometimes settles one replanning later (the 3rd against the 2nd).

With the buffer the cost can stay near plan cost through a glut. A semidurable
can reach its 90-day limit and trigger an overproduction alert while a durable
is still below its 365-day limit. Check the volume withdrawn and stock on hand too.

## Checking the results

[The tables](results/summary.md) separate shortages, withdrawals, alerts,
adjustment time, waste and production. See the [technical definitions](README.md),
[results](RESULTS.md) and [setup instructions](../HOW-TO-RUN.md).
From this prototype's directory run

```bash
python -m unittest discover -s tests -t .
python scripts/run.py
```
