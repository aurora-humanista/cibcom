# Dois bairros, uma entrega

[Abrir o laboratório](index.html) · [Etapa 2 · Produção de 69 bens](../../../prototipos/comparacao-br/results/painel.html) · [Parecer do Cibcom](../parecer.html) · [Protocolo para a comparação mais ampla](../protocolo.md)

**Pergunta.** Quando uma entrega falha, quanto da melhora para as famílias de menor renda vem de redistribuir poder de compra? Quanto vem de coordenar a entrega entre os bairros? Uma regra de contratação pública consegue o mesmo resultado?

Este piloto de distribuição usa um alimento divisível, 200 domicílios sintéticos e uma rota. O **piso por cobertura** é uma regra candidata para o Cibcom, ainda sujeita a decisão. A comparação envolve seis mecanismos possíveis e deixa em aberto o desempenho de economias completas. Os números são consequências das hipóteses escolhidas. O corte de 30% por 60 dias foi inspirado no [teste dos 69 bens](../../../prototipos/convergence-br/GUIA.md). A geografia, os orçamentos e a divisão da carga são exemplos novos.

## Experimente nesta ordem

1. Abra [index.html](index.html). Mantenha 40 unidades no bairro A e 100 no B. Cada bairro precisa de 100. Trinta das 40 famílias do quinto de menor renda moram em A.
2. Compare **Mercado** e **Mercado com transferência**. Em “Transporte, renda e cadastro”, reduza a redistribuição de 100% para 50% e depois para zero. A falta média no quinto de menor renda vai de 30% para 44% e 58%. A verba total desse bem permanece a mesma.
3. Selecione **Contrato por unidade** e **Piso por cobertura**. Os dois garantem o mesmo direito inicial. O primeiro não paga mais por transferir uma unidade que já serviria ao piso local. O segundo envia 30 de B para A. Veja a coluna de famílias abaixo do mínimo e também a de famílias abaixo de meio piso.
4. Use **Inverter entregas**. As famílias permanecem onde estavam. O contrato por unidade passa de 45% para 15% de falta entre as famílias de menor renda. O piso por cobertura continua em 30%. A proteção do bairro em pior condição e a proteção do grupo de menor renda são objetivos diferentes.
5. Reponha o exemplo. Teste **Perda de 10%** e **Cadastro errado**. Observe o custo da transferência física e compare as medidas por família e por pessoa.
6. Na seção de 60 dias, escolha outra regra e outro indicador. Baixe o CSV para conferir cada par. O painel funciona no navegador local sem instalação ou servidor.

## O primeiro dia

| Regra | Falta no quinto de menor renda | Falta média por família | Falta no pior bairro | Famílias abaixo do mínimo | Unidades de B para A |
|---|---:|---:|---:|---:|---:|
| Mercado | 58% | 30% | 35,6% | 100% | 24,4 |
| Mercado com transferência integral da verba desse bem | 30% | 30% | 30% | 100% | 30 |
| Piso sem remanejamento | 45% | 30% | 60% | 50% | 0 |
| Contrato por unidade | 45% | 30% | 60% | 50% | 0 |
| Contrato por gravidade | 30% | 30% | 30% | 100% | 30 |
| Piso por cobertura | 30% | 30% | 30% | 100% | 30 |

No contrato por unidade, 100 famílias recebem o piso completo e 100 ficam com 40%. Ao igualar a cobertura, todas ficam com 70%. A primeira solução tem menos famílias abaixo do piso e mais famílias abaixo de metade do piso. A quantidade que falta no conjunto é a mesma. **Qual desses riscos deve ter prioridade é uma escolha social.** Nenhum placar único resolve a escolha.

A igualdade entre três regras é um controle do desenho. Com um bem, mínimos registrados corretamente, verba igual por unidade de necessidade e transporte sem perdas, preços que se igualam entre bairros produzem a mesma cobertura que o plano nesta escassez. A regra híbrida também a reproduz. Esse empate pode ser deduzido antes de simular. Repetir a conta em novas sequências verifica o programa, sem fornecer evidência de campo.

