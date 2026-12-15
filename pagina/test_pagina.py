"""Verificações da página estática e dos dados publicados, sem rede."""

import csv
import io
import json
import posixpath
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree
from zipfile import ZipFile

import contabilidade
import gerar
import guia


class Leitura(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = []
        self.links = []
        self.titulos = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "h1":
            self.titulos.append(tag)
        if "href" in a:
            self.links.append(a["href"])
        if "src" in a:
            self.links.append(a["src"])


class Achados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = gerar.arquivos()
        cls.home = cls.site["index.html"].decode()
        cls.text = cls.site["experimentos.html"].decode()
        cls.data = json.loads(
            re.search(
                r'<script id="evidencia" type="application/json">(.*?)</script>',
                cls.text,
                re.S,
            )[1]
        )

    def test_perguntas_antes_dos_detalhes(self):
        self.assertIn("experimentos.html#sintese", Leitura(self.home).links)
        self.assertIn('id="sintese"', self.text)
        abertura, exemplos = self.text.split('id="achados"', 1)
        for frase in ("1.114,51", "981,85", "132,66", "4,34", "aço", "oficina", "conhecimento local"):
            self.assertIn(frase, abertura)
        self.assertIn('href="#investimento"', abertura)
        self.assertIn('href="#iniciativa"', abertura)
        temas = exemplos.split('<section class="tema"')[1:]
        self.assertEqual(len(temas), 7)
        for tema in temas:
            principal = tema.split("<details", 1)[0]
            for classe in ("motivo", "resposta", "alcance"):
                self.assertIn('class="' + classe + '"', principal)
        for nome in ("index.html", "experimentos.html", "verificacao.html"):
            self.assertIn("comparacao.html", Leitura(self.site[nome].decode()).links)

    def test_comparacao_tem_fontes_e_rodadas_distintas(self):
        texto = self.site["comparacao.html"].decode()
        self.assertIn("experimentos.html#sintese", Leitura(texto).links)
        self.assertIn("dados-comparacao.csv", Leitura(texto).links)
        self.assertNotIn('src="assets/pagina.js"', texto)
        linhas = list(csv.DictReader(io.StringIO(
            self.site["dados-comparacao.csv"].decode("utf-8-sig")
        ), delimiter=";"))
        self.assertEqual(len(linhas), 19)
        for r in linhas:
            src = gerar.RAIZ / r["Tabela"]
            self.assertTrue(gerar.RAIZ in src.resolve().parents)
            with src.open(encoding="utf8", newline="") as entrada:
                candidatos = [x for x in csv.DictReader(entrada)
                              if x["key"] == r["Chave"]
                              and x.get("block", "") == r["Bloco"]
                              and x.get("case", "media") == "media"
                              and float(x.get("limit", "90")) == 90]
            self.assertEqual(len(candidatos), 1)
            x = candidatos[0]
            for campo, chave in (
                ("Cesta (%)", "service"), ("Primeiro quinto (%)", "service20"),
                ("Falta (%)", "d20_60"), ("Trabalho por cesta", "full_cost"),
            ):
                self.assertAlmostEqual(float(r[campo].replace(",", ".")), float(x[chave]), places=5)
            self.assertEqual(int(r["Sequências"]), int(x["n"]))
            self.assertEqual(r["Ambientes"], "2" if r["Bloco"] == "custos" else "8")
            if r["Contraste"]:
                with (gerar.RAIZ / r["Tabela de diferenças"]).open(encoding="utf8", newline="") as f:
                    par = gerar.um(list(csv.DictReader(f)), block=r["Bloco"], case="media",
                                   metric="service", limit=90, comparison=r["Contraste"])
                for campo, chave in (("Diferença", "difference"), ("Limite inferior", "low"),
                                     ("Limite superior", "high")):
                    valor = float(r[campo + " (p.p.)"].replace(",", "."))
                    self.assertAlmostEqual(valor, float(par[chave]), places=7)
        self.assertEqual([r["Chave"] for r in linhas], [
            "cibcom", "leilao", "firmas", "precos", "precos_piso", "hibrido",
            "base_c", "base_l", "base_f", "base_h",
            "cibcom-ajuste", "leilao-ajuste", "firmas-ajuste",
            "cibcom-fixa", "leilao-fixa", "firmas-fixa",
            "c_base", "c_subregistro", "l_base",
        ])
        for trecho in ("87,73%", "83,60%", "84,06%", "81,09%", "82,95%", "83,30%",
                       "88,44%", "87,55%", "91,21%", "90,73%", "91,08%", "90,79%",
                       "89,19%", "+0,19", "+0,39", "62,64", "60,89", "7,70%", "2,83%"):
            self.assertTrue(trecho in texto, trecho)
        self.assertEqual([r["Chave"] for r in linhas if r["Diferença (p.p.)"]],
                         ["leilao", "firmas", "precos", "precos_piso", "hibrido",
                          "base_l", "base_f", "base_h", "leilao-ajuste", "firmas-ajuste",
                          "leilao-fixa", "firmas-fixa"])
        self.assertIn("oferta de trabalho", texto)

    def test_referencia_da_ferrovia(self):
        start = self.data["linha"]
        self.assertEqual(len(start), 2)
        self.assertAlmostEqual(
            start[0]["concluir"] - start[0]["esperar"], 32.69, places=2
        )
        self.assertGreater(start[1]["esperar"], start[1]["concluir"])
        self.assertAlmostEqual(
            start[0]["alta"] - start[0]["esperaAlta"], 151.79, places=2
        )
        self.assertAlmostEqual(start[1]["baixa"], -205.66, places=2)

    def test_criterios_e_casos(self):
        for dias, contagem in (("30", 66), ("90", 87), ("180", 88)):
            recorte = self.data["ajuste"][dias]
            self.assertEqual(recorte["1"][0], contagem)
            for resultados in recorte.values():
                self.assertEqual(sum(resultados), 135)
        self.assertEqual(self.data["ajuste"]["90"]["1"], [87, 25, 23])
        self.assertEqual(self.data["ajuste"]["90"]["0.5"][0], 0)
        self.assertEqual(self.data["ajuste"]["90"]["2"][0], 110)

    def test_escala_e_fechamento(self):
        self.assertEqual(self.data["gpu"][-1], [10000000, 3310, 5188])
        self.assertAlmostEqual(self.data["distribuicao"]["30"][0], 0.644372)
        self.assertAlmostEqual(self.data["distribuicao"]["50"][0], 0.719444)
        self.assertTrue("2,24%" in self.text, "2,24%")
        self.assertTrue("95,82%" in self.text, "95,82%")
        self.assertTrue("1.134" in self.text, "1.134")

    def test_plenaria_nas_paginas_e_nos_paineis(self):
        marca = guia.assinatura()
        icone = gerar.DOCS / "assets/sinal.svg"
        for arquivo in (marca, icone.read_text("utf8")):
            svg = ElementTree.fromstring(arquivo)
            bancadas = svg.findall(".//*[@class='bancadas']/{*}path")
            self.assertEqual([p.get("d").count("M") for p in bancadas], [12, 6])
            nos = svg.findall(".//*[@class='participantes']/{*}circle")
            self.assertEqual(len(nos), 6)
            raios = svg.find(".//*[@class='ligacoes']/{*}path")
            self.assertEqual(raios.get("d").count("M"), len(nos))
            self.assertEqual(len(svg.findall(".//*[@class='sacci']/{*}circle")), 1)
        for nome, pagina in self.site.items():
            if not nome.endswith(".html"):
                continue
            html = pagina.decode()
            cabecalho = html.split("<header", 1)[1].split("</header>", 1)[0]
            self.assertEqual(cabecalho.count(marca), 1, nome)
            prefixo = "../../../" if nome.startswith("ensaios/") else ""
            self.assertIn(f'href="{prefixo}assets/sinal.svg"', html, nome)
            destino = prefixo + "index.html" + ("#simulacoes" if prefixo else "")
            self.assertIn(f'href="{destino}"', cabecalho, nome)

    def test_textos_e_destinos(self):
        self.assertFalse("@@" in self.text, "@@")
        self.assertFalse("CiberCom" in self.text, "CiberCom")
        self.assertFalse("file://" in self.text, "file://")
        self.assertTrue('lang="pt-BR"' in self.text, 'lang="pt-BR"')
        paginas = {
            p: Leitura(b.decode()) for p, b in self.site.items() if p.endswith(".html")
        }
        for f, page in paginas.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), f)
            self.assertEqual(len(page.titulos), 1)
            for href in page.links:
                if href.startswith("https://"):
                    continue
                self.assertFalse(href.startswith(("/", "http:")), href)
                path, _, fragment = unquote(href).partition("#")
                destino = (
                    ((gerar.DOCS / f).parent / path).resolve()
                    if path
                    else gerar.DOCS / f
                )
                rel = destino.relative_to(gerar.DOCS).as_posix()
                self.assertTrue(
                    rel in self.site or rel in gerar.RECURSOS and destino.is_file(),
                    (f, href),
                )
                if fragment and rel in paginas:
                    self.assertIn(fragment, paginas[rel].ids, (f, href))
        for area in gerar.AREAS:
            self.assertTrue(
                any(
                    h.startswith(f"ensaios/{area}/")
                    for h in paginas["experimentos.html"].links
                ),
                area,
            )

    def _conferir_links_markdown(self, arquivo, corpo, destinos):
        for href in re.findall(r"\]\(([^)]+)\)", corpo.decode()):
            if href.startswith(("https://", "http://", "#")):
                continue
            destino = unquote(href.split("#")[0])
            relativo = posixpath.normpath(
                posixpath.join(posixpath.dirname(arquivo), destino)
            )
            self.assertIn(relativo, destinos, f"{arquivo} aponta para {href}")

    def test_links_dos_resumos_publicados(self):
        for arquivo, corpo in self.site.items():
            if arquivo.endswith(".md"):
                self._conferir_links_markdown(arquivo, corpo, self.site.keys())

    def test_caderno_e_origem(self):
        with ZipFile(io.BytesIO(self.site["dados.zip"])) as z:
            for area in gerar.AREAS:
                self.assertIn(f"prototipos/{area}/GUIA.md", z.namelist())
            for arquivo in z.namelist():
                self.assertNotIn("..", arquivo.split("/"))
                corpo = z.read(arquivo)
                if arquivo.endswith(".md"):
                    self._conferir_links_markdown(arquivo, corpo, z.namelist())
                else:
                    original = gerar.texto_lf(gerar.RAIZ / arquivo)
                    if arquivo == "prototipos/convergence-br/results/painel.html":
                        original = gerar.titulo_painel(original.decode()).encode()
                    self.assertTrue(corpo == original, arquivo)
            self.assertIn("LEIA-ME.md", z.namelist())
        for arquivo, blob in self.site.items():
            if arquivo.startswith("ensaios/") and arquivo.endswith((".csv", ".txt")):
                original = gerar.RAIZ / "prototipos" / arquivo.removeprefix("ensaios/")
                self.assertTrue(
                    blob == original.read_bytes().replace(b"\r\n", b"\n"), arquivo
                )
            self.assertFalse(b"file:///" in blob, arquivo)
        self.assertTrue(
            self.site == gerar.arquivos(), "A geração deve ser determinística."
        )

    def test_publicacao_independe_de_outros_arquivos_em_docs(self):
        publicos = gerar.publicacao(self.site)
        self.assertIn("index.html", publicos)
        self.assertIn(".nojekyll", publicos)
        self.assertTrue(set(publicos) == set(self.site) | set(gerar.RECURSOS))
        for nome, conteudo in publicos.items():
            self.assertFalse(nome.startswith(("/", ".git", "superpowers/")), nome)
            self.assertNotIn("..", nome.split("/"))
            if nome.endswith(".svg"):
                ElementTree.fromstring(conteudo)
            if nome.endswith(".woff2"):
                self.assertEqual(conteudo[:4], b"wOF2")
                familia = nome.removesuffix(".woff2").removesuffix("-italico")
                self.assertIn(familia + "-OFL.txt", publicos)
            if nome.endswith((".html", ".js", ".css", ".svg", ".md", ".txt")):
                self.assertFalse(
                    re.search(
                        r"(?i)file://|[ce]:[/\\](?:my_notes|temp|code|users)|\bCibercom\b|@@\w+@@",
                        conteudo.decode(),
                    ),
                    nome,
                )
        for nome in gerar.RECURSOS:
            if nome.endswith(".css"):
                for href in re.findall(r'url\("([^"]+)"\)', publicos[nome].decode()):
                    self.assertIn("assets/" + href, publicos)
        with ZipFile(io.BytesIO(gerar.compactar(publicos))) as z:
            self.assertTrue(set(z.namelist()) == set(publicos))
            self.assertIsNone(z.testzip())

    def test_referencias_visiveis_sem_javascript(self):
        for trecho in [
            "87</b> passaram",
            "25</b> ainda",
            "23</b> mudavam",
            "51,8%",
            "47,1%",
            "43,6%",
            "20</b></span>",
            "3,13 h",
            "1.134 cenários",
            "32,69",
            "750 horas",
        ]:
            self.assertTrue(trecho in self.text, trecho)
        self.assertFalse(re.search(r"width:(?:1\d\d\.\d*[1-9]|\d+,)", self.text))

    def test_guia_e_navegacao(self):
        paginas = {nome: corpo.decode() for nome, corpo in self.site.items()
                   if nome.endswith(".html") and "/" not in nome}
        self.assertEqual(set(paginas), {
            "index.html", "como-funciona.html", "democracia.html", "planejamento.html",
            "trabalho.html", "distribuicao.html", "sacci.html", "investimentos.html", "assembleia.html",
            "passo-a-passo.html", "central.html", "verificacao.html", "glossario.html", "experimentos.html", "comparacao.html",
        })
        for nome, conteudo in paginas.items():
            self.assertIn('<nav aria-label="Navegação principal">', conteudo, nome)
            self.assertIn('<main id="conteudo">', conteudo, nome)
            self.assertNotIn("noindex", conteudo, nome)
            self.assertNotIn("mockups/", conteudo, nome)
            self.assertNotIn('href="file:', conteudo, nome)
            self.assertNotIn('href="https://mises.org/', conteudo, nome)
            self.assertNotIn('@@', conteudo, nome)
            self.assertNotIn('](', conteudo, nome)
            self.assertNotIn("**", conteudo, nome)
        for c in guia.GUIA:
            nome = c.chave + ".html"
            self.assertIn(nome, Leitura(self.home).links)
            self.assertIn('<nav class="avanco"', paginas[nome])
            self.assertIn('<a href="' + nome + '" aria-current="page">', paginas[nome])
        self.assertEqual(paginas["planejamento.html"].count('class="prazos"'), 1)
        self.assertIn("5–10 anos", paginas["planejamento.html"])
        self.assertIn("Preferências de 100 votantes", paginas["democracia.html"])
        self.assertIn("B · 58", paginas["democracia.html"])
        self.assertIn("B · 77", paginas["democracia.html"])
        for dias, total in ((30, 66), (90, 87), (180, 88)):
            self.assertRegex(self.text, rf'<span>{dias} dias</span>.*<b>{total}</b>')
        self.assertIn("119,74 h", self.text)
        self.assertIn("O caminho do pão", paginas["como-funciona.html"])
        self.assertIn("planejamento cibernético", self.home)
        self.assertIn("propriedade social", self.home)
        self.assertIn("como-funciona.html", self.home)
        self.assertIn("dados-da-mesa.csv", self.home)
        self.assertIn("<noscript>", self.home)

    def test_glossario_cobre_a_documentacao(self):
        texto = self.site["glossario.html"].decode()
        termos = guia.definicoes(gerar.RAIZ / "Glossario.md")
        self.assertGreaterEqual(len(termos), 48)
        self.assertEqual(texto.count("<dt>"), len(termos))
        for nome in termos:
            self.assertIn("<dt>" + guia.escape(nome) + "</dt>", texto)
        self.assertIn("lei-de-parametros", texto)
        self.assertIn("minimos-cibercomunistas", texto)

    def test_edicao_do_site_e_do_caderno(self):
        bloqueio = re.compile(r"(?i)\b(?:mises|hayek|cibercom|artigo)\b|o cálculo sem preços")
        def conferir(nome, conteudo):
            if nome.endswith((".html", ".md", ".js", ".css", ".svg")):
                self.assertIsNone(bloqueio.search(conteudo.decode()), nome)
        for nome, conteudo in gerar.publicacao(self.site).items():
            conferir(nome, conteudo)
        with ZipFile(io.BytesIO(self.site["dados.zip"])) as pacote:
            for nome in pacote.namelist():
                conferir(nome, pacote.read(nome))

    def test_a_planilha_e_a_mesa_coincidem(self):
        pauta = json.loads(re.search(
            r'<script id="evidencia" type="application/json">(.*?)</script>', self.home
        )[1])
        linhas = list(csv.DictReader(io.StringIO(
            self.site["dados-da-mesa.csv"].decode("utf-8-sig")
        ), delimiter=";"))
        self.assertEqual(len(pauta["mesa"]), 7)
        self.assertEqual([linha["Medidor"] for linha in linhas], [
            "32,69", "119,74", "10", "35", "140", "280", "87", "110", "64,4",
            "71,9", "18,86", "4,18", "0,682", "5,19"
        ])
        for n, tema in enumerate(pauta["mesa"]):
            self.assertEqual(len(tema["casos"]), 2)
            for i, caso in enumerate(tema["casos"]):
                row = linhas[2*n+i]
                self.assertEqual(caso["visor"], row["Medidor"])
                self.assertEqual(caso["formula"], row["Cálculo"])
                self.assertEqual(tema["titulo"], row["Pergunta"])
                self.assertEqual(caso["opcao"], row["Cenário"])
                for letra, (rotulo, valor) in zip(("A", "B"), caso["pares"], strict=True):
                    self.assertEqual(rotulo, row["Leitura " + letra])
                    self.assertEqual(valor, row["Valor " + letra])
        for k in ("linha", "gpu", "previsoes"):
            self.assertEqual(pauta[k], self.data[k])

    def test_contabilidade_das_padarias(self):
        planilha = self.site["dados-contabilidade.csv"].decode("utf-8-sig")
        linhas = list(csv.DictReader(io.StringIO(planilha), delimiter=";"))
        self.assertEqual(len(linhas), 13)
        plano, norte, centro, sul, conjunto, minuta, *rotas = linhas
        self.assertEqual([r["Total (h)"] for r in (plano, norte, minuta)], ["32", "35", "35"])
        self.assertEqual([r["Período"] for r in (plano, norte, minuta)], ["Encerrado", "Encerrado", "Próximo"])
        for linha in linhas:
            total = sum(int(linha[k]) for k in ("F (h)", "C com transporte (h)", "L (h)"))
            self.assertEqual(total, int(linha["Total (h)"]))
            minutos = 60 * total / int(linha["Pães"])
            self.assertEqual(linha["Minutos por pão"], f"{minutos:.2f}".replace(".", ","))
        for campo in ("Pães", "F (h)", "C com transporte (h)", "L (h)", "Total (h)"):
            self.assertEqual(int(conjunto[campo]), sum(int(c[campo]) for c in (norte, centro, sul)))
        self.assertEqual((conjunto["Pães"], conjunto["Total (h)"], conjunto["Minutos por pão"]),
                         ("3000", "90", "1,80"))

        html = self.site["trabalho.html"].decode()
        self.assertIn("dados-contabilidade.csv", Leitura(html).links)
        self.assertIn("assets/contabilidade.js", Leitura(html).links)
        self.assertIn('<td data-conta="total">33 h</td>', html)
        self.assertIn("<td>3.000</td><td>90 h</td><td>1,80</td>", html)
        opcoes = re.findall(r'<input type="radio" name="frete" [^>]+>', html)
        self.assertEqual(len(opcoes), 7)
        for extra, (linha, opcao) in enumerate(zip(rotas, opcoes, strict=True)):
            self.assertEqual(linha["Transporte adicional (h)"], str(extra))
            self.assertEqual(linha["L (h)"], "11")
            self.assertEqual(linha["Total (h)"], str(32 + extra))
            self.assertEqual(linha["Horas poupadas ante a minuta"], str(3 - extra))
            self.assertIn(f'value="{extra}"', opcao)
            self.assertIn(f'data-insumos="{19 + extra}"', opcao)
            self.assertIn(f'data-total="{32 + extra}"', opcao)
            self.assertEqual(" checked" in opcao, extra == 1)

    def test_perda_sem_saida_aceita(self):
        perda = contabilidade.Conta(0, 1, 2, 3)
        self.assertIsNone(perda.minutos)
        self.assertEqual(contabilidade.minutos(perda), "")
        total = contabilidade.consolidar(iter([perda, contabilidade.NORTE]))
        self.assertEqual((total.paes, total.total, contabilidade.minutos(total)), (1000, 41, "2,46"))
        with self.assertRaises(ValueError):
            contabilidade.Conta(1000, 1, -1, 1)

    def test_central_integrada(self):
        central = self.site["passo-a-passo.html"].decode()
        leitura = Leitura(central)
        for nome in ("percurso.js", "horizonte.js", "ciclos.js", "votacao.js", "central.js", "central.css", "imprevistos.js", "imprevistos.css",
                     "balanco.js", "balanco.css"):
            self.assertIn("assets/" + nome, leitura.links)
            self.assertIn("assets/" + nome, gerar.RECURSOS)
        self.assertLess(central.index('src="assets/central.js"'), central.index('src="assets/vila.js"'))
        self.assertEqual(central.count('id="central"'), 1)
        self.assertLess(central.index('id="revisao"'), central.index('id="central"'))
        self.assertLess(central.index('class="passagem interativo"'), central.index('id="central"'))
        self.assertLess(central.index('id="central"'), central.index('<aside class="notas"'))
        self.assertIn('<h2 id="titulo-central">Central de acompanhamento</h2>', central)
        self.assertNotIn('target="_blank"', central)
        self.assertNotIn('<iframe', central)
        self.assertIn('aria-labelledby="curvas-titulo curvas-desc"', central)
        self.assertIn('aria-labelledby="serie-final-titulo serie-final-desc"', central)
        self.assertEqual(central.count('id="balanco-final"'), 1)
        self.assertLess(central.index('src="assets/balanco.js"'), central.index('src="assets/central.js"'))
        self.assertEqual(re.findall(r'data-ano-final="([1-6])"', central), list("123456"))
        self.assertEqual(re.findall(r'data-ano="([1-6])"', central), list("123456"))
        for aba in ("plano", "execucao", "imprevistos", "historico"):
            self.assertIn(f'aria-controls="{aba}"', central)
            self.assertIn(f'id="{aba}"', central)
        self.assertIn('id="abrir-central" aria-controls="central"', central)
        self.assertIn('id="situacao-central">Somente leitura', central)
        self.assertEqual(central.count("data-fechar disabled hidden"), 3)
        self.assertIn('href="#central-imprevistos"', central)
        self.assertEqual(central.count('id="central-imprevistos"'), 1)
        self.assertEqual(central.count('id="experimentar-evento"'), 1)
        self.assertLess(central.index('src="assets/imprevistos.js"'), central.index('src="assets/central.js"'))
        for campo in ("dia-evento", "surpresa-anual", "sortear-evento", "resposta-evento", "resultado-evento"):
            self.assertEqual(central.count(f'id="{campo}"'), 1)
        self.assertNotIn("Nova minuta anual", central)
        self.assertNotIn("Reabrir último ano", central)
        self.assertIn('id="previa-anual"', central)
        self.assertIn('id="heranca-anual"', central)
        self.assertIn('class="energia-setorial"><b data-dado="redeMesa"', central)
        self.assertIn("#revisao", leitura.links)
        self.assertIn("data-retomar-etapa", central)
        self.assertIn('id="resolver-plano"', central)
        self.assertIn('id="meu-plano" hidden', central)
        self.assertIn("<noscript>", central)

    def test_atalhos_da_central(self):
        for nome, html in self.site.items():
            if nome.endswith(".html") and "/" not in nome:
                links = Leitura(html.decode()).links
                alvo = "#central" if nome == "passo-a-passo.html" else "passo-a-passo.html#central"
                self.assertIn(alvo, links, nome)
                self.assertFalse(any(link.startswith("central.html") for link in links), nome)
        atalho = self.site["central.html"].decode()
        self.assertNotIn('id="curvas"', atalho)
        self.assertIn("passo-a-passo.html#triagem", Leitura(atalho).links)
        self.assertIn("passo-a-passo.html#central-exemplo", Leitura(atalho).links)
        self.assertIn("passo-a-passo.html#central-exemplo", Leitura(self.site["planejamento.html"].decode()).links)
        self.assertIn("passo-a-passo.html#triagem", Leitura(self.site["sacci.html"].decode()).links)

    def test_passo_a_passo(self):
        pagina = self.site["passo-a-passo.html"].decode()
        leitura = Leitura(pagina)
        for nome in ("votacao.js", "percurso.js", "selecao.js", "mandatos.js", "formacao.js", "horizonte.js", "vila.js",
                     "percurso.css", "formacao.css", "conciliacao.css", "conciliacao.js"):
            self.assertIn("assets/" + nome, leitura.links)
            self.assertIn("assets/" + nome, gerar.RECURSOS)
        self.assertIn('href="#percurso" aria-current="page"', pagina)
        self.assertIn('class="conhecer" href="passo-a-passo.html"', self.home)
        for nome, html in self.site.items():
            if nome.endswith(".html") and "/" not in nome:
                destino = "#percurso" if nome == "passo-a-passo.html" else "passo-a-passo.html"
                self.assertIn(destino, Leitura(html.decode()).links, nome)
        self.assertIn("assets/dicas.js", leitura.links)
        self.assertIn("assets/dicas.js", gerar.RECURSOS)
        self.assertLess(pagina.index('src="assets/dicas.js"'), pagina.index('src="assets/vila.js"'))
        for area in ("percurso", "central"):
            self.assertEqual(pagina.count(f'id="guia-{area}"'), 1)
            self.assertEqual(pagina.count(f'aria-controls="dica-{area}"'), 1)
            self.assertEqual(pagina.count(f'id="dica-{area}"'), 1)
        self.assertEqual(pagina.count('<section class="etapa"'), 18)
        passos = ("edital", "prova", "recurso", "sorteio",
                  "diretrizes", "cestas", "procura", "minuta", "emenda", "votacao",
                  "bairro", "conselhos", "transporte", "assembleia", "moinho", "padaria", "retirada", "revisao")
        self.assertEqual(tuple(re.findall(r'<section class="etapa" id="([^"]+)"', pagina)), passos)
        self.assertEqual(re.findall(r'<p class="posicao"><span>([0-9]{2}) / 18</span>', pagina),
                         [f"{i:02d}" for i in range(1, len(passos) + 1)])
        for regra in ("iguais", "proporcionais"):
            self.assertIn(f'data-regra="{regra}"', pagina)
            self.assertIn(f'aria-labelledby="{regra}-title {regra}-desc"', pagina)
        for id_ in passos:
            self.assertIn(f'<section class="etapa" id="{id_}"', pagina)
            self.assertIn("#" + id_, leitura.links)
        self.assertIn('aria-labelledby="municipio-title municipio-desc"', pagina)
        self.assertIn('aria-labelledby="rede-title rede-desc"', pagina)
        self.assertIn('aria-labelledby="partilha-title partilha-desc"', pagina)
        self.assertEqual(re.findall(r'class="rodada-mesa" data-mesa="(\d)"', pagina), ["0", "1", "2"])
        for campo in ("mandatos", "alvo-mandato", "peticao", "comparecimento", "destituir",
                      "realizar-troca", "proxima-rotacao", "renovacao-ciclo"):
            self.assertEqual(pagina.count(f'id="{campo}"'), 1)
        for campo in ("familias", "lavagem", "mesa", "minuta"):
            self.assertIn(f'data-campo="{campo}"', pagina)
        for dado in ("roupaA", "roupaB", "filaA", "filaB", "trabalhoA", "trabalhoB"):
            self.assertEqual(pagina.count(f'data-dado="{dado}"'), 2)
        for trecho in ("400 × 2 = 800 pães", "800 + 200 = 1.000 pães", "102 kg", "1.600 pães",
                       "B vence por 250 a 249", "(2 + 20) + 11 = 33 h", "8 VT"):
            self.assertIn(trecho, pagina)

    def test_voto_de_seis_anos_e_resultados_da_central(self):
        pagina = self.site["passo-a-passo.html"].decode()
        self.assertLess(pagina.index('id="sorteio"'), pagina.index('id="diretrizes"'))
        self.assertLess(pagina.index('id="diretrizes"'), pagina.index('id="cestas"'))
        self.assertEqual(re.findall(r'data-cedula="([MR])"', pagina), ["M", "R"])
        self.assertEqual(re.findall(r'data-ano-longo="(\d)"', pagina), list("123456"))
        self.assertEqual(pagina.count('data-campo="moinho"'), 1)
        self.assertNotIn('data-campo="teto"', pagina)
        self.assertNotIn('data-escolha="aumento"', pagina)
        for nome in ("alternativas-longo", "votar-diretrizes", "ata-longa",
                     "quorum-longo", "investimento", "meta-historia"):
            self.assertEqual(pagina.count(f'id="{nome}"'), 1)
        for serie in ("demanda", "meta", "entrega"):
            for prefixo in ("valor", "chave"):
                self.assertEqual(pagina.count(f'id="{prefixo}-{serie}"'), 1)
        guia = self.site["planejamento.html"].decode()
        self.assertIn("passo-a-passo.html#diretrizes", Leitura(guia).links)

    def test_assembleia_e_organogramas(self):
        pagina = self.site["assembleia.html"].decode()
        leitura = Leitura(pagina)
        for nome in ("votacao.js", "assembleia.js", "assembleia.css"):
            self.assertIn("assets/" + nome, leitura.links)
            self.assertIn("assets/" + nome, gerar.RECURSOS)
        self.assertIn('href="assembleia.html" aria-current="page"', pagina)
        self.assertIn("assembleia.html", Leitura(self.home).links)
        self.assertIn("assembleia.html#organogramas", Leitura(self.home).links)
        democracia = self.site["democracia.html"].decode()
        for alvo in ("edital", "prova", "recurso", "sorteio"):
            self.assertIn("passo-a-passo.html#" + alvo, Leitura(democracia).links)
        for alvo in ("votar", "apuracao", "mapa-selecao", "organogramas"):
            self.assertIn("assembleia.html#" + alvo, Leitura(democracia).links)
        self.assertEqual(democracia.count('name="alcance"'), 3)
        self.assertEqual(len(re.findall(r'id="escala-(?:unidade|bairro|municipio)"', democracia)), 3)
        self.assertEqual(len([i for i in leitura.ids if i.startswith("papel-")]), 16)
        for cargo in ("eleitores", "cdt", "iniciativa", "sacci", "executivo", "recurso", "painel", "sorteio"):
            self.assertIn("#papel-" + cargo, leitura.links)
        self.assertEqual(pagina.count('class="organograma"'), 2)
        self.assertEqual(pagina.count('class="linha-nos"'), 8)
        self.assertIn("58 a 42", pagina)
        self.assertIn("77 a 23", pagina)
        desenho = re.search(r"<svg .*?</svg>", guia.ler("moinho.html.in"), re.S)[0]
        moinho = ElementTree.fromstring(desenho)
        self.assertEqual(moinho.get("role"), "img")
        self.assertEqual([moinho.find("title").get("id"), moinho.find("desc").get("id")],
                         moinho.get("aria-labelledby").split())
        for nome, html in self.site.items():
            if nome.endswith(".html") and "/" not in nome:
                self.assertIn("assembleia.html", Leitura(html.decode()).links, nome)

    def test_marcacao_limitada(self):
        self.assertEqual(guia.linha("<img>"), "&lt;img&gt;")
        self.assertEqual(guia.linha("[ler](sacci.md)"), '<a href="sacci.html">ler</a>')
        with self.assertRaises(ValueError):
            guia.linha("[ler](javascript:alert)")
        self.assertNotIn("<", gerar.json_seguro({"nome": "</script>"}))

    def test_artefatos_estao_atualizados(self):
        for p, b in self.site.items():
            self.assertTrue(gerar.atualizado(gerar.DOCS / p, b), p)


if __name__ == "__main__":
    unittest.main()
