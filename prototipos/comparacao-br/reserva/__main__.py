"""Reproduzir e conferir o ensaio de reserva alimentar a partir de comparacao-br."""

import argparse
from pathlib import Path
import math
from . import conferir

PARTS = (*conferir.BLOCKS, "janela", "horas")


def arguments(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--etapa",
        choices=("conferir", "repetir", "tudo", "relatorio", *PARTS),
        default="conferir",
        help="Sem argumentos apenas verifica os arquivos existentes.",
    )
    p.add_argument("--out", type=Path, default=conferir.HERE, help="Destino do painel e da subpasta dados.")
    p.add_argument("--jobs", type=int, default=1, help="Número de processos em paralelo.")
    a = p.parse_args(argv)
    if a.jobs < 1:
        p.error("--jobs precisa ser positivo")
    return a


def replay(root):
    """Repetir todos os tratamentos de uma unidade por bloco, nos dois lados da revisão."""
    from .blocos import job, SEEDS, CLOCK
    from .janela import diagnose
    from .trabalho import observe

    def check(saved, actual):
        if saved.keys() != actual.keys():
            raise ValueError("Mudança de colunas")
        for k, value in actual.items():
            ok = (
                str(value) == saved[k]
                if isinstance(value, str)
                else saved[k] == ""
                if value is None
                else math.isclose(float(saved[k]), value, abs_tol=1.0e-7, rel_tol=1.0e-8)
            )
            if not ok:
                raise ValueError(f"Divergência em {k} do registro {actual}")

    for task in (
        ("principal", "supply_cut", 95, SEEDS[0]),
        ("principal", "forecast", 90, SEEDS[-1]),
        ("duracao", "grave", 95, SEEDS[0]),
        ("custos", "combined", 95, SEEDS[-1]),
        ("calendario", 179, 95, CLOCK[0]),
        ("calendario", 180, 95, CLOCK[0]),
    ):
        batch = job(task)
        tables = [(task[0], batch.scores), ("alimentos", batch.food), ("dias", batch.days)]
        if task[0] == "principal":
            tables.append(("janela", [diagnose(task)]))
            if task[2] == 95:
                scores, profiles = observe((task[1], task[-1]))
                tables.extend([("horas", scores), ("limites", profiles)])
        for name, series in tables:
            if not series:
                continue

            def index(x):
                return tuple(
                    str(x.get(k, ""))
                    for k in ("case", "seed", "cap", "rule", "fee", "start", "code", "day", "source", "month")
                )

            expected = {index(x): x for x in conferir.rows(root, name)}
            for row in series:
                check(expected[index(row)], row)
        print(task[0], task[1], len(batch.scores), "trajetórias reproduzidas")


def include_notes(root):
    """Manter os links diretos do painel em uma reprodução feita em pasta nova."""
    if root.resolve() == conferir.HERE:
        return
    for name in ("README.md", "PROTOCOLO.md", "conferir.py"):
        try:
            with (root / name).open("xb") as dest:
                dest.write((conferir.HERE / name).read_bytes())
        except FileExistsError:
            continue


def main(argv=None):
    a = arguments(argv)
    root = a.out
    if a.etapa in ("conferir", "repetir"):
        conferir.verify(root)
        hits = conferir.audit(root)
        print(f"Arquivos conferidos. Quatro critérios atendidos em {hits} de 8 cenários com teto de 95%.")
        if a.etapa == "repetir":
            replay(root)
        return
    from . import blocos, janela, painel, resultados, trabalho

    folder = root / "dados"
    for key in PARTS:
        if a.etapa in ("tudo", key):
            if key == "horas":
                trabalho.calculate(folder, a.jobs)
            elif key == "janela":
                janela.calculate(folder, a.jobs)
            else:
                blocos.calculate(folder, key, a.jobs)
    if a.etapa in ("tudo", "relatorio"):
        resultados.analyze(folder)
        trabalho.analyze(folder)
        painel.build(root, root / "painel.html")
        conferir.audit(root)
        include_notes(root)
        conferir.sign(root)
        conferir.verify(root)
        print("Painel e tabelas conferidos em", root.resolve())


if __name__ == "__main__":
    main()
