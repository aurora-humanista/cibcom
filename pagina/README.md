# Site do Cibcom

Abra [a página inicial](../docs/index.html) no navegador ou extraia o site portátil e abra o `index.html` da pasta extraída. O site funciona também sob o prefixo `/cibcom/`. As fontes, os gráficos e os dados dos controles ficam no próprio site. Não é preciso instalar um servidor.

## O que há no site

- O [passo a passo](../docs/passo-a-passo.html) acompanha a formação do plano central em seis etapas e a execução local em outras oito. O município divide farinha e energia, protege as cestas, examina uma emenda e vota. A padaria recebe uma ordem, enfrenta mudanças de rota e presta contas. A simulação usa dados fictícios e o mesmo método de apuração da Assembleia. Sem JavaScript, as 14 etapas formam uma leitura contínua.
- A [Mesa de planejamento](../docs/index.html#mesa) apresenta sete pautas, com duas hipóteses em cada uma. A cédula é um exercício individual. Cada escolha fica na memória da página até a recarga. A cor pode ficar salva no navegador.
- A [Assembleia do pão](../docs/assembleia.html) simula uma escolha entre planos de abastecimento. É possível [ir direto à cédula](../docs/assembleia.html#votar), [recontar o exemplo](../docs/assembleia.html#apuracao) e explorar os [organogramas de decisão e fiscalização](../docs/assembleia.html#organogramas).
- O [guia](../docs/como-funciona.html) reúne oito capítulos escritos a partir da documentação do projeto. O [glossário](../docs/glossario.html) permite procurar termos e definições com ou sem acentos.
- No capítulo sobre trabalho, a [conta da padaria](../docs/trabalho.html#contabilidade-social-geral) compara o plano e a apuração, calcula o tempo médio social e permite testar uma emenda. A [planilha](../docs/dados-contabilidade.csv) reúne as três padarias e as sete hipóteses de transporte. Os dados são fictícios. A coluna de horas poupadas compara a minuta e a emenda, antes de avaliar o cumprimento dos prazos.
- O [balanço dos experimentos](../docs/experimentos.html#sintese) explica o que foi testado e por quê. A página reúne sete perguntas, os resultados de seis testes, os dois painéis e o [caderno de dados](../docs/dados.zip). As tabelas originais conservam os nomes, os campos e as escalas de cada experimento.
- A [comparação com mercados simulados](../docs/comparacao.html) apresenta uma pergunta separada. A [planilha de comparação](../docs/dados-comparacao.csv) identifica a origem das médias e dos intervalos em cada rodada.
- A [planilha da Mesa](../docs/dados-da-mesa.csv) usa UTF-8, ponto e vírgula entre campos e vírgula decimal. As contas de minério e pão são exemplos aritméticos. Os demais cenários usam resultados dos protótipos.

## O que editar

| Parte | Fonte |
| --- | --- |
| Marca Plenária (11B) e ícone da aba | [Assinatura vetorial](../docs/assets/cibcom.svg) e [ícone para tamanhos pequenos](../docs/assets/sinal.svg) |
| Cabeçalho, menu principal e rodapé | [Modelo comum](base.html.in), [gerador do guia](guia.py), [estilo](../docs/assets/comum.css) e [navegação](../docs/assets/site.js) |
| Apresentação e Mesa | [Página inicial](index.html.in), [cálculos e CSV](mesa.py), [interações](../docs/assets/mesa.js) e [estilo](../docs/assets/mesa.css) |
| Como nasce o plano | [Etapas](passo-a-passo.html.in), [município](municipio.html.in), [bairro](vila.html.in), [contas](../docs/assets/percurso.js), [interações](../docs/assets/vila.js) e [estilo](../docs/assets/percurso.css) |
| Assembleia do pão | [Página](assembleia.html.in), [moinho](moinho.html.in), [organogramas](organizacao.py), [apuração](../docs/assets/votacao.js), [interações](../docs/assets/assembleia.js) e [estilo](../docs/assets/assembleia.css) |
| Contabilidade Social Geral | [Cálculos, tabelas e CSV](contabilidade.py), [controle da rota](../docs/assets/contabilidade.js) e [proposta](../Contabilidade%20Social%20Geral.md) |
| Guia e glossário | [Capítulos em Markdown](conteudo/), [esquema do pão](fluxo.html.in), [gerador do guia](guia.py) e [estilo de leitura](../docs/assets/leitura.css) |
| Resultados | [Modelo dos experimentos](experimentos.html.in), [estilo](../docs/assets/pagina.css) e [gráficos](../docs/assets/pagina.js) |
| Comparação | [Texto e tabelas](comparacao.html.in), função `comparacao` em [gerar.py](gerar.py) e [dados de origem](../prototipos/comparacao-br/instituicoes/dados/) |
| Geração, dados e pacote público | [Gerador principal](gerar.py) e [apresentação do caderno](LEIA-ME.md) |

A Plenária tem duas fileiras de bancadas, com seis pontos ligados ao centro. O gerador incorpora a assinatura do Cibcom nos cabeçalhos das páginas e dos painéis do site. Para atualizar a marca, edite os dois SVGs indicados na tabela e gere o site de novo. As classes `simbolo` e `letreiro` fazem a marca acompanhar as cores da página. O ícone da aba tem traços mais grossos e acompanha o tema do navegador.

Os capítulos são adaptações editoriais. O campo `origens` em [guia.py](guia.py) identifica os documentos usados em cada um. Ao mudar a proposta, revise também os capítulos correspondentes. O primeiro bloco de cada capítulo contém o título e o segundo, a abertura. Os demais admitem parágrafos, subtítulos de nível 2, ênfase, links entre capítulos e exemplos iniciados por `>`. A tabela do capítulo de democracia fornece os votos das comparações. O [diagrama de esferas](esferas.html.in) fica na seção sobre quem participa da decisão. No capítulo sobre trabalho, o gerador insere as contas após a abertura das seções `contabilidade-social-geral` e `como-emendar-o-plano`. O gerador lê os horizontes diretamente de [Planos de Producao.md](../Planos%20de%20Producao.md).

O [glossário geral](../Glossario.md) determina os termos. O [arquivo de leitura](conteudo/glossario.md) contém versões mais acessíveis de algumas definições. Se um verbete não tem adaptação, o site usa a definição original.

Para refazer os experimentos, siga [Como rodar](../prototipos/COMO-RODAR.md). O gerador lê os resultados já calculados e prepara cópias dos painéis com um link de volta ao site. Edite os originais nos respectivos protótipos. As notas do caderno recebem ajustes de contexto e de caminhos durante a exportação. Os arquivos de origem permanecem nas pastas de cada protótipo.

## O que a Assembleia simula

Os [mínimos do exemplo de abastecimento](../Provas%20de%20Aptidao.md#exemplo-de-prova-de-abastecimento) delimitam as divisões possíveis. O CDT acolhe uma divisão nova dentro desses limites como variante de B. Esta resposta, as escolhas dos demais cidadãos e a recomendação do minipúblico são hipóteses didáticas. As demais condições do plano são mantidas iguais. O exercício não executa a economia inteira nem implementa o protocolo de uma eleição real.

A [apuração](../Algoritmos.md#6-apuração-de-votações) compara cada par e distingue branco, abstenção registrada e ausência. Cada cenário fornece as cédulas das demais pessoas. A última escolha do visitante completa o conjunto. No caso do guia, votar B, C, A recompõe as 100 preferências. Se a iniciativa popular não foi admitida, a simulação retira C das preferências dos outros participantes. As opções que já entraram por iniciativa popular permanecem na rodada seguinte.

O [procedimento de impasse](../Quorum%20Minimo.md#2-rodadas-e-dissolução) admite duas séries de três rodadas no exemplo. Repetir o cenário conserva a mesma distribuição de votos. Se a soma das margens e a contagem das primeiras escolhas ainda empatarem, a regra não especifica outro desempate. O simulador mostra essa lacuna.

## Gerar e testar

Execute na raiz do projeto com Python 3.12 e a biblioteca padrão.

```powershell
py -3.12 -B pagina/gerar.py
py -3.12 -B pagina/gerar.py --check
py -3.12 -B -m unittest discover -s pagina -p test_pagina.py
```

Para conferir as regras da Assembleia e o ciclo da padaria, execute também os [testes de votação](test_votacao.cjs) e os [testes do percurso](test_percurso.cjs) com Node.js, sem instalar pacotes.

```powershell
node --test pagina/test_votacao.cjs pagina/test_percurso.cjs
```

O modo `--check` confere os arquivos gerados sem regravá-los. Os testes validam as páginas, os destinos internos, os exemplos numéricos, a planilha, o conteúdo do caderno e a lista de arquivos públicos. Se as hipóteses mudarem, revise a interpretação dos números e os valores de referência dos testes.

Para transportar o site completo, escolha um nome novo para o arquivo ZIP.

```powershell
py -3.12 -B pagina/gerar.py --check --zip ../Cibcom-GitHub-Pages.zip
```

### Conferência no navegador

- No passo a passo, mude a capacidade do moinho de 96 kg para 108 kg com o teto de 72 kWh. No cenário inicial a capacidade passa de 1.600 para 1.800 pães. Teste a falta de quórum, uma recusa de horas adicionais, a conferência do peso e o retorno à minuta com 90 dias de observação.
- Na Mesa, troque a previsão da ferrovia. A indicação deve passar de esperar para concluir. Experimente os votos e os links para o guia e para cada resultado.
- Na Assembleia, distribua 55 e 45 kg e varie entre duas e três assinaturas. Ordene B, C, A com os três planos. Confira os resultados de 58 a 42 e 77 a 23 e simule a falta de 2 kg na entrega.
- Teste “Um voto pode decidir” com A em primeiro e depois com B. Em “Maiorias em círculo”, use o exemplo B, C, A e repita o cenário. Na terceira rodada, muda o CDT. Na sexta, B recebe um mandato provisório.
- Confira os dois organogramas e alterne os três casos no [diagrama de esferas](../docs/democracia.html#quem-participa-da-decisao). Sem JavaScript, o exemplo completo, as explicações das funções e o diagrama de esferas continuam disponíveis.
- Na emenda da padaria, escolha 3 h de transporte adicional e confira o empate em 35 h. Ao escolher 4 h, o resultado deve passar a 36 h. Marque o atraso e confira o aviso. Com os scripts desligados, o exemplo inicial e o CSV devem continuar disponíveis.
- No guia, avance pelos oito capítulos e confira o sumário no celular. No glossário, pesquise `quorum` e confirme que encontra “Quórum mínimo”.
- Nos experimentos, abra o exemplo de produção fixa. Ao passar de 100 para 101 unidades de minério, o trabalho deve cair de 750 para 749,5 horas.
- Em **Estabilidade**, mantenha 90 dias e alterne entre 0,5%, 1% e 2% de tolerância. Devem passar 0, 87 e 110 casos de um total de 135.
- Confira o retorno pela marca de cada painel e os dois downloads da página inicial. O guia, o glossário e os resultados de referência permanecem legíveis com os scripts desativados.

## Publicação

O gerador reúne as páginas e os recursos definidos em [gerar.py](gerar.py). O ZIP contém apenas os arquivos dessa lista.

Para publicar por branch no GitHub Pages, confira se as páginas HTML em `docs/`, `.nojekyll`, `dados-da-mesa.csv`, `dados-contabilidade.csv`, `dados-comparacao.csv`, `dados.zip`, `assets/` e `ensaios/` estão versionadas na mesma revisão. Revise `git ls-files -- docs`. Use a pasta `/docs` do branch escolhido como origem do site. Consulte as [instruções do GitHub Pages](https://docs.github.com/pt/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Tipografia

EB Garamond, Public Sans, IBM Plex Mono e Unbounded são distribuídas localmente. As licenças SIL Open Font License acompanham os arquivos em [fontes](../docs/assets/fontes/).
