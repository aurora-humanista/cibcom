# Quanto pão teria saído se a prateleira não esvaziasse?

Este guia explica como se estima a procura na loja. Usamos um produto de cada
vez para enxergar o efeito do horário em que acaba, do prazo de reposição e
da validade. A [decisão de produção da cesta](../convergence-br/GUIA.md)
entra em outro ensaio, com 69 bens disputando os mesmos recursos.

## O que a loja sabe

A padaria recebeu 70 pães e os vendeu até a metade do expediente. A esse ritmo,
se tivesse pão o dia todo, venderia 140. A estimativa pressupõe que os clientes
cheguem ao longo do dia a um ritmo regular. Se quase todo mundo compra cedo,
ela exagera a procura. No registro de consumo ficam as 70 unidades que saíram.

O ponto de distribuição compara a estimativa com as 70 unidades entregues. Com
ganho de 0,2, o pedido em vales subiria 20%. O limite diário reduz a alta a 10%.
Se não há entrega ou não há tempo com estoque, a loja mantém o pedido em vales
e informa a interrupção. Se havia produto o dia todo e ninguém o quis, houve
uma observação válida de procura zero.

## Como simular uma falta

Na simulação sabemos quanto as pessoas tentaram levar. Isso permite calcular
quando acabou o estoque, arredondando o horário para cima em 24 intervalos.
Na conta da loja entram as retiradas e a parte do dia com estoque. Para aferir
o erro, o programa guarda a procura total em separado.

Testamos também outros instrumentos. Uma loja de comparação observa toda a
procura, inclusive a de quem voltou para casa de mãos vazias. Outra aumenta
o pedido em vales pelo máximo diário quando o bem acaba. Uma terceira tenta
manter uma quantidade fixa em estoque. Na última há uma fila que, no teste
de referência, registra metade dos pedidos que ficaram sem atendimento.
A fila entra em um experimento com estoque de segurança.

| Cenário | O que acontece |
|---|---|
| Só variações (`noise`) | Nenhum choque, só as variações sorteadas da demanda |
| Alta da demanda (`demand_up`) | A demanda sobe 20% e fica lá |
| Plano curto (`plan_short`) | O plano começa 20% abaixo da demanda |
| Corte de oferta (`supply_shock`) | As entregas caem 30% durante 60 dias e depois voltam ao normal |

A grade principal tem 8.640 simulações de 3.650 dias. Destas, 1.728 usam a
estimativa pelo tempo com estoque. Outras 2.048 exploram as hipóteses da fila
e 4.864 tratam dos tipos de produto e da frequência de revisão.
O modelo testa os cenários com e sem variação aleatória da procura. Para cada
conjunto de parâmetros, a sequência de variações é a mesma entre as lojas.

## O que o custo e a quantidade mostram

Tomemos o corte de oferta com três dias de estoque inicial, atraso de 30 dias,
ganho diário de 0,2, variação aleatória de 5% e revisão anual da previsão.
A elasticidade mede quanto a quantidade procurada reage a uma mudança do
pedido em vales. Quanto menor, menos as pessoas reduzem o pedido quando
o produto fica mais caro.

Com elasticidade de 0,5, o estoque foi suficiente. Com 0,2, houve 45 dias de
ruptura e o custo subiu em 38 deles. O alarme que exige duas altas consecutivas
no teto diário e prateleira vazia não disparou. Se em vez disso usarmos o
limite experimental de 1,5 vez o custo de plano, há 42 dias de alarme
mesmo com encomendas suficientes. O problema estava na entrega.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/shortage-dark.svg">
  <img alt="Custo e falta durante o corte de entregas, com quatro formas de observar a loja." src="results/charts/shortage-light.svg" width="900">
</picture>

**Dá para atender a procura ao custo cobrado e ainda levar menos para casa.**
No cenário de encomenda 20% abaixo da procura, com elasticidade de 0,5, não
houve ruptura. As retiradas somaram 95,82% do que as pessoas teriam levado
ao custo de plano. O custo mais alto também pode racionar o consumo.

## O que significa estabilizar

