# O que chega à mesa enquanto a reserva se forma?

[Abrir o painel offline](painel.html) · [Protocolo da primeira rodada](PROTOCOLO.md) · [Teste adicional](ADENDO.md) · [Contraprova](CONTRAPROVA.md) · [Médias](dados/medias.csv) · [Intervalos](dados/pares.csv) · [Como reproduzir](#como-reproduzir)

**A loja pode guardar comida para amanhã sem reduzir a cesta de hoje das famílias com menos vales?** No primeiro dia do ensaio com 90% das horas disponíveis, a cobertura da cesta dessas famílias caiu de 68,53% para 65,34% quando a loja passou a formar a reserva. Dividir por igual uma parte dos novos vales elevou a cobertura a **71,20%**.

Esse resultado depende do que as famílias querem comprar. Quando os cinco grupos desejam os mesmos produtos em proporções iguais, a nova divisão protege o grupo de menor dotação em todos os primeiros 240 dias das 1.440 trajetórias principais. Quando esse grupo dá mais peso à comida, a mesma regra ainda deixa uma perda no primeiro dia. Isso motivou uma [segunda rodada](#quando-o-primeiro-quinto-prioriza-alimentos).

## Duas datas importam

O [ensaio anterior](../reserva/README.md) encontrou um problema sob o teto de 90% das horas. A proposta atendia mais da cesta no longo prazo e, mesmo assim, atendia menos durante os dias 180 a 239 em todos os oito cenários. Esses são os 60 dias do corte logístico. É importante distingui-los dos primeiros 60 dias da nova regra.

No exemplo abaixo, perdem-se 30% das entregas de sete alimentos entre os dias 180 e 239. A loja serve o mínimo de hoje antes de guardar o que ainda poderá usar a tempo. O **mensal** mantém o cálculo anterior. A **reserva** combina previsão por saldo, realocação de trabalho, armazenamento pela validade e reposição de perdas. A **nova divisão** acrescenta a parcela igual. A produção é revista a cada mês nos três casos.

| Implantação e janela | Mensal | Reserva | Reserva com nova divisão |
|---|---:|---:|---:|
| Abertura no dia 0, primeiro dia | 68,53% | 65,34% | 71,20% |
| Abertura no dia 0, média dos dias 0 a 59 | 66,98% | 66,64% | 70,06% |
| Abertura no dia 0, média dos dias 180 a 239 | 59,20% | 59,01% | 64,00% |
| Troca no dia 180, primeiro dia | 63,59% | 60,45% | 65,66% |
| Troca no dia 180, média dos dias 180 a 239 | 59,20% | 59,13% | 64,20% |

Cada entrada mede a cobertura da cesta do primeiro quinto, os 20% com menos vales, em 30 sequências pareadas. Na abertura no dia 0, o ganho nos dias 180 a 239 é de 4,80 pontos percentuais, com intervalo de 95% de 4,79 a 4,82. A falta média dos 11 alimentos mínimos cai de 5,57% para 4,15%. Essa queda já ocorre com a reserva sozinha.

Na implantação tardia, o motor conserva os estoques por idade, as encomendas em trânsito, os preços, os investimentos e as decisões até o fechamento do dia 179. A primeira encomenda nova é feita antes de conhecer a perda nas entregas do dia 180. A loja decide a divisão dos novos vales após observar o que chegou e antes de receber os pedidos das famílias. Bens com prazo de entrega de 30 a 120 dias não podem ser fabricados a tempo de resolver a falta daquela manhã.

## De onde vêm os vales

O mínimo em espécie de 0,80 de cada alimento é separado antes das escolhas adicionais. A verba livre é igual nos cenários pareados. Os cinco grupos têm o mesmo tamanho e começam com 12%, 16%, 20%, 24% e 28% dessa verba. São hipóteses do modelo.

Na abertura de cada dia, a loja mede quanto falta para uma unidade de cada bem. Conta o estoque anterior e a remessa que acabou de chegar, exclui o que guardou e inclui a entrega básica de hoje. Calcula a média das faltas dos 69 bens com pesos de trabalho. O excedente de um produto não cobre a falta de outro. Chamamos essa média de `g`.

1. Nos 240 primeiros dias, dividir por igual a fração `a = min(0,20, 0,10 + 2g)` dos vales livres do dia. O restante segue a proporção inicial.
2. Reduzir a fração linearmente ao longo dos 120 dias seguintes. A partir do dia 360 depois da troca, voltar à divisão de partida.
3. Cada grupo com parcela inicial `s` recebe `(1 − a) × s + a / 5` da emissão livre. Os vales emitidos em dias anteriores continuam com seus titulares.

Se faltam 2,5% da cesta de referência na abertura, a loja reparte 15% igualmente. Para cada 100 vales livres, o primeiro quinto recebe 13,2 em vez de 12. O segundo recebe 16,6, o terceiro continua com 20, o quarto passa a 23,4 e o último a 26,8. **Apenas 1,8 dos 100 vales mudam de destinatário líquido.** Parte do que cada grupo destina à parcela comum volta a ele.

A [regra do teste](regra.py) aplica à emissão livre a ideia de uma dedução proporcional com parcela por pessoa. O projeto estabelece que os [vales são intransferíveis e o mínimo é gratuito](../../../tokens-valor.md). Esta simulação local não fixa a renda básica, a dedução social nem os [parâmetros sujeitos a deliberação](../../../Parametros.md).

## Quem ganha e quem perde

Na interrupção logística, com implantação no dia 0 e teto de 90%, a tabela mostra as diferenças frente ao mensal, em pontos percentuais da cesta de referência.

| Quinto | Volume nos primeiros 60 dias | Cobertura nos primeiros 60 dias | Volume em 900 dias | Cobertura em 900 dias |
|---|---:|---:|---:|---:|
| 1º · menos vales | +3,08 | +3,08 | +1,69 | +1,85 |
| 2º | +1,25 | +1,25 | +1,26 | +1,73 |
| 3º | −0,58 | −0,61 | +0,83 | +1,76 |
| 4º | −2,40 | −0,41 | +0,39 | +1,16 |
| 5º · mais vales | −4,23 | −0,36 | −0,04 | +0,64 |

**Volume** soma as quantidades entregues a pesos de trabalho. **Cobertura** limita cada item ao alvo daquele grupo. Receber dois litros extras de leite pode aumentar o volume sem resolver a falta de arroz. Por isso o quinto mais alto, neste exemplo, recebeu ligeiramente menos volume em 900 dias e cobriu uma parte maior da cesta. O indicador não mede satisfação nem autoriza concluir que toda família prefere essa troca.

Nos 60 dias iniciais, os dois quintos inferiores melhoraram a cobertura média nas 48 combinações principais. O terceiro melhorou em cinco. Os dois quintos superiores tiveram queda em todas. Em 900 dias, todos os quintos tiveram maior cobertura média nas 48 combinações, mas o volume do quinto mais alto só cresceu em 15.

Quando os gostos são comuns, o pedido de cada grupo é proporcional à sua verba. O mesmo vale para a parte recebida em caso de racionamento e para o saldo que financia substituições. Mudar a divisão conserva as compras agregadas, os preços, as encomendas e o trabalho. Na comparação com a reserva sozinha, o ganho vem de **quem recebe o que foi produzido**. A [conta por grupo](medida.py) verifica pagamentos, saldos e quantidades. O [teste com cinco contas abertas na loja](perfis.py) reproduz essa solução quando os gostos coincidem.

## O que mudou nos oito cenários

As duas primeiras colunas de resultados mostram a variação da cobertura do primeiro quinto nos dias 180 a 239. Em seguida vem a variação da cobertura em 900 dias. Os valores são pontos percentuais frente ao mensal. A última coluna é a mudança relativa do trabalho por cesta. As últimas três colunas usam a proposta com divisão temporária. A regra começa no dia 0 e o teto é de 90%.

| Cenário | Dias 180–239 só com reserva | Dias 180–239 com nova divisão | 1º quinto em 900 dias | Cesta geral em 900 dias | Trabalho por cesta |
|---|---:|---:|---:|---:|---:|
| Sem choque estrutural | −0,58 | +2,28 | +1,63 | +1,42 | −1,32% |
| Interrupção logística | −0,19 | +4,80 | +1,85 | +1,43 | −1,50% |
| Quebra de safra | −0,29 | +2,83 | +1,49 | +1,37 | −1,43% |
| Mudança de preferências | −0,55 | +2,18 | +1,57 | +1,46 | −1,53% |
| Nova técnica sob escassez | −0,19 | +2,67 | +1,67 | +1,52 | −1,35% |
| Choques combinados | −0,21 | +4,76 | +1,85 | +1,48 | −1,63% |
| Erro de previsão | −0,35 | +4,60 | +1,31 | +0,81 | −1,52% |
| Interrupções repetidas | −0,19 | +4,80 | +2,04 | +1,38 | −1,12% |

O índice divide o trabalho efetivamente usado, descontada a variação de estoques e lotes em trânsito em horas de referência, pela soma das cestas atendidas. Na interrupção, o trabalho usado passou de 89,86% para 90% da base. O índice caiu de 1,07386 para 1,06188 com a mudança produtiva e para 1,05776 com a nova divisão. Essa última queda decorre do aumento da cobertura com os mesmos recursos.

Também limitamos a proposta a cada mês às horas efetivamente usadas pelo mensal no ensaio de 95%. O resultado inicial e os quatro critérios conjuntos se mantiveram nas 16 combinações. Já formar o estoque em 90 dias ou priorizar encomendas rápidas, mantendo a divisão antiga, não passou no teste inicial em nenhuma das 16 combinações.

## Depois da retirada

O teste inicial exige ganho médio no primeiro dia e nos 60 dias após a implantação, nenhuma perda em qualquer um desses dias em qualquer sequência e falta alimentar média sem aumento nessa janela. A regra temporária passou nas 48 combinações principais. A menor diferença nos primeiros 240 dias foi de +0,72 ponto. A soma acumulada das diferenças desde a troca nunca ficou negativa. Houve, contudo, períodos posteriores de perda.

| Divisão da emissão livre com reserva | Verba líquida deslocada em 900 dias | Sequências sem perda diária nos primeiros 60 dias | Nos primeiros 240 dias | Até o fim |
|---|---:|---:|---:|---:|
| Sem parcela igual | 0% | 0 | 0 | 0 |
| 5% temporários | 0,20% | 0 | 0 | 0 |
| 15% temporários | 0,60% | 1.440 | 1.406 | 20 |
| 20% temporários | 0,80% | 1.440 | 1.440 | 20 |
| **10% a 20% conforme a oferta** | **0,49%** | **1.440** | **1.440** | **20** |
| Mesma regra até o fim | 1,23% | 1.440 | 1.440 | 1.369 |

Cada linha tem 1.440 trajetórias pareadas, com as mesmas 30 sequências repetidas sob oito cenários, três tetos e duas datas. A comparação diária começa na troca. Os percentuais de verba usam o calendário completo, inclusive os dias anteriores à mudança. Uma parcela fixa de 5% recuperou a média inicial do primeiro quinto em todas as combinações, mas ainda houve dias de perda em todas as trajetórias.

Quando a parcela termina, a regra de produção continua. No teste com gostos comuns, a cobertura volta a coincidir com a da reserva sozinha. A média do período sem a parcela supera o mensal em 45 de 48 combinações. As três exceções foram a nova técnica com 100% das horas nas duas datas de implantação e o erro de previsão com 90% das horas na abertura. A pior janela móvel de 60 dias entre todas as sequências ficou 3,22 pontos abaixo do mensal. Manter a parcela até o fim reduz a frequência das perdas e prolonga o custo para os quintos que cedem verba.

Nas cinco [datas adicionais](dados/datas.csv) de implantação, as 600 trajetórias passaram os primeiros 240 dias sem perda de cobertura do primeiro quinto. O [teste de resistência](dados/resistencia.csv) também passou no critério inicial sob cortes mais severos, ruído maior e prazos dobrados. Com partes iguais desde a partida, a fórmula não movimenta verba. A perda média nos 60 dias iniciais foi de 0,61 ponto na abertura e 0,47 na troca do dia 180.

## Quando o primeiro quinto prioriza alimentos

Na [primeira rodada com gostos diferentes](dados/preferencias.csv), abrimos cinco contas no instante da venda. A procura de cada grupo passou a afetar os estoques, os preços, as substituições e a produção do mês seguinte. Para o primeiro quinto que prioriza comida, multiplicamos as preferências por 1,4 nos alimentos e por 0,6 nos outros bens. Os demais quintos seguem uma gradação até a ordem inversa. Cada cesta de referência mantém o mesmo valor em horas e respeita os gostos daquele grupo.

A regra de 10% a 20% passou no teste inicial nos 16 casos com pesos invertidos e nos 16 com pesos variados por bem. **Falhou nos 16 em que o primeiro quinto priorizou comida.** Nesses casos a média dos 60 dias subiu, mas o primeiro dia piorou. Um vale livre dá pouco acesso ao leite que a loja já separou para amanhã.

O [adendo](ADENDO.md) registra a resposta a esse achado. Antes da [segunda rodada](dados/ajuste.csv), fixamos 15 novas sequências, os dois momentos de implantação, teto de 90% das horas e os oito cenários. As condições abaixo usam os mesmos choques e a mesma contabilidade de cada grupo.

| Regra quando o primeiro quinto prefere alimentos | Casos que passam no teste inicial, de 16 | Ganho no primeiro dia | Ganho nos 60 primeiros dias | Mudança da falta nos dias 180 a 239 | Verba deslocada nos primeiros 60 dias |
|---|---:|---:|---:|---:|---:|
| Parcela de até 20% | 0 | −1,33 | +3,12 | −0,77 | 1,63% |
| Parcela de até 25% | 3 | −0,05 | +3,58 | −0,78 | 1,85% |
| Até 25% com oferta adicional no balcão | 16 | +1,69 | +3,59 | −0,53 | 1,84% |
| **Reforço de até 35%** | **16** | **+2,51** | **+4,49** | **−0,78** | **2,28%** |
| Reserva gradual e encomendas rápidas | 12 | +2,99 | +3,65 | −0,38 | 1,55% |
| Mensal com reforço de até 35% | 11 | +2,99 | +4,09 | −0,04 | 1,84% |

Ganho e falta são diferenças médias em pontos percentuais frente ao mensal sem parcela. Uma queda da falta indica mais alimentos entregues. As médias dão o mesmo peso a cada combinação de cenário e data. O número de aprovações também considera a pior ocorrência diária e a falta do mínimo na janela inicial de cada implantação.

**Se a prioridade for proteger o consumo inicial e preservar os alimentos básicos, o reforço é a opção mais promissora desta rodada.** A parcela igual sobe cinco pontos para cada ponto em falta na abertura, partindo de 10% até o teto de 35%. No máximo 4,2% dos vales livres mudam de destinatário líquido em um dia. Na interrupção com implantação no dia 0, a cobertura do primeiro quinto foi de 68,53% no mensal, 67,05% com a parcela original e 71,08% com o reforço. O ganho do reforço frente ao mensal foi de 2,55 pontos no primeiro dia, com intervalo de 95% de 2,45 a 2,64.

**O balcão é uma opção de menor redistribuição.** A loja permite a compra livre de até 0,10 unidade adicional de referência por alimento quando a oferta livre está abaixo disso e a reserva supera três dias do mínimo. Apenas a sobra acima desse limite pode completar a oferta. No mesmo exemplo, a cobertura inicial chegou a 70,31%. O custo de abrir o estoque aparece na crise. A falta média nos dias 180 a 239 foi de 4,99% no balcão, 4,18% com o reforço e 5,95% no mensal.

Há outras diferenças importantes.

- No perfil que prioriza alimentos, a cobertura média do quarto e do quinto grupos nos primeiros 60 dias caiu 0,83 e 0,53 ponto com o reforço. Com o balcão, as perdas foram 0,62 e 0,37. O reforço passou nos quatro critérios conjuntos contra o mensal com o mesmo reforço em 14 das 16 combinações.
- Nos quatro perfis com dotação desigual, tanto o balcão quanto o reforço passaram no teste inicial em **64 de 64 combinações**. Foram 960 trajetórias sem perda diária nos primeiros 60 dias para cada alternativa. Até o dia 240 após a troca, foram 945 em 960. A exceção apareceu no erro de previsão com a troca no dia 180, quando o primeiro quinto dava menos peso aos alimentos.
- Com dotação e gostos iguais, nenhuma das duas opções passa no teste inicial. A formação gradual, em 45 dias, com prioridade a pedidos rápidos na primeira encomenda, manteve o primeiro dia no nível do mensal e aumentou a média dos 60 dias nos 16 casos. Ainda houve dias piores.
- A segunda rodada foi desenhada depois de observar a falha no primeiro teste. Ela não constitui validação externa. Uma [contraprova com os dois mercados](#o-reforço-diante-dos-dois-mercados) examina o reforço em separado.

## O que se pode atribuir à produção

Em 900 dias, o Cibcom com reserva e divisão de 10% a 20% superou o mensal com a mesma fórmula de distribuição nas 48 combinações principais. O critério exige maior cobertura do primeiro quinto e da população, menor trabalho por cesta e falta alimentar sem aumento nos dias 180 a 239. Nos primeiros 60 dias, a cobertura do primeiro quinto superou a do mensal com a mesma fórmula em 35 das 48 combinações. Com a mesma parcela de 15% em ambos, a proposta continua passando nos quatro critérios conjuntos em 48 de 48.

A regra adaptativa usa a oferta de cada loja. Duas lojas podem aplicar a mesma fórmula e calcular parcelas diferentes. A parcela fixa de 15% elimina também essa diferença. Os controles de mercado começam no dia 0. O leilão recebe previsão, reposição e reserva equivalentes às do plano. As firmas com compra pública voluntária escolhem pelo lucro esperado e podem recusar pedidos. Nesse mercado também mudam os preços, o crédito, o estoque e a forma de contratar. A comparação não isola todos esses efeitos.

| Interrupção, 90% das horas, mesma fórmula de 10% a 20% | 1º quinto nos primeiros 60 dias | Falta nos dias 180 a 239 | 1º quinto em 900 dias | Cesta geral em 900 dias | Trabalho por cesta |
|---|---:|---:|---:|---:|---:|
| Cibcom mensal | 70,03% | 5,57% | 63,05% | 84,62% | 1,07000 |
| Cibcom com reserva | 70,06% | 4,15% | 63,81% | 85,74% | 1,05776 |
| Leilão protegido | 70,06% | 4,53% | 63,80% | 85,79% | 1,05713 |
| Compra pública voluntária | 73,75% | 12,84% | 63,02% | 84,03% | 1,06935 |

Nas 24 combinações de cenário e teto, a compra voluntária cobriu mais da cesta do primeiro quinto nos primeiros 60 dias. A proposta passou nos quatro critérios conjuntos em **11 de 24** frente à compra voluntária e em **2 de 24** frente ao leilão protegido. Com 15% fixos, os resultados foram 14 e 3 de 24, respectivamente. Há evidência para testar a regra no Cibcom. A comparação com uma economia de mercado em geral exige outras evidências.

## O reforço diante dos dois mercados

Na [contraprova](CONTRAPROVA.md), os três arranjos receberam o mesmo reforço de 10% a 35%. Mantivemos a prioridade alimentar do primeiro quinto, a implantação no dia 0 e o teto de 90% das horas. Repetimos os oito cenários com [30 novas sequências](dados/mercados.csv). Os valores diferem um pouco dos da rodada anterior porque os sorteios mudaram.

O mercado com compra voluntária mantém três marcas por produto. Quando uma marca esgota o estoque, o cliente pode procurar outra e depois tentar um substituto. Cada firma recebe o preço que cobrou. As famílias pagam pelas compras com o saldo disponível. O reforço redistribui parte da dotação entre elas sem aumentar o total. As vendas observadas afetam as decisões seguintes das firmas.

| Interrupção com reforço | Verba deslocada em 60 dias | 1º quinto em 60 dias | Falta nos dias 180 a 239 | 1º quinto em 900 dias | Cesta geral em 900 dias | Trabalho por cesta |
|---|---:|---:|---:|---:|---:|---:|
| Cibcom mensal | 1,20% | 70,06% | 5,70% | 63,09% | 84,74% | 1,06855 |
| Cibcom com reserva | 1,61% | 70,30% | 4,17% | 63,92% | 85,82% | 1,05678 |
| Leilão protegido | 1,61% | 70,30% | 4,56% | 63,79% | 85,84% | 1,05653 |
| Compra pública voluntária | 1,65% | 74,29% | 4,35% | 64,03% | 84,34% | 1,06610 |

**O resultado muda conforme a pergunta.** Nos primeiros 60 dias, a compra voluntária cobriu 3,99 pontos a mais da cesta do primeiro quinto em todos os cenários. O leilão e o Cibcom com reserva empataram nessa janela. Na interrupção logística, a reserva do Cibcom reduziu a falta dos 11 mínimos em 0,39 ponto frente ao leilão e 0,18 frente à compra voluntária.

Em 900 dias, o Cibcom com reserva cobriu mais da cesta geral que a compra voluntária em todos os cenários. Para o primeiro quinto, essa vantagem apareceu em apenas três. Frente ao leilão, o Cibcom cobriu mais da cesta do primeiro quinto em sete cenários e mais da cesta geral em apenas um.

| Comparação do Cibcom com reserva e reforço | Maior cobertura do 1º quinto | Maior cobertura geral | Menos trabalho por cesta | Falta sem aumento | Quatro critérios juntos |
|---|---:|---:|---:|---:|---:|
| Frente ao mensal com reforço | 8 | 8 | 8 | 8 | 8 |
| Frente ao leilão protegido | 7 | 1 | 2 | 8 | **1** |
| Frente à compra voluntária | 3 | 8 | 6 | 8 | **2** |

Cada coluna conta cenários, de um total de oito. A falta usa a janela dos dias 180 a 239. Os demais critérios usam 900 dias. As contagens comparam médias. No cenário de erro de previsão, a vantagem média do primeiro quinto frente ao mensal com reforço foi de apenas 0,001 ponto, com intervalo de 95% de −0,018 a +0,021. Os dados são compatíveis com um empate nesse caso.

O controle com 35% fixos por 240 dias desloca 4,2% da verba livre por dia em todos os arranjos antes da retirada gradual. Nessa condição o Cibcom passou nos quatro critérios em 7 de 8 cenários frente à compra voluntária e em 1 de 8 frente ao leilão. O custo de redistribuição é maior. A comparação ainda deixa de fora o balcão, outros tetos de horas e a implantação tardia com esse perfil de preferências.

## Como reproduzir

O [painel](painel.html) contém os dados dos gráficos, o código de navegação e os estilos. Abra-o diretamente em um navegador. Para conferir as dez tabelas, as três notas de método, as médias, as contagens de perdas, a orientação das diferenças e a identificação dos dados do painel, basta a biblioteca padrão do Python. Parta de `prototipos/comparacao-br`.

```powershell
py -3.12 -B -X utf8 transicao/conferir.py
```

Para reproduzir as simulações, use Python 3.12 com as [dependências do comparativo](../requirements.txt). Os comandos abaixo usam o ambiente virtual do protótipo vizinho. Se ainda precisar de um, crie-o com `py -3.12 -m venv .venv`, use `$python = "./.venv/Scripts/python.exe"` e rode `& $python -m pip install -r requirements.txt`.

```powershell
$python = "../convergence-br/.venv/Scripts/python.exe"
& $python -B -X utf8 -m unittest discover -s transicao/tests
& $python -B -X utf8 -m transicao --etapa repetir
$destino = Join-Path ([System.IO.Path]::GetTempPath()) ("cibcom-transicao-" + [guid]::NewGuid())
& $python -B -X utf8 -m transicao --etapa tudo --jobs 6 --out $destino
& $python -B -X utf8 transicao/conferir.py --out $destino
```

Sem argumentos, `-m transicao` só confere os resultados. A etapa `repetir` refaz uma seleção de casos de todos os blocos. Para recalcular por partes, rode as etapas `principal`, `datas`, `resistencia`, `preferencias`, `ajuste` e `mercados` com a mesma pasta de saída. Por fim, use `relatorio`. A ordem das séries no arquivo é fixa, mesmo com vários processos.

| Arquivo | Como ler |
|---|---|
| [Principal](dados/principal.csv) | 18.720 registros por cenário, teto, data, sequência e alternativa. |
| [Datas](dados/datas.csv) e [resistência](dados/resistencia.csv) | 2.400 e 480 registros, respectivamente. |
| [Preferências](dados/preferencias.csv) e [ajuste](dados/ajuste.csv) | 2.880 e 8.400 registros de compras com cinco contas simultâneas. |
| [Contraprova](dados/mercados.csv) | 2.640 registros com prioridade alimentar, incluindo os dois mercados. |
| [Dias](dados/dias.csv) | 43.200 médias diárias do primeiro quinto, falta do mínimo e incidência da parcela. O dia 0 abre a simulação. |
| [Médias](dados/medias.csv) | Cada linha resume as sequências de uma condição. `early1` a `early5` medem cobertura nos 60 primeiros dias da troca. `group1` a `group5` usam 900 dias. `raw60_1` a `raw60_5` e `volume1` a `volume5` medem o volume antes de limitar a cesta. |
| [Decisão](dados/decisao.csv) | Diferenças diretas frente ao mensal. `transition` testa a implantação, `window` a janela fixa e `long_run` os quatro critérios conjuntos. `daily60` e `daily240` contam sequências que não perderam um só dia na respectiva janela. |
| [Pares](dados/pares.csv) | `gain` positivo favorece a alternativa à esquerda. Para falta e trabalho por cesta, isso significa redução. `low` e `high` são os limites do intervalo de 95%. |

Há 35.520 registros de comparação. Uma mesma trajetória física admite vários rateios quando a composição das compras é idêntica. Repetir sementes sob regras, datas e cenários diferentes não amplia o número de observações independentes. Os intervalos usam 4.000 reamostragens das diferenças entre sequências completas. A variação reflete apenas os sorteios de preferências deste modelo. Não há correção de múltiplas comparações.

Os pesos e prazos vêm do [protótipo de produção](../METODO.md). As parcelas iniciais, a intensidade dos choques e a validade dos alimentos são escolhas experimentais. O custo administrativo da nova emissão, as reações à mudança de renda, a formação de poupança e a viabilidade política de cada divisão exigem investigação própria. A validação cobre os [arquivos identificados por SHA-256](SHA256SUMS). Nenhuma regra geral do projeto foi substituída.
