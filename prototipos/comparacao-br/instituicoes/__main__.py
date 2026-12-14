"""python -m instituicoes --help, a partir de prototipos/comparacao-br."""

from argparse import ArgumentParser
from dataclasses import asdict, replace
import json
from pathlib import Path

from duelo.design import CASES, Config, world
from .config import policies
from .execucao import ROOT, measure
from .motor import run
from .conferir import verify, audit_raw
from .resultados import summarize


def options():
    parser = ArgumentParser(
        description="Informação, propriedade e técnicas no Cibcom e em mercados simulados."
    )
    parser.add_argument(
        "--etapa",
        choices=["exemplo", "conferir", "repetir", "medir", "busca", "reposicao", "analisar", "tudo"],
        default="conferir",
    )
    parser.add_argument("--out", type=Path, help="outra pasta para gerar ou conferir tabelas")
    parser.add_argument(
        "--retomar", type=Path, help="pasta opcional de lotes intermediários com assinatura do protocolo"
    )
    parser.add_argument("--jobs", type=int, default=1, help="processos para a rodada completa")
    ex = parser.add_argument_group("uma trajetória independente, somente com --etapa exemplo")
    ex.add_argument("--sistema", choices=policies(), default="cibcom")
    ex.add_argument("--cenario", choices=CASES, default="supply_cut")
    ex.add_argument("--perfil", choices=["comum", "alimentos", "pof"], default="alimentos")
    ex.add_argument("--semente", type=int, default=89103)
    ex.add_argument("--dias", type=int, default=900)
    ex.add_argument("--teto", type=int, default=90)
    ex.add_argument("--canal", dest="channel", choices=["preco", "local", "rede"])
    ex.add_argument("--atraso", dest="delay", type=int)
    ex.add_argument("--revisao", dest="review", type=int)
    ex.add_argument("--acesso", dest="access", choices=["licenca", "aberto", "segredo"])
    ex.add_argument("--exclusividade", dest="exclusivity", type=int)
    ex.add_argument("--aprendizado", dest="adoption", type=int)
    ex.add_argument(
        "--quota", dest="passive", type=float, help="participação inicial do grupo sem salário, entre 0 e 1"
    )
    ex.add_argument("--poupanca", dest="save", type=float)
    ex.add_argument("--compras-de-acoes", dest="buy", type=float)
    ex.add_argument("--parcela-igual", dest="public", type=float)
    ex.add_argument("--custo", dest="fee", type=float)
    ex.add_argument("--velocidade", dest="speed", type=float)
    ex.add_argument("--registro", dest="report", type=float)
    ex.add_argument("--pesquisa-por-retorno", dest="endogenous", action="store_true", default=None)
    return parser


def example(args):
    p = policies()[args.sistema]
    patch = {k: v for k, v in vars(args).items() if k in asdict(p) and v is not None}
    if p.coordination == "plano" and set(patch).intersection({"passive", "buy", "save"}):
        raise ValueError("No Cibcom não há ações privadas sobre as unidades de produção.")
    conf = replace(p, **patch)
    w = world(Config(case=args.cenario, seed=args.semente, horizon=args.dias))
    score = run(w, conf, args.teto, args.perfil).stats
    print(
        json.dumps(
            dict(
                sistema=args.sistema,
                cenario=args.cenario,
                semente=args.semente,
                dias=args.dias,
                teto=args.teto,
                perfil=args.perfil,
                regra=asdict(conf),
                resultado=score,
            ),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    )


def main(argv=None):
    args = options().parse_args(argv)
    if args.etapa == "exemplo":
        return example(args)
    output = (args.out or ROOT / "dados").resolve()
    if args.etapa in ("conferir", "repetir"):
        verify(output, recheck=args.etapa == "repetir")
        from .painel import validate_panel

        validate_panel(output)
        return
    if output == ROOT / "dados":
        raise ValueError("Para gerar uma nova rodada, indique outra pasta com --out.")
    if args.etapa in ("medir", "tudo"):
        measure(output, args.jobs, args.retomar)
    if args.etapa in ("busca", "tudo"):
        from .ajuste import measure_search

        measure_search(output, args.jobs)
    if args.etapa in ("reposicao", "tudo"):
        from .reposicao import measure_renew

        measure_renew(output, args.jobs)
    if args.etapa in ("analisar", "tudo"):
        audit_raw(output)
        summarize(output)
        from .painel import build

        build(output)
        verify(output)


if __name__ == "__main__":
    main()
