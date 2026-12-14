"""Exemplo fictício da Contabilidade Social Geral no capítulo sobre trabalho."""
import csv
from dataclasses import dataclass, replace
from decimal import Decimal
from io import StringIO


@dataclass(frozen=True)
class Conta:
    paes: int
    desgaste: Decimal | int
    insumos: Decimal | int  # Inclui o transporte uma única vez.
    diretas: Decimal | int

    def __post_init__(self):
        if min(self.paes, self.desgaste, self.insumos, self.diretas) < 0:
            raise ValueError("Quantidades e horas devem ser não negativas")

    @property
    def total(self):
        return self.desgaste + self.insumos + self.diretas

    @property
    def minutos(self):
        return Decimal(60) * self.total / self.paes if self.paes else None


def consolidar(contas):
    """Mesmo produto, período, etapa, qualidade e base. Inclui perdas atribuídas."""
    contas = tuple(contas)
    return Conta(sum(c.paes for c in contas), sum(c.desgaste for c in contas),
                 sum(c.insumos for c in contas), sum(c.diretas for c in contas))


PLANO = Conta(1000, 2, 18, 12)
NORTE = Conta(1000, Decimal(400) / 200,
              60 * Decimal("0.20") + 40 * Decimal("0.05") + 1 + 4, 14)
PADARIAS = {"Norte": NORTE, "Centro": Conta(1500, 3, 24, 15), "Sul": Conta(500, 1, 8, 4)}
CONJUNTO = consolidar(PADARIAS.values())

# No período seguinte, a minuta repete o observado. A proposta libera 3 h na Norte.
MINUTA = NORTE
ROTAS = {extra: replace(MINUTA, insumos=MINUTA.insumos + extra, diretas=MINUTA.diretas - 3)
         for extra in range(7)}
INICIAL = 1


def numero(n):
    return format(Decimal(n).normalize(), "f").replace(".", ",")


def minutos(conta):
    return "" if conta.minutos is None else format(conta.minutos, ".2f").replace(".", ",")


def planilha():
    arquivo = StringIO()
    tabela = csv.writer(arquivo, delimiter=";", lineterminator="\n")
    tabela.writerow(["Período", "Registro fictício", "Unidade", "Pães", "F (h)", "C com transporte (h)",
                     "L (h)", "Total (h)", "Minutos por pão", "Transporte adicional (h)",
                     "Horas poupadas ante a minuta"])

    def incluir(periodo, registro, unidade, conta, extra=""):
        saldo = "" if extra == "" else numero(MINUTA.total - conta.total)
        tabela.writerow([periodo, registro, unidade, conta.paes, numero(conta.desgaste),
                         numero(conta.insumos), numero(conta.diretas), numero(conta.total),
                         minutos(conta), extra, saldo])

    incluir("Encerrado", "Plano", "Norte", PLANO)
    for nome, conta in PADARIAS.items():
        incluir("Encerrado", "Apuração", nome, conta)
    incluir("Encerrado", "Soma das apurações", "Conjunto", CONJUNTO)
    incluir("Próximo", "Minuta", "Norte", MINUTA)
    for extra, conta in ROTAS.items():
        incluir("Próximo", "Emenda estimada", "Norte", conta, extra)
    return arquivo.getvalue().encode("utf-8-sig")


def tabela(antes, depois, colunas, legenda):
    def linha(rotulo, chave):
        a, b = numero(getattr(antes, chave)), numero(getattr(depois, chave))
        return (f'<tr><th scope="row">{rotulo}</th><td>{a} h</td>'
                f'<td data-conta="{chave}">{b} h</td></tr>')

    return f"""<table class="balanco">
<caption>{legenda}</caption>
<thead><tr><th scope="col">Parcela</th><th scope="col">{colunas[0]}</th><th scope="col">{colunas[1]}</th></tr></thead>
<tbody>
{linha("Desgaste do forno", "desgaste")}
{linha("Insumos e transporte", "insumos")}
{linha("Trabalho na padaria", "diretas")}
</tbody>
<tfoot>{linha("Total", "total")}</tfoot>
</table>"""


def apuracao():
    def unidade(nome, conta):
        quantidade = f"{conta.paes:,}".replace(",", ".")
        return (f'<tr><th scope="row">{nome}</th><td>{quantidade}</td>'
                f'<td>{numero(conta.total)} h</td><td>{minutos(conta)}</td></tr>')

    linhas = "".join(unidade(nome, conta) for nome, conta in PADARIAS.items())
    return f"""{tabela(PLANO, NORTE, ("Previsto", "Apurado"), "Padaria Norte · Mil pães no período encerrado")}
<details class="memoria">
<summary>Conferir a média das três padarias</summary>
<table class="balanco">
<caption>Mesmo pão, mesma qualidade e mesma etapa de entrega</caption>
<thead><tr><th scope="col">Padaria</th><th scope="col">Pães</th><th scope="col">Horas</th><th scope="col">Min/pão</th></tr></thead>
<tbody>{linhas}</tbody>
<tfoot>{unidade("Conjunto", CONJUNTO)}</tfoot>
</table>
<p>Somamos as horas antes de dividir pelo número de pães aceitos. A padaria do Centro produziu três vezes mais pães que a do Sul. Por isso, pesa três vezes mais na média.</p>
</details>"""


def efeito(conta):
    saldo = MINUTA.total - conta.total
    if not saldo:
        return "As duas rotas exigiriam o mesmo trabalho."
    horas = "1 hora" if abs(saldo) == 1 else f"{numero(abs(saldo))} horas"
    return f"A mudança pouparia {horas}." if saldo > 0 else f"A mudança exigiria {horas} a mais."


def descricao(extra):
    if extra == 0:
        return "A padaria libera 3 h sem aumentar o trabalho no transporte."
    return f"A padaria libera 3 h e o transporte exige {extra} h a mais."


def emenda():
    opcoes = []
    for extra, conta in ROTAS.items():
        ativo = " checked" if extra == INICIAL else ""
        opcoes.append(f'<label><input type="radio" name="frete" value="{extra}"{ativo} '
                      f'data-insumos="{numero(conta.insumos)}" data-total="{numero(conta.total)}" '
                      f'data-efeito="{efeito(conta)}" data-descricao="{descricao(extra)}"><span>{extra} h</span></label>')
    exemplo = ROTAS[INICIAL]
    return f"""<div class="rota">
<fieldset hidden>
<legend>Quantas horas a mais exige a nova rota?</legend>
<div class="trajeto">{"".join(opcoes)}</div>
<label class="prazo"><input type="checkbox"> Outra entrega fica fora do prazo</label>
</fieldset>
{tabela(MINUTA, exemplo, ("Minuta", "Emenda"), "Padaria Norte · Mil pães no próximo período")}
<div role="status" aria-atomic="true">
<strong>{efeito(exemplo)}</strong>
<span>{descricao(INICIAL)}</span>
<p hidden>A rota descumpre um prazo. É preciso rever o percurso para que o pão chegue a tempo a todos os bairros.</p>
</div>
<noscript><p>Com 3 h a mais de transporte, o total seria 35 h. Com 4 h a mais, passaria a 36 h.</p></noscript>
<a href="dados-contabilidade.csv" download>Baixar contas e cenários de transporte (CSV)</a>
</div>"""
