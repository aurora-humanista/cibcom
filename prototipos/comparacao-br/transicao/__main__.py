"""Reproduzir a comparação de consumo na transição. Usar a partir de comparacao-br."""

from pathlib import Path
import argparse
import math
from . import conferir


def arguments(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--etapa",
        choices=("conferir", "repetir", "tudo", "relatorio", *conferir.BLOCKS),
        default="conferir",
        help="Sem argumentos, só confere as entregas existentes.",
    )
    p.add_argument("--jobs", type=int, default=1, help="Quantidade de processos para as simulações.")
    p.add_argument("--out", type=Path, default=conferir.HERE, help="Pasta do painel e dos dados.")
    a = p.parse_args(argv)
    if not 1 <= a.jobs <= 48:
        p.error("Escolha entre 1 e 48 processos.")
    return a


def replay(root):
    from .blocos import job

    for args in (
        ("principal", "supply_cut", 90, "comum", 88101),
        ("principal", "combined", 95, "comum", 88130),
        ("datas", "repeated", 90, "comum", 88201),
        ("resistencia", "grave", 90, "comum", 88301),
        ("preferencias", "harvest", 90, "variados", 88415),
        ("ajuste", "supply_cut", 90, "alimentos", 88501),
        ("mercados", "combined", 90, "alimentos", 88601),
    ):
        block, case, cap, profile, seed = args
        saved = [
            r
            for r in conferir.rows(root, block)
            if (r["case"], int(r["cap"]), r["profile"], int(r["seed"])) == (case, cap, profile, seed)
        ]
        fresh = job(args).rows
        for a, b in zip(saved, fresh, strict=True):
            conferir.require(a.keys() == b.keys(), "Colunas diferentes.")
            for k, v in b.items():
                same = (
                    v == a[k]
                    if isinstance(v, str)
                    else math.isclose(float(a[k]), v, rel_tol=1.0e-8, abs_tol=1.0e-7)
                )
                conferir.require(same, f"Divergência em {args}, {k}, {b['arm']}, data {b['start']}.")
        print(f"{block} · {case} · sequência {seed} · {len(fresh)} registros reproduzidos.")


def include_notes(root):
    if root.resolve() == conferir.HERE:
        return
    for name in ("README.md", "PROTOCOLO.md", "ADENDO.md", "CONTRAPROVA.md", "conferir.py"):
        origin = conferir.HERE / name
        dest = root / name
        if origin.is_file() and not dest.exists():
            with dest.open("xb") as f:
                f.write(origin.read_bytes())
    if any(
        (root / name).read_bytes() != (conferir.HERE / name).read_bytes()
        for name in ("PROTOCOLO.md", "ADENDO.md", "CONTRAPROVA.md")
    ):
        raise ValueError("Há outro protocolo na pasta de saída.")


def main(argv=None):
    a = arguments(argv)
    if a.etapa in ("conferir", "repetir"):
        conferir.check(a.out)
        if a.etapa == "repetir":
            replay(a.out)
        return
    from .blocos import run_block

    for block in conferir.BLOCKS:
        if a.etapa in ("tudo", block):
            run_block(a.out, block, a.jobs)
    if a.etapa in ("tudo", "relatorio"):
        from . import painel, resultados

        include_notes(a.out)
        resultados.analyze(a.out)
        painel.build(a.out)
        conferir.audit(a.out)
        conferir.sign(a.out)
        conferir.verify(a.out)
        print("Tabelas e painel conferidos em", a.out.resolve())


if __name__ == "__main__":
    main()
