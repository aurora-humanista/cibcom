"""Confronto de produção dos 69 bens. Execute a partir de comparacao-br."""

import argparse
from pathlib import Path
from duelo import ROOT
from duelo.study import calculate, train_blocks, select, standard_blocks, stress_blocks, read, SEEDS


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--suite",
        choices=(
            "rapido",
            "calibrar",
            "principal",
            "stress",
            "fronteira",
            "bairros",
            "resposta",
            "calendario",
            "componentes",
            "ajustes",
            "relatorio",
            "tudo",
        ),
        default="rapido",
    )
    cli.add_argument("--jobs", type=int, default=1)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    if args.jobs < 1:
        cli.error("Use ao menos um processo")
    output = (args.out or (ROOT / "scratch" / args.suite)).resolve()
    if args.suite == "rapido":
        calculate(
            [block for block in standard_blocks(SEEDS[:1]) if block[1].case == "supply_cut"],
            args.jobs,
            output / "rapido.csv",
        )
        return
    train = output / "calibracao.csv"
    if args.suite in ("calibrar", "tudo"):
        calculate(train_blocks(), args.jobs, train)
        print("Escolhas de treino:", select(read(train)), flush=True)
    if args.suite in ("principal", "tudo"):
        if not train.is_file():
            cli.error("Execute calibrar com a mesma pasta de saída antes de principal")
        calculate(standard_blocks(tuned=select(read(train))), args.jobs, output / "trajetorias.csv")
    if args.suite in ("stress", "tudo"):
        calculate(stress_blocks(), args.jobs, output / "sensibilidade.csv")
    if args.suite in ("fronteira", "tudo"):
        from duelo.frontier import calculate_frontier

        calculate_frontier(output, args.jobs)
    if args.suite in ("bairros", "tudo"):
        from duelo.local import calculate_local

        calculate_local(output, args.jobs)
    if args.suite in ("resposta", "tudo"):
        from duelo.response import calculate_response

        calculate_response(output, args.jobs)
    if args.suite in ("calendario", "tudo"):
        from duelo.response import calculate_response

        calculate_response(output, args.jobs, calendar_test=True)
    if args.suite in ("componentes", "tudo"):
        from duelo.decompose import calculate_diagnostic

        calculate_diagnostic(output, args.jobs)
    if args.suite in ("ajustes", "tudo"):
        from duelo.adjust import calculate_adjustment

        calculate_adjustment(output, args.jobs)
    if args.suite in ("relatorio", "tudo"):
        from duelo.report import render

        render(output)


if __name__ == "__main__":
    main()
