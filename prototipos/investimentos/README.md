# Staged investment and accountability

The [offline panel](results/painel.html), [summary](results/resumo.md) and [worked example in Portuguese](GUIA.md) use synthetic inputs. The experiment shares no data or dependencies with the Brazilian consumption prototype. Its fixed service requirements are annual freight and grain drying. Limited crews, steel and labour couple the two sectors. The plan can invest, wait, convert a prepared bed into a short branch, maintain operations or dismantle the railway.

## Reproduce

From this directory use Python 3.12 and the standard library. No installation, downloads or server are required.

```sh
python -B -W error -m unittest discover -s tests -t .
python -B scripts/run.py --out scratch/reproduction
```

On Windows use `py -3.12` in place of `python`. Omit `--out` to regenerate `results/`. All input assumptions are in source. The panel embeds its own data. Links to sibling experiments use the repository layout.

## Source and records

| Module | Scope |
|---|---|
| [portfolio](ferrovia/portfolio.py) | All feasible subsets of a small independent project set with integer resource columns. |
| [model](ferrovia/model.py) | Finite-horizon backward induction. State includes site, dryer and available steel. Information is initially empty, then a noisy survey, then the persistent load. Decisions are common to all futures with the same available information. Ties prefer lower current construction hours, then action code. |
| [review](ferrovia/review.py) | Replay with optional overrides and a separate evaluation distribution. The new observation is applied after the current action. Python years are zero-based. |
| [account](ferrovia/account.py) | Ledger identity, disputed readings, review prompts and the value of adding an alternative through a protected technical trial. |
| [reports](ferrovia/reports.py) | Sequential paired forecasts and an exhaustive best response over integer percentages. The hidden probability is used only for evaluation in the paired experiment. |
| [experiments](ferrovia/experiments.py) | Deterministic CSV, Markdown and HTML publication. Tests include independent path enumeration using the same physical transitions. |

The baseline uses road transport and the old dryer. `no_rail` still permits upgrading the dryer. All decision costs are discounted to year 1. Terminal value is zero. Service ends with the horizon. Figures in the chart are undiscounted. A lower cost is better.

| File | Unit of observation |
|---|---|
| [trajetorias](results/trajetorias.csv) | One year for each case, survey, realized freight and second-year intervention at the 65% prior. Group by those four fields. Only `info` enters the decision. `base_pv`, `path_pv`, `news` and savings are path totals repeated on annual rows. `decision_gap` is the cost of imposing the action relative to the best continuation at that date. |
| [cenarios](results/cenarios.csv) | One of 1,134 parameter combinations. `cost`, `without_rail` and `without_spur` are separately optimized expected costs. `risk` is the probability of a negative saving against the road and old dryer. |
| [iniciativa](results/iniciativa.csv) | One technical trial per low-load regime. The independent pre-contract trial consumes six protected hours even if unsuccessful. |
| [incentivos](results/incentivos.csv) | One possible sponsor report per decision rule. `penalty` is expected score loss in private points. `excess` is expected social work in hours. These units are never added. |
| [previsoes](results/previsoes.csv) | One of six forecast rules for the same 320 successive synthetic corridors, seed 20261212. `report_i` and `weight_i` reproduce `forecast`. `expected_cost` uses the reported prior. `realized_cost` covers the realized path. `evaluated_cost` reweights all four paths by the generating distribution. `reference_cost` uses its optimum without future revelation. |
| [revisao](results/revisao.csv) | Five illustrative reviews. A disputed receipt has missing score and outcome. Confirmed procedural breaches are external inputs following a hearing. |
| [retencao](results/retencao.csv) | One of five holding durations after the favourable survey and low demand. Steel is available the year after dismantling, possibly outside the horizon. |

The behavioural stress tests assume particular interests, signals and independent checks. They do not estimate compliance, identify unobserved counterfactual savings from real receipts or establish economy-wide performance. See the [decision protocol](../../Investimento%20e%20Responsabilidade.md).
