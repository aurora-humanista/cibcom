"""Páginas de leitura. O gerador aceita somente a marcação usada nos capítulos."""
from dataclasses import dataclass
from html import escape, unescape
from pathlib import Path
import re
import unicodedata

import contabilidade
import organizacao

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
CONTEUDO = AQUI / "conteudo"


@dataclass(frozen=True)
class Capitulo:
    chave: str
    rotulo: str
    origens: tuple[str, ...]


GUIA = (
    Capitulo("como-funciona", "A proposta", ("README", "Mínimos Cibercomunistas/introducao", "Elaboracao Democratica do Plano")),
    Capitulo("democracia", "Democracia direta", ("Democracia Direta Digital", "Elaboracao Democratica do Plano", "Provas de Aptidao", "VoteSystem", "Quorum Minimo", "Parametros")),
    Capitulo("planejamento", "Plano de produção", ("Planos de Producao", "Algoritmos", "Comercio Exterior")),
    Capitulo("trabalho", "Conselhos e cooperativas", ("Cooperativas", "SACCI", "Verificacao e Incentivos", "Elaboracao Democratica do Plano", "Contabilidade Social Geral")),
    Capitulo("distribuicao", "Consumo e vales", ("Distribuicao", "tokens-valor", "Mínimos Cibercomunistas/introducao")),
    Capitulo("sacci", "Informação e ajuste", ("SACCI", "SACCI-Core", "NodeClient", "Replanejamento do Consumo")),
    Capitulo("investimentos", "Investimento e inovação", ("Investimento e Responsabilidade", "Inovacao e Entrada")),
    Capitulo("verificacao", "Verificação e privacidade", ("Governanca e Privacidade", "Programa de Verificacao", "Verificacao e Incentivos")),
)
REPO = "https://github.com/aurora-humanista/cibcom"


def ler(nome):
    return (AQUI / nome).read_text(encoding="utf8").strip()


def assinatura():
    """Insere o mesmo SVG nos cabeçalhos para que a marca siga a paleta da página."""
    return (RAIZ / "docs" / "assets" / "cibcom.svg").read_text(encoding="utf8").strip()


def identificador(texto):
    normal = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", normal.lower()).strip("-")


def pagina(ativo, titulo, descricao, corpo, *, estilos=(), scripts=(), evidencia=""):
    """Um único cabeçalho para a mesa, o guia, o glossário e o caderno de testes."""
    nav = []
    for chave, destino, rotulo in [
        ("percurso", "passo-a-passo.html", "Passo a passo"),
        ("central", "passo-a-passo.html#central", "Central"),
        ("guia", "como-funciona.html", "Como funciona"),
        ("mesa", "index.html#mesa", "Mesa"),
        ("assembleia", "assembleia.html", "Assembleia"),
        ("experimentos", "experimentos.html", "Experimentos"),
        ("glossario", "glossario.html", "Glossário"),
    ]:
        atributo = ' aria-current="page"' if ativo == chave else ""
        if ativo == "comparacao" and chave == "experimentos":
            atributo = ' aria-current="location"'
        if chave == "guia":
            rotulo = '<span class="nome-guia">Como funciona</span><span class="guia-curto">Guia</span>'
        if ativo == "percurso" and chave in ("percurso", "central"):
            destino = "#" + chave
        if ativo == "mesa" and chave == "mesa":
            destino = "#mesa"
        nav.append(f'<a href="{destino}"{atributo}>{rotulo}</a>')
    css = "\n  ".join(f'<link rel="stylesheet" href="assets/{n}.css">' for n in estilos)
    js = "\n  ".join(f'<script defer src="assets/{n}.js"></script>' for n in scripts)
    info = f'<script id="evidencia" type="application/json">{evidencia}</script>' if evidencia else ""
    base = ler("base.html.in")
    campos = {
        "ativo": ativo, "titulo": escape(titulo), "descricao": escape(descricao),
        "estilos": css, "scripts": js, "menu": "\n      ".join(nav), "conteudo": corpo,
        "assinatura": assinatura(), "evidencia": info, "repositorio": REPO,
    }
    html = re.sub(r"@@(\w+)@@", lambda m: campos[m[1]], base)
    return (re.sub(r"(?m)^[ \t]+$", "", html) + "\n").encode()