Se a quantidade entregue se mantém constante e há estoque, perto do equilíbrio
o erro diário em logaritmo é multiplicado aproximadamente por 1 − g·ε.
O ganho g controla a rapidez da reação e ε é a elasticidade. No gráfico,
com g·ε igual a 0,5 o custo se aproxima sem ultrapassar o alvo. Com 1,5
passa do ponto e volta. Com 2,5 continua oscilando até o fim do teste.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/fast-loop-dark.svg">
  <img alt="Ajuste diário do pedido em vales quando aumenta a procura." src="results/charts/fast-loop-light.svg" width="900">
</picture>

Para estudar prazos, simulamos uma previsão para um bem isolado. A cada revisão
usamos a média da procura observada e a média dos pedidos em vales nos mesmos
dias para estimar o que sairia ao custo de plano. Avançamos metade da distância
em logaritmo. Se nenhum dia da janela tiver observação, a encomenda é mantida.
Com a estimativa correta da elasticidade, sem ruído e com a encomenda inicial
20% abaixo da procura, o erro entra na tolerância a partir da terceira revisão
anual para as quatro elasticidades.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/slow-loop-dark.svg">
  <img alt="Efeito de subestimar ou superestimar a elasticidade numa previsão anual de um único bem." src="results/charts/slow-loop-light.svg" width="900">
</picture>

O cenário mais desfavorável da medição pelo tempo com estoque deixou 4,32% da
procura sem atendimento. Esse teste reiniciou o custo a cada ano, com ε de 0,2,
ganho de 0,1, encomenda inicial 20% curta, sem atrasos e sem ruído. A previsão
passou no critério a partir da quinta revisão. O Cibcom mantém o custo da loja
entre revisões. O ensaio mostra por que acompanhamos também o atendimento.

## Estoque e validade

A política de fila aparece como `proposed` nos arquivos. Quando o estoque cai
abaixo do nível de segurança, o pedido em vales sobe. Testamos duas maneiras
de lidar com uma sobra. Com uma **faixa**, o estoque entre o nível de segurança
e o limite deixa de pressionar o custo, e o excesso acima do limite sai com
desconto. Com um **amortecedor**, o estoque dentro da faixa absorve o choque.
A encomenda seguinte é reduzida para escoar o que ultrapassou o limite,
com um corte máximo de metade da encomenda.

| Tipo | Validade | Estoque de segurança | Limite | Demora para produzir mais |
|---|---|---|---|---|
| perecível | 7 dias | 3 dias | 5 dias | 30 dias |
| perecível de reposição lenta (como uma colheita) | 7 dias | 3 dias | 5 dias | 120 dias |
| semidurável | sem | 7 dias | 90 dias | 30 dias |
| durável | sem | 7 dias | 365 dias | 90 dias |

As classes e os prazos são ilustrativos. No ensaio com fila, um limite único
de três dias para o alarme de superprodução sinaliza até o estoque normal de
sete dias de um bem durável. Um limite alto demais, por sua vez, pode deixar
passar um excesso se o custo já caiu o bastante para escoá-lo.

### Como o excedente é absorvido

Os exemplos a seguir comparam a faixa e o amortecedor, com revisão anual,
estoque inicial de segurança e ε de 0,5, salvo indicação em contrário.

- **Um estoque herdado é escoado devagar, mas pelo custo.** Com a faixa, um durável que começa com
  730 dias de estoque chega a 5% do limite de 365 dias depois de 828 dias (ε = 0,5): o excesso cai
  cerca de dois terços a cada 280 dias. Ele sai porque as pessoas levam mais a um custo menor, que
  chega a 0,2005 do custo de plano no começo; o plano continua do tamanho da demanda, então a
  produção não é cortada. Sem a faixa, o estoque chega a 5% do limite em 76 dias e segue caindo até
  os 7 dias de segurança, com o custo a 0,0108. Um desconto menor escoaria mais devagar.
