# Cibcom, informação e propriedade

[Abrir o painel interativo](painel.html) · [Como as regras funcionam](METODO.md) · [Protocolo](PROTOCOLO.md) · [Escolha de parâmetros](AJUSTE.md) · [Reposição dos equipamentos](REPOSICAO.md)

**A pergunta deste caderno é quanto da cesta chega a cada grupo de famílias.** A [comparação dos usos de um recurso](../../../Calculo%20e%20Conhecimento.md) enfrenta outra questão. Aqui cada instituição usa informações, compromissos de entrega e critérios de investimento que podem mudar o resultado.

O Cibcom de referência cobriu mais da cesta que o mercado protegido nas 32 combinações de ambiente e teto de trabalho. Com o teto de 90%, a diferença média foi de 4,13 pontos percentuais. Uma parte importante depende das regras de consumo e de reposição. Quando cada um escolheu a própria política e todos tiveram de manter a mesma capacidade, em outra amostra, a diferença foi de 0,29 ponto. O Cibcom atendeu melhor os mínimos alimentares do primeiro quinto. O mercado protegido entregou mais dos outros 58 bens a esse grupo.

Comparamos **economias simuladas**, com 69 bens, oferta de trabalho fixa e remunerações hipotéticas. A [síntese no site](../../../docs/comparacao.html) apresenta as principais medidas. O painel permite abrir cada ambiente e conferir as situações em que o resultado muda.

## O que cada um poderia saber

O Cibcom conhece pedidos registrados, estoques, retiradas e entregas das unidades da própria rede no fechamento do dia. Ele não conhece os pedidos de amanhã nem a produção de uma economia concorrente. Os mercados de referência conhecem registros próprios com cinco dias de atraso. Também simulamos as duas versões do mercado, protegido e voluntário, recebendo como sinal de demanda somente as cotações com 15 dias de atraso. Um concorrente em rede tem os mesmos relatórios do dia e o mesmo acesso às técnicas do Cibcom.

Nenhum regime escolhe hoje quantas horas trabalhar olhando o que outro regime usará amanhã. Tetos, regras e direitos são definidos de antemão. O avaliador compara os registros encerrados usando a mesma sequência de preferências, oportunidades técnicas e choques nos dois lados. Os cálculos retrospectivos de comparação não voltam para os produtores.

## A comparação principal

Médias de 900 dias em oito ambientes com 24 sequências por ambiente, a 90% da dotação de trabalho. A coluna de falta mede somente os dias 180 a 239. Ela informa a fração média não atendida dos 11 mínimos no primeiro quinto da distribuição inicial de salários. Valores menores indicam menos privação. O trabalho por cesta corrige a variação de estoque e inclui uma estimativa do tempo de busca. A capacidade inicial era 1,15 cesta por dia.

| Arranjo | Cesta geral | Primeiro quinto | Falta dos mínimos | Trabalho por cesta | Capacidade final |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cibcom | 87,73% | 74,33% | 0,43% | 1,026 | 1,094 |
| Mercado protegido | 83,60% | 68,20% | 1,56% | 1,083 | 1,125 |
| Firmas com venda pública voluntária | 81,09% | 65,77% | 10,60% | 1,111 | 1,166 |
| Só preços e segredo, protegido | 83,30% | 67,86% | 2,04% | 1,090 | 1,119 |
| Só preços e segredo, voluntário | 82,95% | 67,22% | 0,84% | 1,092 | 1,122 |
| Protegido com rede e técnicas abertas | 84,06% | 68,88% | 1,47% | 1,077 | 1,130 |

As versões “só preços e segredo” mudam **dois mecanismos**. O teste isolado de cada um está nas [médias](dados/medias.csv), no bloco `mecanismos`. As firmas de venda voluntária podem recusar a compra pública. No protegido, um contrato impõe o fornecimento básico. Em ambos os mercados, os lotes adicionais dependem da margem prevista. Neste caderno as lojas anunciam uma cotação comum por bem. O teste anterior em que as firmas definem preços próprios mede outra instituição.