**Por que aparecem 58%?** O orçamento inicial por pessoa do primeiro quinto é 60% da média. Com 70% das unidades necessárias, transporte suficiente e sem perdas, esse grupo recebe 0,60 × 0,70 = 42% do mínimo. Se a diferença de orçamento inicial for zero, a falta cai a 30% já no mercado inicial. O painel permite mudar essa hipótese. O resultado de 58% não estima a situação brasileira.

## O que foi mantido igual

- Dois bairros com 100 famílias cada. Metade de cada grupo local tem um morador e metade tem três. A necessidade ilustrativa é de meia unidade por pessoa. São 400 pessoas e 200 unidades necessárias ao todo.
- Cinco grupos com 40 famílias cada, definidos pela renda por pessoa antes das políticas. No exemplo, os números de famílias por grupo no bairro A são 30, 20, 20, 20 e 10. No bairro B a ordem se inverte. Alterar a localização do primeiro grupo desloca o último na direção oposta.
- A verba deste bem por unidade necessária é 0,6, 0,8, 1,0, 1,2 e 1,4 para os cinco grupos. Alterar a diferença de orçamento muda esses valores simetricamente, sem alterar o total nem a classificação original. A verba é específica desse alimento. Não se iguala toda a renda.
- O direito registrado de uma família é `r = (1 − e) × m + e × 1`, onde `m` é sua necessidade e `e` o erro de cadastro entre zero e um. O erro aproxima famílias de tamanhos diferentes de uma cota única. Em cada bairro a soma dos direitos continua em 100. Transferências e contratos veem o cadastro. Só o avaliador usa diretamente o mínimo individual verdadeiro para apurar a falta.
- A produção chegou antes da decisão. Uma remessa de `x` unidades retira `x` da origem e acrescenta `y × x` ao destino. `y` é a parcela que chega. O limite diário inicial é de 40 unidades. Todos têm acesso à mesma rota. O controle local desliga seu uso por construção. A carga de hoje não passa para amanhã.

## Como cada decisão é tomada

**Compras a preço de mercado.** Cada família destina ao bem uma verba fixa e aceita quantidades adicionais. O preço local que esgota a oferta é o orçamento local dividido pelas unidades disponíveis. Cada um retira a fração correspondente à sua verba. Se uma localidade ficar sem estoque, as compras locais ficam em zero e o orçamento ali não é gasto. O comércio entre bairros segue o incentivo de vender onde se obtém maior receita líquida da perda em trânsito, até o limite da rota.

Se `S` é a carga da origem, `D` a do destino, `u` o orçamento da origem e `v` o do destino, a condição de parar é `y × v / (D + yx) = u / (S − x)`. O fluxo calculado fica entre zero e a menor das quantidades permitidas pelo estoque e pela rota. Não há aqui escolha entre alimentos, custos monetários de frete, poupança ou produção pelas empresas. É um mercado competitivo simplificado de curto prazo.

**Transferência.** Para uma fração `t` de redistribuição, a nova verba individual é `(1 − t) × verba inicial + t × r`. O total de 200 é conservado. Depois a troca segue exatamente a regra de mercado. Aumentar a renda de um grupo aqui reduz a de outro.

**Piso físico.** Em cada bairro, se a quantidade disponível for menor que os direitos registrados, a divisão é proporcional aos direitos. Acima disso, atendem-se os direitos e o excedente segue os pesos da verba original. Essa regra local é idêntica nas quatro alternativas com piso. O que varia é a remessa entre bairros.

| Alternativa | Critério da remessa |
|---|---|
| Sem remanejamento | Usar somente a própria entrega. É o controle da importância da rota. |
| Contrato por unidade | Maximizar a quantidade total que satisfaz o piso registrado. Se houver empate, transportar menos. Só envia o excedente local até cobrir o destino. |
| Contrato por gravidade | O valor marginal de entregar é a fração local ainda descoberta. Transferir enquanto o valor no destino multiplicado por `y` superar o da origem. É a regra híbrida que minimiza a soma dos quadrados das faltas proporcionais ponderadas pelos direitos. |
| Piso por cobertura | Maximizar a menor cobertura registrada, limitada a 100%. Se for possível cobrir os dois bairros, usar a menor remessa suficiente. |

