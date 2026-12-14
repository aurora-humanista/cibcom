# Replanejamento do consumo individual

A loja informa quanto saiu, a que custo e durante quanto tempo o bem esteve disponível.
O SACCI usa esses registros para propor uma cesta que caiba nos recursos disponíveis.
O ponto de distribuição cancela os vales na retirada. Nenhum produtor recebe os vales,
a diferença entre custos ou o valor calculado para um limite.

O cálculo segue [Algoritmos §4](Algoritmos.md#4-custos-sociais) e respeita o custo de
plano, a votação dos limites, os direitos dos Mínimos, as janelas dos nós e a
[equação de fechamento](Planos%20de%20Producao.md).

## 1. Medir a procura no ponto de distribuição

O plano previa 100 pães para o dia. Chegaram 70. O último saiu na metade do
expediente. Se os clientes chegam a um ritmo aproximadamente constante, o ponto
de distribuição estima uma procura de 140 pães. O desvio em relação às 70
entregas é de 100%. Com ganho de 0,2, o pedido em vales subiria 20%. O teto
diário limita a alta a 10%.

Para cada item do PD, registre a entrega utilizável `A`, a retirada efetiva `R`, o
tempo com estoque como fração do expediente `f`, os VT cancelados `V` e, quando
observável, a quantidade `T` retirada como substituto de outro item. A substituição
já faz parte de R. Quando não se puder distingui-la, use T = 0 e identifique a limitação.

```text
se A = 0 ou f = 0
    manter P e avisar o responsável pelo abastecimento
    marcar a leitura como ausente
senão
    D_est = (R − T) / f + T
    Δ = limitar(g × (D_est − A) / A, −Δ_max, +Δ_max)
    P_seguinte = P × (1 + Δ)
```

No exemplo, só 70 pães aparecem no consumo e só os vales dessas retiradas entram em V.
Se houve estoque o dia todo e ninguém retirou o bem, a procura observada é zero.
Se não houve estoque, desconhecemos a procura. A interrupção exige investigar a entrega
e acionar os procedimentos de [abastecimento](SACCI.md). A demanda estimada entra apenas
no ajuste da loja. O desvio entre o encomendado e o recebido continua no registro logístico.

O PD calcula a estimativa local antes da agregação. Onde houver um custo regional,
o SACCI soma as estimativas e entregas das observações válidas da região e aplica a
mesma fórmula uma vez. Publica também a cobertura e as falhas de entrega, observados
os limiares de privacidade. Horários de pico, desistências e substituições sem registro
podem enviesar a extrapolação. O programa de verificação deve medir esse erro.

Na entrada de um item, P começa em P*. Uma revisão da cesta preserva o último P.
O ganho e o teto votados limitam o passo diário. Não dão uma garantia de convergência.

## 2. Rever em conjunto as quantidades

A cada revisão da cesta, preserve primeiro os usos e níveis que exigem outra votação
para mudar. Conte os insumos disponíveis depois das reservas, o trabalho por qualificação
e região, os prazos e as capacidades. Só concorrem pelos recursos restantes combinações
permitidas pelo plano. O SACCI segue os passos abaixo.

1. **Restabelecer a viabilidade.** Tome por base a última cesta executável, ajustada
   aos limites vigentes. Chame essa cesta de `q`. Se os compromissos obrigatórios
   forem incompatíveis, publique a infactibilidade e submeta as alternativas à
   instância competente, conforme [Algoritmos §3](Algoritmos.md#3-otimização-sob-restrições-programação-linear).
2. **Ler os pedidos em VT.** Para cada bem, some os VT efetivamente cancelados e as
   unidades retiradas na janela W. Divida esses totais, `Sⱼ = ΣVⱼ / ΣRⱼ`. Com o FAA
   vigente, use `bⱼ = Sⱼ / FAAⱼ` na comparação entre bens. Se P = P* em todas as
   retiradas e a técnica ficou a mesma, b coincide com o trabalho por unidade.
   Uma conversão comum positiva de VT em horas não altera a ordem das alternativas.
   Um bem sem retiradas na janela conserva a quantidade viável enquanto se investiga
   a causa. Um item novo requer uma quantidade inicial aprovada.
3. **Estimar a resposta.** Para cada quantidade possível z do bem j, use como pedido
   marginal estimado `bⱼ × (z / qⱼ)^(−1 / ε̂ⱼ)`, com elasticidade estimada positiva.
   A hipótese é que a quantidade adicional encontre um pedido menor. A curva parte
   dos registros da loja. Publique a estimativa, sua origem e a janela usada.
4. **Comparar cestas viáveis.** Divida a faixa de produção de cada bem em intervalos.
   A cada intervalo atribua o pedido marginal do seu ponto médio. Maximize a soma
   dos pedidos marginais vezes as quantidades atendidas em cada intervalo, com as
   restrições conjuntas do plano. Cada intervalo admite no máximo sua largura.
   O resultado é uma cesta candidata `y`. Uma técnica pode poupar minério à custa
   de mais trabalho ou água. O cálculo considera essas trocas ao mesmo tempo.
5. **Limitar a mudança.** Faça `dQ = y − q`. Estime como muda a vantagem da troca
   ao percorrer o segmento entre as duas cestas.

```text
D(a) = Σⱼ bⱼ × dQⱼ × (1 + a × dQⱼ / qⱼ)^(−1 / ε̂ⱼ)
se D(0) ≤ 0, α = 0
se D(0) > 0 e D(1) ≥ 0, α = 1
nos outros casos, procurar por bisseção o α entre 0 e 1 em que D(α) = 0
Q_proposta = q + η × α × dQ
```

Para quantidades positivas, D é decrescente em toda direção não nula que envolva
bens observados. Com `0 < η ≤ 1`, o passo fica no segmento. Sob restrições lineares e
atividades divisíveis, uma combinação das duas programações viáveis produz a cesta
intermediária. Em lotes indivisíveis, valide a programação discreta antes de emitir
ordens. A garantia de viabilidade de um passo deixa em aberto o comportamento de uma
sequência de passos.

Com a cesta proposta, o SACCI volta ao problema de técnicas de [Algoritmos §3](Algoritmos.md),
aplica a função objetivo votada, recalcula H, normaliza o FAA e refaz o fechamento.
Se o fechamento ou as aprovações necessárias falharem, a proposta não vira ordem.
Mudar a intensidade ou a jornada continua exigindo anuência do conselho do nó.
Variações setoriais acima do limiar seguem para decisão por exceção.

## 3. O que os limites e os sinais permitem concluir

Se um P usa duas unidades de minério e um Q usa uma, abrir mão de um P libera minério
para dois Q. Se P e Q custam dez horas cada, ainda é preciso encontrar as dez horas
adicionais. Com os pedidos da loja expressos numa escala comum de 13 e 12 horas,
o excedente por unidade de minério é `(13 − 10)/2 = 1,5` em P e `(12 − 10)/1 = 2` em Q.
A prioridade inicial é Q quando se pode liberar o trabalho necessário àquele custo.
A quantidade a transferir depende do que acontece com a procura em seguida.

O caso de um só insumo esclarece a direção inicial. Com vários limites, a comparação
recai sobre as cestas viáveis. O valor dual de um recurso no problema de **cesta fixa**
mede a economia na função objetivo ao relaxar o limite. Na **escolha da cesta**, o
dual mede o ganho no objetivo daquela escolha. São contas distintas. O SACCI publica
ambas com suas unidades. Somar esses valores ao custo cobrado na loja duplicaria a
cobrança de uma escassez já considerada no plano.

A razão P/P* permanece visível ao público. Um pedido alto pode decorrer de uma falha
de entrega, de uma restrição duradoura ou de uma mudança de preferência. A razão por
si só não determina a quantidade a produzir.

## 4. Prazos e conferência

O ajuste da loja é diário. A cesta é revista no intervalo votado, com referência
inicial de 180 dias, janela de observação de 90 dias e η de 0,5. O SACCI continua a
redespachar ordens a qualquer momento dentro das janelas autorizadas. Uma interrupção
pode exigir restaurar a viabilidade antes da revisão seguinte. Isso preserva o calendário
regular e evita contar várias vezes os mesmos sinais.

Publique as quantidades de partida, a cobertura dos registros, os custos médios,
as elasticidades, a grade dos intervalos, as restrições, os valores duais, a cesta
candidata e o passo realizado. Informe as retiradas, as faltas, as perdas e as
reposições separadamente. Uma cesta quase imóvel ainda pode admitir uma troca vantajosa.

O [protótipo de referência](prototipos/convergence-br/GUIA.md) testa a regra e
documenta as hipóteses adicionais da simulação. As funções de referência são
[`shop_update`](prototipos/convergence-br/convbr/shop.py) e
[`update_basket`](prototipos/convergence-br/convbr/simulation.py).

## 5. O que significa estabilizar?

Imagine que uma padaria esgote o pão às dez da manhã. A saída dos últimos pães
encerra as vendas do dia. Ainda pode haver gente que compraria pão pelo mesmo
preço à tarde. Para avaliar o abastecimento, importa saber quanto tempo a
prateleira ficou vazia e quantas pessoas saíram sem o que buscavam.

Num mercado, uma pergunta é se existe um conjunto de preços em que as
quantidades procuradas e oferecidas coincidam. Outra é se as negociações
efetivamente levam a esses preços. [Herbert Scarf (1960)](https://www.jstor.org/stable/2556215)
construiu economias em que, mesmo com um equilíbrio, o ajuste dos preços pelo
excesso de procura pode fazê-los oscilar em torno dele.

Nos leilões duplos estudados por [Vernon Smith](https://www.nobelprize.org/uploads/2018/06/advanced-economicsciences2002.pdf#page=4),
os preços negociados chegaram perto do equilíbrio previsto. Em experimentos
com a economia de Scarf, [Anderson e colegas (2004)](https://authors.library.caltech.edu/records/pvhqy-8kz29)
observaram convergência em algumas configurações e oscilações persistentes em
outras. Os resultados mostram que o ajuste depende das condições da troca.
Não permitem contar em que proporção dos mercados reais ocorre cada comportamento.

Uma safra ruim pode mudar a quantidade disponível antes que termine o ajuste
à safra anterior. Nesse caso, o próprio equilíbrio de referência pode mudar.
É possível haver preços diferentes em duas datas e a oferta atender a procura
em ambas. Também é possível um preço permanecer constante e faltar pão todo dia.

O Cibcom precisa responder a duas perguntas igualmente concretas.

- **Depois de um choque isolado**, se as condições se mantêm, as oscilações
  diminuem? A cesta deixa de admitir trocas que aproveitariam melhor os
  recursos segundo os pedidos observados?
- **Enquanto os choques se sucedem**, quanto as pessoas conseguem retirar,
  por quanto tempo faltam produtos, quanto se perde e quanto demora a
  recomposição dos estoques? Os resultados variam por bem e região?

A ausência de uma garantia geral para mercados deixa inteira a obrigação de
testar o plano. Uma comparação entre os dois mecanismos exigiria os mesmos
choques, recursos iniciais, prazos e critérios de abastecimento.
O [ensaio com 69 bens](prototipos/convergence-br/GUIA.md) mede o comportamento
do plano. Ele não simula uma economia de mercado.
