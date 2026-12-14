"""Decisões por lucro esperado. Execute em comparacao-br/lucro com o ambiente vizinho."""

import argparse
from pathlib import Path
from ambiente import HERE
from auditoria import audit
from experimento import calculate
from painel import render
from esforco import investigate


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--suite",
        choices=("rapido", "auditar", "principal", "trabalho", "relatorio", "tudo"),
        default="rapido",
    )
    cli.add_argument("--out", type=Path, default=HERE / "scratch")
    cli.add_argument("--jobs", type=int, default=1)
    args = cli.parse_args()
    if args.jobs < 1:
        cli.error("Informe ao menos um processo")
    root = args.out.resolve()
    data = root / "dados"
    if args.suite == "rapido":
        calculate(data, args.jobs, quick=True)
        return
    if args.suite in ("auditar", "tudo"):
        audit(data, args.jobs)
    if args.suite in ("principal", "tudo"):
        calculate(data, args.jobs)
    if args.suite in ("trabalho", "tudo"):
        investigate(data, args.jobs)
    if args.suite in ("relatorio", "tudo"):
        if not all(
            (data / (name + ".csv")).exists()
            for name in ("auditoria", "exemplo", "mercados", "firmas", "meses", "trabalho", "limites_mensais")
        ):
            cli.error("Rode auditar, principal e trabalho na mesma pasta antes de gerar o relatório")
        render(root)


if __name__ == "__main__":
    main()
