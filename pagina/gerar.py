"""Gera as páginas e os downloads do site do Cibcom em docs/. Requer Python 3.12."""

import argparse
import csv
import json
import posixpath
import re
from collections import Counter
from html import escape
from io import BytesIO, StringIO
from pathlib import Path
from statistics import fmean, median
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

import guia
import mesa

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "prototipos"
DOCS = RAIZ / "docs"
MODELO = Path(__file__).with_name("index.html.in")

# Só estes arquivos de resultados podem sair do diretório de protótipos.
# As tabelas maiores que não têm link próprio ficam apenas no caderno.
AREAS = {
    "investimentos": "painel.html trajetorias.csv previsoes.csv iniciativa.csv incentivos.csv retencao.csv revisao.csv cenarios.csv resumo.md",
    "convergence-br": "painel.html economies.csv periods.csv goods.csv pilot_paths.csv pilot.csv",
    "equilibrium-cost": "runs.csv",
    "plan-br": "economies.csv",
    "closure-br": "closure.csv",
    "labval-gpu": "measurements.txt tables.md",
}
CADERNO = {
    "investimentos": "",
    "convergence-br": "summary.md",
    "equilibrium-cost": "classes.csv proposed_sensitivity.csv summary.md charts/fast-loop-light.svg charts/fast-loop-dark.svg charts/slow-loop-light.svg charts/slow-loop-dark.svg charts/shortage-light.svg charts/shortage-dark.svg",
    "plan-br": "goods_detail.csv summary.md charts/d-path-light.svg charts/d-path-dark.svg",
    "closure-br": "closure.md structure.md",
    "labval-gpu": "checks.txt host-prep-before.txt charts/dense-light.svg charts/dense-dark.svg charts/host-light.svg charts/host-dark.svg charts/sparse-light.svg charts/sparse-dark.svg",
}
# Esta lista também delimita a versão portátil. Nada é selecionado por varredura de docs/.
RECURSOS = (
    "assets/cibcom.svg",
    "assets/sinal.svg",
    "assets/grao.svg",
    "assets/comum.css",
    "assets/site.js",
    "assets/mesa.css",
    "assets/mesa.js",
    "assets/assembleia.css",
    "assets/votacao.js",
    "assets/assembleia.js",
    "assets/percurso.css",
    "assets/percurso.js",
    "assets/formacao.css",
    "assets/selecao.js",
    "assets/mandatos.js",
    "assets/formacao.js",
    "assets/conciliacao.css",
    "assets/conciliacao.js",
    "assets/dicas.js",
    "assets/vila.js",
    "assets/central.css",
    "assets/imprevistos.css",
    "assets/imprevistos.js",
    "assets/balanco.css",
    "assets/balanco.js",
    "assets/horizonte.js",
    "assets/ciclos.js",
    "assets/central.js",
    "assets/leitura.css",
    "assets/contabilidade.js",
    "assets/pagina.css",
    "assets/pagina.js",
    "assets/fontes/public-sans.woff2",
    "assets/fontes/public-sans-OFL.txt",
    "assets/fontes/eb-garamond.woff2",
    "assets/fontes/eb-garamond-italico.woff2",
    "assets/fontes/eb-garamond-OFL.txt",
    "assets/fontes/ibm-plex-mono.woff2",
    "assets/fontes/ibm-plex-mono-OFL.txt",
    "assets/fontes/unbounded.woff2",
    "assets/fontes/unbounded-OFL.txt",
)


def ler(area, tabela):
    with (ORIGEM / area / "results" / (tabela + ".csv")).open(
        encoding="utf8", newline=""
    ) as f:
        return list(csv.DictReader(f))


def escolher(dados, **campos):
    return [r for r in dados if all(r[k] == str(v) for k, v in campos.items())]


def um(dados, **campos):
    itens = escolher(dados, **campos)
    if len(itens) != 1:
        raise ValueError(f"Esperava uma linha em {campos}, encontrei {len(itens)}")
    return itens[0]


def numero(v, decimais=0):
    return f"{float(v):,.{decimais}f}".translate(str.maketrans(",.", ".,"))


def pct(v, casas=2):
    return numero(100 * float(v), casas) + "%"


