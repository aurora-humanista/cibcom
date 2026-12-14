# A plain-language guide: Cibcom's closure on Brazil's 2015 data

*Versão em português: [GUIA.md](GUIA.md).*

**Cibcom** is a proposal for a planned economy without money, described in the documents
of this repository (in Portuguese): the population votes on what to produce, a computer system works
out how, and people receive vouchers for the hours they work. Each **prototype** in `prototipos/` is
a small program that tests one claim of those documents with numbers.

This guide explains, without assuming any training in economics, what the closure-br prototype
computes, where its data comes from, what each letter means and how to read the results. The
technical version, with every formula, is in [README.md](README.md), and the full numbers are in
[RESULTS.md](RESULTS.md) and the `results/` folder.

A few formulas appear in grey boxes, for readers who want to check them. The text in words next to
them is enough to follow.

## 1. The question

In Cibcom, people who work receive **labour vouchers** (VT, from the Portuguese *vales-trabalho*):
one voucher per hour worked. Vouchers are used to take goods and are destroyed when used. Since one
hour is worth one voucher, income, vouchers and hours are the same measure: "a fraction of income"
and "a fraction of hours" mean the same thing.

Part of the hours worked never becomes vouchers in the worker's pocket: this is the **social
deduction rate**, the letter **d**. If d = 0.40, out of every 10 hours worked, 4 go to a common fund
and 6 become vouchers the person spends as they like.

The common fund pays for what belongs to everyone:

- **investment**: machines, buildings, roads, and the replacement of what wears out;
- the **Mínimos**: the floor everyone receives free of charge (health, education, basic food,
  housing and more);
- **administration** and collective services;
- a **reserve fund** for the unexpected;
- and the **social basic income**, the letter **B**: an amount of vouchers every citizen receives,
  whether they work or not.

[Parametros.md](../../Parametros.md) proposes reference values for two of these quantities. B would
be 30% to 50% of the median income of the people who work; that fraction is the letter **b**
(b = 0.3 to 0.5). And d would be between 35% and 50%.

The prototype asks: **with the Brazilian economy as it was in 2015, do these two ranges fit
together?** Can a basic income of that size be paid, plus investment, the Mínimos, administration
and the reserve, while withholding at most half of the hours?

The calculation is called the **closure** because it is the one that has to close: what the common
fund pays out must equal what goes into it. It is in section 5 of [Algoritmos.md](../../Algoritmos.md)
and section 6 of [Planos de Produção](../../Planos%20de%20Producao.md).

**Why it matters.** The project's [Programa de Verificação](../../Programa%20de%20Verificacao.md)
(verification programme) lists **refutation criteria**: results that, if they show up, prove part of
the proposal wrong. Criterion 1 says the design of distribution (the deduction d and the basic
income B) fails if the closure only balances with a d the population would not accept, or with a B
below any decent floor. Criterion 5 says the Mínimos are incompatible with today's economy if they do
not fit in the resulting d without cutting individual consumption too far. The prototype is a first
test of these two criteria with real data.

## 2. A picture to start with

Think of a large family in which only some of the members work outside the home. Those who work put
part of their pay into a shared kitty. The kitty pays the household's expenses (fixing the roof, the
electricity bill) and an equal allowance to every member: the children, the grandparents, and the
workers too.

Two things decide how much of each wage goes into the kitty: the size of the household expenses, and
the size of the allowance multiplied by the number of people each worker supports. The prototype
does this calculation for the whole of Brazil. The household expenses are investment, the Mínimos,
administration and the reserve. The allowance is B. And in 2015 there were **2.235 residents for
every employed person**.

## 3. The data