def linha(s):
    """Subconjunto explícito de Markdown sem HTML ou scripts livres."""
    def marcar(m):
        if m[1]:
            return "<strong>" + escape(m[1]) + "</strong>"
        if m[2]:
            return "<em>" + escape(m[2]) + "</em>"
        if m[3]:
            return "<code>" + escape(m[3]) + "</code>"
        href = re.sub(r"\.md(?=#|$)", ".html", m[5])
        if not (href == REPO or re.fullmatch(r"[a-z0-9/-]+\.html(#[a-z0-9-]+)?", href)):
            raise ValueError(f"Destino não previsto no guia: {href}")
        return f'<a href="{escape(href)}">{escape(m[4])}</a>'

    out, anterior = [], 0
    padrao = r"\*\*(.+?)\*\*|\*([^*\n]+)\*|\x60([^\x60]+)\x60|\[([^\]]+)\]\(([^)]+)\)"
    for m in re.finditer(padrao, s):
        out.extend([escape(s[anterior:m.start()]), marcar(m)])
        anterior = m.end()
    return "".join(out) + escape(s[anterior:])


def votos(bloco):
    nome = "Preferências de 100 votantes"
    linhas = [[c.strip() for c in texto.strip().strip("|").split("|")] for texto in bloco.splitlines()]
    topo, separador, *itens = linhas
    if not itens or any(len(celulas) != len(topo) for celulas in linhas) or not all(re.fullmatch(r":?-+:?", c) for c in separador):
        raise ValueError(f"Tabela inválida em {nome}")
    titulos = "".join(f'<th scope="col">{linha(c)}</th>' for c in topo)
    corpo = "".join(
        '<tr><th scope="row">' + linha(row[0]) + "</th>"
        + "".join(f"<td>{linha(c)}</td>" for c in row[1:]) + "</tr>" for row in itens
    )
    tabela = f'<table class="apurar"><caption>{escape(nome)}</caption><thead><tr>{titulos}</tr></thead><tbody>{corpo}</tbody></table>'

    # As barras são calculadas das cédulas do capítulo, incluindo as
    # preferências de quem não escolheu nenhuma das duas opções em primeiro.
    if sum(int(item[0]) for item in itens) != 100 or any(sorted(item[1:]) != list("ABC") for item in itens):
        raise ValueError("Confira as preferências e a contagem das cédulas no exemplo")
    barras = []
    for rival in ("A", "C"):
        n = sum(int(item[0]) for item in itens if item.index("B") < item.index(rival))
        barras.append(
            f'<div><span style="width:{n}%">B · {n}</span>'
            f'<span style="width:{100-n}%">{rival} · {100-n}</span></div>'
        )
    return (tabela + '<figure class="apuracao"><figcaption>Votos na comparação entre dois planos</figcaption>'
            + "".join(barras) + '</figure>')


def prazos():
    fonte = (RAIZ / "Planos de Producao.md").read_text("utf8")
    trechos = re.findall(r"^\| (.+? prazo) \((.*?)\) \| (.*?) \| (.*?) \|$", fonte, re.M)
    if len(trechos) != 3:
        raise ValueError("Confira os três horizontes em Planos de Producao.md")
    saida = []
    for nome, prazo, objeto, voto in reversed(trechos):
        conteudo = objeto.split(": ", 1)[-1]
        saida.append(f'<li><b>{escape(prazo.replace(", referência", ""))}</b>'
                     f'<strong>{escape(nome)}</strong><span>{escape(conteudo[0].upper() + conteudo[1:])}.</span>'
                     f'<small>Votação · {escape(voto[0].lower() + voto[1:])}</small></li>')
    return '<ol class="prazos" aria-label="Horizontes de planejamento">' + "".join(saida) + "</ol>"


def sumario(atual):
    links = []
    for i, c in enumerate(GUIA, 1):
        estado = ' aria-current="page"' if c.chave == atual else ""
        links.append(f'<li><a href="{c.chave}.html"{estado}><span>{i:02d}</span>{c.rotulo}</a></li>')
    return '<nav class="indice-guia" aria-label="Capítulos do guia"><details open><summary>Capítulos do guia</summary><ol>' + "".join(links) + "</ol></details></nav>"