def largura(valor, total):
    if not 0 <= valor <= total:
        raise ValueError(
            f"O gráfico de escala {total} não comporta {valor}. Reveja o eixo."
        )
    return f"{valor / total * 100:.2f}%"


def investimento(dados, texto):
    t = ler("investimentos", "trajetorias")
    t = escolher(t, case="8-65-1")
    inicial = um(t, year=1, signal=False, high=True, intervention="protect")

    def sondagem(sinal):
        def caminho(acao, alta):
            return um(t, year=2, signal=sinal, high=alta, intervention=acao)

        def custo(acao):
            return float(caminho(acao, False)["remaining_cost"])

        def saldo(acao, alta):
            return float(caminho(acao, alta)["net_saving"])

        return dict(
            esperar=custo("protect"),
            concluir=custo("line"),
            alta=saldo("line", True),
            baixa=saldo("line", False),
            esperaAlta=saldo("protect", True),
            esperaBaixa=saldo("protect", False),
        )

    linha = [sondagem(False), sondagem(True)]
    dados["linha"] = linha
    # Os dois futuros têm probabilidade inicial de 65% e 35%.
    # A sondagem acerta 80% das vezes tanto na alta como na baixa.
    for caso, acerto in zip(linha, (0.2, 0.8), strict=True):
        caso["chance"] = (0.65 * acerto) / (0.65 * acerto + 0.35 * (1 - acerto))
    for i, (opcao, outra) in enumerate([("esperar", "concluir"), ("concluir", "esperar")]):
        ganho = linha[i][outra] - linha[i][opcao]
        texto[f"economia{i}"] = numero(ganho, 2)
        texto[f"faixa{i}"] = largura(ganho, 150)
    c = linha[0]
    g = ler("investimentos", "cenarios")
    prev = ler("investimentos", "previsoes")
    disp = ler("investimentos", "incentivos")
    teste = um(ler("investimentos", "iniciativa"), low=20)
    ret = ler("investimentos", "retencao")
    texto.update(
        chanceBaixa=pct(linha[0]["chance"]),
        chanceAlta=pct(linha[1]["chance"]),
        barraEspera=largura(c["esperar"], 1000),
        barraObra=largura(c["concluir"], 1000),
        custoEspera=numero(c["esperar"], 2),
        custoObra=numero(c["concluir"], 2),
        custoExtra=numero(c["concluir"] - c["esperar"], 2),
        deuCerto=numero(c["alta"] - c["esperaAlta"], 2),
        perda=numero(-c["baixa"], 2),
        vantagem=numero(
            float(inicial["expected_no_rail"]) - float(inicial["remaining_cost"]), 2
        ),
        referencia=numero(inicial["expected_base"], 2),
        semLinha=numero(inicial["expected_no_rail"], 2),
        comLinha=numero(inicial["remaining_cost"], 2),
        cenarios=numero(len(g)),
        mudam=numero(sum(x["if_weak"] != x["if_strong"] for x in g)),
        risco=numero(
            sum(float(x["planned"]) > 1e-7 and float(x["worst"]) < -1e-7 for x in g)
        ),
        opcao=numero(sum(float(x["option"]) > 1e-7 for x in g)),
        inicio=numero(sum(x["initial"] == "start" for x in g)),
        proposta=numero(teste["option"], 2),
        ensaio=numero(teste["trial_net"], 2),
        retido=numero(um(ret, delay=1)["loss"], 2),
        fim=numero(um(ret, delay=4)["loss"], 2),
        casos=numero(len(escolher(prev, rule="independent"))),
    )
    dados["previsoes"] = {}
    for regra in ("sponsor", "equal", "history", "independent", "joint_bias", "honest"):
        resultados = escolher(prev, rule=regra)
        valor = fmean(float(p["excess"]) for p in resultados)
        texto[regra] = numero(valor, 2)
        # O mostrador subtrai os dois valores exibidos, arredondados aos centésimos.
        dados["previsoes"][regra] = round(valor, 2)
        texto["barra_" + regra] = largura(valor, 24)
    for regra in ("sponsor", "equal"):
        minimo = min(
            float(r["report"]) for r in escolher(disp, rule=regra, starts=True)
        )
        texto["inflar_" + regra] = pct(minimo, 0)