A vantagem de cobertura do Cibcom sobre o protegido foi de 4,13 pontos, com faixa simultânea de 95% de +4,01 a +4,25. Em relação ao mercado em rede aberta, a diferença foi de +3,67 pontos, com faixa de +3,57 a +3,78. Reamostramos as mesmas 24 sequências em conjunto. As faixas simultâneas cobrem as 120 comparações desta edição do [protocolo](PROTOCOLO.md) e medem a variação dos sorteios sob as hipóteses adotadas.

**Quem perde?** No quinto superior, o Cibcom cobriu 95,41% da cesta e o protegido, 97,98%. A conta sem remuneração de trabalho teve cobertura de 46,07% no Cibcom e 99,42% no protegido. Na regra de referência do plano, esse grupo recebe o piso alimentar e participa da parcela igual dos vales. A atribuição de direitos a quem não trabalha é decisiva para essa comparação. O modelo não distingue aposentadoria, incapacidade, cuidado não remunerado e outras razões para não receber salário.

**O controle de renda custa alguma coisa?** Com a mesma verba nominal de cada grupo definida antes das compras, o Cibcom cobriu 88,44% da cesta e o leilão com rede e técnicas abertas, 87,55%. A cobertura dos demais 58 bens no primeiro quinto contribuiu com 45,81 e 45,93 pontos da cesta, respectivamente. O garantidor do mercado terminou devendo o equivalente a 44,53 dias da dotação nominal de referência. Tratar essa verba como uma regra fiscal sustentável exigiria indicar quem financia o desequilíbrio. No plano, a falta de oferta pode deixar vales sem uso.

**E com o mesmo esforço efetivo?** Nas faixas em que há observações dos dois lados, interpolamos apenas entre tetos consecutivos. Incluindo a busca, o Cibcom cobriu de 2,72 a 5,34 pontos a mais que o protegido em níveis de esforço de 87% a 98%. Diante do mercado em rede aberta, a diferença a favor do Cibcom vai de 2,31 a 4,97 pontos nas comparações de 87% a 97%. Consulte os [pontos interpolados](dados/horas_comuns.csv) e as [metas alcançáveis sem interpolar](dados/fronteira.csv). Uma estimativa entre tetos não representa uma execução adicional.

## Quanto vale receber o aviso primeiro?

No dia 180, chega à loja apenas 70% do volume previsto dos bens atingidos pela interrupção logística. Comparamos cada trajetória com outra, do mesmo arranjo, em que essa interrupção não ocorreu. A comparação é feita após as duas execuções. As datas coincidiram nas 24 sequências.

| Sinal | Notícia disponível | Primeira encomenda diferente | Primeiro volume diferente previsto para entrega |
| --- | ---: | ---: | ---: |
| Rede do Cibcom ou mercado em rede | 180 | 180 | 210 |
| Registros locais após cinco dias | 185 | 190 | 220 |
| Cotações após 15 dias | 195 | 200 | 230 |

Os pedidos são revistos a cada dez dias e os produtos mais rápidos exigem outros trinta. O dia 180 coincide com uma revisão. Com a data do choque distribuída uniformemente entre as dez posições do calendário, a espera média até a primeira revisão possível seria 4,5, 9,5 e 19,5 dias, respectivamente. Esse último cálculo é de calendário. A produção efetiva depende da decisão tomada. O [diário](dados/diario.csv.gz) traz uma sequência e o [relógio](dados/relogio.csv) traz os pares de todas as sequências.

No teste de mecanismos com **16 novas sequências**, manter apenas a interrupção logística e atrasar o relatório da rede do Cibcom mudou a falta dos mínimos do primeiro quinto de 0,44% no mesmo dia para 1,22% com cinco dias e 2,42% com quinze. Com acesso somente às cotações após quinze dias, a falta chegou a 3,75%. As coberturas gerais de 900 dias com a rede nos três atrasos ficaram entre 87,85% e 87,89%. O tempo de comunicação fez diferença no dano localizado.

