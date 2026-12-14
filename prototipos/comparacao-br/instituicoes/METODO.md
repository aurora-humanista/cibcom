# Como uma economia decide sem observar a outra

[Resultados](README.md) · [Protocolo](PROTOCOLO.md) · [Abrir o painel](painel.html)

## Qual informação está disponível?

No Cibcom, as lojas enviam à rede os pedidos registrados, as retiradas e os estoques do próprio dia. A rede pode comparar suas unidades. Ninguém conhece a trajetória da economia concorrente nem o que será pedido amanhã. O controle com a mesma verba fixa os direitos antes das compras. O teste em que só os preços chegam aos produtores é uma hipótese restritiva. Há também empresas com registros próprios e um mercado com a mesma rede de informação e o mesmo acesso às técnicas. Receber a mensagem, decidir e concluir a fabricação são três datas distintas.

Nas simulações de referência dos mercados com propriedade concentrada, o grupo sem salário corresponde a 1% da população e começa com 60% das participações privadas. São premissas para testar a concentração. As tabelas separam quanto esse grupo recebe de renda, que parcela dos bens retira e quanto do patrimônio parcial detém no começo e no fim. A maior parte da propriedade inicial pode coexistir com uma parcela muito menor das retiradas. Os resultados valem para os arranjos simulados.

O motor roda [uma única economia por chamada](motor.py). O ambiente guarda os sorteios futuros. A loja recebe as preferências realizadas naquele dia, a mercadoria disponível e o orçamento de cada grupo. A decisão industrial recebe os limites físicos em vigor e uma previsão produzida por [seu canal](sinais.py). As famílias podem comprar e a firma pode receber dinheiro antes de conhecer o relatório de demanda. O canal “só preços” restringe o sinal comercial usado nas previsões. A firma continua conhecendo suas próprias encomendas, capacidade, caixa, técnicas e custos.

O programa de avaliação lê as trajetórias encerradas e só então as põe lado a lado. Uma medida como “a primeira encomenda que teria sido diferente sem a interrupção” pertence ao avaliador. O Cibcom pode consultar os registros das demais unidades da sua rede. Esses registros não revelam o que aconteceria em outra economia.

## Um dia, do vencimento dos lotes à nova encomenda

1. Vencem as encomendas feitas há 30, 90 ou 120 dias, conforme o bem. O ambiente determina o que chega ao balcão. Os três fornecedores por bem começam com os mesmos equipamentos e lotes, inclusive as encomendas que já estavam em trânsito.
2. A [loja](loja.py) atende o compromisso com os 11 alimentos, se houver estoques e fornecimento. O piso de referência vale 80% da quantidade de partida de cada um. Nos mercados voluntários, uma firma pode reservar mercadoria para uma venda privada se espera melhor receita. A loja tenta proteger até 15% do piso por dia de prazo de reposição nos arranjos com reserva. Respeita a validade, entrega primeiro os lotes mais antigos e registra perdas.
3. As famílias fazem pedidos simultâneos com a verba já disponível. Se o pedido exceder a oferta, cada grupo recebe a mesma proporção do que pediu. Até metade do valor dos pedidos frustrados pode ir para substitutos do mesmo grupo. A soma das compras adicionais respeita o orçamento. A entrega gratuita também conta no que foi recebido.
4. O balcão ajusta a cotação por bem segundo pedidos, entradas e estoque. O ganho diário de referência é 0,001, com pressão limitada e retorno parcial à cotação inicial. O valor pode variar de 0,25 a 3 vezes o custo de referência. A mesma fórmula serve à cobrança em vales e à venda em dinheiro. Isto simplifica a formação de preços. O experimento separado de decisão por lucro permite que firmas escolham os próprios preços.
5. A loja emite o relatório do dia. Nos dias de revisão, cada operador estima as encomendas e os recursos. A regra de referência revisa a cada dez dias, inclusive no dia zero. Em variantes, a revisão é diária ou a cada trinta dias. A hipótese instantânea significa ausência de atraso adicional dentro da resolução diária.
6. Uma encomenda consome recursos hoje e entra na fila de entrega. A [contabilidade](contas.py) registra o que foi efetivamente pago e recebido. A renda monetária de hoje afeta os próximos orçamentos. A cobrança em vales cancela os títulos usados na retirada.