def avaliar(r, limite):
    if any(
        float(r[k]) > alvo
        for k, alvo in [
            ("late_step", 0.05),
            ("late_shop", 0.05),
            ("late_inventory", 0.01),
        ]
    ):
        return "moving"
    if float(r["late_gap"]) > limite / 100:
        return "quiet_gap"
    return "settled"


def producao(dados, texto):
    matriz = ler("convergence-br", "economies")
    piloto = ler("convergence-br", "pilot")
    inicio = um(
        ler("convergence-br", "pilot_paths"), method="proportional", gain=4, period=0
    )
    curvas = escolher(matriz, rule="curves")
    completo = escolher(curvas, section="project")
    choque = um(completo, scenario="combined")
    ajuste = {}
    for dias in (30, 90, 180):
        grid = escolher(
            curvas, section="stress" if dias == 30 else "window", window=dias
        )
        ajuste[dias] = {}
        for limite in (0.5, 1, 2):
            contagem = Counter(avaliar(x, limite) for x in grid)
            if limite == 1 and any(avaliar(x, limite) != x["status"] for x in grid):
                raise ValueError(
                    "Mudou o critério de estabilidade. Confira os dados da página."
                )
            ajuste[dias][limite] = [
                contagem[k] for k in ("settled", "moving", "quiet_gap")
            ]
    dados["ajuste"] = ajuste
    for dias, recortes in ajuste.items():
        contagem = recortes[1]
        if sum(contagem) != sum(ajuste[90][1]):
            raise ValueError("As janelas de observação têm tamanhos de amostra distintos")
        texto[f"passaram{dias}"] = numero(contagem[0])
        texto[f"faixa{dias}"] = largura(contagem[0], sum(contagem))
    # Mantemos a observação da loja igual nas duas regras de produção.
    for regra, bloco in (("curves", "stress"), ("band", "cross_stress")):
        amostra = escolher(
            matriz, section=bloco, rule=regra, shop_used="timed", elasticity_error=1
        )
        reserva = escolher(matriz, section="holdout", rule=regra, shop_used="timed")
        if len(amostra) != 45 or len(reserva) != 20:
            raise ValueError(
                "Rever o tamanho das séries usadas na comparação dos métodos."
            )
        texto["serie_" + regra] = numero(len(escolher(amostra, status="settled")))
        texto["reserva_" + regra] = numero(len(escolher(reserva, status="settled")))
    padrao = escolher(curvas, section="window", window=90, gain="0.5")
    texto["noPasso"] = numero(len(escolher(padrao, status="settled")))
    dobrados = escolher(padrao, elasticity_error=2, lag_scale=2)
    texto["semSucesso"] = numero(
        len(dobrados) - len(escolher(dobrados, status="settled"))
    )
    if len(dobrados) != 5 or len(padrao) != 45:
        raise ValueError("O recorte do passo de referência mudou.")
    pos = um(piloto, gain=4, method="proportional")
    fixo = um(piloto, gain=4, method="fixed")
    if fixo["status"] != "cycle":
        raise ValueError("Rever a descrição do passo fixo")
    texto.update(
        retiradas=pct(choque["consumed"], 3),
        saque=numero(choque["draw_days"], 3),
        dia=numero(choque["settled_day"]),
        distancia=pct(choque["end_gap"], 3),
        referenciaSemRuido=numero(len(escolher(completo, status="settled"))),
        acertos=numero(ajuste[90][1][0]),
        oscilaram=numero(ajuste[90][1][1]),
        distantes=numero(ajuste[90][1][2]),
        totalCasos=numero(sum(ajuste[90][1])),
        passos=numero(pos["settled_at"]),
        raiz=numero(pos["reference_p"], 2),
        ganhoP=numero(inicio["ep"], 1),
        ganhoQ=numero(inicio["eq"], 1),
        totalTrajetorias=numero(len(matriz)),
    )
    for shop in ("arrivals", "timed"):
        choques = escolher(curvas, section="shortage", shop_used=shop)
        for campo in ("cut_unspent", "cut_consumed"):
            texto[f"{shop}_{campo}"] = pct(median(float(r[campo]) for r in choques), 3)


