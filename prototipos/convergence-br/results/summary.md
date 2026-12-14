# Resultados da simulação

O arquivo [economies.csv](economies.csv) contém 2.010 trajetórias de 69 bens. Os choques e os parâmetros de comportamento são sintéticos. O [guia](../GUIA.md) explica as unidades e os critérios.

## Replanejamento da cesta sem ruído

Revisão a cada 180 dias, janela de 90 dias e ganho de produção de 0,5. O dia indica o início da sequência final aprovada. O consumo é a média dos 3.600 dias, ponderada pelo trabalho da cesta de 2015.

| Cenário | Resultado | Dia | Distância final | Consumo | Saque em dias |
|---|---|---|---|---|---|
| Sem choque | Estabilizou | 180 | 0,000% | 100,000% | 0,000 |
| Mudança da procura | Estabilizou | 1440 | 0,033% | 99,973% | 0,000 |
| Corte de entregas | Estabilizou | 360 | 0,000% | 99,890% | 0,000 |
| Escassez persistente | Estabilizou | 1080 | 0,037% | 99,081% | 0,000 |
| Nova técnica na escassez | Estabilizou | 1080 | 0,039% | 99,079% | 0,000 |
| Choques simultâneos | Estabilizou | 1080 | 0,026% | 99,113% | 6,525 |

## Loja e produção separadas

Choques simultâneos, ruído de 5% e elasticidade estimada corretamente. Cada célula conta os casos aprovados nos mesmos 45 testes com janela de 30 dias. Variam as defasagens, os ganhos e as cinco sementes.

| Loja | Trocas simultâneas | Meta pela procura estimada |
|---|---|---|
| Procura estimada e entregas | 26 | 9 |
| Retiradas e entregas | 26 | 9 |
| Fila e faixa de estoque | 27 | 9 |

## Validação com outras sequências de procura

Mesmos choques, ganho de 0,5, prazos por classe, estimativas corretas e 20 novas sementes. A janela de observação é de 90 dias. As duas últimas colunas são medianas.

| Loja | Produção | Aprovados | Distância final | Consumo |
|---|---|---|---|---|
| Procura estimada e entregas | Trocas simultâneas | 20/20 | 0,576% | 99,138% |
| Procura estimada e entregas | Meta pela procura estimada | 20/20 | 0,690% | 98,816% |
| Retiradas e entregas | Trocas simultâneas | 20/20 | 0,576% | 99,138% |
| Retiradas e entregas | Meta pela procura estimada | 20/20 | 0,690% | 98,816% |
| Fila e faixa de estoque | Trocas simultâneas | 20/20 | 0,575% | 99,107% |
| Fila e faixa de estoque | Meta pela procura estimada | 20/20 | 0,695% | 98,803% |

## Ruptura severa

Durante 60 dias só chegam 30% das entregas de carnes e laticínios afetadas. Comparamos lojas mantendo as trocas simultâneas na produção. As medianas das cinco sementes cobrem o orçamento e a cesta inteiros nos dias de corte.

| Loja | VT que ficaram sem uso | Retiradas frente a 2015 |
|---|---|---|
| Procura estimada e entregas | 3,708% | 84,209% |
| Retiradas e entregas | 13,849% | 85,915% |
| Fila e faixa de estoque | 3,158% | 83,872% |

## Sensibilidade com ruído

Os limites das colunas se aplicam à distância até o melhor plano com os sinais atuais. Os demais critérios ficam fixos. A avaliação usa sempre os últimos 30 dias.

| Regra | Janela (dias) | Casos | Até 0,5% | Até 1% | Até 2% |
|---|---|---|---|---|---|
| Trocas simultâneas | 30 | 135 | 0 | 66 | 107 |
| Faixa de estoque | 30 | 135 | 0 | 21 | 79 |
| Só trabalho | 30 | 135 | 0 | 6 | 69 |
| Razão com duais | 30 | 135 | 0 | 0 | 0 |
| Uma direção | 30 | 135 | 0 | 0 | 0 |
| Trocas simultâneas | 90 | 135 | 0 | 87 | 110 |
| Faixa de estoque | 90 | 135 | 0 | 34 | 82 |
| Trocas simultâneas | 180 | 135 | 0 | 88 | 110 |
| Faixa de estoque | 180 | 135 | 0 | 8 | 46 |

## Estabilidade e consumo

Trocas simultâneas, 90 dias de observação e tolerância de 1%. O resultado classifica as últimas revisões. A coluna de consumo mostra a mediana das retiradas médias de cada simulação ao longo de 3.600 dias, ponderadas pelo trabalho da cesta de 2015. Uma média alta pode esconder faltas de produtos específicos.

| Resultado | Casos | Consumo mediano |
|---|---|---|
| Estabilizou | 87 | 99,138% |
| Produção em movimento | 25 | 99,779% |
| Ainda há troca vantajosa | 23 | 97,744% |

## Horizonte e hipótese do ajuste

Choque combinado sem ruído, janela de 30 dias. Cada distância usa os pedidos ao final do respectivo horizonte. Um valor menor em uma rodada longa ainda não demonstra convergência.

| Regra | Dia 3.600 | Dia 18.000 | Resultado no horizonte longo |
|---|---|---|---|
| Trocas simultâneas | 0,018% | 0,018% | Estabilizou |
| Faixa de estoque | 0,506% | 0,506% | Estabilizou |
| Só trabalho | 0,313% | 0,313% | Estabilizou |
| Razão com duais | 11,957% | 11,957% | Ainda há troca vantajosa |
| Uma direção | 4,763% | 1,099% | Ainda há troca vantajosa |

## Exemplo de P e Q

Raiz independente de P em 96,520395. O limite do teste linear local é 9,750688 para o ganho proporcional. A coluna final mostra o último P válido, mesmo quando o passo seguinte sai do domínio.

| Passo | Ganho | Resultado em 60 revisões | Desde | Último P |
|---|---|---|---|---|
| Proporcional | 1 | Sem estabilização no prazo | — | 96,520690 |
| Proporcional | 2 | Estabilizou | 39 | 96,520395 |
| Proporcional | 4 | Estabilizou | 16 | 96,520395 |
| Proporcional | 6 | Estabilizou | 7 | 96,520395 |
| Proporcional | 8 | Estabilizou | 21 | 96,520395 |
| Proporcional | 9 | Sem estabilização no prazo | — | 96,520404 |
| Proporcional | 10 | Sem estabilização no prazo | — | 100,543705 |
| Proporcional | 11 | Fora do domínio | — | 106,534872 |
| Proporcional | 12 | Fora do domínio | — | 103,705401 |
| Fixo | 4 | Ciclo | — | 100,000000 |

O maior resíduo absoluto nas verificações físicas e contábeis ficou em 1,1e-11 nas unidades internas do modelo, dentro da tolerância de 10⁻⁶.
