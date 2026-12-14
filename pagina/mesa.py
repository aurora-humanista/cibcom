"""A mesa e a planilha mostram as mesmas 14 leituras, inclusive o arredondamento."""
import csv
from io import StringIO

PAUTAS = (
    dict(tema="Investimento", titulo="Vale a pena terminar a ferrovia?",
         comando="Previsão de carga", unidade="Horas poupadas",
         origem="Investimento e responsabilidade · 1.134 cenários de investimento."),
    dict(tema="Recursos escassos", titulo="Como produzir 80 peças?",
         comando="Minério disponível", unidade="Horas poupadas",
         origem="Plano de produção · Exemplo das duas técnicas de uma oficina."),
    dict(tema="Procura e estoques", titulo="Quantos pães teriam saído?",
         comando="Tempo com estoque", unidade="Pães procurados",
         origem="Procura e ruptura de estoque · Exemplo simplificado de correção por disponibilidade."),
    dict(tema="Estabilidade", titulo="A produção se estabiliza?",
         comando="Ganho ainda tolerado", unidade="Casos aprovados",
         origem="Ajuste da produção · Cesta brasileira de 69 bens, 90 dias de histórico e variação aleatória de 5% na procura."),
    dict(tema="Distribuição", titulo="A renda cabe no orçamento?",
         comando="Renda básica sobre a mediana", unidade="Dedução em %",
         origem="Renda básica e orçamento coletivo · Cenário de referência da matriz brasileira de 2015."),
    dict(tema="Responsabilidade", titulo="Quem deve prever a carga?",
         comando="Duas avaliações", unidade="Horas poupadas",
         origem="Investimento e responsabilidade · Ensaio com seis regras de previsão de carga."),
    dict(tema="Escala de cálculo", titulo="Dá tempo de fazer a conta?",
         comando="Setores da matriz", unidade="Segundos no 2º cálculo",
         origem="Tempo de cálculo · Ryzen 9 5900X e RTX 3080, matriz esparsa sintética."),
)


def montar(dados, numero):
    pautas = [dict(p, casos=[]) for p in PAUTAS]
    arquivo = StringIO(newline="")
    gravar = csv.writer(arquivo, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    gravar.writerow(("Pauta", "Tema", "Pergunta", "Condição", "Cenário", "Leitura A", "Valor A",
                     "Leitura B", "Valor B", "Indicador", "Medidor", "Cálculo", "Origem"))

    def caso(indice, opcao, leitura_a, leitura_b, valor, casas, formula, **campos):
        pauta = pautas[indice-1]
        visor = numero(valor, casas)
        pauta["casos"].append(dict(opcao=opcao, pares=[leitura_a, leitura_b], valor=valor,
                                   visor=visor, formula=formula, **campos))
        gravar.writerow((indice, pauta["tema"], pauta["titulo"], pauta["comando"], opcao, *leitura_a, *leitura_b,
                         pauta["unidade"], visor, formula, pauta["origem"]))

    def h(v):
        return numero(v, 2) + " h"

    for opcao, linha in zip(("Pouca carga", "Muita carga"), dados["linha"], strict=True):
        a, b = linha["esperar"], linha["concluir"]
        ganho = abs(b - a)
        caso(1, opcao, ("Esperar um ano", h(a)), ("Concluir agora", h(b)), ganho, 2,
             f"{h(max(a,b))} − {h(min(a,b))} = {h(ganho)}")

    # Exemplos aritméticos de uma oficina e de um ponto de retirada.
    for n in (100, 150):
        a = n - 80
        b = 80 - a
        trabalho = 9*a + 9.5*b
        caso(2, f"{n} unidades", ("Técnica A", f"{a} peças"), ("Técnica B", f"{b} peças"),
             80*9.5 - trabalho, 0, f"{a} × 9 h + {b} × 9,5 h = {trabalho:g} h",
             n=n, a=a, b=b, trabalho=trabalho)

    for opcao, fracao in (("Metade do dia", .5), ("¼ do dia", .25)):
        total = int(70/fracao)
        caso(3, opcao, ("Pães entregues", "70"), ("Procura estimada", str(total)), total, 0,
             f"70 ÷ {str(fracao).replace('.', ',')} = {total} pães", fracao=fracao)

    for limite in (1, 2):
        aprovados, oscilam, trocam = dados["ajuste"][90][limite]
        total = aprovados + oscilam + trocam
        caso(4, f"{limite}%", ("Passaram", f"{aprovados} casos"),
             ("Ficaram fora", f"{oscilam+trocam} casos"), aprovados, 0,
             f"{total} − {oscilam} − {trocam} = {aprovados} casos", oscilam=oscilam, trocam=trocam)

    for taxa in (30, 50):
        deducao = 100*dados["distribuicao"][taxa][0]
        leitura = numero(deducao, 1) + "%"
        caso(5, f"{taxa}%", ("Teto proposto", "50%"), ("Necessário", leitura), deducao, 1,
             f"{leitura} − 50% = {numero(deducao-50, 1)} pontos percentuais", taxa=taxa)

    autor = dados["previsoes"]["sponsor"]
    for opcao, regra in (("Independentes", "independent"), ("Mesmo viés", "joint_bias")):
        extra = dados["previsoes"][regra]
        caso(6, opcao, ("Só o proponente", h(autor)), ("Duas equipes", h(extra)), autor-extra, 2,
             f"{h(autor)} − {h(extra)} = {h(autor-extra)}", extra=extra)

    tempos = {n: (horas, producao) for n, horas, producao in dados["gpu"]}
    for opcao, n, casas in (("1 milhão", 1_000_000, 3), ("10 milhões", 10_000_000, 2)):
        horas, producao = tempos[n]
        caso(7, opcao, ("Trabalho incorporado", numero(horas/1000, casas) + " s"),
             ("Produção bruta", numero(producao/1000, casas) + " s"), producao/1000, casas,
             f"{numero(producao)} ms ÷ 1.000 = {numero(producao/1000, 3)} s", setores=n)
    return pautas, arquivo.getvalue().encode("utf-8-sig")