def consumo(dados, texto):
    por_bem = ler("equilibrium-cost", "runs")
    loja = escolher(
        por_bem,
        variant="timed",
        g="0.2",
        lag=30,
        replan=365,
        reset=False,
        noise="0.05",
        stock_days="3.0",
    )
    anormal = um(loja, epsilon="0.2", scenario="supply_shock")
    curto = um(loja, epsilon="0.5", scenario="plan_short")
    planos = ler("plan-br", "economies")
    plano = um(
        planos,
        rule="band",
        budget_mode="plan",
        scenario="demand_shift",
        replan=365,
        elasticity_scale="1.0000",
        noise="0.0500",
    )
    if int(curto["stockout_days"]) != 0:
        raise ValueError("Rever o exemplo da loja sem ruptura.")
    texto.update(
        ensaiosLoja=numero(len(por_bem)),
        ruptura=numero(anormal["stockout_days"]),
        servido=pct(curto["served_at_pstar"]),
        planos=numero(len(planos)),
        estaveis=numero(sum(float(x["settled_share"]) == 1 for x in planos)),
        trabalho=pct(float(plano["ratio_max"]) - 1),
        expansao=pct(plano["drift_final"], 1),
        retiradaPlano=pct(float(plano["consumed_vs_2015"]) - 1, 1),
        falta=pct(max(float(x["shortfall_at_pstar"]) for x in planos), 1),
    )
    for regra in ("band", "per_class"):
        grupo = [
            float(r["reserve_year_max"])
            for r in escolher(planos, rule=regra)
            if r["budget_mode"] != "none"
        ]
        texto[regra] = pct(max(map(abs, grupo)), 2)


def distribuicao(dados, texto):
    base = ler("closure-br", "closure")
    cenarios = (
        "baseline",
        "all favourable combined",
        "all favourable, employment N/E 1.8",
        "all favourable, employment N/E 1.6",
    )
    dados["distribuicao"] = {}
    for b in (30, 50):
        fatia = escolher(base, b=f"{b / 100:.6f}", reading="net")
        dados["distribuicao"][b] = [float(um(fatia, scenario=s)["d"]) for s in cenarios]
    for indice, taxa in enumerate(dados["distribuicao"][30]):
        texto[f"fundo{indice}"] = pct(taxa, 1)
        texto[f"larguraFundo{indice}"] = largura(taxa, 1)
    centro = um(base, reading="net", scenario="baseline", b="0.300000")
    bruto = um(base, reading="gross", scenario="baseline", b="0.300000")
    texto.update(
        liquida=pct(centro["d"], 1),
        media=pct(centro["average_burden"], 1),
        mediana=pct(centro["net_burden_median"], 1),
        bruta=pct(bruto["d"], 1),
        liquida50=pct(dados["distribuicao"][50][0], 1),
    )


def escala(dados, texto):
    # As tabelas já agregam as repetições das medições cruas.
    fonte = (ORIGEM / "labval-gpu/results/tables.md").read_text("utf8")
    tempos = {}
    for linha in fonte.splitlines():
        if not re.match(r"^\| \d+ \| [Hx] \|", linha):
            continue
        col = [c.strip() for c in linha.strip("|").split("|")]
        tempos.setdefault(int(col[0]), {})[col[1]] = float(col[8].replace(",", ""))
    dados["gpu"] = [[n, tempos[n]["H"], tempos[n]["x"]] for n in sorted(tempos)]
    maior = tempos[10000000]
    texto.update(
        barraH=largura(maior["H"], 6000),
        barraX=largura(maior["x"], 6000),
        horasGPU=numero(maior["H"] / 1000, 2),
        brutaGPU=numero(maior["x"] / 1000, 2),
    )


def json_seguro(dados):
    return json.dumps(
        dados, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).replace("<", "\\u003c")