O estoque inicial vem de uma situação normalizada, com uma cesta de referência por dia em trânsito segundo cada prazo. O experimento não reproduz o balanço observado de uma economia na véspera de uma transição.

## Quais sinais chegam ao produtor?

| Canal | Informação para prever reposição | Atraso de referência |
| --- | --- | ---: |
| Rede | Cotação, quantidades registradas, estoque, chegadas e encomendas vencidas das três unidades, mais faltas registradas no primeiro quinto | 0 dia |
| Local | Cotação e registros atribuídos à própria linha, sem o mapa de faltas por grupo das outras unidades | 5 dias |
| Preço | Só a cotação do bem como sinal comercial. A previsão usa sua variação relativa ao custo inicial e uma elasticidade | 15 dias |

Há um balcão comum por bem. Para o registro local, a venda é atribuída à unidade que cedeu o lote e as tentativas frustradas registradas são repartidas em três partes iguais. Isso aproxima pontos de venda semelhantes. A vantagem de uma rede com bairros e preferências distantes pode ser diferente. Por padrão, entram 75% das tentativas frustradas. A taxa de registro mede apenas quem tentou comprar. Ela deixa invisível parte da necessidade de quem nem pôde fazer um pedido.

A previsão suaviza a procura e a cotação com peso diário 0,18. Onde há relatórios de chegada, atualiza também a fração entregue, com peso 0,45. O saldo desejado leva em conta o que a unidade já encomendou e a diferença entre giro previsto e estoque registrado. Com revisão de `r` dias, o ganho efetivo é `1 − (1 − ganho mensal)^(r/30)`. A correção por estoques registrados não entra no canal de preço. A variante com filas permite reduzir em até metade a reserva por bem quando há tentativas frustradas entre as famílias do primeiro quinto. A rede planejada também pode aumentar a prioridade daquele bem nas encomendas. A avaliação cobra o trabalho de registro adicional na variante e fornece um controle de custo equivalente.

