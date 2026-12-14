# What changes when goods share a budget?

If households spend more vouchers on food, they have less left for clothing and
furniture. This experiment asks how that link affects the plan and the deduction
d, the share of labour income that finances common uses and basic income.

## 1. The question

Can every good reach its projected demand at plan cost while the basket as a
whole requires too much work? This model measures the labour required by each
basket. For the joint decision under binding limits, see
[convergence-br](../convergence-br/README.md).

## 2. What is simulated

- **The goods.** The 69 consumer goods that can be stored (food, clothing, fuels, appliances, cars,
  furniture...), from IBGE's 2015 input-output table. Each one carries its share of the trade margin
  (wholesale and retail: in Cibcom, distribution is part of delivering a good) and the imports it needs.
- **What stays still.** Services (domestic work, eating out, private health and education, transport...)
  are 44% of the labour in what households consume and cannot be stored; they stay at their 2015 level,
  and so do energy, water, investment, public services and the external balance.
- **The vouchers.** Households spend a voucher budget on the 69 goods. What they spend on one good is
  not available for the others: that is how the goods affect each other.
- **The plan.** Every day each good's cost is adjusted; once a year (or every six months) each good's
  plan is revised. With each new plan, the input-output table gives how much each of the 67 sectors
  must produce and how many workers that takes, and the closure gives d.
- **Ten years, day by day**, for 288 combinations of inventory policies, budgets and scenarios.

## 3. Handling stock and closing the accounts

We compare two inventory policies from [equilibrium-cost](../equilibrium-cost/GUIDE.md).
Both use a waiting list which records half of unmet demand.

- **Stock band.** When stocks exceed a limit, the shop asks for fewer vouchers to
  help clear the surplus.
- **By product class.** Perishables use the band. For longer-lived goods,
  production falls temporarily while households draw down existing stocks.

We test two ways of setting the budget in the [closure](../closure-br/GUIDE.md).

- **With computed d**, vouchers follow the plan's value and d changes with the plan.
- **With fixed d**, the budget stays at its 2015 value and the proposed quantities
  are scaled to fit it.

A third experiment considers each good independently without a shared budget.

## 4. The scenarios

- **Noise only:** demand wobbles 5% a day, nothing else.
- **A shift in demand:** people want 20% less of the perishables and 20% more of the durables.
- **A supply cut:** meat and dairy deliveries fall 30% for 60 days.
- **A wrong plan:** half the goods start planned 20% short, half 20% long.

The product classes and how strongly demand reacts to the cost (the elasticities) are illustrative
values in a table, `goods.csv`, also run with every elasticity halved and doubled.

## 5. What the results say

**A plan can settle and still require too much work.** In the demand shift,
with the stock band, computed d, annual reviews, the table's elasticities and
5% noise, the final plan's value is 6.5% above 2015. Average consumption is
4.9% higher. The plan requires up to 2.24% more labour. The final deduction is
0.6396. With fixed d the total is constrained by construction.

**What people take home matters too.** In the 288 simulations every good passed
this prototype's stability test. Even when the shop serves the orders at the
posted cost, people might have taken more at plan cost. The shortfall against
that reference reached 2.7%.

**Voucher balances and physical stocks measure different things.** In runs with
a budget the largest absolute annual difference between spending and the plan
value of withdrawals, divided by 2015 occupations, was 0.42% with the stock
band and 2.2% by product class. Measuring a physical draw requires inventory data.

The chart follows d when initial orders alternate between 20% above and 20% below
the reference.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/d-path-dark.svg">
  <img alt="The deduction stays close to its 2015 value under both inventory policies." src="results/charts/d-path-light.svg" width="900">
</picture>

## 6. What the prototype does not say

- **It is one year's structure,** 2015, a recession year in a capitalist economy.
- **Demand is invented,** with illustrative elasticities; the classes are illustrative too.
- **Labour requirements are measured after the basket is chosen.** All sectors
  remain in operation, with no input rationing or substitution between goods.
- **Stability has a specific meaning here.** It measures how closely each quantity
  approaches its reference. The joint model also checks feasibility and whether
  the bids would support a better allocation.

## 7. How to run it (only for readers who want to reproduce the numbers)

It needs closure-br's data. From the `prototipos` folder:

```bash
cd closure-br && python scripts/fetch.py && cd ../plan-br
python -m unittest discover -s tests -t .   # runs the tests (about half a minute)
python scripts/run.py                       # runs the 288 economies
```

The tables are in `results/summary.md`.

See the [technical definitions](README.md), [results](RESULTS.md) or
[installation instructions](../HOW-TO-RUN.md).
