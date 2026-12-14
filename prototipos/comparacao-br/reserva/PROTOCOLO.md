# Protocolo da previsão por saldo com reserva de alimentos

Este roteiro fixa uma comparação interna do protótipo. Não houve registro público independente. Os cenários, os direitos, as classes de validade dos bens e as empresas são hipóteses. As sementes novas variam as oscilações diárias das preferências no mesmo modelo.

## Hipótese e desenvolvimento

O plano pode manter o mínimo de alimentos com uma reserva fisicamente utilizável e atender mais da cesta dos 20% de menor renda inicial se, ao rever o saldo, permitir que a procura adicional concorra apenas pelo que resta depois dos compromissos. A política terá de pagar o trabalho de produção, as perdas, a reposição e os lotes em trânsito. Manter a mesma renda relativa dos cinco grupos, o mesmo orçamento, as mesmas técnicas e o mesmo limite de recursos em cada par.

A previsão por saldo simples veio do ensaio anterior de calendário. As três sequências de desenvolvimento 81001 a 81003 foram usadas nos oito cenários conhecidos, com tetos de 90%, 95% e 100%. Testamos reservas de 5%, 10%, 15% e 20% do piso por dia de reposição. Comparamos tomar a previsão como teto, transferir recursos usando o pedido total e transferir apenas com base na parte livre. O último procedimento protegeu melhor o mínimo sob o teto mais apertado. A configuração de 15% mantém uma diferença entre prazos curtos e longos e evitou pioras de falta nas médias de desenvolvimento.

No exercício de escassez com técnica nova, avaliar a hora livre a 0,75 reduziu o atendimento do primeiro quinto com o teto de 100%. Exploramos 0, 0,25, 0,40, 0,50, 0,60, 0,65, 0,70 e 0,75 nos cenários de técnica nova, choque combinado, erro e mudança da procura, com 95% e 100%. Escolhemos 0,40 por recuperar a cobertura do primeiro quinto sem perder a economia de trabalho por cesta naquele caso. Manter o mesmo valor em todos os cenários da validação e oferecê-lo também ao leilão. O valor é um parâmetro ilustrativo da decisão sobre uma hora adicional. Não identifica um preço social verdadeiro nem a preferência das famílias. Manter o controle a 0,75 para testar a sensibilidade. As sequências 81080, 81081, 95007 e 97001 são usadas em testes de implementação, fora da validação.

## Regra fechada para a validação

1. O direito diário é 80% da unidade de referência de cada um dos 11 alimentos. O mínimo técnico da etapa anterior, de 20% nos demais bens, continua valendo nas versões contratadas. Nenhum dos dois muda ao calcular a falta.
2. Servir o mínimo atual antes da reserva e esgotar os lotes antigos primeiro. O alvo de reserva por bem é o menor valor entre 15% do piso vezes o prazo de entrega e o piso vezes o número de dias de validade restantes de um lote novo. O segundo limite não se aplica aos bens sem vencimento. Com validade de sete dias, os alvos são 3,6 unidades para prazo de 30 dias e 4,8 para 120 dias. A cada dia, limitar esse alvo ao que pode ser servido antes dos vencimentos reais. Liberar o restante para pedidos adicionais. Se ninguém quiser a sobra, o vencimento continua contado. Não há estoque inicial gratuito adicional.
3. O histórico de transações, exposição, pedidos, saldo e fila de fabricação determina uma previsão de consumo diário ao valor de referência. A quantidade ajustada incorpora a diferença entre reserva técnica mais procura durante o prazo e estoque mais fila, dividida pelo prazo mais um mês. O ajuste percorre metade da distância até esse pedido. A reserva técnica da previsão continua sendo a da base para ambos os lados. A reserva de loja regula o que pode sair hoje.
4. O plano compara parcelas adicionais com utilidade marginal decrescente estimada apenas acima do piso de consumo. O mínimo técnico e a compensação de transporte são limites de fabricação. A decisão desconta o valor de uma hora livre para evitar produzir sem utilidade estimada. O leilão recebe a mesma fórmula de previsão, o mesmo valor da hora e a mesma regra de reserva, mantendo empresas, lances, custos de crédito e liquidação. Cada um usa seus próprios dados passados.
5. Quando chegou menos de 95% da remessa prevista no dia anterior, a revisão mensal eleva o mínimo de produção ao piso dividido pela taxa recebida, limitado pela capacidade. O motor verifica a viabilidade conjunta. O prazo futuro da interrupção não entra na encomenda. Na data 180 a revisão antecede a primeira perda de entrega. Uma decisão que leva em conta essa perda só muda as remessas a partir do dia 240. A janela inicial mede sobretudo a preparação e a distribuição.

