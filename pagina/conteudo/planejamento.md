# Como saber se o plano é viável?

Um plano reúne entregas, prazos e limites. Para saber se ele cabe na economia, é preciso contar também o trabalho e os materiais usados pelos fornecedores de cada unidade.

## Da quantidade final aos insumos

Se uma padaria precisa entregar mais pão, alguém terá de moer o trigo, transportar a farinha e abastecer o forno. A **lista de materiais** de cada unidade indica quanto se usa por produto, as horas de trabalho direto e as alternativas técnicas permitidas.

O [SACCI](sacci.md) reúne essas relações numa matriz de insumos e produtos. O cálculo percorre a rede para estimar a produção necessária em cada setor. O mesmo raciocínio permite somar às horas da padaria as horas de trabalho já empregadas na farinha, na energia e no transporte. A [conta de mil pães](trabalho.md#contabilidade-social-geral) mostra como os conselhos podem conferir essas estimativas depois da entrega.

## Quem fica na fila quando falta energia?

Na [votação de seis anos](passo-a-passo.md#diretrizes), abra **Simular outra procura ou votação** e escolha o moinho já ampliado para **108 kg**. Vote em M e faça a apuração. Na [mesa dos conselhos](passo-a-passo.md#minuta), mantenha os pedidos de **oito famílias**. Há farinha para os 1.700 pães pedidos. Os fornos precisam de 68 kWh e a lavanderia pede 16 kWh. A rede fornece 80 kWh por dia.

A proposta A reserva 16 kWh para lavar as 160 peças e deixa 100 pães por entregar. Em B, assar os 1.700 pães deixa energia para lavar 120 peças em cargas separadas. O abrigo recebe tudo. Quatro famílias ficam na fila.

Em **Conciliação**, teste juntar pedidos compatíveis. Cada par poupa um ciclo de máquina e acrescenta 15 minutos de triagem. O conselho de trabalhadores da lavanderia pode recusar ou autorizar a mudança. Se aceitar quatro pares, as duas entregas cabem nos 80 kWh. Compare as horas de trabalho antes de [votar](passo-a-passo.md#votacao) e veja o que acontece com a fila na [Central de acompanhamento](passo-a-passo.md#central).

## Duas técnicas para a mesma entrega

Uma oficina precisa fabricar 80 peças. A técnica A usa duas unidades de minério e nove horas por peça. B usa uma unidade de minério e nove horas e meia. Com apenas 100 unidades de minério, a oficina pode fazer 20 peças por A e 60 por B.

> Essa combinação leva 750 horas. Uma unidade adicional de minério permite trocar uma peça de B por A. O trabalho cai para 749,5 horas.

O ganho de meia hora mede o valor de aliviar aquele limite naquele ponto. Quando todas as 80 peças já usam A, uma unidade adicional deixa de economizar tempo. Experimente mudar o minério disponível na [Mesa](index.html#minerio) ou examine a [conta unidade por unidade](experimentos.html#escassez).

## Decisões em diferentes prazos

Uma comunidade pode precisar de uma entrega já no próximo mês e de um novo moinho daqui a três anos. O projeto organiza essas necessidades em três horizontes. Os planos mais curtos devem ser compatíveis com as escolhas de prazo maior.

## Qual obra vem primeiro?

Na [etapa 5](passo-a-passo.md#diretrizes), o Corpo Deliberativo Técnico (CDT) apresenta dois planos para a mesma demanda. Com a capacidade inicial de 96 kg de farinha, as duas propostas ocupam a mesma equipe por 2.400 horas. O que muda é a ordem das obras e a repartição da energia.

Em **M**, o moinho vem primeiro. A meta do sexto ano é de 1.800 pães por dia. Em **R**, a rede elétrica vem primeiro e a meta final é de 1.700. Os 4 kWh que ficam livres em R permitem lavar até quatro lotes familiares a mais por dia. São vagas disponíveis. O número de lavagens depende dos pedidos e da organização do trabalho.

A população vota o plano de seis anos antes da primeira minuta anual. Na [etapa 10](passo-a-passo.md#votacao), escolhe entre as propostas anuais A e B. A [Central de acompanhamento](passo-a-passo.md#central) mostra a demanda dos bairros, a meta votada e a produção. A projeção do Sul começa em 700 pães por dia e pode crescer em 0, 20 ou 40 a cada ano. O Norte revê a procura com base nas retiradas e na consulta local.

> Com 1.800 pedidos diários e meta de 1.700, assar 1.700 pães cumpre a meta e deixa 100 pedidos por atender. Em 300 dias de operação, a falta soma 30 mil pães.

Cada ciclo dura um ano. Na [etapa 18](passo-a-passo.md#revisao), confira a procura e siga para a Central. A primeira obra veio da votação de seis anos. Agora decida se a equipe continua a obra, troca de prioridade ou faz uma pausa **no ano seguinte**. Cada etapa exige 600 horas. A capacidade aumenta no ano posterior à conclusão da segunda etapa. Uma pausa preserva o trabalho já feito e a meta original.

A confirmação registra o balanço. Se houver outro ano, seis titulares do CDT são renovados e a nova minuta recebe a fila da lavanderia, a capacidade instalada e os pedidos revistos. A Central volta ao modo de consulta. Depois do sexto ano, o histórico reúne os resultados e permite baixar a tabela.

O [exemplo com triagem](passo-a-passo.md#central-exemplo) mantém as metas de M e muda apenas a ordem das obras. Use **Ver evolução** para acompanhar a produção. Em **Histórico**, compare as duas sequências.

Se o moinho vier primeiro, a farinha adicional começa a chegar no terceiro ano. Nessa altura, os pedidos já somam 1.740 pães por dia. A energia permite produzir 1.700 sem deixar roupa na fila. Se a rede vier primeiro, ainda faltará farinha e o município produzirá 1.600. As duas sequências chegam à mesma capacidade no quinto ano, mas os moradores receberam quantidades diferentes até lá.

> No exemplo com triagem, antecipar o moinho permite entregar 100 pães a mais por dia durante dois anos de 300 dias. São 60 mil pães na simulação. Compare os anos 3 e 4 no gráfico.

No início do percurso, a lavanderia usa cargas separadas. Com oito pedidos das famílias e oito lotes do abrigo, ela precisa de 16 dos 80 kWh diários. Sobram 64 kWh para assar 1.600 pães. Nesse caso, ampliar o moinho primeiro só aumenta as entregas depois que a rede também estiver pronta. A decisão da equipe sobre a triagem muda o resultado das obras.

## E se os pedidos mudarem durante o ano?

Na [revisão do plano](passo-a-passo.md#revisao), abra a Central, entre em **Imprevistos** e escolha **Procura**. No dia 151, a Vila Sul confirma mais 100 pedidos por dia. Se o ano começou com 1.700 pedidos diários, a média sobe para 1.750. A meta aprovada na etapa 5 continua no gráfico.

Uma votação pode transferir até 100 avulsos diários do Norte para o Sul. A decisão vale do dia 171 ao fim do ano. Com os valores iniciais do plano B, 13 mil pães mudam de destino. Compare a falta em cada vila e a falta total. Uma transferência pode modificar quem fica sem atendimento mesmo quando a quantidade produzida permanece igual.

A revisão seguinte incorpora os 100 pedidos diários confirmados, qualquer que tenha sido o voto. A mudança se soma ao crescimento previsto na pesquisa do Sul. No [exemplo da rede elétrica](passo-a-passo.md#central-imprevistos), o que muda a próxima minuta é a fila de pedidos de lavagem.

## Limites que a conta precisa respeitar

O plano deve proteger os mínimos de atendimento, o tempo de trabalho disponível, os estoques, a capacidade instalada e os limites ambientais. Se a soma das metas exigir mais do que existe, a equipe precisa mostrar o conflito e oferecer alternativas à votação.

Para um bem importado, o cálculo considera o trabalho empregado nas exportações necessárias para pagá-lo. O balanço de comércio exterior faz parte do plano votado. O modelo continua sujeito aos preços e às condições de oferta no exterior.