def abertura_e_experimentos():
    dados = {}
    texto = {}
    for etapa in (investimento, producao, consumo, distribuicao, escala):
        etapa(dados, texto)
    pautas, planilha = mesa.montar(dados, numero)
    capa = guia.ler("index.html.in").replace("@@capitulos@@", guia.capitulos())
    caderno = re.sub(
        r"@@(\w+)@@", lambda m: escape(texto[m[1]]), guia.ler("experimentos.html.in")
    )
    return {
        "index.html": guia.pagina(
            "mesa", "Cibcom · Planejamento econômico por democracia direta",
            "Conheça a proposta do Cibcom. Veja quem decide o que produzir, como o plano usa os recursos comuns e como a produção responde ao consumo.",
            capa, estilos=("mesa",), scripts=("mesa",),
            evidencia=json_seguro(dict(mesa=pautas, linha=dados["linha"],
                                       previsoes=dados["previsoes"], gpu=dados["gpu"])),
        ),
        "experimentos.html": guia.pagina(
            "experimentos", "Experimentos · Cibcom",
            "Como escolher entre duas obras e aproveitar o conhecimento de uma oficina? Entenda o motivo, o resultado e os limites de cada experimento.",
            caderno, estilos=("pagina",), scripts=("pagina",), evidencia=json_seguro(dados),
        ),
        "dados-da-mesa.csv": planilha,
    }


def comparacao():
    """As médias e os intervalos vêm da mesma rodada e do mesmo teto de horas."""
    pasta = ORIGEM / "comparacao-br/instituicoes/dados"
    texto = {}
    planilha = StringIO(newline="")
    csv_out = csv.writer(planilha, delimiter=";", lineterminator="\n")
    csv_out.writerow([
        "Rodada", "Chave", "Bloco", "Ambientes", "Sequências", "Teto (%)", "Cesta (%)",
        "Primeiro quinto (%)", "Falta (%)", "Demais bens no primeiro quinto (p.p.)",
        "Trabalho por cesta", "Capacidade final", "Diferença (p.p.)", "Limite inferior (p.p.)",
        "Limite superior (p.p.)", "Tabela", "Contraste", "Tabela de diferenças",
    ])

    def linhas(nome):
        with (pasta / nome).open(encoding="utf8", newline="") as f:
            return [r for r in csv.DictReader(f) if r["case"] == "media" and r["limit"] == "90"]

    rodadas = (
        ("Partida", "principal", 8, 24, "medias.csv", "pares.csv",
         ("cibcom", "leilao", "firmas", "precos", "precos_piso", "hibrido")),
        ("Verba comum", "principal", 8, 24, "medias.csv", "pares.csv",
         ("base_c", "base_l", "base_f", "base_h")),
        ("Ajuste", "teste", 8, 16, "avaliacao.csv", "ganhos.csv",
         ("cibcom-ajuste", "leilao-ajuste", "firmas-ajuste")),
        ("Capacidade fixa", "curto", 8, 12, "reposicao.csv", "diferencas_reposicao.csv",
         ("cibcom-fixa", "leilao-fixa", "firmas-fixa")),
        ("Registro de pedidos", "custos", 2, 10, "medias.csv", "", ("c_base", "c_subregistro", "l_base")),
    )
    campos = ("service", "service20", "d20_60", "nonfood20", "full_cost", "capacity")
    for nome, bloco, ambientes, n, tabela, resumo, chaves in rodadas:
        medias = linhas(tabela)
        pares = linhas(resumo) if resumo else []
        referencia = um(medias, key=chaves[0], block=bloco, n=n)
        for chave in chaves:
            r = um(medias, key=chave, block=bloco, n=n)
            prefixo = chave.replace("-", "_") + "_"
            for campo in campos:
                texto[prefixo + campo] = numero(r[campo], 3 if campo in ("full_cost", "capacity") else 2)
            contraste, faixa = "", [""] * 3
            if resumo and chave != chaves[0]:
                if bloco == "curto":
                    contraste = "cibcom vs " + chave
                elif bloco == "teste":
                    contraste = "cibcom-" + chave.removesuffix("-ajuste")
                else:
                    contraste = chaves[0] + "-" + chave
                par = um(pares, comparison=contraste, metric="service", block=bloco, n=n)
                faixa = [par[k] for k in ("difference", "low", "high")]
                diferenca = float(referencia["service"]) - float(r["service"])
                if abs(float(faixa[0]) - diferenca) > 1e-8:
                    raise ValueError(f"Contraste incompatível com as médias de {nome}: {contraste}")
                for campo, valor in zip(("dif", "inf", "sup"), faixa, strict=True):
                    sinal = "+" if float(valor) > 0 else ""
                    texto[prefixo + campo] = sinal + numero(valor, 2).replace("-", "−")
            numeros = [r[k] for k in campos] + faixa
            csv_out.writerow([
                nome, chave, bloco, ambientes, n, 90, *(v.replace(".", ",") for v in numeros),
                (pasta / tabela).relative_to(RAIZ).as_posix(), contraste,
                (pasta / resumo).relative_to(RAIZ).as_posix() if contraste else "",
            ])
    corpo = re.sub(
        r"@@(\w+)@@", lambda m: escape(texto[m[1]]), guia.ler("comparacao.html.in")
    )
    return {
        "comparacao.html": guia.pagina(
            "comparacao", "Quem recebe a cesta? · Cibcom",
            "Um estudo sobre abastecimento e distribuição. Compare os efeitos das regras de produção, "
            "da renda disponível e da reposição das máquinas nas economias simuladas.",
            corpo, estilos=("pagina",),
        ),
        "dados-comparacao.csv": planilha.getvalue().encode("utf-8-sig"),
    }