O protegido também pode receber o sinal mais cedo. No mesmo corte logístico, com registros locais, a falta foi de 2,83% no próprio dia e 2,73% com cinco dias. A perda de uma entrega pode estimular reposição para o piso e reduzir o retorno das vendas adicionais. Uma notícia mais rápida não corrige por si só uma reação inadequada.

## Que diferença fazem a informação, o prazo e a técnica?

No leilão protegido, cruzamos três mudanças em oito combinações. Cada linha da tabela tira a média dos quatro pares que diferem em uma única regra. São quatro ambientes, 16 sequências e teto de 90%. As diferenças são expressas em pontos percentuais.

| Mudança isolada | Cesta geral | Primeiro quinto | Falta dos mínimos | Trabalho poupado pela técnica |
| --- | ---: | ---: | ---: | ---: |
| Consolidar registros das três unidades | +0,016 | +0,038 | +0,006 | −0,022 |
| Tirar cinco dias de atraso | +0,082 | +0,025 | +0,045 | −0,007 |
| Abrir a técnica em vez de esperar a licença | +0,386 | +0,601 | −0,123 | +1,196 |

A coluna de trabalho mostra a economia bruta para o volume produzido. O efeito da rede isolada sobre a cobertura geral foi muito pequeno. A loja de cada bem já reúne a procura de todas as famílias antes de atribuir as vendas às três linhas. Isso limita a variedade de informações locais que a rede pode revelar. O [fatorial](dados/fatorial.csv) também traz interações entre pares de mudanças e intervalos de 95%.

No protegido com registros locais, 99,82% das unidades elegíveis usavam uma técnica aberta em até 180 dias, contra 33,28% com licença após exclusividade e 33,27% com segredo. Em 360 dias, a licença alcançou 99,77% e o segredo permaneceu em 33,31%. Uma licença imediata atingiu 99,78% já em 180 dias. Nesse teste, o prazo de exclusividade pesou mais que a cobrança de royalties.

O efeito também existe dentro do Cibcom. Mantendo a informação do próprio dia, a cobertura média nos quatro ambientes foi de 87,93% com técnicas abertas, 87,28% com licença após 180 dias e 86,84% com segredo. O acesso aberto ainda exige gastar trabalho na implantação.

## Quem se apropria do produto?

No leilão protegido da comparação principal, atribuímos 60% das participações privadas ao grupo de 1% sem remuneração direta do trabalho. A parcela dos bens retirados se forma endogenamente. Ela depende do que as firmas pagam, dos impostos e transferências, da poupança, da quantidade disponível e dos preços.

| Medida na referência de 90% das horas | Parcela |
| --- | ---: |
| Aluguéis, juros e dividendos de todos os proprietários na renda monetária bruta | 21,72% |
| Renda bruta do grupo sem salário na renda monetária bruta | 13,03% |
| Renda disponível do grupo no total adicional | 8,83% |
| Bens retirados pelo grupo nas retiradas totais, incluindo o piso | 6,83% |
| Retiradas do grupo em relação à produção iniciada | 6,80% |
| Depósitos do grupo no total dos depósitos das famílias ao final | 13,19% |
| Patrimônio parcial do grupo na abertura e no fechamento | 55,27% → 55,25% |

O 1% retirou uma parcela dos bens muito acima de seu peso populacional. A maior parte do patrimônio parcial desse grupo já estava presente no início, por hipótese. Confundir esse saldo com o fluxo de bens retirados daria a impressão de que o grupo consumiu a maioria da produção.

No bloco separado de propriedade, com 960 trajetórias, a maior parcela das retiradas foi 37,23% e a maior parcela em relação à produção iniciada foi 36,76%. O extremo atribuiu ao grupo todo o capital privado, aumentou o aluguel, reduziu o salário-base, elevou os dividendos e zerou a parcela distribuída por pessoa. Em 62 trajetórias, todas nessa hipótese extrema, os depósitos do grupo superaram metade dos depósitos das famílias. Em 640 trajetórias, o grupo encerrou com mais de metade do patrimônio parcial. Em todas elas, já possuía essa maioria na abertura.