Os contratos representam incentivos a entregar. O exercício supõe execução integral das regras, com entrega física já financiada. Ainda não modela licitação, margem, custo administrativo, desvio ou fonte de receita pública. A regra de cobertura favorece o pior bairro **por construção** quando o cadastro está correto. Para avaliar seus efeitos colaterais, importa olhar as outras colunas.

## Como medir sem escolher uma conclusão de antemão

Em cada dia, para cada família, calcular `falta = máximo(0, 1 − quantidade recebida / necessidade)`. A falta de um domicílio não pode ser compensada pelo excedente de outro. O indicador principal é a média no quinto de menor renda inicial, em porcentagem. Cada domicílio conta uma vez. Os controles incluem a média geral, a falta por pessoa, a pior das duas médias locais, a incidência abaixo de 100% e 50% do piso, o volume transportado e as perdas.

Dois testes mostram por que é preciso publicar todos esses resultados.

- **Perda física.** Com 10% de perda em trânsito, igualar bairros exige enviar 31,58 unidades. Perdem-se 3,16. A falta no pior bairro cai de 60% no contrato por unidade para 31,58%. A falta média por família sobe de 30% para 31,58%. O contrato por gravidade chega a 33,15% no pior bairro e 31,49% na média.
- **Cadastro por família.** Com 70 unidades em cada bairro e direitos iguais por domicílio, uma casa de uma pessoa recebe 0,7 para uma necessidade de 0,5. Uma de três recebe 0,7 para uma necessidade de 1,5. A falta média por domicílio cai de 30% para 26,67%. A falta por pessoa sobe de 30% para 40%, e a das famílias maiores chega a 53,33%.

### Repetição de 60 dias

Em cada uma das 30 sementes de 1001 a 1030, variar a entrega do bairro com menor carga inicial em até dez unidades para cima ou para baixo, tirando ou devolvendo o mesmo montante ao vizinho. A amplitude não supera a menor das duas entregas iniciais. Com cargas iguais o desvio é aplicado primeiro a A. As duas séries são geradas antes de comparar as regras. Inverter entregas diferentes espelha também os desvios. Não há estoque, aprendizado ou efeitos acumulados entre os dias.

Para cada sequência, calcular a diferença entre a média da alternativa e a do piso por cobertura. Diferença positiva em falta significa menos privação com o piso por cobertura. A diferença entre porcentagens é expressa em pontos percentuais. Os indicadores de movimento e perda usam unidades físicas. O gerador pseudoaleatório de cada sequência usa uma recorrência congruencial de 32 bits, com multiplicador 1.664.525 e incremento 1.013.904.223. As sementes servem para repetir os cenários ilustrativos. O intervalo entre sequências não é um intervalo de confiança.

| Região mais atingida | Diferença da falta no quinto mais pobre frente ao contrato por unidade | Frente à transferência integral | Frente ao contrato por gravidade |
|---|---:|---:|---:|
| A, com 30 das 40 famílias de menor renda | +13,76 p.p. | 0 | 0 |
| B, com 10 das 40 famílias de menor renda | −13,76 p.p. | 0 | 0 |

Os 13,76 pontos são a diferença média nos 60 dias em 30 sequências. Os 15 pontos do caso fixo valem para entregas exatamente iguais a 40 e 100. A simetria entre os cenários é deliberada. Se a localização da falta não estiver correlacionada com a renda e os dois choques forem igualmente frequentes, os dois efeitos espelhados se anulam. Além de olhar médias, devemos investigar **onde e com que frequência os cortes de fato acontecem**. Não há 1.800 choques reais observados.

## O próximo confronto