## Amostra e desfechos

Usar 30 sequências novas de 86201 a 86230, oito cenários da etapa de produção, 900 dias e tetos de 90%, 95% e 100% fixos antes da primeira encomenda. A comparação principal é proposta menos Cibcom mensal vigente com teto de 95%. Os outros tetos medem sensibilidade. O concorrente institucional principal é o leilão com a mesma previsão, reserva, reposição e valor da hora. Separar a compra pública voluntária, que muda também crédito, estoque e formação de preços.

Avaliar em cada situação quatro indicadores, orientando o ganho para favorecer a primeira regra. As médias dos pares da proposta contra a regra mensal devem atender aos quatro critérios simultaneamente.

- A falta do piso no primeiro quinto nos primeiros 60 dias não aumenta.
- A cobertura da cesta completa do primeiro quinto em 900 dias não cai.
- A cobertura dos cinco grupos em 900 dias aumenta.
- O trabalho por cesta em 900 dias diminui, líquido das mudanças no estoque e na fila.

Considerar 0,0000001 apenas como tolerância numérica. Exibir contagens pelas médias e a verificação mais exigente usando o limite inferior dos intervalos pareados de 95% para cada critério. Não ajustar pesos depois de conhecer os números. Sem margem mínima escolhida pelos participantes, uma diferença pequena pode não justificar a troca. Mostrar perdas do primeiro quinto em 60 dias, faltas por alimento, pior grupo e esforço bruto mesmo quando os quatro critérios forem atendidos. Uma piora de acesso no curto prazo ou dano localizado impede recomendar uma troca geral automática. Nenhuma alteração da regra padrão faz parte do ensaio.

Os blocos que repetem as mesmas sementes não aumentam a amostra. Calcular 4.000 reamostragens com reposição das diferenças entre sequências completas. Para as datas, calcular a média dentro da sequência antes de reamostrar. Os intervalos são exploratórios, sem correção de múltiplas comparações. Não implicam validade em produção real.

## Controles

- Nos oito cenários principais isolar previsão, transferência de recursos, reserva na loja e compensação na encomenda. Comparar a regra mensal com a mesma proteção e confrontar a versão por saldo com e sem realocação. Variar o valor da hora em ambos os arranjos. A comparação de instituições deve sempre incluir a alternativa protegida.
- Usar as sequências 86301 a 86330, teto de 95%, janela de 300 dias e 30 datas do dia 151 ao 180 para o corte logístico. Comparar a falta nos 60 dias do corte colocando as mesmas regras diante das mesmas datas. A avaliação desse bloco é específica à janela curta.
- Medir o custo em trabalho de uma e cinco horas adicionais por mil, retiradas do orçamento de produção antes da revisão e contadas uma vez no custo da cesta. Manter orçamentos nominais, sem modelar o financiamento nem supor que um arranjo tenha gasto administrativo maior. Relatar a sensibilidade ao custo de um lado e ao mesmo custo nos dois.
- Estudar perturbações adicionais, inclusive interrupção de um só dia, perda leve e interrupção mais intensa. Preservar os mesmos preços iniciais, direitos e sorteios no par. Marcar separadamente os diagnósticos acrescentados depois da avaliação.