O mercado secundário de participações foi pouco ativo. Só vende quem precisa recompor uma reserva de quinze dias. Quando o grupo começou com 25% ou 60%, sua participação não mudou nesse teste. Partindo de 1%, a participação final média ficou entre 1,002% e 1,004%, conforme o regime. A troca entre grupos modelada aqui é insuficiente para avaliar uma dinâmica histórica de concentração. Heranças, compra de empresas, poder de monopólio, imóveis e valorização de ativos ficam fora do modelo. Veja as [contagens de maioria](dados/maioria.csv).

## Cada instituição escolhe a própria política

Depois dos primeiros resultados, testamos se o resultado mudaria com [o mesmo orçamento de busca](AJUSTE.md). Esse ensaio é exploratório e adicional ao protocolo inicial. O Cibcom, o mercado protegido e o mercado de venda voluntária receberam doze combinações de parâmetros e escolheram usando só o próprio treino. A escolha ficou [gravada](dados/escolhas.json) antes de observar o conjunto de avaliação.

Todos escolheram distribuir por pessoa a totalidade da verba adicional e usar ganho mensal de quantidade de 0,5. O ajuste diário do preço de balcão ficou em 0,003 no Cibcom e em 0,001 nos mercados. Em 16 sequências de teste separadas, teto de 90%, oito ambientes e 900 dias, os resultados foram os seguintes.

| Arranjo | Cobertura de partida | Cobertura com ajuste | Primeiro quinto após ajuste | Falta após ajuste | Capacidade final |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cibcom | 87,74% | 91,21% | 91,60% | 0,30% | 1,090 |
| Mercado protegido | 83,62% | 90,73% | 90,35% | 0,83% | 1,123 |
| Venda voluntária | 81,10% | 88,84% | 88,35% | 9,14% | 1,172 |

A venda pública voluntária excedeu o limite de 3% de falta em todas as alternativas do treino. Reportamos a opção de maior cobertura mesmo assim. Diante do protegido, a diferença do Cibcom ajustado foi de +0,48 ponto de cobertura geral, com intervalo pareado pontual de 95% de +0,40 a +0,55. No primeiro quinto a diferença foi de +1,25 ponto e a falta dos mínimos foi 0,53 ponto menor. O Cibcom gastou cerca de 0,010 unidade de trabalho a menos por cesta coberta e terminou com 0,034 cesta por dia a menos de capacidade.

O Cibcom cobriu mais da cesta geral em sete dos oito ambientes. No cenário de erro de previsão, o protegido teve média ligeiramente maior. A diferença do Cibcom foi de −0,02 ponto, com intervalo de −0,12 a +0,09. A média geral depende dos pesos dos cenários. Consulte a [avaliação](dados/avaliacao.csv) e os [contrastes pareados](dados/ganhos.csv).

**A ressalva comportamental é decisiva.** Os grupos fornecem trabalho em quantidade fixa e as firmas continuam escolhendo pela margem mesmo se todo o rendimento disponível for redistribuído. A cobertura também limita o valor de receber mais que a meta de cada bem. Essas hipóteses tornam a distribuição igual particularmente eficaz para essa medida. A rodada não demonstra que a oferta de trabalho e o esforço de inovação sobreviveriam à mesma regra em uma economia real.

## Onde o resultado pode falhar

Nos testes de custo e de informação, médias de interrupção logística e choques combinados, o Cibcom de referência cobriu 87,36% da cesta com 0,48% de falta dos mínimos. Há três resultados importantes para o desenho do sistema.

