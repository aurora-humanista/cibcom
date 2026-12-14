# closure-br

A prototype that tests Cibcom's closure equation on Brazil's official 2015 input-output data:
item 1.2 of the [Programa de Verificação](../../Programa%20de%20Verificacao.md), and its refutation
criteria 1 ("the closure only balances with a d the population would not accept, or with B below
any decent floor") and, by approximation, 5 ("the Mínimos do not fit in the resulting d without
sacrificing individual consumption to unacceptable levels").

It computes the labour embodied in every sector, the share of all labour that goes to each final
use, and the deduction d of [Algoritmos](../../Algoritmos.md) §5 against b (B = b × median income),
next to the net burden, for every reading of the definitions the documents leave open.

The results are in [RESULTS.md](RESULTS.md) (tables in `results/`).
A step-by-step guide for readers without a background in economics, with every variable
explained: [GUIDE.md](GUIDE.md) (English) and [GUIA.md](GUIA.md) (Português).
Setting up a computer from scratch to run the prototypes, step by step:
[HOW-TO-RUN.md](../HOW-TO-RUN.md) (English) and [COMO-RODAR.md](../COMO-RODAR.md) (Português).

## Data

`python scripts/fetch.py` downloads four public files into `data/` (git-ignored). Each download is
checked (a spreadsheet for the MIP and the TRU, a SIDRA table with values for the two series) and
written under a temporary name first, so an error page or an interrupted run never leaves a file that
looks downloaded:

| File | Source |
|---|---|
| `mip2015_67.ods` | IBGE, Matriz de Insumo-Produto 2015, 67 activities × 127 products (Contas Nacionais n. 62): `https://ftp.ibge.gov.br/Contas_Nacionais/Matriz_de_Insumo_Produto/2015/Matriz_de_Insumo_Produto_2015_Nivel_67.ods` |
| `tru68_2015.ods` | IBGE, Tabelas de Recursos e Usos, 68 activities, 2015 edition (the base of the 2015 MIP), member `68_tab2_2015.ods` of `https://ftp.ibge.gov.br/Contas_Nacionais/Sistema_de_Contas_Nacionais/2015/tabelas_ods/tabelas_de_recursos_e_usos/nivel_68_2010_2015_ods.zip` |
| `sidra_population_2015.json` | SIDRA table 6579, estimated resident population, 2015 |
| `sidra_employed_2015.json` | SIDRA table 4093 (PNAD Contínua), employed persons aged 14+, the four quarters of 2015 |

From the MIP: sheets 03 and 04 (domestic and imported supply and demand at basic prices), 11 (Bn),
12 (Bm), 13 (D, market shares), 14 (A = D·Bn) and 15 (Leontief, used only to check the reading).
From the TRU, sheet `VA`: output ("Valor da produção") and occupations ("Fator trabalho
(ocupações)") per activity; the TRU's activities 4500 and 4680 add up to the MIP's 4580.

## Requirements and usage (Git Bash, Windows)

Python 3.12 and numpy; nothing else. The `.ods` files are read with the standard library.

```bash
python scripts/fetch.py                      # data/ (skips files already present)
python -m unittest discover -s tests -t .    # 45 tests; the data tests skip without data/
python scripts/run.py                        # results/structure.md, closure.md, closure.csv
python scripts/run.py --hours-per-year 2000  # the same, with total labour also shown in hours
```

`run.py` exits with 1 and names the missing files if `data/` is incomplete, or the file it could not
read. Its output is deterministic.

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
| `closure/ods.py` | minimal `.ods` reader (standard library) |
| `closure/sources.py` | the four URLs and their file names in `data/` |
| `closure/ibge.py` | loaders for the MIP, the TRU and SIDRA; columns are found by header text |
| `closure/model.py` | Leontief inverse, labour coefficients, embodied labour, the labour cost of each final use |
| `closure/categories.py`, `categories.csv` | the mapping of final uses to Cibcom's categories |
| `closure/closure.py` | the closure formulas, the net burden and the replacement adjustment |
| `closure/report.py`, `scripts/run.py` | the 24 scenarios and the result tables |
| `scripts/fetch.py` | downloads the data |
| `tests/` | unit tests on small hand-made cases and on the real data |
| `tests/doccheck.py`, `tests/docs_numbers.json` | the check of the documents' numbers (below Usage) |

## Model

Labour is counted in **occupation-years** (IBGE's count of occupations; one occupation counts 1
whatever its weekly hours). Money is in R$ million of 2015 at basic prices. `--hours-per-year` only
adds total labour in hours to `structure.md`: d and every share are ratios of labour, the same in
occupation-years or in uniform hours.

- `l_j = occupations_j / output_j`; `H = l·(I − A)⁻¹` per activity; per product `H·D`.
- Domestic labour of final use k: `H·D·y_k` with `y_k` the domestic final demand (sheet 03). These
  add up to the total occupations exactly.
- Imports of k: its imported final demand (sheet 04) plus the imported inputs it pulls,
  `1ᵀ·Bm·(I − A)⁻¹·D·y_k`. They cost labour at `e`, the **net** export earnings per occupation-year
  of export labour: (domestic exports + re-exported imports − the imports the exports contain) /
  export labour. This is what [Comércio Exterior](../../Comercio%20Exterior.md) §2 implies: the
  labour embodied in exports includes the labour that pays for their imported inputs, so "export
  revenue per hour embodied in exports", `e = X / (L_X + M_X / e)`, solves to `e = (X − M_X) / L_X`.
  Every import is then paid exactly once.
- Each use other than exports costs its domestic labour plus its imports at e, and goes to a Cibcom
  category by `categories.csv`; the export labour left after paying those imports is the external
  balance. `c` = individual-consumption share, `i` = investment share, `f = 1 − c`.
- Replacement: a fraction φ of the labour in gross fixed capital formation is replacement, which
  [Algoritmos](../../Algoritmos.md) §2 puts inside A (changes in inventories are not capital that
  wears out, so they stay out of it). With `i_fixed` the share of gross fixed capital formation in
  all labour, "spread" moves it into the cost of every final use in proportion to its labour,
  `c' = c / (1 − φ·i_fixed)`; "limit" puts all of it on individual consumption,
  `c' = c + φ·i_fixed`. The reserve fund is then set aside: `c' − reserve`.
- Employment: N/E is 2015's unless a scenario sets a target N/E. Then `E_target / E_2015` times as
  many people work, the common uses (investment, Mínimos, administration, external balance) keep
  their 2015 size and the extra labour goes to individual consumption: the common share before the
  reserve is divided by that ratio, and the reserve keeps its share.
- Closure, with ΔS = 0, L the labour that produces goods, S the paid labour that produces none
  (care, study; σ = S/L), s the B supplements as a fraction of B·N, μ = median / mean income of an
  employed person, `β = b·μ·(N/E)·(1 + s)` and `g = (f + σ)/(1 + σ)`:
  - B as a fraction of median **gross** income: `d = g + β`;
  - B as a fraction of median **net** income: `d = (g + β)/(1 + β)`;
  - net burden of the median employed person: `d − b` (gross) or `d − b·(1 − d)` (net);
  - average burden: `(d·(L + S) − B·N·(1 + s)) / (L + S) = g`, the same for every b.

  The median income is taken as `μ·(L + S)/E`: the paid care and study hours are assumed to go to
  people already employed, so B grows with them. If they went to new earners and B stayed on the
  income from production alone, σ would raise d less than the tables show.

## `categories.csv`

Columns `variant,final_use,product,category`. `final_use` is one of `exports`, `government`,
`npish`, `households`, `gfcf`, `inventories`; `product` is a 5-digit MIP product code or `*` (every
other product); `category` is one of `individual`, `minimos`, `administration`, `investment`. The
`base` rows apply to every variant; another variant adds rows that override them.

## Result files

- `results/structure.md`: totals, labour by final use, the categories of each variant, the activities
  with the most and least embodied labour per R$ million.
- `results/closure.md`: the baseline table of d against b and sensitivity tables at b = 0.3 and 0.5.
- `results/closure.csv`: every scenario × b × reading, columns `scenario, variant, phi, mode,
  reserve, mu, ne_basis, sigma, supplements, employment_ne, b, reading, c, f, d, net_burden_median,
  average_burden, valid` (`employment_ne` empty = 2015 employment; `valid` = 0 ≤ d < 1). Its `c` and
  `f` are after the scenario's replacement, employment and reserve adjustments; `structure.md` shows
  each variant's `c` and `f` before them.
