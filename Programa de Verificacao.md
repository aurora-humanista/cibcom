# Programa de Verificação

A primeira rodada de simulações está concluída. A [síntese de cálculo e conhecimento](Calculo%20e%20Conhecimento.md) liga cada pergunta aos resultados e às ressalvas. Os protótipos permitem conferir o raciocínio e encontrar casos em que uma regra falha. Este programa distingue o que já foi observado nos modelos, as hipóteses de trabalho e o que exige observar pessoas e instituições.

## Balanço desta etapa

| Pergunta | Já verificado nos exemplos | Evidência que ainda falta |
| --- | --- | --- |
| Como comparar técnicas e obras? | [Minério](docs/experimentos.html#escassez) e [ferrovia](docs/experimentos.html#investimento) permitem medir o custo de renunciar a outro uso nas datas em que os recursos são necessários. | Custos e prazos efetivos de alternativas propostas em unidades reais. O resultado da opção recusada continua estimado. |
| Como uma decisão local pode revisar o plano? | [Ensaio do ramal e previsões](docs/experimentos.html#iniciativa) separam o valor de uma ideia dos interesses de quem a apresenta. | Quantas propostas deixaram de chegar, quem pôde agir e quanto tempo e trabalho custou verificar o dado. |
| O que ocorre quando a procura muda? | [Loja](docs/experimentos.html#consumo) e [cesta](docs/experimentos.html#estabilidade) revelam procura oculta e casos de ajuste incompleto. | Horários, perdas, filas, desistências, substituições e entregas observados de ponta a ponta. |
| Há tempo e trabalho suficientes? | A [medição computacional](docs/experimentos.html#escala) cobre duas operações. A [conta distributiva](docs/experimentos.html#distribuicao) ultrapassa o teto na referência. | Tempo do processo completo, disponibilidade efetiva de trabalho e parâmetros distributivos que a população aceitaria. |

**Quando repetir um teste.** Uma falha reproduzível, uma mudança de regra ou novos dados que permitam distinguir hipóteses justificam repetir a simulação. A [comparação com mercados](avaliacoes/mercado/README.md) tem protocolo próprio. A possibilidade de fazer um cálculo e o desempenho relativo dos sistemas são perguntas distintas.

As frentes abaixo são o programa de pesquisa. Cada resultado alcançado está identificado pelo respectivo relatório. Os itens restantes são propostas de verificação.

## 1. Simulação com matrizes de insumo-produto reais

**Dados.** Matriz de Insumo-Produto do Brasil 2015 (IBGE, Contas Nacionais n. 62, 2018) e bases multirregionais públicas (EXIOBASE, WIOD, OECD ICIO) com resolução setorial semelhante; dados de horas trabalhadas por setor (PNAD Contínua, Contas Nacionais); dados de emissões e uso de água por setor.

**O que calcular.**
1. Horas embutidas H por setor/produto e custos de plano P*.
2. A dedução d implícita na estrutura atual: fração das horas destinada a investimento, administração, serviços públicos e transferências. Verificar se a equação de fechamento (1 − d)·Σ mᵢhᵢ + B·N − ΔS = Σ FAAⱼHⱼQⱼ fecha com B e ΔS de magnitudes plausíveis.
3. FAA normalizado por classe de impacto (emissões, água) e seu efeito sobre custos relativos; reproduzir com dados brasileiros o resultado de Dapprich (2023) de que a valoração por custo de oportunidade dá mais peso a objetivos ambientais que o valor-trabalho puro.
4. Choques de demanda, de oferta importada e de capacidade, inclusive remoção de um nó. Medir tempo de estabilização, oscilação, faltas, perdas e diferença para o melhor remanejamento viável sob os sinais observados. O [convergence-br](prototipos/convergence-br/GUIA.md) cruza o ajuste diário da loja com a revisão da cesta em cenários sintéticos sobre a estrutura de 2015 e mede separadamente o abastecimento e a estabilidade.
5. Restrições de mínimos: custo em horas de garantir os Mínimos Cibercomunistas por domínio, e sua compatibilidade com o d resultante.

**Como comparar com mercados.** A [análise de estabilidade](Replanejamento%20do%20Consumo.md#5-o-que-significa-estabilizar) distingue a existência de um equilíbrio, a aproximação a ele e a resposta a novos choques. Para comparar os mecanismos, mantenha iguais os recursos disponíveis, os estoques iniciais, as tecnologias, os prazos e os choques. Defina como se mede a necessidade das famílias em ambos. Registre quantidades recebidas, dias de falta, filas, substituições, perdas e tempo de recuperação por produto e grupo de famílias. Observe também quem deixa de obter o produto quando sobe o preço ou o pedido em vales. Uma média agregada pode esconder a exclusão de um grupo. O ensaio original de estabilidade com 69 bens estuda o ajuste interno. Os [ensaios comparativos com 69 bens](prototipos/comparacao-br/README.md) já medem parte desses efeitos em cenários simulados.

**Limitação.** A resolução setorial de uma matriz nacional permite examinar a coerência macro e o comportamento das regras nessa agregação. A operação de uma rede de unidades exige dados mais detalhados.

## 2. Simulação baseada em agentes

**Regime de incentivos.** Centenas a milhares de nós, cada um com uma estratégia de reporte (honesto, subdeclaração de capacidade, superdeclaração de insumos, recusa estratégica), submetidos às regras de [Verificação e Incentivos](Verificacao%20e%20Incentivos.md): partida dobrada, comparação de coeficientes, prêmios tabelados, prazos, redundância, metas por comparação, regime especial. Medir: folga declarada agregada ao longo do tempo; taxa de detecção; convergência do plano sob ruído e má-fé realistas; ponto em que a folga deixa de compensar.

**Carga decisória.** População simulada com custos de atenção heterogêneos, submetida às regras de [Democracia Direta Digital](Democracia%20Direta%20Digital.md) (lei de parâmetros, decisão por exceção, delegação por tema com teto, minipúblicos, teto de atenção). Medir: participação efetiva versus quórum; concentração de delegações; frequência de dissoluções; captura por minorias mobilizadas.

**Esteira de entrada.** Propostas com qualidade heterogênea entrando pelos portões de [Inovação e Entrada](Inovacao%20e%20Entrada.md). Medir: taxa de entrada de bens novos, taxa de saída automática, uso do orçamento de experimentação, viés do sorteio ponderado.

## 3. Experimento em escala reduzida

Uma rede de cooperativas reais operando com uma implementação do SACCI e vales internos, dentro da legalidade vigente, como já fazem redes de economia solidária com moedas sociais. É o único lugar onde se testa o que nenhuma simulação alcança: se as pessoas registram, contestam, delegam e sorteiam como o desenho supõe. Medir: qualidade dos registros, uso dos canais de contestação, participação nas decisões, tamanho da troca informal.

## 4. Critérios de refutação

| Resultado | O que refuta |
|---|---|
| A equação de fechamento só fecha com um d que a população plausivelmente não aceitaria, ou com B abaixo de qualquer piso decente | O desenho distributivo |
| O ajuste da loja e da cesta oscila de modo persistente, ou se imobiliza apesar de ganhos materiais de remanejamento, sob choques comparáveis aos de cadeias reais | A regra de ajuste ou seus parâmetros precisam de revisão |
| A decisão de hoje depende de informação que só chegou amanhã, uma obra consome o estoque da outra ou a enumeração independente encontra plano de custo menor | A implementação do cálculo de investimento |
| A vantagem de inflar a procura persiste mesmo com avaliação independente, ou o custo das verificações supera o trabalho que evitam | A regra de previsão e os controles adotados naquele contexto |
| O material liberado na contabilidade não chega ao próximo uso, sem correção no prazo | A execução da revisão e o regime de nós críticos |
| A folga declarada cresce com o tempo apesar das regras de incentivo | A resposta a Kornai é insuficiente |
| A participação cai abaixo do quórum em poucos meses no experimento, ou as delegações se concentram em poucos | A carga decisória está subestimada |
| Os Mínimos não cabem no d resultante sem sacrificar o consumo individual a níveis inaceitáveis | O piso material é incompatível com a estrutura produtiva atual e exige plano de longo prazo |
| A troca informal no experimento supera uma fração relevante do consumo | O custo de equilíbrio não está lendo preferências |

Cada uma dessas falhas é observável. É assim que "coerente" se converte em "viável" — ou não.

## 5. Organização

- Repositório de simulação público, com os dados, o código e os resultados reproduzíveis.
- Resultados publicados por frente, com os parâmetros usados ([Parâmetros](Parametros.md)).
- Revisão aberta: qualquer pessoa pode reproduzir, contestar e propor cenários.

## 6. Escolha e revisão de investimentos

O [experimento da ferrovia](prototipos/investimentos/GUIA.md) calcula a alocação de equipes e aço entre transporte e secagem, com uma sondagem intermediária. Permite forçar uma decisão com a informação da época e comparar os desfechos. Mede o valor de um ensaio da oficina e o custo de um atraso na devolução do aço. Em um teste, o próprio proponente escolhe a declaração que mais lhe convém. Em outro, seis regras recebem os mesmos 320 corredores sintéticos. Os controles incluem um viés comum aos avaliadores.

Uma verificação de campo precisa registrar previamente grupos de casos comparáveis, fontes de confirmação, prazos e regra de apuração. Acompanhar também propostas recusadas, tempo até o ensaio, desistências, concentração das aprovações, serviço de fato prestado, horas de verificação e intervalo até os recursos liberados chegarem a outro uso. Onde for possível testar duas técnicas em unidades comparáveis, combinar previamente a distribuição dos pilotos. Se houver só uma execução, identificar como estimativa o desempenho da alternativa recusada.

O [protocolo de responsabilidade](Investimento%20e%20Responsabilidade.md) especifica quem responde por cada registro. A simulação não mede a disposição de inovar, o custo real da fiscalização, a independência dos grupos ou o cumprimento de uma ordem contestada.

## 7. Acesso aos conselhos técnicos e controle da pauta

**Protocolo proposto.** A [prova de aptidão](Provas%20de%20Aptidao.md) deve distinguir uma solução inviável de uma solução que respeita as restrições e contraria a preferência do avaliador. Na tarefa da farinha, varie a distribuição entre padarias mantendo todas as restrições. Troque os nomes das unidades e a ordem das respostas. Registre aprovações indevidas, reprovações indevidas, divergências entre corretores e revisões que atingiram também quem não recorreu. Uma reprovação motivada apenas pela escolha entre duas distribuições admissíveis viola a regra.

**Sorteio e fiscalização.** Com a mesma lista e a mesma semente, trocar as notas de dois habilitados não deve mudar os titulares nem a ordem de suplência. Verifique a exclusão de participantes impedidos, a ausência de mandatos simultâneos e a possibilidade de reproduzir a seleção. Registre concentração por unidade de origem, recursos pendentes, vacâncias e tempo total de reposição. Uma concentração observada exige examinar também quem teve acesso à formação e à prova.

**Emendas.** Compare a [proposta da padaria](Elaboracao%20Democratica%20do%20Plano.md#5-a-emenda-da-padaria) com a mesma alteração sugerida pelo CDT. Mantenha iguais a capacidade, os insumos e as entregas. Verifique se a comparação inclui o trabalho adicional no transporte, se o parecer indica o efeito sobre cada bairro e se uma recusa permanece consultável. Registre o tempo gasto em assembleias, análise e correções. Responder às emendas demonstra que foram processadas. Medir quanto elas alteram o plano exige comparar as versões e as escolhas finais.

## 8. Contabilidade Social Geral

**Exemplo reproduzível.** A [planilha das padarias](docs/dados-contabilidade.csv) e o [guia](docs/trabalho.html#contabilidade-social-geral) usam dados fictícios. A soma deve dar 90 horas para 3.000 pães. A emenda libera três horas na padaria. Com uma, três ou quatro horas adicionais de transporte, deve resultar em 33, 35 ou 36 horas. Uma entrega obrigatória fora do prazo invalida a comparação como alternativa de atendimento equivalente.

**Protocolo de campo.** Escolher um produto comum a várias unidades e registrar de antemão a qualidade, os prazos, a base dos insumos e as regras de rateio. Antes de conhecer a apuração, guardar o plano e as estimativas de cada rota. Pedir ao conselho e a uma equipe independente que refaçam as contas. Comparar a previsão da rota executada com as entregas e as horas observadas. Registrar a cobertura, as divergências, o custo de coleta em horas e o tempo até a resposta a uma contestação.

**Falhas a procurar.** Introduzir uma remessa sem confirmação, uma baixa duplicada, uma perda sem saída aceita e uma retificação de período fechado. A apuração falha se omitir a pendência, contar o mesmo trabalho duas vezes, apagar as horas perdidas ou alterar a versão usada na decisão. Verificar se duas consultas permitem deduzir uma jornada individual. Em uma rede fechada com os mesmos coeficientes, conferir o total de trabalho direto e o incorporado à demanda final conforme a [identidade contábil](Contabilidade%20Social%20Geral.md#5-como-a-conta-local-se-liga-ao-plano-inteiro).
