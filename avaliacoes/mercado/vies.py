"""Quanto depende do viés atribuído ao proponente da ferrovia?"""

import argparse
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from statistics import fmean, median

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [*HERE.parents, Path.cwd()] if (p / "prototipos/investimentos/ferrovia").is_dir())
INV = ROOT / "prototipos/investimentos"
sys.path.insert(0, str(INV))
from ferrovia.model import Case, Policy  # noqa: E402
from ferrovia.reports import History, blend, series  # noqa: E402
from ferrovia.review import evaluate  # noqa: E402

ORIGINAL = 20261212
SEEDS = tuple(range(3001, 3013))
TREATMENTS = [(pp, 0) for pp in (0, 5, 10, 15, 20, 25)] + [(25, 25)]


@lru_cache(maxsize=128)
def optimum(low, prob):
    return Policy(Case(low=low, prior=prob)).value()


def one(seed):
    events = series(n=320, seed=seed)
    reference = {}
    if seed == ORIGINAL:
        with (INV / "results/previsoes.csv").open(encoding="utf-8") as f:
            reference = {(int(r["episode"]), r["rule"]): float(r["excess"]) for r in csv.DictReader(f)}
    rows = []
    for bias, common in TREATMENTS:
        hist = History()
        triples = []
        for j, e in enumerate(events, 1):
            a, b, c = e.reports
            reports = (min(0.95, a + bias / 100), min(0.95, b + common / 100), min(0.95, c + common / 100))
            weights = hist.weights()
            field = Case(low=e.low, prior=e.true_prob)
            target = optimum(e.low, e.true_prob)

            def excess(p):
                return evaluate(Policy(Case(low=e.low, prior=p)), field) - target

            # Pesos de acerto anteriores à decisão. O fato só entra depois.
            h = excess(blend(reports, weights))
            out = (0.0, weights[1] / (weights[1] + weights[2]), weights[2] / (weights[1] + weights[2]))
            v = excess(blend(reports, out))
            if reference:
                matches = {
                    (0, 0): [("honest", h)],
                    (25, 0): [("history", h), ("independent", v)],
                    (25, 25): [("joint_bias", v)],
                }
                for rule, value in matches.get((bias, common), []):
                    if not math.isclose(value, reference[j, rule], abs_tol=1e-8, rel_tol=0):
                        raise ValueError(f"Série de origem inconsistente no episódio {j} e na regra {rule}.")
            triples.append((h, v, h - v))
            hist.resolve(reports, e.high)
        all_three, two, saved = zip(*triples)
        rows.append(
            dict(
                sample="original" if seed == ORIGINAL else "nova",
                seed=seed,
                sponsor_pp=bias,
                reviewers_pp=common,
                n=len(saved),
                history_h=fmean(all_three),
                outside_h=fmean(two),
                saved_h=fmean(saved),
                median_h=median(saved),
                wins=sum(v > 1e-8 for v in saved),
                losses=sum(v < -1e-8 for v in saved),
            )
        )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--out", type=Path, default=HERE / "resultados")
    args = cli.parse_args()
    seeds = (ORIGINAL, *SEEDS)
    if args.workers == 1:
        groups = list(map(one, seeds))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            groups = list(pool.map(one, seeds))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "vies.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(groups[0][0]), lineterminator="\n")
        writer.writeheader()
        for group in groups:
            writer.writerows(group)
    print("Viés (pontos percentuais) e diferença em horas nas 12 séries novas.")
    for i, pair in enumerate(TREATMENTS):
        x = [group[i]["saved_h"] for group in groups[1:]]
        print(
            pair,
            f"média {fmean(x):.4f}, mínimo {min(x):.4f}, máximo {max(x):.4f}, positivas {sum(a > 0 for a in x)}",
        )