Everything comes from public IBGE sources (Brazil's national statistics office), and
`scripts/fetch.py` downloads the files by itself.

| Source | What it says | What it is used for here |
|---|---|---|
| 2015 input-output matrix (MIP) | Who buys from whom: how much each of 67 economic activities uses of each of 127 products, and how much of each product goes to households, government, investment and exports. It separates what is produced at home from what is imported. | Following labour from sector to sector down to what is consumed |
| 2015 supply and use tables (TRU) | How much each activity produces and how many occupations it has | Knowing how much labour each activity uses |
| 2015 population estimate (SIDRA, table 6579) | 204,450,049 residents | The number of people who receive B (the letter **N**) |
| 2015 PNAD Contínua labour survey (SIDRA, table 4093) | 91,479,000 employed persons, average of the four quarters | The number of people who work (the letter **E**) |

**The unit of labour is the occupation-year:** one occupation for one year. IBGE counts occupations,
not hours, and the prototype uses that count. Someone with two jobs counts twice, which is why the
occupations (101,945,076) outnumber the employed persons (91,479,000). Counting occupations is the
same as counting hours only if every activity has the same working hours per occupation, which is
one of the limitations (section 7).

Money appears only to read the matrix: values in millions of 2015 reais. In the final result
everything is labour, and every important quantity is a fraction of all labour.

## 4. Step by step

### Step 1. How much labour each activity uses directly

For each of the 67 activities, the program divides occupations by output. The result is the
**labour coefficient** (the letter **l**): how many occupation-years the activity uses to produce
one million reais. An activity with 1,000 occupations producing R$ 100 million uses 10
occupation-years per million.

### Step 2. Embodied labour, direct and indirect

A loaf of bread does not contain only the baker's work. It contains the work of the farmer who grew
the wheat, the mill, the driver who carried the flour, the power plant that ran the oven, the work
inside each of their machines, and so on.

The input-output matrix says how much each activity buys from the others to produce one real (that
table is the letter **A**). Following the chain backwards, stage by stage, and adding up the labour
of every stage gives the **embodied labour** (the letter **H**): all the labour, direct and
indirect, contained in one million reais of each activity's output. One formula adds up all the
stages at once; it is called the **Leontief inverse**. It is the same calculation as the "embodied
hours" of the project's [Glossário](../../Glossario.md).

```
H = l · (I − A)⁻¹        read as: embodied labour = labour coefficient × Leontief inverse
```

(There is no need to follow the notation; it only records the calculation described above.)

Examples of the result: domestic services embody 102.93 occupation-years per million reais,
livestock 52.66, real estate 1.43.

### Step 3. How much labour goes to each final use

Everything the economy produces in a year ends up in a **final use**:

- household consumption;
- government consumption;
- the consumption of non-profit institutions (associations, unions, churches; IBGE calls them
  ISFLSF);
- investment in fixed capital (GFCF, gross fixed capital formation: machines, buildings, works);
- changes in inventories (what was produced and stored, or what came out of storage);
- exports.

Multiplying embodied labour by what each final use buys, the program shares the 101.9 million
occupations among the uses. The parts add up to the total exactly, and this is checked. In 2015 the
labour done in the country went like this: 55.6% to household consumption, 15.9% to investment in
fixed capital, 15.1% to government consumption and 11.4% to exports.

### Step 4. Imports become export labour

In Cibcom, all trade with the outside world is run by the Corpo Executivo (the executive body that
carries out what is voted), and an imported good costs the hours of export labour needed to pay for
it ([Comércio Exterior](../../Comercio%20Exterior.md)). The program computes the letter **e**: how
much Brazil earned abroad, net, per occupation-year of export labour. In 2015 it was
**R$ 54,864**. So an import worth R$ 54,864 costs one occupation-year of export labour.

"Net" means that the exports themselves contain imported parts, and those parts are subtracted before
the division. That way no import is counted twice.

Each final use now costs its domestic labour **plus** its imports converted into export labour. The
export labour left over after paying for all the imports is the **external balance**. In 2015 it was
negative (−0.012 of all labour): imports cost more export labour than the exports supplied.

### Step 5. Cibcom's categories

The file `categories.csv` assigns each final use to a Cibcom category:

| Cibcom category | What goes into it (an approximation with 2015 data) | Share of labour |
|---|---|---|
| Individual consumption, paid in vouchers | Household consumption | 0.634 |
| Mínimos | Public health, education and social assistance, plus the consumption of non-profit institutions | 0.111 |
| Administration and collective services | The rest of government consumption | 0.076 |
| Investment | GFCF and changes in inventories | 0.192 |
| External balance | What is left over (or missing) of export labour | −0.012 |

The numbers in this table are larger than those of Step 3 (0.634 for households against 55.6%,
0.192 for investment against 15.9%) because each use now includes its imports, converted into
export labour in Step 4.

The letter **c** is the share of individual consumption, and the letter **f** is everything else
(f = 1 − c): what the common fund must pay before the basic income. From the table, c = 0.634 and
f = 0.366.

**The reserve comes out of individual consumption.** The reserve fund (4% of labour in the baseline)
is set aside afterwards: individual consumption falls to c = 0.594 and the common uses rise to
f = 0.406. It is this f = 0.406, reserve included, that enters the closure. The two still add up to
1 (0.594 + 0.406).

A variant also counts private health and education as Mínimos. The Mínimos rise to 0.168 and
individual consumption falls to 0.577, before the reserve. This only reclassifies 2015 consumption:
people consume the same services, which now come free instead of being paid in vouchers.

### Step 6. The adjustments

- **Replacement (the letter φ, "phi").** Part of investment only replaces machines and buildings
  that wore out. Section 2 of [Algoritmos.md](../../Algoritmos.md) counts that replacement inside the
  cost of the goods themselves: whoever takes a good also pays, in vouchers, for the wear of the
  machines that made it. So replacement leaves the common fund (f falls) and is paid through
  consumption (c rises). φ is the share of investment in fixed capital that is replacement. The
  baseline uses φ = 0, as if all investment stayed in the common fund; that is why it gives an f,
  and a d, higher than the true ones. Other scenarios test φ = 0.3, 0.5 and 0.7, in two ways:
  - **spread** (`spread` in the tables): replacement is divided among all final uses in proportion
    to their labour, and part of it stays in the common uses;
  - **all on individual consumption** (`limit` in the tables): all of the replacement leaves the
    common fund. This is the case that lowers d the most.

  Changes in inventories stay out of this calculation, because stocks do not wear out.
- **Reserve.** 4% of labour in the baseline; 3% and 5% in other scenarios.
- **Employment.** Some scenarios assume more people at work: 2.0, 1.8 or 1.6 residents per employed
  person instead of 2.235. That helps in two ways. Each worker supports fewer people in the basic
  income (the N/E of the next step falls). And since investment, the Mínimos and administration keep
  their 2015 size while the extra labour goes to individual consumption, the common uses become a
  smaller share of the total (f falls).

### Step 7. The closure calculation

Now the basic income comes in, and with it two notions of a "typical" income:

- the **mean income** is the income of all workers added up and divided by the number of workers;
- the **median income** is that of the worker in the middle of the line, when all are lined up by
  income.

In Cibcom incomes differ by premiums (for arduous work, for example), and the median usually sits
below the mean. The letter **μ** ("mu") is the median divided by the mean. The baseline uses μ = 1,
as if the two were equal.

**What the basic income costs.** Each of the N citizens receives B = b × (median income). Added up,
the basic income costs b × (median income) × N. The income of all workers together is E × (mean
income). Dividing one by the other, the basic income takes this share of all labour income:

```
β = b × μ × N/E          (β is the Greek letter "beta")
```

With b = 0.3, μ = 1 and N/E = 2.235, β = 0.3 × 1 × 2.235 = 0.67: the basic income alone would take
67% of all labour income.

**Why the basic income enters the deduction.** The B vouchers are spent on individual consumption,
like any others. But they are paid by the common fund: the hours withheld by the deduction become
the B vouchers. So the deduction must cover both things, the common uses (f) and the basic income
(β).

The documents' wording allows two readings of "a fraction of median income", and the prototype
computes both:

- **Gross reading:** B is a fraction of median income *before* the deduction. Then d = f + β. With
  b = 0.3: d = 0.406 + 0.670 = 1.076. A deduction above 100% is impossible, and
  [Algoritmos.md](../../Algoritmos.md) requires d to stay between 0 and 1.
- **Net reading:** B is a fraction of what the worker takes home, the income after the deduction,
  (1 − d). The basic income then costs β × (1 − d), and the equation becomes d = f + β × (1 − d).
  Solving for d: d = (f + β) / (1 + β). With b = 0.3: d = 1.076 / 1.670 = 0.644. This reading always
  gives d below 1, but it is circular: the larger d, the smaller the worker's take-home income and,
  with it, the smaller B itself.

Two expenses that d also pays are not in the 2015 data, and [Parametros.md](../../Parametros.md)
gives them no value:

- **paid labour that produces no goods**, such as paid study and **care by entitlement** (care of
  children, elderly or disabled family members, paid as a fixed number of hours per registered
  dependant). The letter **σ** ("sigma") measures this labour as a share of the labour that produces
  goods;
- the **B supplements** for age and disability (the letter **s**, as a share of the total paid in
  basic income).

The baseline sets both to zero, and other scenarios test σ of 5%, 10% and 15% and s of 10% and 20%.
They enter the full formulas in [README.md](README.md).

### Step 8. Why a high d is not the same as a high burden

The basic income comes back to everyone, workers included. So d does not measure what each person
loses. The prototype computes two measures of **net burden**:

- **Average burden:** the share of all labour that goes to common uses, net of what comes back as
  B. It is f itself, 0.406 in the baseline, whatever b is.
- **Burden of the median worker:** what they pay in deduction minus what they get back as B, as a
  share of their income before the deduction. On the net reading it is d − b × (1 − d). With
  b = 0.3: 0.644 − 0.3 × 0.356 ≈ 0.538 (the table uses unrounded values).

The median worker carries more than the average (0.538 against 0.406) because, on top of their share
of the common uses, they pay the B of those who do not work: there are 2.235 residents for every
employed person.

### Step 9. The scenarios

The program runs 24 scenarios, each with b from 0 to 0.6 and both readings. Each scenario changes
one thing from the baseline, except the combined ones. The name in brackets is the one used in the
tables.

| Scenario | What changes |
|---|---|
| Baseline (`baseline`) | Nothing: the 2015 structure as it is, φ = 0, a 4% reserve, μ = 1, N/E with employed persons |
| Median 0.9 or 1.1 of the mean (`median income 0.9 / 1.1 of mean`) | μ = 0.9 or 1.1 |
| E counted in occupations (`N/E with occupations as E`) | E counts occupations instead of persons (2.005 residents per occupation) |
| Replacement 0.3, 0.5 or 0.7, spread or all on individual consumption (`replacement … spread / limit`) | φ = 0.3, 0.5 or 0.7, each in both ways |
| Private health and education in the Mínimos (`private health and education in Mínimos`) | The variant of Step 5 |
| Reserve of 3% or 5% (`reserve 3% / 5%`) | The reserve |
| Paid labour that produces no goods, 5%, 10% or 15% (`paid non-production labour … of L`) | σ = 0.05, 0.10 or 0.15 (in the tables, L is the labour that produces goods) |
| B supplements, 10% or 20% (`B supplements …`) | s = 0.10 or 0.20 |
| All favourable assumptions (`all favourable combined`) | Everything that lowers d at once: φ = 0.7 all on individual consumption, a 3% reserve, μ = 0.9, E counted in occupations |
| More employment, N/E 2.0, 1.8 or 1.6 (`employment N/E …`) | More people at work, with the 2015 structure |
| Favourable with more employment, N/E 1.8 or 1.6 (`all favourable, employment N/E …`) | More people at work and the favourable assumptions |

## 5. Glossary of letters and terms

| Symbol or term | Name | In plain words | Baseline value |
|---|---|---|---|
| VT | Labour voucher | A right to consume: one voucher per hour worked, destroyed when used | — |
| d | Social deduction rate | Share of hours that goes to the common fund instead of becoming vouchers in the worker's pocket | Computed: 1.076 (gross) or 0.644 (net) with b = 0.3 |
| B | Social basic income | Amount of vouchers every citizen receives, working or not | b × median income |
| b | Basic-income fraction | B divided by the median income of the people who work | Tested from 0 to 0.6; reference 0.3 to 0.5 |
| N | Population | How many people receive B | 204,450,049 |
| E | Employed persons | How many people work and earn vouchers | 91,479,000 |
| N/E | Residents per employed person | How many people each worker supports in the basic income, themselves included | 2.235 |
| mean income | — | The income of all workers divided by the number of workers | — |
| median income | — | The income of the worker in the middle of the line, when all are lined up by income | — |
| μ | Median over mean | Median income divided by mean income | 1 |
| β | Weight of the basic income | Share of all labour income taken by the basic income: b × μ × N/E | 0.670 with b = 0.3 |
| occupation-year | Unit of labour | One occupation for one year | — |
| l | Labour coefficient | Occupation-years an activity uses directly per million reais of output | One value per activity |
| A | Technical coefficients matrix | How much each activity buys from the others per real of output | From the 2015 MIP |
| Leontief inverse | — | The calculation that adds up the labour of every stage of the production chain | Computed |
| H | Embodied labour | Direct plus indirect labour per million reais of output | From 1.43 to 102.93 |
| e | Export earnings per occupation-year | Reais earned abroad, net, per occupation-year of export labour | R$ 54,864 |
| c | Individual-consumption share | Share of labour that goes to what people take with vouchers | 0.634 before the reserve; 0.594 after |
| f | Common-use share | Everything that is not individual consumption | 0.366 before the reserve; 0.406 after |
| φ | Replacement | Share of investment in fixed capital that only replaces wear | 0 |
| reserve | Reserve fund | Share of labour set aside for the unexpected, taken from individual consumption | 4% |
| σ | Paid labour that produces no goods | Care by entitlement and paid study, as a share of the labour that produces goods | 0 |
| s | B supplements | Additions to B for age and disability, as a share of the total paid in basic income | 0 |
| gross / net reading | — | B as a fraction of income before or after the deduction | Both are computed |
| average burden | — | Share of all labour that goes to common uses, net of B | Equal to f |
| burden of the median worker | — | What the person with the median income pays in deduction minus what they receive as B | 0.538 with b = 0.3 (net) |

## 6. What the results say

**With 2015 employment, the two ranges do not fit together.** The table shows d on the net reading,
the one that always stays below 1. The reference range for d goes up to 0.50.

| Scenario | d with b = 0.3 | d with b = 0.5 |
|---|---|---|
| Baseline | 0.644 | 0.719 |
| The best of the one-change scenarios (replacement 0.7 all on individual consumption) | 0.562 | 0.654 |
| All favourable assumptions | 0.518 | 0.610 |
| Favourable, with 1.8 residents per employed person | 0.471 | 0.565 |
| Favourable, with 1.6 residents per employed person | 0.436 | 0.531 |

**They fit only with far more people at work and favourable assumptions at the same time.** In 2015
about 45% of the population was employed. With 1.8 residents per employed person (about 55% at work)
or 1.6 (about 62%), and the favourable assumptions, d falls below 0.50 at b = 0.3. At b = 0.5 it does
not, in any scenario.

**The gross reading breaks the closure in most cases.** In the baseline, the gross d passes 1 already
at b = 0.3 (1.076). At b = 0.3 it stays below 1 only when a large part of investment is treated as
replacement or when far more people work. At b = 0.5, only with all the favourable assumptions and
1.6 residents per employed person (0.913).

**A high d is not a burden of the same size.** The average burden is 0.406. The median worker
carries 0.538 at b = 0.3 and 0.579 at b = 0.5 (net reading).

**What this says about criterion 1.** The criterion asks whether the d required is one the
population would not accept. Acceptance was not measured, and a d of 0.5 to 0.7 may or may not be
accepted, all the more since the net burden is lower than d. So the result does not refute the
design of distribution. But it shows that the reference values of
[Parametros.md](../../Parametros.md) do not fit together, and the document has to choose among four
ways out:

- define B on net income, stating that the calculation is circular;
- lower b;
- accept a higher d;
- or state as an assumption an employment level far above 2015's.

## 7. What the prototype does not say

- **It is the 2015 economy, not a Cibcom plan.** What is consumed, how it is produced and the trade
  with the outside world are those of a capitalist economy in a recession year.
- **It counts occupations, not hours.** The activities with the most labour per real (domestic
  services, livestock) sell mostly to households. If their occupations have shorter hours than
  average, the labour going to individual consumption is overcounted, and d slightly undercounted.
  PNAD hours by activity would measure this.
- **The Mínimos are a rough approximation.** The consumption of non-profit institutions goes mostly
  to associations, unions and condominium services, which are not Mínimos.
- **There are errors in both directions.** The missing expenses (care, supplements, paid study) make
  the true d higher than the computed one. Counting all replacement as investment (φ = 0) makes the
  computed d higher than the true one. The prototype does not say which effect weighs more.
- **Criterion 5 cannot really be tested yet.** The Mínimos here are the public services that existed
  in 2015, measured in the 2015 economy itself; so they fit, by definition. A real test needs a level
  of Mínimos above today's (how much health care, how much education per person) and a check that it
  fits. So far the documents set that level only for food.

## 8. How to run it (only for readers who want to reproduce the numbers)

This section can be skipped. It needs Python 3.12 or newer and numpy. In Git Bash, inside the
prototype's folder:

```bash
python scripts/fetch.py                      # downloads the four IBGE files into data/
python -m unittest discover -s tests -t .    # runs the tests
python scripts/run.py                        # writes the tables to results/
```

The output is always the same for the same data. The tables are in `results/structure.md` (the
structure of labour), `results/closure.md` (d against b and the scenarios) and
`results/closure.csv` (every number).

If you have never used a terminal or do not have Python installed yet, the complete walkthrough,
from installation to results, is in [HOW-TO-RUN.md](../HOW-TO-RUN.md).