def capitulo(pos, c):
    for origem in c.origens:
        if not (RAIZ / (origem + ".md")).is_file():
            raise ValueError(f"Confira a origem do capítulo {c.chave}: {origem}")
    conteudo = ler("conteudo/" + c.chave + ".md")
    titulo, abertura, *blocos = re.split(r"\n\s*\n", conteudo)
    if not titulo.startswith("# "):
        raise ValueError(f"O capítulo {c.chave} precisa de título")
    titulo = titulo[2:]
    html = [f'<p class="ordem">{pos+1:02d} de {len(GUIA):02d} &nbsp; / &nbsp; {escape(c.rotulo)}</p>',
            f"<h1>{escape(titulo)}</h1>", f'<p class="resumo">{linha(abertura)}</p>']
    if pos == 0:
        html.append(ler("fluxo.html.in"))
    secao = ""
    exemplos = {
        ("democracia", "quem-participa-da-decisao"): lambda: ler("esferas.html.in"),
        ("planejamento", "decisoes-em-diferentes-prazos"): prazos,
        ("trabalho", "contabilidade-social-geral"): contabilidade.apuracao,
        ("trabalho", "como-emendar-o-plano"): contabilidade.emenda,
    }
    for bloco in blocos:
        if bloco.startswith("## "):
            secao = identificador(bloco[3:])
            html.append(f'<h2 id="{secao}">{linha(bloco[3:])}</h2>')
        elif bloco.startswith("> "):
            html.append(f'<p class="exemplo">{linha(bloco[2:])}</p>')
        elif bloco.startswith("|"):
            html.append(votos(bloco))
        else:
            html.append(f'<p>{linha(" ".join(bloco.splitlines()))}</p>')
        exemplo = exemplos.get((c.chave, secao))
        if exemplo and not bloco.startswith("#"):
            html.append(exemplo())
            secao = ""
    ant = GUIA[pos-1] if pos else None
    prox = GUIA[pos+1] if pos+1 < len(GUIA) else None
    volta = (ant.chave, ant.rotulo) if ant else ("index", "Início")
    segue = (prox.chave, prox.rotulo) if prox else ("experimentos", "Experimentos")
    html.append(f'<nav class="avanco" aria-label="Percorrer o guia"><a href="{volta[0]}.html">← {volta[1]}</a><a href="{segue[0]}.html">{segue[1]} →</a></nav>')
    corpo = f'<div class="livro largura">{sumario(c.chave)}<article class="capitulo" id="leitura">' + "\n".join(html) + "</article></div>"
    descricao = unescape(re.sub(r"<[^>]+>", "", linha(abertura)))
    scripts = ("contabilidade",) if c.chave == "trabalho" else ()
    return pagina("guia", titulo + " · Cibcom", descricao, corpo, estilos=("leitura",), scripts=scripts)



def capitulos():
    itens = []
    for i, cap in enumerate(GUIA, 1):
        pergunta = ler(f"conteudo/{cap.chave}.md").splitlines()[0].removeprefix("# ")
        itens.append(f'<li><a href="{cap.chave}.html"><span>{i:02d}</span>'
                     f'<b>{escape(pergunta)}</b></a></li>')
    return '<ol class="capitulos">' + "\n".join(itens) + "</ol>"


def definicoes(caminho):
    texto = caminho.read_text("utf8")
    pares = re.findall(r"^\*\*(.+?)\*\*\s+(?:—\s+)?(.+)$", texto, re.M)
    if not pares or len(dict(pares)) != len(pares):
        raise ValueError(f"Confira os verbetes em {caminho}")
    return dict(pares)