- **Registrar poucos pedidos pode inverter o resultado alimentar.** Ao registrar 20% das tentativas frustradas e subestimar as quantidades em 15%, a falta subiu a 7,70%. O protegido de referência teve 2,83% de falta nos mesmos ambientes. Os dois erros foram introduzidos juntos. Sem reserva de alimentos, mantendo os demais parâmetros, o Cibcom teve 4,17% de falta.
- **Observar a fila não garante uma decisão melhor.** Com custo administrativo de 1,2% das horas, a regra que reduziu parte da reserva e reviu prioridades diante de pedidos frustrados elevou a falta de 0,57% para 2,45% em relação ao controle de mesmo custo. O primeiro quinto também perdeu cobertura. Essa regra não foi incorporada ao projeto.
- **O custo da coordenação pode consumir a vantagem.** Com gestão usando 5% das horas do Cibcom, a cobertura caiu para 83,83%, próxima dos 83,53% do protegido com o custo de referência de 0,6%. As firmas de mercado também são sensíveis a parâmetros. No protegido, elevar o ganho diário dos preços de 0,001 para 0,012 reduziu a cobertura de 83,53% para 75,39% e produziu episódios recorrentes de insolvência. Um mercado instável sob essa regra não estabelece que todos os mercados sejam instáveis.

O teste de calendário separa a velocidade da notícia da frequência das decisões. Em 450 dias, a revisão diária do Cibcom reduziu a falta dos mínimos de 0,58% para 0,34% em comparação à revisão a cada dez dias. A cobertura média caiu de 87,01% para 85,02%. A revisão mensal obteve 86,78% de cobertura e 1,09% de falta. A hipótese de resposta instantânea não resolve a escolha de quanto e quando encomendar.

No bloco de direitos, usar uma composição aproximada com quatro grupos de alimentos da POF resultou em 87,71% de cobertura geral no Cibcom e 83,61% no protegido. Os demais bens e as tecnologias continuam simulados. A retirada gradual da parcela igual de 35% da verba comum reduziu o atendimento do primeiro quinto no Cibcom de 77,27% para 66,69% nos últimos 180 dias, em comparação a manter a parcela. A hipótese de direitos permanentes tem consequências materiais.

## O que muda em 3.600 dias

Com as mesmas oportunidades de pesquisa e os parâmetros de partida, a simulação longa cobriu dois ambientes de crise com dez sequências cada. Cada arranjo ensaiou 345 processos, com 238,5 êxitos em média. O Cibcom cobriu 90,77% da cesta ao longo do período e 89,09% nos últimos 180 dias. O protegido cobriu 85,85% e 85,93%, respectivamente. A capacidade final foi de **0,923 cesta por dia no Cibcom e 1,237 no protegido**, partindo de 1,15.

A rede pode disseminar bem o que já foi descoberto e ainda investir pouco em equipamento. No modelo de partida, a expansão no Cibcom depende da pressão da demanda prevista sobre a capacidade instalada. Esse sinal pode não disparar mesmo com depreciação acumulada. A firma usa a margem esperada e o caixa. A comparação com capacidades finais diferentes precisa dessa ressalva.

Quando cada sistema decide se pesquisa, os resultados mudam com o retorno exigido. Ao custo de 2,5 dias de referência por tentativa, o Cibcom financiou 344,95 ensaios, o protegido com licenças 309,80 e o mercado em rede aberta 149,45. Ao custo de 3,5 dias, a versão em rede aberta não financiou nenhum ensaio. Isso expõe uma hipótese decisiva do teste. Uma firma conta apenas a economia própria e o licenciamento esperado. O Cibcom estima o ganho das três unidades. A pesquisa em consórcio, o financiamento público e os retornos privados por outras vias podem mudar essa comparação.

## Quanto muda ao repor os equipamentos?

A perda de capacidade motivou [um teste adicional](REPOSICAO.md) com novas sequências e as regras já escolhidas. O teto continuou em 90% das horas. Manter exatamente a capacidade inicial de cada linha custa 0,23% da dotação de trabalho e os respectivos insumos. Nessa condição, nenhum sistema pode expandir a capacidade. Todos encerram com equipamento para 1,15 cesta por dia.

| Capacidade fixa, 900 dias, oito ambientes | Cesta geral | Primeiro quinto | Falta dos mínimos, dias 180 a 239 | Trabalho por cesta |
| --- | ---: | ---: | ---: | ---: |
| Cibcom | 91,08% | 91,49% | 0,30% | 0,989 |
| Mercado protegido | 90,79% | 90,33% | 0,82% | 0,998 |
| Venda voluntária | 89,19% | 88,71% | 9,03% | 1,013 |

