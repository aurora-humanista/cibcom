# Investimentos e responsabilidade

Dados ilustrativos. As horas são trazidas ao início do primeiro ano. O horizonte de referência é de seis anos, com desconto de 2% ao ano.

## Obras que disputam equipes

Com dez equipes, A poupa 90 h. B + C poupam 140 h em conjunto. Começar por A deixa de poupar 50 h. A comparação mantém a mesma disponibilidade de equipes.

## A ferrovia

A probabilidade inicial de carga alta é de 65%. A sondagem favorável a eleva para 88,14%. A desfavorável a reduz para 31,71%. Atendem-se os mesmos lotes de carga e a mesma secagem de grãos por todos os caminhos. A economia prevista do conjunto frente à estrada e à secagem existentes é de 186,50 h.

Sem investir, o custo previsto é 1168,36 h. Se a ferrovia for excluída e o secador puder ser trocado, o mínimo é 1114,51 h. Com todas as opções, cai para 981,85 h. Portanto, poder escolher a ferrovia vale 132,66 h frente ao melhor plano sem ela.

| Sondagem | Carga anual após a sondagem | Segundo ano | Economia do conjunto (h) |
|---|---:|---|---:|
| Desfavorável | 8 | Conservar a base | -87,32 |
| Desfavorável | 100 | Conservar a base | 225,26 |
| Favorável | 8 | Concluir a linha | -205,66 |
| Favorável | 100 | Concluir a linha | 377,05 |

Depois da sondagem desfavorável, concluir a linha custa 32,69 h a mais em expectativa que conservar a base por um ano. Se a carga depois for alta, concluir logo acaba poupando 151,79 h a mais que esperar. Essa informação só chega no terceiro ano.

## A proposta de ramal

| Carga baixa | Ganho se a técnica funcionar (h) | Ganho esperado do teste já descontadas 6 h (h) |
|---:|---:|---:|
| 8 | 0,00 | -6,00 |
| 20 | 20,68 | 4,34 |

A chance de sucesso adotada para o ensaio preliminar é de 50%. As seis horas saem do tempo de experimentação antes do início das obras.

## Alcance do teste

Em 1134 configurações, a terraplenagem começa logo em 559. A segunda decisão muda com a sondagem em 424. A opção do ramal reduz o custo esperado em 363. Uma economia prevista positiva convive com uma perda em pelo menos um desfecho em 673 casos. Essas contagens descrevem a grade escolhida.

## Previsões e responsabilidade

Os mesmos corredores sintéticos são avaliados em todas as regras. A última coluna compara o custo esperado da política adotada com o de uma política que conhece a probabilidade geradora, sem antecipar a sondagem ou a carga realizada.

| Previsão | Casos | Terraplenagens no ano 1 | Erro quadrático médio | Excesso médio (h) |
|---|---:|---:|---:|---:|
| Só o proponente | 320 | 308 | 0,2842 | 21,99 |
| Pesos iguais | 320 | 257 | 0,2156 | 4,66 |
| Histórico dos três | 320 | 250 | 0,2112 | 3,96 |
| Dois independentes | 320 | 226 | 0,2057 | 3,13 |
| Dois com o mesmo viés | 320 | 310 | 0,2743 | 17,81 |
| Três sem viés imposto | 320 | 228 | 0,2048 | 2,58 |

## Se o proponente puder escolher a previsão que mais lhe convém

Os três estimam 40%. O proponente atribui quatro pontos privados à aprovação da terraplenagem. Cada desvio da estimativa tem um custo esperado de 100 vezes o quadrado do desvio em fração. O cálculo percorre [101 declarações por regra](incentivos.csv).

| Quem decide a previsão | Declaração preferida | Previsão usada | Perda de nota | Excesso social (h) |
|---|---:|---:|---:|---:|
| Só o proponente | 46% | 46,00% | 0,36 | 13,95 |
| Pesos iguais | 56% | 45,33% | 2,56 | 13,95 |
| Dois independentes | 40% | 40,00% | 0,00 | 0,00 |

Os pontos descrevem uma preferência hipotética. O plano não paga um prêmio pela autorização de uma obra.

## Quando o único operador mantém a linha em uso

Depois da sondagem favorável e da carga baixa, a linha deve ser desmontada no ano 3. Isso libera quatro lotes de aço para o ano 4. Com um ano de atraso o novo secador deixa de compensar no prazo restante e o trabalho adicional chega a 32,33 h. Se a linha continuar até o fim, são 104,18 h a mais. Os cinco [prazos de liberação](retencao.csv) preservam todas as entregas.

Os [casos de revisão](revisao.csv) distinguem surpresa, decisão, execução, registro contestado e reincidência confirmada. A [documentação no caderno de dados (ZIP)](../../../dados.zip) explica as hipóteses.