def glossario():
    # O glossário geral determina a lista. A edição para leitores substitui
    # apenas as definições que precisam de explicação adicional ou exemplos.
    termos = definicoes(RAIZ / "Glossario.md")
    revisados = definicoes(CONTEUDO / "glossario.md")
    if extras := revisados.keys() - termos.keys():
        raise ValueError(f"Termos ausentes do glossário original: {sorted(extras)}")
    termos.update(revisados)
    grupos = {}
    for nome in sorted(termos, key=identificador):
        chave = identificador(nome.split(" (")[0])
        texto = termos[nome]
        grupos.setdefault(chave[0], []).append(
            f'<div id="{chave}" class="verbete"><dt>{escape(nome)}</dt>'
            f'<dd>{linha(texto[0].upper() + texto[1:])}</dd></div>'
        )
    descricao = "Consulte os termos que o Cibcom usa para descrever a votação, o trabalho, a distribuição e a revisão do plano."
    letras = " ".join(f'<a href="#letra-{k}">{k.upper()}</a>' for k in grupos)
    lista = "\n".join(
        f'<section class="grupo" aria-labelledby="letra-{k}"><h2 id="letra-{k}">{k.upper()}</h2>'
        f'<dl>{"".join(itens)}</dl></section>' for k, itens in grupos.items()
    )
    corpo = f"""<div class="largura dicionario">
    <header>
      <h1>Glossário</h1>
      <p>{descricao}</p>
      <div class="busca" role="search">
        <label for="buscar">Buscar por termo ou definição</label>
        <input id="buscar" type="search" placeholder="Ex. quórum, vale, SACCI" autocomplete="off" aria-controls="definicoes">
        <div><span id="encontrados" role="status">{len(termos)} verbetes</span>
          <button hidden type="button" id="apagar">Limpar busca</button></div>
      </div>
      <nav class="letras" aria-label="Ir à letra">{letras}</nav>
    </header>
    <div id="definicoes">{lista}</div>
    </div>"""
    return pagina("glossario", "Glossário · Cibcom", descricao, corpo, estilos=("leitura",))


def assembleia():
    corpo = ler("assembleia.html.in").replace("@@moinho@@", ler("moinho.html.in"))
    corpo = corpo.replace("@@organogramas@@", organizacao.organogramas())
    return pagina("assembleia", "Assembleia do pão · Cibcom",
                  "Simule a divisão da farinha entre dois bairros. Apresente uma emenda, ordene os planos e confira cada voto.",
                  corpo, estilos=("assembleia",), scripts=("votacao", "assembleia"))


def percurso():
    corpo = ler("passo-a-passo.html.in").replace("@@vila@@", ler("vila.html.in"))
    corpo = corpo.replace("@@rede@@", ler("municipio.html.in"))
    corpo = corpo.replace("@@formacao@@", ler("formacao.html.in"))
    corpo = corpo.replace("@@balanco@@", ler("balanco-setorial.html.in"))
    corpo = corpo.replace("@@central@@", ler("central.html.in"))
    return pagina("percurso", "Como nasce o plano · Passo a passo · Cibcom",
                  "Forme os conselhos, vote o plano municipal em 18 etapas e acompanhe seis anos de produção, obras e filas na mesma página.",
                  corpo, estilos=("percurso", "formacao", "conciliacao", "central", "imprevistos", "balanco"),
                  scripts=("votacao", "percurso", "selecao", "mandatos", "formacao", "conciliacao", "horizonte", "ciclos", "imprevistos", "dicas", "balanco", "central", "vila"))


def atalho_central():
    """Mantém os endereços anteriores acessíveis, inclusive sem JavaScript."""
    return pagina("atalho-central", "Central de acompanhamento · Cibcom",
                  "A Central de acompanhamento fica abaixo do passo a passo.",
                  """<section class="largura">
      <h1>Central de acompanhamento</h1>
      <p>Acompanhe a produção no <a href="passo-a-passo.html#central">painel abaixo do passo a passo</a>.</p>
      <p>Exemplos disponíveis · <a href="passo-a-passo.html#central-exemplo">Plano com triagem</a>
        · <a href="passo-a-passo.html#triagem">Falha na lavanderia</a></p>
    </section>""")


def paginas():
    return {
        "passo-a-passo.html": percurso(),
        "central.html": atalho_central(),
        "assembleia.html": assembleia(),
        **{c.chave + ".html": capitulo(i, c) for i, c in enumerate(GUIA)},
        "glossario.html": glossario(),
        "dados-contabilidade.csv": contabilidade.planilha(),
    }