**Qual o efeito de exigir a mesma capacidade?** Com as mesmas 12 sequências, a diferença de cobertura do Cibcom diante do mercado protegido foi de +0,48 ponto com as decisões de investimento originais, +0,46 com reposição mínima e liberdade de expansão e +0,29 com capacidade fixa. Neste último caso o intervalo pareado de 95% vai de +0,19 a +0,39. As faixas deste ensaio são pontuais, com 4.000 reamostragens das sequências.

**O que chegou ao primeiro quinto?** Com capacidade fixa, o Cibcom cobriu 1,17 ponto a mais da cesta do grupo, com intervalo de +1,07 a +1,26. Os alimentos contribuíram com um ganho de 2,91 pontos e os demais bens com uma perda de 1,75 ponto. O ganho líquido usa os valores sem arredondamento. A falta dos mínimos nos dias 180 a 239 foi 0,52 ponto menor, com intervalo de −0,54 a −0,50. Nos piores 60 dias consecutivos, a cobertura média do grupo foi melhor no mercado protegido, 84,81% diante de 84,26% no Cibcom.

**Qual foi o custo?** A diferença de trabalho por cesta foi de −0,0089 a favor do Cibcom, com intervalo de −0,0102 a −0,0075. Esse cálculo inclui o tempo estimado de busca e a correção pelos estoques. O esforço produtivo médio ficou próximo de 90% nos dois lados. O volume físico total das retiradas, que inclui as quantidades acima da meta individual, correspondeu a 93,00% da cesta-base no Cibcom e 92,09% no protegido.

**E se a depreciação continuar por 3.600 dias?** Nas dez sequências adicionais com choques combinados e interrupções repetidas, o Cibcom de partida passou de 90,89% para 92,70% de cobertura ao exigir reposição mínima e permitir expansão. A capacidade final passou de 0,923 para 1,153. No mercado protegido a cobertura passou de 85,92% para 86,07% e a capacidade de 1,245 para 1,344.

Com os parâmetros ajustados e capacidade fixa, o Cibcom cobriu 95,91% nesses dois ambientes e o mercado protegido, 95,37%. A diferença média foi de +0,54 ponto, com intervalo de +0,40 a +0,69. O Cibcom usou mais trabalho, 86,37% da dotação contra 85,81%, e teve custo menor por cesta, 0,899 contra 0,902. Nos últimos 180 dias, o mercado protegido cobriu 99,06% e o Cibcom, 98,09%. O horizonte da comparação importa.

## Onde termina esta rodada

As regras simples de reposição tornam visível o custo de conservar a capacidade. Uma decisão real depende também da confiabilidade dos equipamentos, da vida útil e das condições de cada oficina. O [programa de verificação](../../../Programa%20de%20Verificacao.md) dá prioridade à observação dessas decisões.

