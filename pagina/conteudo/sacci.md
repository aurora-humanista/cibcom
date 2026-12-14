# Como corrigir faltas e sobras?

O Sistema Automatizado de Coleta e Computação de Informação, ou **SACCI**, reúne dados das unidades, calcula alternativas e devolve instruções de produção e suprimento. Os resultados de cada entrega entram na revisão seguinte. No [passo a passo da Vila Norte](passo-a-passo.md#revisao), compare uma falta isolada com um pedido confirmado na janela de observação.

## Uma falta que o total esconde

Uma padaria entregou 70 pães. Se o último saiu na hora de fechar, o registro cobre o dia inteiro. Se a prateleira esvaziou ao meio-dia, uma parte da procura ficou sem registro.

> Se as pessoas chegam a um ritmo constante e havia pão durante metade do expediente, a estimativa é de 70 ÷ 0,5 = 140 pães para o dia inteiro.

O horário importa. Se quase todo mundo passa na padaria de manhã, dobrar o número de retiradas pode superestimar a procura. Se a loja passou o dia sem pão, falta a observação que permitiria fazer a divisão. Nesse caso, é preciso recolher pedidos ou repor uma quantidade de teste. Experimente os dois horários na [Mesa](index.html#estoque).

## O que muda na padaria e no moinho

A informação sobre o pão volta às unidades como uma previsão de necessidade. O sistema verifica os estoques, a capacidade dos fornos, os prazos do moinho e a farinha comprometida com outros produtos. Uma estimativa de 140 pães não autoriza, sozinha, uma ordem para dobrar a produção.

Se faltar um insumo, o sistema pode propor o uso das reservas, de substitutos autorizados ou de outra unidade. Mudanças que afetem a jornada seguem as [regras do conselho](trabalho.md). As que ultrapassem o mandato do plano voltam à decisão política.

## Menos horas para qual entrega?

Na [falha da lavanderia](passo-a-passo.md#triagem), as equipes previram 1.700 pães e 160 peças lavadas em 68 h 06 min. Ao separar as roupas, só encontraram dois pares de pedidos compatíveis. O balanço indica 67 h 18 min de trabalho. Vinte peças ficaram por lavar. Comparar apenas as horas esconderia a perda de atendimento.

As duas famílias voltam à fila antes dos oito pedidos do dia seguinte. O CDT calcula três distribuições de energia. Em **Execução e ajustes**, selecione uma alternativa e veja o que o SACCI pode reordenar de imediato. Prolongar uma mudança acima da margem votada abre um prazo de contestação. Se a nova escala exigir mais trabalho, a equipe precisa aceitá-la.

## Onde os dados ficam

A proposta de software divide o trabalho entre as unidades e a rede. Na padaria, o programa da unidade, chamado **NodeClient**, mantém o registro local e envia os totais necessários ao plano. O **SACCI-Core** reúne essas informações, verifica o que é possível produzir e devolve as instruções de entrega.

A comunidade precisa conseguir distinguir uma padaria que produziu menos por falta de farinha de outra em que os pães ficaram na prateleira. Pode fazer isso a partir dos registros da unidade e dos totais de retiradas. Os dados de cada pessoa seguem [regras próprias de privacidade](verificacao.md).

## Como reconhecer uma correção bem-sucedida

É preciso observar se as quantidades param de oscilar e se ainda existe uma combinação viável que aproveite melhor os recursos. Também importa medir quantos dias as pessoas ficaram sem pão e quais bairros foram atendidos.

O [teste com 69 bens](experimentos.html#estabilidade) mostra por que essas perguntas têm respostas diferentes. Uma produção que quase não varia ainda pode deixar de atender uma necessidade.