def texto_lf(p):
    """Os exemplos publicados são textos. O Git no Windows pode usar CRLF."""
    return p.read_bytes().replace(b"\r\n", b"\n")


def compactar(conteudos):
    out = BytesIO()
    with ZipFile(out, "w") as z:
        for nome, corpo in sorted(conteudos.items()):
            info = ZipInfo(nome)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, corpo, compress_type=ZIP_DEFLATED, compresslevel=9)
    return out.getvalue()


def titulo_painel(texto):
    return re.sub(r"<title>.*? \| Cibcom</title>", "<title>Ajuste da produção | Cibcom</title>", texto, count=1)


def edicao_publica(nome, texto):
    """Adapta as notas ao caderno de dados e preserva os originais."""
    if nome == "Investimento e Responsabilidade.md":
        texto = re.sub(
            r"(?s)## 6\. Alcance da resposta.*?(?=O resultado é condicional)",
            "## 6. Alcance do teste\n\n", texto,
        )
    elif nome == "Replanejamento do Consumo.md":
        texto = re.sub(
            r"(?s)Num mercado, uma pergunta .*?(?=Uma safra ruim)",
            "A existência de um preço que igualaria oferta e procura deixa em aberto se os ajustes chegam até ele. O resultado depende, entre outras coisas, das regras de troca.\n\n", texto,
        )
    elif nome == "prototipos/convergence-br/GUIA.md":
        texto = re.sub(
            r"(?s)Nos \[leilões .*?(?=Se a colheita)",
            "As condições de troca podem favorecer a aproximação ou manter as oscilações.\n\n", texto,
        )
    elif nome == "prototipos/convergence-br/PILOTO.md":
        texto = re.sub(r"(?s)Reproduzimos a conta .*?(?=Há 5\.400)", "", texto)
        texto = re.sub(r"^O 1,7 citado .*?\n", "", texto, flags=re.M)
    return texto


def caderno(fontes):
    arquivos = {p.resolve().relative_to(RAIZ).as_posix(): texto_lf(p) for p in fontes}
    arquivos["LEIA-ME.md"] = texto_lf(MODELO.with_name("LEIA-ME.md"))

    # Os guias originais também apontam para o código. Dentro do caderno
    # informamos o caminho de cada referência sem criar links locais quebrados.
    def adaptar_link(m):
        titulo, href = m.groups()
        if href.startswith(("https://", "http://", "#")):
            return m[0]
        destino = unquote(href.split("#")[0])
        alvo = posixpath.normpath(posixpath.join(posixpath.dirname(nome), destino))
        if alvo in arquivos:
            return m[0]
        return f"{titulo} (no repositório, `{alvo}`)"

    for nome in arquivos:
        if nome == "prototipos/convergence-br/results/painel.html":
            arquivos[nome] = titulo_painel(arquivos[nome].decode()).encode()
        if nome.endswith(".md"):
            origem = edicao_publica(nome, arquivos[nome].decode())
            arquivos[nome] = re.sub(
                r"\[([^\]\n]*)\]\(([^)\n]+)\)", adaptar_link, origem
            ).encode()
    return compactar(arquivos)


def publicacao(saida):
    """Reúne a saída do gerador e os recursos estáticos do site."""
    return {**saida, **{p: (DOCS / p).read_bytes() for p in RECURSOS}}


