# Site do Cibcom

Abra [a página inicial](../docs/index.html) no navegador ou extraia o site portátil e abra o `index.html` da pasta extraída. O site funciona também sob o prefixo `/cibcom/`. As fontes, os gráficos e os dados dos controles ficam no próprio site. Não é preciso instalar um servidor.

## O que há no site

- A [Mesa de planejamento](../docs/index.html#mesa) apresenta sete pautas, com duas hipóteses em cada uma. A cédula é um exercício individual. Cada escolha fica na memória da página até a recarga. A cor pode ficar salva no navegador.
- O [guia](../docs/como-funciona.html) reúne oito capítulos escritos a partir da documentação do projeto. O [glossário](../docs/glossario.html) permite procurar termos e definições com ou sem acentos.
- O [balanço dos experimentos](../docs/experimentos.html#sintese) explica o que foi testado e por quê. A página reúne sete perguntas, os resultados de seis testes, os dois painéis e o [caderno de dados](../docs/dados.zip). As tabelas originais conservam os nomes, os campos e as escalas de cada experimento.
- A [comparação com mercados simulados](../docs/comparacao.html) apresenta uma pergunta separada. A [planilha de comparação](../docs/dados-comparacao.csv) identifica a origem das médias e dos intervalos em cada rodada.
- A [planilha da Mesa](../docs/dados-da-mesa.csv) usa UTF-8, ponto e vírgula entre campos e vírgula decimal. As contas de minério e pão são exemplos aritméticos. Os demais cenários usam resultados dos protótipos.

## O que editar

| Parte | Fonte |
| --- | --- |
| Marca Plenária (11B) e ícone da aba | [Assinatura vetorial](../docs/assets/cibcom.svg) e [ícone para tamanhos pequenos](../docs/assets/sinal.svg) |
| Cabeçalho, menu principal e rodapé | [Modelo comum](base.html.in), [gerador do guia](guia.py), [estilo](../docs/assets/comum.css) e [navegação](../docs/assets/site.js) |
| Apresentação e Mesa | [Página inicial](index.html.in), [cálculos e CSV](mesa.py), [interações](../docs/assets/mesa.js) e [estilo](../docs/assets/mesa.css) |
| Guia e glossário | [Capítulos em Markdown](conteudo/), [esquema do pão](fluxo.html.in), [gerador do guia](guia.py) e [estilo de leitura](../docs/assets/leitura.css) |
| Resultados | [Modelo dos experimentos](experimentos.html.in), [estilo](../docs/assets/pagina.css) e [gráficos](../docs/assets/pagina.js) |
| Comparação | [Texto e tabelas](comparacao.html.in), função `comparacao` em [gerar.py](gerar.py) e [dados de origem](../prototipos/comparacao-br/instituicoes/dados/) |
| Geração, dados e pacote público | [Gerador principal](gerar.py) e [apresentação do caderno](LEIA-ME.md) |

A Plenária tem duas fileiras de bancadas, com seis pontos ligados ao centro. O gerador incorpora a assinatura do Cibcom nos cabeçalhos das páginas e dos painéis do site. Para atualizar a marca, edite os dois SVGs indicados na tabela e gere o site de novo. As classes `simbolo` e `letreiro` fazem a marca acompanhar as cores da página. O ícone da aba tem traços mais grossos e acompanha o tema do navegador.

Os capítulos são adaptações editoriais. O campo `origens` em [guia.py](guia.py) identifica os documentos usados em cada um. Ao mudar a proposta, revise também os capítulos correspondentes. O primeiro bloco de cada capítulo contém o título e o segundo, a abertura. Os demais admitem parágrafos, subtítulos de nível 2, ênfase, links entre capítulos e exemplos iniciados por `>`. A tabela do capítulo de democracia fornece os votos das comparações. O gerador lê os horizontes diretamente de [Planos de Producao.md](../Planos%20de%20Producao.md).

O [glossário geral](../Glossario.md) determina os termos. O [arquivo de leitura](conteudo/glossario.md) contém versões mais acessíveis de algumas definições. Se um verbete não tem adaptação, o site usa a definição original.

Para refazer os experimentos, siga [Como rodar](../prototipos/COMO-RODAR.md). O gerador lê os resultados já calculados e prepara cópias dos painéis com um link de volta ao site. Edite os originais nos respectivos protótipos. As notas do caderno recebem ajustes de contexto e de caminhos durante a exportação. Os arquivos de origem permanecem nas pastas de cada protótipo.

## Gerar e testar

Execute na raiz do projeto com Python 3.12 e a biblioteca padrão.

```powershell
py -3.12 -B pagina/gerar.py
py -3.12 -B pagina/gerar.py --check
py -3.12 -B -m unittest discover -s pagina -p test_pagina.py
```

O modo `--check` confere os arquivos gerados sem regravá-los. Os testes validam as páginas, os destinos internos, os exemplos numéricos, a planilha, o conteúdo do caderno e a lista de arquivos públicos. Se as hipóteses mudarem, revise a interpretação dos números e os valores de referência dos testes.

Para transportar o site completo, escolha um nome novo para o arquivo ZIP.

```powershell
py -3.12 -B pagina/gerar.py --check --zip ../Cibcom-GitHub-Pages.zip
```

### Conferência no navegador

- Na Mesa, troque a previsão da ferrovia. A indicação deve passar de esperar para concluir. Experimente os votos e os links para o guia e para cada resultado.
- No guia, avance pelos oito capítulos e confira o sumário no celular. No glossário, pesquise `quorum` e confirme que encontra “Quórum mínimo”.
- Nos experimentos, abra o exemplo de produção fixa. Ao passar de 100 para 101 unidades de minério, o trabalho deve cair de 750 para 749,5 horas.
- Em **Estabilidade**, mantenha 90 dias e alterne entre 0,5%, 1% e 2% de tolerância. Devem passar 0, 87 e 110 casos de um total de 135.
- Confira o retorno pela marca de cada painel e os dois downloads da página inicial. O guia, o glossário e os resultados de referência permanecem legíveis com os scripts desativados.

## Publicação

O gerador reúne as páginas e os recursos definidos em [gerar.py](gerar.py). O ZIP contém apenas os arquivos dessa lista.

Para publicar por branch no GitHub Pages, confira se as páginas HTML em `docs/`, `.nojekyll`, `dados-da-mesa.csv`, `dados-comparacao.csv`, `dados.zip`, `assets/` e `ensaios/` estão versionadas na mesma revisão. Revise `git ls-files -- docs`. Use a pasta `/docs` do branch escolhido como origem do site. Consulte as [instruções do GitHub Pages](https://docs.github.com/pt/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Tipografia

EB Garamond, Public Sans, IBM Plex Mono e Unbounded são distribuídas localmente. As licenças SIL Open Font License acompanham os arquivos em [fontes](../docs/assets/fontes/).