Uma empresa pode obter outros sinais além dos preços. Um exemplo concreto é a [consulta de estoque em tempo real oferecida pelo Walmart a vendedores atendidos por sua logística](https://developer.walmart.com/us-marketplace/page/new-wfs-inventory-api). A existência desse recurso justifica testar um mercado com informação rápida. A demora de cinco ou quinze dias neste caderno é uma hipótese mensurável e pode ser substituída.

## Três formas de escolher os lotes

A [decisão industrial](producao.py) dá aos três operadores a mesma dotação de referência de 1.000 unidades de trabalho por dia, sujeita ao teto escolhido. Há 69 bens, três linhas por bem e duas restrições adicionais associadas a minério e a serviços de água. **As duas últimas são índices de exposição monetária construídos com a matriz brasileira de insumo-produto de 2015.** Não têm unidade de tonelada ou litro. A referência incorpora margens de distribuição. O caderno não estima rotas e custos locais de frete em separado.

- **Cibcom.** Uma programação linear procura cobrir primeiro o piso viável por bem e depois a procura prevista em nove faixas de benefício marginal decrescente. Escolhe a combinação de linhas com os recursos disponíveis. O custo de trabalho entra no objetivo como penalidade, sem gerar receita para uma unidade. A versão aqui estudada adapta a revisão conjunta da cesta ao laboratório. Ela não substitui a regra geral de produção do projeto.
- **Mercado protegido.** A obrigação de fornecer o piso vem antes das vendas adicionais. Depois dela, cada linha estima quanto espera receber pelo lote extra, desconta folha, aluguel, juros e royalties e apresenta lances. Um leiloeiro resolve as restrições comuns e calcula os adicionais dos preços dos fatores. Ele vê os lances e os recursos, sem consultar a cesta de referência das famílias. Verificamos se sobra algum bloco lucrativo que a firma pudesse comprar aos preços finais. É uma versão exigente de coordenação pelos preços dos fatores.
- **Mercado de venda voluntária.** O compromisso público vira uma oferta de compra. Cada firma pode recusá-la e pode parar. Em oito rodadas, pede lotes com margem prevista positiva e reage aos adicionais dos preços dos fatores. Se faltar um fator na última rodada, aplica-se um rateio proporcional. O modelo permite erros de previsão e lucro realizado negativo. O contraste com o protegido muda, ao mesmo tempo, a obrigação pública, a reserva e a forma de resolver disputas por recursos.

Para os dois mercados, a receita esperada do lote privado parte do menor entre a última cotação suavizada e uma média com 65% dessa cotação e 35% do custo inicial. Multiplica-se pelo rendimento de entrega estimado e pela chance de venda do bloco, `1 / (1 + 0,125 × m^(4/ε))`. Aqui `m` é a posição média da faixa em relação à quantidade prevista e `ε` a elasticidade de previsão. O lance incorpora risco e nunca promete vender um lote privado acima da cotação usada. Nenhuma firma recebe uma recompensa por reduzir a falta de alimentos ou por melhorar a pontuação do avaliador.

## Destino da renda e dos bens

Os quatro primeiros grupos têm 20% da população cada. No quinto superior da distribuição inicial, separamos 19% com trabalho remunerado e 1% sem salário. Os seis pesos da folha são 12%, 16%, 20%, 24%, 28% e zero. A composição dos grupos fica fixa, mesmo que sua posição na renda se altere. Usamos “primeiro quinto” para o primeiro grupo de trabalhadores, sem reclassificar as pessoas depois de observar o resultado.

A conta sem salário isola um papel econômico. Proprietários que também trabalham aparecem nos outros grupos. Na regra concentrada, a conta sem salário recebe 60% da renda de propriedade. Do restante, os cinco grupos ativos recebem 2,5%, 5%, 10%, 22,5% e 60%.

**Onde a renda entra.** Nos mercados, o salário-base é 0,68 por unidade de trabalho e o aluguel 0,10 por unidade de produto ponderada pelo custo inicial. O leilão ou as rodadas podem elevar a remuneração de trabalho e recursos escassos. Os juros incidem sobre o custo previsto durante o prazo, a 0,3% por mês. Royalties passam de uma firma para outra. Cada firma distribui diariamente 40% da parcela de caixa acima do saldo inicial. Dividendos medem saídas do caixa excedente e podem refletir lucros acumulados em dias anteriores.

O pagamento da administração e os alimentos efetivamente comprados pelo poder público saem da renda bruta. Da renda disponível, 35% vão por pessoa e o restante segue os rendimentos brutos na referência. A renda de propriedade é dividida pela soma de salários, aluguéis, juros e dividendos. Essa medida de fluxo de caixa difere da participação do capital nas contas nacionais. Por exemplo, o [estudo divulgado pelo Ministério da Fazenda para 2019](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2025/agosto/estudo-internacional-inedito-aponta-que-a-desigualdade-tributaria-no-brasil-e-maior-do-que-se-estimava) atribui 27,4% da renda nacional ao 1% de maior renda no Brasil. Esse grupo observado pode acumular remuneração de trabalho e capital. O dado não identifica o consumo de uma classe sem trabalho direto. Não foi usado para fixar a participação inicial.

**O que pode ser gasto.** A abertura concede aos domicílios o equivalente a 15 dias de orçamento em depósitos e às firmas 45 dias de capital de giro, mais uma linha de crédito de igual tamanho. A procura privada tenta gastar 99% da renda suavizada dos grupos ativos e 65% da renda do grupo sem salário, com correção de 1/24 do desvio da reserva em relação a 15 dias de renda. As compras ficam limitadas pelo depósito. Assim, poupar parte da renda, investir e consumir têm efeitos diferentes. A poupança desejada pode divergir da realizada.

Ao estourar o crédito, a firma pede capital aos proprietários até o limite de seus depósitos. Não há resgate automático. Um episódio é contado quando o limite é cruzado. A linha sem recursos pode ficar sem capacidade de financiar novas encomendas. Em uma variante, no fim de cada mês, quem está abaixo da reserva desejada pode vender participações a grupos com saldo excedente. O valor pago sai de uma família e entra em outra. O patrimônio parcial inclui os depósitos e a fração societária no valor de reposição do equipamento, do investimento em curso e dos lotes, acrescido do caixa líquido das firmas. A marcação usa o índice de custo da cesta. Não há bolsa, imóveis ou valorização independente de terrenos.

**No Cibcom.** A verba diária de vales equivale a 1.000 unidades menos o custo do piso de referência. Uma parte segue a população e o restante, os pesos de trabalho. A pessoa pode gastar até 1/30 do saldo anterior além da emissão diária. O saldo expira acima do limite experimental de 180 dotações iniciais. Vales não dão direito a dividendos. As horas de administração, pesquisa, treinamento e instalação reduzem a capacidade física de atender aos vales. Uma emissão nominal constante não garante que a cesta será entregue.

**Controle de verba comum.** O programa fixa a mesma verba diária por grupo nos regimes comparados e impede que poupança passada aumente o limite daquele dia. Nos mercados, o garantidor absorve a diferença entre a verba anunciada e a renda disponível. Um saldo negativo persistente limita a interpretação econômica do controle. No plano, o custo do descompasso aparece em vales acumulados, expiração e falta de bens. Um saldo fiscal zero no plano decorre da contabilidade em vales e não demonstra equilíbrio orçamentário de um Estado em dinheiro.

**O que cada grupo retira.** Primeiro somamos as unidades efetivamente recebidas, inclusive as gratuitas, ponderadas pelo trabalho de referência de cada bem. Uma parcela divide as retiradas do grupo pelas retiradas de todos. Outra divide as mesmas retiradas pela produção iniciada no horizonte. Essa segunda razão inclui a diferença entre fazer e entregar. A produção do dia pode ainda estar viajando ao fim do período.

## Quem descobre e quem consegue usar a técnica?

O [laboratório](tecnicas.py) sorteia uma linha responsável por cada oportunidade. A cada 180 dias há uma rodada para cerca de um quarto dos bens. O teste leva 90 dias e consome o equivalente a 1,5 dia de trabalho de referência daquele bem. A probabilidade de êxito é 72%. As descobertas reduzem o coeficiente de trabalho entre 7% e 15% e alteram as necessidades intermediárias. Na variante de escassez mineral, alguns processos trocam parte da exposição ao minério por maior exposição a serviços de água. São hipóteses experimentais.

| Regra | Unidade de origem | Outras duas unidades |
| --- | --- | --- |
| Aberta | Acesso ao fim do ensaio | Mesmo dia e sem royalties |
| Licença imediata | Acesso ao fim do ensaio | Mesmo dia e pagamento pelo uso |
| Licença com exclusividade | Acesso ao fim do ensaio | Após 180 dias e pagamento pelo uso |
| Segredo | Acesso ao fim do ensaio | Acesso por imitação em 360 a 720 dias, se outra técnica não a substituir antes |

A [OMPI descreve a publicação da invenção e o licenciamento de patentes](https://www.wipo.int/en/web/patents/faq_patents). Separar informação divulgada, permissão de aplicação e segredo industrial permite estudar casos diferentes. Os prazos no modelo são regras hipotéticas de acesso, sem pretensão de reproduzir vigência legal. A licença aqui dá acesso à implementação. Até o dia 720 contado da descoberta, cobra 2,5% do custo inicial por unidade produzida pelo licenciado. O pagamento vai para a linha de origem.

O acesso só inicia a avaliação. A implantação exige que a economia prevista em 180 dias de produção compense 0,55 dia de trabalho de referência e que haja recursos. A qualificação dura pelo menos 30 dias. Uma técnica usada em dois locais ao fim de 180 dias conta como duas implantações em três oportunidades, mesmo que a terceira unidade esteja parada. Uma descoberta recente ainda sem 180 dias completos permanece fora desse denominador. Fazemos outra conta aos 360 dias. A espera média até o uso inclui apenas os casos concluídos, portanto a comparação mais segura considera também quantas oportunidades foram aproveitadas.

Na rodada principal, os mesmos ensaios são financiados em todos os regimes para isolar a difusão. No teste de 3.600 dias, também deixamos as unidades decidirem se pesquisam. A rede estima a economia nas três linhas. A firma estima a economia salarial na própria linha e um retorno provável de licenças tomando como referência sua escala. O prazo de retorno é de 180 dias. Variam os custos do experimento. Os projetos possíveis são exógenos e substituem processos em bens já existentes. O teste não modela invenção de novas categorias de bens nem o orçamento democrático completo de experimentação do projeto.

A capacidade começa em 1,15 cesta de referência por dia e deprecia 0,2% na virada de cada mês de 30 dias. O projeto de expansão leva 30 dias. Linhas ocupadas em pelo menos 91% podem propor expansão. O plano usa a pressão das encomendas previstas, as firmas usam a margem prevista e o caixa. O investimento conjunto pode usar até 2,5% da dotação diária. A capacidade final registra o que já está instalado. Um arranjo pode cobrir mais hoje e deixar menos equipamento para o próximo ano.

## O que entra na pontuação

Cada grupo tem uma cesta de referência que varia com suas preferências realizadas. O mínimo é o mesmo para todos. O complemento é normalizado para que cada cesta completa valha 1.000 unidades de trabalho de referência. A cesta de comparação é comum aos regimes e só o avaliador a observa. Para cada bem e grupo, vale o menor entre a quantidade retirada por pessoa e a meta. Uma retirada acima do alvo conta no volume físico e na parcela de consumo, porém deixa de elevar a cobertura. Essa escolha dá prioridade à satisfação disseminada de necessidades. Outra definição de bem-estar pode ordenar os sistemas de outra maneira.

O perfil principal dá aos grupos de remuneração menor peso relativo maior nos 11 alimentos e menor nos demais bens. A variação alcança 40% para cada lado antes da normalização. Uma alternativa iguala a composição de todos. Outra aproxima a composição de quatro famílias de alimentos com dados de aquisição domiciliar por quinto da [POF 2017–2018, tabela 7 do IBGE](https://www.ibge.gov.br/biblioteca/visualizacao/livros/liv101704.pdf#page=36). Usamos as proporções de carnes, pescados, laticínios e cereais e leguminosas dentro dessas quatro famílias, em relação à composição média. A associação aos bens do modelo é aproximada e está em [config.py](config.py). Aquisições observadas dependem de renda, preços e oferta. Não se deduz que o grupo que compra menos precise de menos.

| Indicador nos arquivos | Leitura |
| --- | --- |
| `service`, `service20`, `group1` a `group5` | Percentual da cesta atendido por pessoa. A média geral pesa cada quinto igualmente. |
| `service20_60`, `shock20`, `worst60`, `end20` | Cobertura do primeiro quinto nos primeiros 60 dias, nos dias 180 a 239, na pior janela móvel de 60 dias e nos últimos 180. |
| `d20_60`, `d20_full` | Percentual faltante no primeiro quinto, em média simples entre os 11 alimentos. Janela fixa de 60 dias desde o dia 180 e período inteiro, respectivamente. Uma compra privada pode completar o mínimo. |
| `food20`, `nonfood20` | Pontos da cesta completa do primeiro quinto devidos aos 11 alimentos e aos outros 58 bens. Juntos somam `service20`. |
| `effort`, `search`, `hours_search` | Percentual da dotação de referência usado no trabalho total, tempo de busca estimado e soma dos dois. A busca é estimada em 4% do trabalho equivalente dos pedidos frustrados na primeira tentativa. É tempo adicional das famílias. |
| `inventory_days`, `net_hours` | Variação conjunta de loja e trânsito em dias da cesta-base e esforço corrigido por essa variação. Retirar lotes herdados eleva o custo corrigido. |
| `full_cost`, `labor_raw` | Esforço corrigido mais busca, ou esforço bruto, dividido pela cobertura geral. Uma unidade corresponde ao trabalho de uma cesta completa da base. A cobertura já entra nessa razão. |
| `capacity`, `projects` | Capacidade instalada no fechamento em cestas da base por dia e percentual da dotação dedicado ao investimento. |
| `gross_passive`, `net_passive`, `spending_passive` | Parcela da renda bruta, da renda adicional disponível e da despesa privada paga pela conta sem salário. Nos vales, a primeira é zero por construção. |
| `physical_passive`, `gross_output_passive` | Retiradas do grupo como percentual das retiradas totais ou da produção iniciada. Pesos fixos de trabalho inicial. |
| `cash_passive`, `equity_begin`, `equity_end` | Parcela do saldo final das famílias e participações no início e no fim. No Cibcom os saldos são vales e as participações privadas são inaplicáveis. |
| `wealth_begin`, `partial_wealth`, `wealth_growth` | Parcela inicial e final do patrimônio parcial e mudança de valor deflacionado do grupo, em dias de cesta. Os dois primeiros são percentuais. Para o plano, ignore os campos de patrimônio privado marcados com zero. |
| `failures`, `rescues`, `backstop_days`, `treasury_days` | Episódios de insolvência, aporte privado, resgate fiscal de firmas e saldo do garantidor. Os três últimos são medidos em dias de dotação nominal. |
| `tech`, `research`, `training` | Economia bruta de trabalho comparada ao custo inicial para o mesmo volume produzido, pesquisa e qualificação. Todos em percentual da dotação. |
| `diffusion180`, `diffusion360` | Adoções sobre oportunidades com 180 ou 360 dias completos. Se `eligible180` ou `eligible360` for zero, o valor zero armazenado não tem interpretação como taxa. |
| `first_loss`, `first_message`, `first_update` | Primeiro lote com perda, recepção de um sinal correspondente àquele dia e primeira revisão elegível. O valor −1 marca evento ausente. |

O saldo físico é verificado por bem e fornecedor. Estoque e trânsito iniciais mais produção iniciada devem equivaler a retiradas, vencimentos, perdas logísticas e saldos finais. A soma do trabalho corrigido por estoques equivale ao volume entregue, descontada a economia técnica e acrescentados perdas, gestão, instalação, pesquisa e treinamento. A conta monetária fecha entre domicílios, caixa líquido das firmas e garantidor. No Cibcom, a emissão deve igualar cancelamentos, expiração e saldo. A nota de esforço incorpora o tempo de busca uma vez. Cada transferência monetária tem uma contraparte e não consome trabalho por si.

## O que falta medir

A população que oferece trabalho é fixa. Repartir toda a verba por pessoa pode alterar a oferta de trabalho e os incentivos de gestão e inovação. O ensaio de escolha de regras não dá uma resposta comportamental a essa questão. O mesmo vale para as decisões de proprietários quando o governo redistribui quase toda a renda.

Os custos de reunião, administração, conferência, coleta de pedidos, auditoria e crédito entram em uma taxa agregada, de 0,6% das horas no caso de referência. O teste varia essa taxa entre 0,2% e 5%. Faltam medições separadas de tempo, privacidade, qualidade do sinal e custos de transição. Há uma matriz de exposição para 69 bens, sem encadeamentos de encomendas entre todas as empresas, sem comércio exterior endógeno e sem um mercado completo de trabalho, capital ou crédito.

Para confrontar estes resultados com observações, o primeiro passo é registrar datas de pedidos, rupturas, cotações, início de produção, perdas, deslocamento e chegada em serviços reais. O [Prohort da Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/arquivos-de-dados) fornece séries de atacado. O [FreshRetailNet-50K](https://arxiv.org/abs/2505.16319) permite estudar procura em períodos de ruptura com dados horários. Nenhuma dessas fontes identifica sozinha o efeito de adotar uma instituição. Uma validação mais forte compararia em redes independentes previsões feitas antes da compra, decisões de reposição, tempos reais e acesso das famílias, preservando os mínimos.
