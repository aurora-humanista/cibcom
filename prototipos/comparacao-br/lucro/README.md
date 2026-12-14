# E se a firma puder recusar o pedido?

[Abrir o painel](painel.html) · [Voltar à comparação com contratos](../README.md) · [Médias](dados/medias.csv) · [Diferenças pareadas](dados/pares.csv)

**Neste ensaio, cada produtor busca apenas o próprio lucro esperado.** O mesmo objetivo cabe em mercados diferentes. Uma firma que aceita o preço dado escolhe quanto produzir. Uma firma com poder de preço também precisa estimar quantos clientes perderá se cobrar mais. A diferença aparece tanto no [modelo competitivo](https://openstax.org/books/principles-microeconomics-3e/pages/8-2-how-perfectly-competitive-firms-make-output-decisions) quanto no [caso de um único vendedor](https://openstax.org/books/principles-microeconomics-2e/pages/9-2-how-a-profit-maximizing-monopoly-chooses-output-and-price).

A exclusividade do lucro é uma hipótese para o teste. Há evidência de que acionistas podem atribuir peso também ao bem-estar de consumidores. Um [experimento de pesquisa sobre as preferências de acionistas](https://www.nber.org/papers/w32064) investigou como eles votariam. Isso não determina o comportamento de cada empresa real.

## O que o leilão anterior pressupunha

O [modelo com contratos](../METODO.md) já continha previsões locais de vendas, margens, custos financeiros e prejuízos. Os fornecedores disputavam a produção adicional. A produção de partida, porém, estava contratada em todas as revisões. No braço sem piso alimentar havia um mínimo técnico de 20% da referência por bem. No protegido, os 11 alimentos passavam a 80%, limitados pela capacidade. As empresas podiam ganhar ao assinar contratos desse tipo. A assinatura não fazia parte da decisão simulada.

O [leilão de trabalho e insumos](../duelo/market.py) compatibiliza os lances simultaneamente por programação linear. Os fornecedores tomam os preços dos fatores como dados. Essa parte do mercado é idealizada. As vendas no varejo ainda podem frustrar as expectativas. O exercício também parte de uma conta setorial para repartir a receita e permite que um entrante assuma uma instalação insolvente.

Para medir **só a obrigação de 20%**, repetimos o leilão sem piso alimentar, retirando o mínimo e preservando as demais regras. No dia 180 dos choques combinados, sequência 2001, a encomenda de laminados e tubos de aço passou de 20% da referência para zero. Em 90 das 240 trajetórias algum setor parou ao menos um mês. A maior mudança absoluta na cobertura média da cesta, entre os oito cenários, foi de 0,0051 ponto percentual. No corte logístico a falta continuou em 37,82%. A restrição era efetiva em alguns setores e teve pouco efeito nesse indicador agregado.

O [controle](auditoria.py) reproduz também o leilão com contratos. Na repartição de receitas antiga, quando não chega lote algum e ainda há estoque para vender, usamos a última divisão registrada no setor. Esse ajuste evita dividir por zero na suspensão da produção. As 480 trajetórias dos dois tratamentos de referência reproduzem as métricas anteriores. Consulte [as execuções](dados/auditoria.csv) e [os exemplos dos dias 180 e 210](dados/exemplo.csv).

## O que aconteceu na interrupção logística

Por 60 dias, 30% das remessas de sete alimentos se perdem. Os números são médias de 30 sequências. A coluna sem choque usa os mesmos dias e sorteios na ausência da interrupção.

| Regra | Falta sem choque | Falta com corte | Cesta atendida | Horas usadas | Trabalho por cesta |
|---|---:|---:|---:|---:|---:|
| Cibcom com piso, revisão mensal | 0,00% | 6,40% | 88,97% | 99,89% | 1,119 |
| Firmas com compra voluntária e parcelas fixas | 0,00% | 12,34% | 87,34% | 94,30% | 1,106 |
| Mesmas firmas, saldo da compra devolvido | 0,00% | 13,25% | 87,57% | 95,70% | 1,111 |
| Firmas sem compra pública, gastos conforme a renda | 38,03% | 49,16% | 79,95% | 93,69% | 1,201 |
| Firmas sem compra pública, parcelas fixas | 27,54% | 41,40% | 85,18% | 93,69% | 1,130 |
| Firmas sem compra pública, parcelas iguais | 0,03% | 9,73% | 93,72% | 93,69% | 1,033 |
| Cibcom sem piso alimentar, parcelas fixas | 24,97% | 37,86% | 87,04% | 99,99% | 1,143 |

A falta mede a parcela dos 11 mínimos alimentares que o quinto de menor renda inicial deixou de receber nos dias 180 a 239. Cada mínimo vale 80% da referência do produto. A cobertura mede quanto da cesta de 69 bens foi atendido nos cinco grupos nos dias 180 a 539, com pesos de trabalho e limite por bem. Excedentes de um produto não cobrem outros. Horas e trabalho por cesta abrangem os 900 dias. O índice divide o trabalho total, líquido da variação de estoques e de lotes em trânsito, pela quantidade atendida no mesmo período. Um índice menor indica menos trabalho por cesta.

**O choque explica só parte da falta.** No mercado sem compra pública ou transferências, 38,03% já faltariam sem a interrupção. O acréscimo foi de 11,14 pontos. Alterar apenas a divisão da verba muda muito o acesso porque supomos os mesmos perfis de compra e o mesmo orçamento total. Nesse caso as vendas agregadas e a fabricação ficam idênticas. A mudança é distributiva.

**O pedido pode ser recusado.** Com parcelas fixas, de cada 100 unidades solicitadas em média, o comprador público recebeu 82,20. As firmas não tinham 8,99 para ofertar e destinaram 8,82 ao varejo, onde previam receber mais. O quinto de menor renda repôs 5,46 com suas compras. Restaram 12,34 de falta. Há pequenas diferenças de arredondamento. A [tabela por firma](dados/firmas.csv) distingue indisponibilidade, preferência por outra venda e entrega abaixo do aceite. A alternativa com devolução reabre a procura e libera a verba não usada para compras privadas no mesmo dia. Nesse cenário, mais mercadoria passou ao varejo e a falta final do primeiro grupo aumentou.

**Cobertura e eficiência podem indicar direções diferentes.** Com as mesmas parcelas fixas, o Cibcom com piso cobriu mais da cesta do que as firmas com compra voluntária nos oito cenários. As firmas usaram menos trabalho por cesta nos oito. A troca de leilão por firmas com preços próprios também altera coordenação, crédito, estoques, falências e frequência do preço. Seria incorreto atribuir toda a diferença ao lucro.

## E se o plano dispuser de menos horas?

Com o mesmo limite inicial, as empresas podem deixar trabalho sem uso. Repetimos o plano impondo em cada mês um teto igual às horas usadas pelas firmas na mesma sequência. Ele continua sujeito às restrições materiais e pode usar menos que esse teto. O orçamento de consumo e a unidade de medida continuam os mesmos. Trata-se de uma comparação retrospectiva. Uma economia em operação não observaria a alternativa simulada.

| Cenário com proteção | Cibcom usual | Firmas com compra voluntária | Cibcom com teto mensal | Diferença do plano limitado, em p.p. |
|---|---:|---:|---:|---:|
| Sem choque estrutural | 90,41% | 89,54% | 89,22% | −0,31 |
| Interrupção logística | 88,97% | 87,34% | 87,79% | +0,45 |
| Quebra de safra | 88,47% | 86,86% | 86,94% | +0,08 |
| Mudança de preferências | 89,65% | 87,84% | 88,05% | +0,21 |
| Nova técnica sob escassez | 87,92% | 84,18% | 84,11% | −0,07 |
| Choques combinados | 86,65% | 83,34% | 84,23% | +0,89 |
| Erro de previsão | 86,65% | 82,47% | 83,50% | +1,03 |
| Interrupções repetidas | 88,26% | 86,54% | 87,13% | +0,58 |

São coberturas da cesta em 360 dias. Calculamos as diferenças antes de arredondar. No corte simples a vantagem média caiu de 1,63 para 0,45 ponto, com intervalo de 95% de 0,36 a 0,55 para o plano limitado. A falta no plano passou de 6,40% para 6,74%. Na quebra de safra, o intervalo de cobertura vai de −0,02 a +0,19 ponto, compatível com ambas as direções. O plano com teto mensal usou menos trabalho por cesta nos oito cenários desse confronto.

Testamos também um teto **fixo de 95% só para o plano**, próximo ao esforço observado nas empresas. Ele prescinde da decisão mensal do concorrente. A cobertura do plano superou a das firmas em três cenários com proteção. No corte simples caiu para 86,27%. Os dois testes foram propostos após a leitura inicial dos dados. A regra oficial do Cibcom permanece como estava. Consulte [os resultados](dados/trabalho.csv) e [os tetos mês a mês](dados/limites_mensais.csv).

### Checagem em novas sequências

Repetimos a comparação com proteção para o corte simples e a ausência de choque, preservando os parâmetros e trocando apenas as sequências para 81001 a 81030. Com o teto mensal observado, o Cibcom cobriu 87,76% ante 87,23% das firmas no corte e 89,22% ante 89,57% sem choque. As diferenças calculadas antes do arredondamento foram de +0,54 e −0,35 ponto percentual. A direção nos dois cenários se manteve. Esses sorteios adicionais não entram nas médias ou intervalos do painel. A checagem testa a variação de demanda dentro do mesmo modelo.

## Como uma firma decide

A [função de decisão](produtor.py) recebe previsões de pedidos privados, um eventual lance público, preço dos fatores, capacidade, caixa e estoque esperado. Nenhuma parcela do ganho vem de alimentar pessoas, utilizar horas, evitar falta ou preservar participação de mercado. As preferências chegam à firma por meio do que ela espera vender.

1. **Preço e procura.** Cada uma das três empresas de um bem considera 21 cotações em torno da sua última. Ela mantém as últimas cotações rivais na previsão. A fração de clientes prevista para cada vendedor é proporcional a seu preço elevado a −8. Os concorrentes podem rever preços ao mesmo tempo. As previsões individuais podem ser incompatíveis. A procura total reage ao preço médio das marcas. O preço de reserva é oito vezes a referência. As firmas aprendem com a procura observada e o tempo de exposição, com velocidades mensais de 0,35, 0,50 e 0,65. O varejo pode encaminhar gasto frustrado a outra marca e parte a outros produtos do mesmo grupo.
2. **Quantidade.** Para cada preço, a firma avalia a receita prevista das vendas privadas e públicas, atendendo primeiro o comprador mais remunerador. Em empate, a oferta pública certa tem prioridade. Se `q` é o lote diário, `s` o estoque previsto por dia no mês da entrega e `a` a fração que deve chegar, a venda esperada total não pode superar `s + a × q`. O custo incide sobre todo o lote produzido. A firma escolhe o volume que maximiza a receita prevista menos esse custo. O ganho marginal cai quando se esgota a procura de cada comprador. Isso permite comparar todos os volumes relevantes sem discretizar a quantidade.
3. **Opção de parar.** Mesmo com `q = 0`, há a opção de vender estoque. O preço dessa alternativa também é otimizado. Só há fabricação quando o melhor resultado com o lote supera o de parar. Na loja, o custo passado do lote já está pago. Uma venda abaixo do custo não obriga a fabricar mais. O exemplo de dez unidades do painel usa essa mesma função, três cotações e nenhuma perda de transporte.
4. **Insumos e prazo.** O salário inicial é 0,84, com mínimo de 0,75. As rendas dos dois insumos começam em zero. Em cada uma de seis rodadas, a firma escolhe a técnica de menor custo disponível e os ofertantes de fatores ajustam cotações conforme o excesso de pedidos. O passo é 0,18, com a variação da procura relativa limitada a 40% em cada sentido. Se ainda falta um fator, aplica-se o menor quociente entre oferta e procura aos pedidos e as firmas podem reduzi-los. Não se exige que o processo encontre um equilíbrio. Os prazos são de 30, 90 ou 120 dias, com custo financeiro de 0,3% ao mês sobre a fabricação. A reserva comum de insumos segue o calendário do cenário, inclusive sua duração prevista.
5. **Caixa e investimento.** Cada empresa começa com caixa equivalente a 45 dias de sua parte da produção de referência mais o prazo de entrega. Paga a fabricação e o custo financeiro na encomenda. Uma obra precisa prometer ganho adicional em 360 dias superior ao seu custo, sob a demanda e as cotações previstas. O limite conjunto de investimento é de 2,5% das dotações por mês. A firma pode gastar até um quarto do caixa na obra, dentro do limite de capacidade. Distribui excedentes acima do caixa de abertura. Não há socorro automático ou entrada de novas empresas. O resultado corrente registra as vendas menos os custos dos lotes que chegaram ao vencimento naquele mês, inclusive perdas de transporte. O fluxo de caixa contém as compras e o investimento atuais. São contas diferentes.
6. **Entrega.** Os estoques são individuais e saem pela ordem de chegada. As firmas podem reservar uma fração da oferta pública e vender o restante aos consumidores. Cada uma recebe só pela própria venda. O preço anunciado e a quantidade fabricada são revistos mensalmente na configuração central. A previsão da produção e a cotação de venda do estoque atual podem diferir. O [registro mensal](dados/meses.csv) e os [registros por firma](dados/firmas.csv) permitem acompanhar as duas decisões.

Essa é uma estratégia de lucro esperado com informação e horizonte limitados. Não há prova de escolha ótima ao longo de toda a vida da empresa, coordenação perfeita, livre entrada ou concorrência perfeita. O número de concorrentes, o crédito, a duração dos preços, as técnicas, as curvas de procura e os prazos são hipóteses de simulação.

## O que varia nas tabelas

As sete configurações centrais compartilham o mesmo objetivo empresarial. Os tratamentos de verba mantêm o gasto total disponível em 1.000 unidades por dia. As famílias partem de reservas financeiras. Salários seguem as parcelas de 12%, 16%, 20%, 24% e 28%. Rendas de fatores, encargos financeiros e dividendos são destinados aos cinco grupos nas proporções de 2,5%, 5%, 10%, 22,5% e 60%. Na compra pública a contribuição segue as parcelas salariais e o gasto só ocorre mediante entrega.

| Chave em `mercados.csv` | Compra pública | Divisão da verba privada |
|---|---|---|
| `income` | Ausente | Renda de salários e propriedade do mês anterior, sem transferências |
| `free` | Ausente | Parcelas fixas de 12% a 28% |
| `equal` | Ausente | 20% por grupo |
| `buyer_income` | Oferta recusável | Renda de salários e propriedade |
| `buyer` | Oferta recusável | Parcelas fixas |
| `buyer_equal` | Oferta recusável | 20% por grupo |
| `refund` | Oferta recusável, devolução no dia | Parcelas fixas |

O poder público propõe até 80% da referência em cada um dos 11 alimentos, ao preço-base, dividido igualmente entre os fornecedores. Em `buyer` o saldo não utilizado fica reservado. Em `refund` o orçamento privado e a procura por alimentos incorporam a parte não entregue. A proposta é uma receita possível para a firma. Não há fabricação obrigatória.

Oito variações aplicadas separadamente a `free` e `buyer` mudam a facilidade de trocar de marca para 4 ou 16, a revisão do preço para cinco dias, o tamanho dos passos de preço, as rodadas de insumos para uma ou doze, o caixa inicial para cinco dias mais o prazo ou o custo financeiro para 1,5% ao mês. A [definição dos tratamentos](experimento.py) registra as escolhas. Não selecionamos a variante por sua capacidade de reduzir a falta.

Os controles `contract`, `private` e `released` usam o leilão. `cibcom30` e `nofloor` são as regras mensais de referência do plano. `plan_equal` e `nofloor_equal` igualam os vales. `plan_cap` e `nofloor_cap` reproduzem os tetos mensais das empresas. `plan95` e `nofloor95` usam o teto fixo. As chaves de cada tabela são locais. Na tabela da etapa 2, `equal` designava outro tratamento.

- [Trajetórias de mercado](dados/mercados.csv) reúne 23 configurações × 8 cenários × 30 sequências, totalizando 5.520 execuções. [Auditoria](dados/auditoria.csv) reúne 1.200 controles. O [diagnóstico de horas](dados/trabalho.csv) acrescenta 960 execuções do plano.
- [Médias](dados/medias.csv) inclui as 36 regras com os controles anteriores. `d20_60` mede a falta em 60 dias. `extra_gap` subtrai o contrafactual sem choque. `service` mede cobertura em 360 dias. `labor_per_service` é o índice de trabalho em 900 dias. Os campos `delivered60`, `short60`, `private60`, `missed60` e `offset60` medem quantidades em 60 dias. `paid_share`, `incapable`, `redirected` e `undelivered` ponderam pelo preço-base nos 900 dias. Células vazias indicam medidas inaplicáveis ou não calculadas.
- [Pares](dados/pares.csv) usa `gain` positivo quando a primeira regra cobre mais ou tem menos falta ou custo. Cada intervalo de 95% usa 4.000 reamostragens das 30 diferenças entre sequências inteiras. O pareamento verifica a assinatura dos mesmos recursos, prazos, choques e sorteios. A incerteza das hipóteses fica fora desse intervalo. A exploração de várias comparações recomenda cautela.
- As contas por mês cobrem a sequência 2001 nos sete tratamentos centrais. A amostra de firmas inclui todos os 11 alimentos em dois cenários para `free` e `buyer` e todos os 69 bens nos dias 180 e 210 dos choques combinados. A base de escala e as hipóteses comuns estão no [método da etapa 2](../METODO.md). Os percentuais não estimam a insegurança alimentar brasileira.

## Reprodução local

O [painel](painel.html) abre sem servidor no navegador. Na pasta `prototipos/comparacao-br/lucro`, o ambiente do protótipo brasileiro contém as dependências da [etapa 2](../requirements.txt). Foram usados Python 3.12, NumPy 2.3.5 e SciPy 1.16.3. A verificação simples usa apenas a biblioteca padrão.

```powershell
py -3.12 -B -X utf8 conferir.py
$python = "../../convergence-br/.venv/Scripts/python.exe"
& $python -B -X utf8 -m unittest discover -s tests
& $python -B -X utf8 conferir.py --repetir
& $python -B -X utf8 rodar.py --suite rapido
& $python -B -X utf8 amostra.py --jobs 2
```

A [checagem adicional](amostra.py) escreve `scratch/amostra_extra.csv` por padrão. Para reproduzir o painel em outra pasta, preservando os dados de referência, mantenha no projeto as [trajetórias da etapa 2](../results/trajetorias.csv). A execução completa pode demorar vários minutos.

```powershell
$destino = Join-Path ([System.IO.Path]::GetTempPath()) ("Cibcom-lucro-" + [guid]::NewGuid())
& $python -B -X utf8 rodar.py --suite tudo --jobs 6 --out $destino
& $python -B -X utf8 conferir.py --out $destino
```

É possível executar `auditar`, `principal` e `trabalho` separadamente com o mesmo destino, seguidos de `relatorio`. O painel e os nove CSV são verificados pelo arquivo [SHA256SUMS](SHA256SUMS).