def atualizado(caminho, conteudo):
    if not caminho.is_file():
        return False
    if caminho.suffix != ".zip":
        return texto_lf(caminho) == conteudo
    # A versão local do zlib pode mudar a compressão, preservando o conteúdo.
    if caminho.read_bytes() == conteudo:
        return True
    try:
        with ZipFile(caminho) as a, ZipFile(BytesIO(conteudo)) as b:
            return a.namelist() == b.namelist() and all(
                a.read(f) == b.read(f) for f in a.namelist()
            )
    except BadZipFile:
        return False


def painel(html):
    # Mantém o painel original utilizável sozinho. No site, a marca volta à página inicial.
    html, n = re.subn(
        r'<a class="(brand|logo)" href="#[^"]+">\s*<svg\b.*?</svg>\s*Cibcom</a>',
        lambda m: (
            f'<a class="{m[1]}" href="../../../index.html#simulacoes" '
            f'aria-label="Cibcom, voltar às simulações">{guia.assinatura()}</a>'
        ),
        html,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise ValueError("Faltou a marca no painel.")
    html = html.replace(
        "</title>",
        '</title>\n  <link rel="icon" type="image/svg+xml" href="../../../assets/sinal.svg">',
        1,
    )
    # Os painéis têm cabeçalho escuro e usam CSS próprio.
    html, n = re.subn(
        r"\.(?:brand|logo) svg\s*\{[^}]*\}",
        ".assinatura{display:block;width:9.25rem;height:auto}\n"
        ".assinatura .simbolo{color:#8fdfda}\n"
        ".assinatura .letreiro{fill:currentColor}",
        html,
        count=1,
    )
    if n != 1:
        raise ValueError("Faltou o estilo da marca no painel.")
    return html.replace(
        'href="resumo.md">Resumo', 'href="resumo.md" download>Resumo'
    ).encode()


def arquivos():
    saida = {**abertura_e_experimentos(), **comparacao(), **guia.paginas(), ".nojekyll": b""}
    fontes = [
        ORIGEM / "COMO-RODAR.md",
        ORIGEM / "convergence-br/PILOTO.md",
        RAIZ / "Investimento e Responsabilidade.md",
        RAIZ / "Replanejamento do Consumo.md",
    ]
    for area, publicos in AREAS.items():
        pasta = ORIGEM / area
        fontes.append(pasta / "GUIA.md")
        fontes.extend(pasta / "results" / f for f in CADERNO[area].split())
        for nome in publicos.split():
            entrada = pasta / "results" / nome
            fontes.append(entrada)
            if nome == "painel.html":
                html = entrada.read_text("utf8")
                conteudo = painel(titulo_painel(html) if area == "convergence-br" else html)
            elif area == "investimentos" and nome == "resumo.md":
                # O guia só acompanha o resumo dentro do caderno de dados.
                conteudo = texto_lf(entrada).replace(
                    b"](../GUIA.md)", b" no caderno de dados (ZIP)](../../../dados.zip)"
                )
            else:
                conteudo = texto_lf(entrada)
            saida[f"ensaios/{area}/results/{nome}"] = conteudo
    saida["dados.zip"] = caderno(fontes)
    return saida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica sem gravar")
    parser.add_argument(
        "--zip",
        type=Path,
        metavar="ARQUIVO",
        help="Exporta apenas o site público para um novo ZIP",
    )
    opt = parser.parse_args()
    mudancas = []
    saida = arquivos()
    for nome, b in saida.items():
        f = DOCS / nome
        if atualizado(f, b):
            continue
        if opt.check:
            mudancas.append(nome)
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b)
    if mudancas:
        raise SystemExit("Regenere a página. Divergências em " + ", ".join(mudancas))
    site = publicacao(saida)
    if opt.zip:
        if opt.zip.exists():
            parser.error("O arquivo ZIP de saída já existe.")
        pacote = compactar(site)
        with opt.zip.open("xb") as stream:
            stream.write(pacote)
        print(f"Página exportada para {opt.zip}.")
    print(
        f"{len(guia.GUIA)} capítulos, {len(AREAS)} experimentos, {len(saida)} arquivos gerados e {len(RECURSOS)} recursos verificados."
    )


if __name__ == "__main__":
    main()