- **O amortecedor escoa o mesmo estoque produzindo menos, ao custo de plano.** O durável que começa
  com 730 dias mantém o custo no custo de plano (1,0000), tem a produção cortada à metade (menor
  plano 0,5000) e, nos 10 anos, produz 0,8877 da demanda ao custo de plano, enquanto a faixa
  continua produzindo e entrega os bens a mais às pessoas a um custo menor (até 0,2005 do custo de
  plano com ε = 0,5, e 0,0212 com ε = 0,2). Para o durável, é mais lento: chega a 5% do limite
  depois de 1.148 dias com replanejamento anual (965 com o semestral), contra 828 com a faixa; e,
  como o corte leva 90 dias para chegar às entregas, o estoque segue caindo até 320 dias, abaixo do
  limite, mas longe do estoque de segurança. Para o semidurável, é mais rápido: 741 dias (384 com
  replanejamento semestral) contra 821 com a faixa, com o plano descendo a 0,7534 da demanda.
- **Com o amortecedor, um estoque dentro da faixa absorve um choque sem mexer no custo.** Começando
  no meio do caminho entre o estoque de segurança e o limite, o corte de oferta deixa o custo de um
  semidurável ou de um durável no custo de plano (no máximo 1,0000, contra 2,0010 com a faixa e ε =
  0,5, e 4,8536 com ε = 0,2), e o durável atende a alta da demanda com o estoque também (1,0000
  contra 1,5048). Começando no estoque de segurança, não há o que absorver, e o custo do amortecedor
  sobe tanto quanto o da faixa (2,0492 contra 2,0223 no corte de oferta, ε = 0,5). Nos perecíveis,
  cuja faixa é estreita, o custo do amortecedor chega um pouco mais alto mesmo começando dentro da
  faixa (2,1523 contra 2,0770), e, com ε = 0,2, ele deixa um pouco mais de demanda sem atender no
  corte de oferta (0,0004 contra 0,0002).
- **O preço do amortecedor é estoque que fica, e mais quanto menos o plano é revisto.** Depois de
  uma sobra que começa no estoque de segurança, o custo ainda cai no começo (a 0,7874, durável, ε =
  0,5), porque perto do estoque de segurança o amortecedor ainda segue as retiradas; depois o
  estoque fica com o resto. O durável termina com 157,6 dias de estoque com replanejamento anual, e
  uns 112 com o semestral, dentro da faixa, onde a regra com faixa termina com 9,1: bens feitos e
  guardados, que depois são o estoque que absorve o choque seguinte. O semidurável chega ao limite
  de 90 dias com replanejamento anual (no máximo 116,4) e tem o plano cortado. O passo do
  replanejamento não foi variado.
- **Perecíveis: o amortecedor é a escolha errada.** A faixa deles, de 3 a 5 dias, tem pouco espaço.
  Uma sobra mantida ao custo de plano estraga de 3,3% a 4,1% do que chega, onde a regra com faixa
  estraga no máximo 0,0006 (com ε = 0,2; nada com ε = 0,5). E, como os cortes do amortecedor são
  pequenos, o estoque dele fica quase sempre um pouco acima do limite de 5 dias, e estraga um pouco
  mesmo nas faltas (de 0,0011 a 0,0015 do que chega, contra no máximo 0,0010 com a faixa).
- **Sem vaivém no estoque de segurança.** Nas faltas, a passagem entre os dois regimes não faz o
  custo ir e voltar: nos bens que duram, o amortecedor inverte o sentido do custo no máximo tantas
  vezes quanto a faixa. Depois de uma alta da demanda, com estoque acima do de segurança, o plano às
  vezes se acerta um replanejamento depois (no 3º, contra o 2º).

Com o amortecedor, o pedido em vales pode ficar perto do custo de plano
enquanto há sobra. Um semidurável pode chegar ao limite de 90 dias e disparar
o alarme de superprodução, enquanto o durável ainda está abaixo dos 365 dias
do seu limite. É preciso acompanhar a quantidade retirada e o estoque também.

## Como conferir

[As tabelas](results/summary.md) separam a falta, as retiradas, os alarmes,
o tempo de ajuste, o desperdício e a produção. Consulte a
[descrição técnica](README.md), a [análise dos resultados](RESULTS.md) e o
[guia de instalação](../COMO-RODAR.md). A partir da pasta deste protótipo, rode

```bash
python -m unittest discover -s tests -t .
python scripts/run.py
```