1. **Calibrar sem usar as compras como definição do mínimo.** Obter de uma rede parceira volumes recebidos e vendidos, horário de ruptura, perdas, tempos de deslocamento e custos de reposição. Pesquisar, com participação voluntária e dados agregados, quem desistiu de comprar, qual alternativa era aceitável e quanto ficou por atender. Usar perfis brasileiros e fontes documentadas no [protocolo](../protocolo.md). Reservar bairros ou episódios inteiros para validação.
2. **Separar proteção e coordenação.** Repetir a distribuição com os mesmos estoques para estimar apenas a proteção. Depois deixar as empresas e unidades do plano encomendarem e produzirem. Usar pelo menos dois fornecedores, um insumo disputado, alimentos substituíveis e perecível, prazos, estoque, preços, orçamentos e preferências. Comparar decisões descentralizadas, contratos públicos, rede híbrida e coordenação pelo Cibcom com os mesmos recursos e acesso aos dados. Financiar de forma explícita a mesma proteção.
3. **Definir o que seria vantagem antes da validação.** Medir como desfecho principal a profundidade da falta no grupo definido antes das políticas. Acordar a diferença mínima que justificaria a mudança e os limites de piora aceitáveis para outros grupos, filas, horas de trabalho, desperdício e livre escolha. Separar o custo de participar da preferência por ter voz nas decisões. Incluir preços, rendas e orçamentos com fechamento físico e financeiro. Se a transferência ou a política híbrida reproduzir o ganho, atribuí-lo à política que bastou.
4. **Conferir na prática.** Registrar previsões concorrentes antes de cada entrega, em paralelo à operação normal de uma cooperativa. Essa fase avalia previsão e custo de informação. Para comparar efeitos reais, um piloto posterior deve distribuir as mudanças entre unidades de maneira que permita comparação, sem retirar direitos, e medir desistências e deslocamentos entre bairros.

## Reprodução

Abra [index.html](index.html) ou execute na pasta do piloto com Node.js. A versão usada foi a 24.22.1. Nenhuma dependência precisa ser instalada.

```powershell
node modelo.test.cjs
node rodar.cjs
$destino = Join-Path ([System.IO.Path]::GetTempPath()) ("cibcom-piloto-" + [guid]::NewGuid())
node rodar.cjs $destino
```

O [modelo](modelo.js) é o mesmo no navegador e na linha de comando. Os [testes](modelo.test.cjs) verificam casos de empate, transferência sem criação de dinheiro, perdas, rota fechada, estoques nulos, distribuição espelhada, pesos e exportação. Incluem 4.500 decisões de remanejamento conferidas contra uma enumeração de rotas físicas em passos de 0,25 unidade. A simulação usa valores contínuos.

[Dia de referência e variações](resultados/dia.csv) · [Resumo dos pares](resultados/pares.csv) · [Gerador de tabelas](rodar.cjs)

O CSV do navegador contém 180 linhas de dados, uma para cada combinação de regra e semente da configuração escolhida. As colunas `a`, `b` e `cap` são unidades físicas. `loss`, `poorA`, `stale`, `rebate` e `spread` são parâmetros percentuais de perda, concentração do quinto em A, erro do cadastro, fração redistribuída e distância do orçamento inicial à média. `d20`, `all`, `volume`, `incidence`, `severe`, `worst`, `gapA`, `gapB`, `dSmall` e `dLarge` são as medidas percentuais de falta no quinto, por família, por morador, abaixo do mínimo, abaixo da metade, no pior bairro de cada dia, em A, em B, em casas de uma e em casas de três pessoas. `moved` é a carga, `lost` a perda, `flow` o fluxo positivo de B para A, `finalA` e `finalB` as quantidades finais, `extra` o que excede os mínimos reais e `refused` o orçamento não gasto em locais sem estoque no mercado.

No resumo dos pares, `mean`, `min` e `max` descrevem a diferença entre os dois resultados nas sequências. `better`, `tied` e `worse` contam sequências em que o piso por cobertura tem valor menor, igual ou maior. No volume remanejado, transportar menos não significa necessariamente atender melhor.