Também é preciso medir quem deixa de registrar um pedido por falta de renda, privacidade ou desistência. A combinação de pedidos e saldos dá ao Cibcom um caminho para lidar com escassez. A experiência com sub-registro mostra quanto a qualidade dessa informação importa. O [método](METODO.md#o-que-falta-medir) propõe dados e observações de campo para confrontar a previsão com decisões e entregas reais.

## Como reproduzir

O painel abre diretamente no navegador, sem servidor nem acesso à internet. Esta edição reúne 13.336 trajetórias do protocolo, 1.152 execuções de treino, 768 de teste exploratório e 1.224 do controle de reposição, totalizando 16.480 execuções. Tratar dias ou trajetórias que compartilham os mesmos sorteios como observações independentes superestimaria a precisão.

Use Python 3.12 com as versões de NumPy e SciPy do arquivo `requirements.txt`. No PowerShell, a partir de `prototipos/comparacao-br`, use o ambiente instalado ou crie um novo.

```powershell
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m unittest discover -s instituicoes/tests
./.venv/Scripts/python.exe -m instituicoes --etapa conferir
./.venv/Scripts/python.exe -m instituicoes --etapa repetir
```

A verificação confere assinaturas, regras, contagens, balanços de cada trajetória, cronologia, pareamento, estimativas e a correspondência do painel com as tabelas. A repetição refaz uma amostra em outra ordem, inclusive os seis diários e as escolhas do ensaio suplementar.

Para inspecionar uma única economia, altere os parâmetros no comando. A saída em JSON mostra a regra e o resultado. A opção `--quota` usa fração entre 0 e 1. Os exemplos mantêm o piso contratado e trocam o sinal e a técnica.

```powershell
./.venv/Scripts/python.exe -m instituicoes --etapa exemplo --sistema cibcom --cenario supply_cut --atraso 0 --revisao 10
./.venv/Scripts/python.exe -m instituicoes --etapa exemplo --sistema precos_piso --cenario supply_cut --atraso 15 --acesso segredo --quota 0.60
./.venv/Scripts/python.exe -m instituicoes --etapa exemplo --sistema leilao --cenario supply_cut --canal rede --atraso 0 --acesso aberto
```

Para refazer todas as trajetórias e compor outro painel em uma pasta separada, execute o comando abaixo. A quantidade de processos pode ser ajustada. O argumento `--retomar` permite aproveitar os lotes do protocolo principal já concluídos com o mesmo código e o mesmo protocolo. Para uma repetição independente, use uma pasta nova para esses lotes ou omita a opção.

```powershell
./.venv/Scripts/python.exe -m instituicoes --etapa tudo --out scratch/instituicoes --jobs 8 --retomar scratch/lotes
```

As etapas `medir`, `busca`, `reposicao` e `analisar` podem ser chamadas nessa ordem com a mesma pasta `--out`. A reprodução integral envolve milhares de otimizações por cenário. Para explorar premissas, a etapa `exemplo` é suficiente.

| Arquivo | Conteúdo |
| --- | --- |
| [Protocolo legível por máquina](dados/protocolo.json) e [busca](dados/busca.json) | Calendários, sementes, arranjos completos, restrições e assinaturas. |
| [Trajetórias](dados/trajetorias.csv.gz), [médias](dados/medias.csv) e [pares](dados/pares.csv) | Medidas por realização, médias por ambiente e diferenças antes do ajuste. `media` dá o mesmo peso a cada ambiente do bloco. |
| [Diário](dados/diario.csv.gz), [relógio](dados/relogio.csv) e [datas medianas](dados/tempos.csv) | Seis séries diárias da interrupção e comparação com a referência sem perda. |
| [Fatorial](dados/fatorial.csv) e [demais contrastes](dados/contrastes.csv.gz) | Alterações isoladas, interações e cenários de sensibilidade. O sinal em `a-b` indica o valor de `a` menos o de `b`. |
| [Fronteira](dados/fronteira.csv) e [horas comuns](dados/horas_comuns.csv) | Menor esforço entre os tetos observados e diferenças interpoladas no intervalo coberto. Uma linha sem valores indica meta fora da grade. |
| [Maioria](dados/maioria.csv) | Quantas sequências superam metade da renda, das retiradas, dos depósitos ou do patrimônio. |
| [Treino](dados/treino.csv.gz), [candidatas](dados/candidatas.csv), [escolhas](dados/escolhas.json) | Busca separada de cada instituição, incluindo regras descartadas. |
| [Teste](dados/teste.csv.gz), [avaliação](dados/avaliacao.csv) e [ganhos](dados/ganhos.csv) | Avaliação em novas sequências. As faixas dessa etapa são pontuais. |
| [Equipamentos](dados/conservacao.csv.gz), [reposição](dados/reposicao.csv) e [diferenças](dados/diferencas_reposicao.csv) | Conservação de capacidade inicial em novas sequências. Ver o [protocolo adicional](REPOSICAO.md). |

Os arquivos com final `.csv.gz` são tabelas CSV comprimidas com gzip. O [método](METODO.md) descreve as unidades, o significado de cada coluna e os limites de uso. Os arquivos de evidência ficam cobertos por [SHA256SUMS](SHA256SUMS).
