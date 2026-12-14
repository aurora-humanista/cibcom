"""Run the experiments. Only --suite all writes results/ by default."""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(var, "1")

from convbr.experiments import design, evaluate, export  # noqa: E402
from convbr.scenarios import RULES, SCENARIOS, SHOPS, Spec  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--suite", choices=("project", "reference", "all", "custom", "pilot"), default="project"
    )
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path)
    group = parser.add_argument_group("options for --suite custom")
    choices = {"shop": ("auto",) + SHOPS, "scenario": SCENARIOS, "rule": RULES, "budget": ("plan", "fixed")}
    for field in fields(Spec):
        group.add_argument(
            "--" + field.name.replace("_", "-"), type=field.type, choices=choices.get(field.name)
        )
    args = parser.parse_args()
    overrides = {f.name: getattr(args, f.name) for f in fields(Spec) if getattr(args, f.name) is not None}
    if overrides and args.suite != "custom":
        parser.error("Use --suite custom when supplying model parameters")
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.suite == "custom":
        try:
            cases = [("custom", Spec(**overrides))]
        except ValueError as e:
            parser.error(str(e))
    else:
        cases = [case for case in design() if args.suite in ("all", case[0])]
    dest = args.out or (ROOT / "results" if args.suite == "all" else ROOT / "scratch" / args.suite)
    results = []
    if cases:

        def collect(rows):
            for i, row in enumerate(rows, 1):
                results.append(row)
                if i % 25 == 0 or i == len(cases):
                    print(f"{i}/{len(cases)} economies", flush=True)

        if args.jobs == 1:
            collect(map(evaluate, cases))
        else:
            with ProcessPoolExecutor(max_workers=args.jobs) as pool:
                collect(pool.map(evaluate, cases, chunksize=2))
    export(dest, results)
    if args.suite == "all":
        from convbr.report import write_report

        write_report(dest)
    if args.suite == "custom":
        m = results[0].summary
        print(f"{m['status']}  final gap {m['end_gap']:.3%}  consumption {m['consumed']:.3%}")
    print(f"Wrote {dest.resolve()}")


if __name__ == "__main__":
    main()
