# Como a comparação foi feita

[Resultados e reprodução](README.md) · [Painel](results/painel.html) · [Protocolo de pesquisa](../../avaliacoes/mercado/protocolo.md)

A [extensão sobre lucro esperado](lucro/README.md) explica o alcance desse leilão e testa preços próprios, produção voluntária e recusa de encomendas. As hipóteses abaixo descrevem o confronto com contratos.

## 1. O que muda de um lado para o outro

O teste compara regras para produzir e entregar os mesmos bens. A pergunta principal é quanto falta dos alimentos no quinto de menor renda inicial, entre os dias 180 e 239 de um corte de 30%. Em paralelo, medimos a cesta de todos os grupos e o trabalho utilizado. Nos testes de reserva, as lojas guardam parte do estoque antes de oferecer o saldo por preços e vales anunciados (`guard` e `guard_contract`) ou por leilão diário (`spot_plan` e `spot`). Em ambos os testes a produção é revista a cada 30 dias. A comparação `cibcom` contra `contract180` mantém a cadência de revisão de 180 dias do projeto nos dois lados. O choque simples e a medida distributiva vêm do protocolo anterior. O estudo é exploratório, sem pré-registro ou margem social de equivalência.

O custo em vales altera as retiradas no Cibcom. Os vales usados são cancelados e não se transformam em receita da unidade produtiva. No mercado, as mesmas retiradas geram vendas. A previsão de margem e os preços dos fatores influenciam encomendas, distribuição da renda, investimento e substituição de operadores. Nas comparações mensais com piso, o poder de compra inicial, a regra do balcão, a capacidade física, o acesso a técnicas e as oportunidades de revisão coincidem. A informação usada na decisão, a forma de investir, os compromissos financeiros e a alocação de recursos podem divergir. Cada par de regras mede o efeito conjunto das diferenças entre elas.

### Origem e unidades

- A cesta, o trabalho relativo, as classes dos 69 bens, as exposições aos insumos e as técnicas vêm da [base do protótipo brasileiro](../convergence-br/base.json) e de [sua leitura em código](../convergence-br/convbr/brazil.py). O projeto parte da matriz de insumo-produto de 2015. Não há uma nova calibração de preços brasileiros neste estudo.
- Uma unidade de cada produto é o fluxo diário de referência daquele produto. Os pesos `w` somam 1.000 unidades de trabalho de referência. O vetor de exposição a cada um dos dois insumos, representados por minério e água, soma 100. São índices derivados de fluxos monetários. Os cálculos não dão toneladas de minério, litros de água ou horas de uma família brasileira.
- O horizonte principal é de 900 dias. Cada mês experimental tem 30 dias. O corte inicia no dia 180, depois da decisão desse dia. A primeira janela termina antes do dia 240 e a segunda antes do dia 540. A terceira interrupção repetida começa justamente no dia 540. Por isso o painel e as tabelas incluem a janela longa até o dia 899.
- As capacidades, os prazos, as elasticidades, os parâmetros financeiros, os custos de administração, a distribuição de renda e os choques são hipóteses de simulação. As quantidades são contínuas. Não há bens indivisíveis, diferenciação de qualidade por fornecedor nem uma distribuição de distâncias individuais.

### Dia e mês

No início do mês, as unidades recebem os registros até ontem e os limites produtivos vigentes. Projetos consomem trabalho e insumos antes das encomendas correntes. A capacidade adicional só opera no mês seguinte. A parte conhecida da duração do aperto de insumos define a liberação da reserva comum. Ambos os lados recebem essa informação. A loja e quem encomenda não conhecem o próximo choque logístico.

No início de cada dia vencem remessas, com os prazos de 30, 90 ou 120 dias da base. No começo da experiência há uma unidade por dia em trânsito para cada prazo. A perda de transporte se aplica na chegada. A loja entrega o piso possível, oferece o saldo, registra as retiradas, esgota primeiro os lotes mais velhos e descarta o que vence. Ao fim do mês, os pagamentos e as dívidas das empresas são liquidados. Uma encomenda não muda de custo nem de fornecedor quando amadurece.

A trajetória externa é gerada antes de escolher uma regra. O gosto de cada produto recebe um fator lognormal independente de média um, com desvio de 0,05 no logaritmo. As mesmas realizações alimentam todos os participantes do par. As demais perturbações de cada cenário são determinísticas. A assinatura `stamp` identifica os insumos externos compartilhados. A avaliação da necessidade é separada da decisão de produzir.

## 2. Piso, compras e consumo

O mínimo para avaliar a alimentação é de 0,8 unidade de cada um de 11 bens. Os códigos são `01922`, `10911` a `10916`, `10934`, `10935`, `01924` e `02802`. Os sete primeiros sofrem o corte logístico. A escolha representa leite, carnes, pescado, derivados, cereais e aves ou ovos conforme as categorias da base. Os códigos podem reunir variedades e estágios diferentes de uma cadeia. Não são onze porções nutricionais equivalentes.

No caso protegido, `F` vale 0,8 nesses bens e zero nos demais. O custo de referência reservado é `w · F`, cerca de 213,29 das 1.000 unidades diárias. O saldo livre é `1.000 − w · F`. Uma entrega que não chega não volta ao orçamento de outras compras naquele dia. O pagamento público efetivo é apenas pelo que foi entregue. Sem garantia, toda a verba é livre. O mínimo usado na avaliação continua igual, inclusive ao variar a garantia para 60% ou 95%.

O contrato técnico mínimo de fabricação é de 0,20 por bem em todos os sistemas. Quando há garantia, vale o maior entre o contrato técnico e o alimentar. Uma limitação exógena da capacidade pode impedir a encomenda completa. A avaliação continua cobrando a quantidade original. Os contratos se referem à fabricação. Se uma remessa se perde pelo caminho, a entrega pode ficar abaixo da garantia. A variante de reposição aumenta a encomenda para enfrentar esse problema.

### Quem compra

Os cinco grupos de igual população têm parcelas iniciais de 12%, 16%, 20%, 24% e 28% da verba livre. O grupo inicial de menor renda é acompanhado até o fim. A variante de transferência integral redistribui a verba até 20% para cada grupo. A variante de propriedade usa a composição da renda bruta recebida no mês anterior. A parcela de cada grupo nas compras opcionais é proporcional à verba. A composição marginal dos gostos é comum aos grupos da mesma loja. Sob essa hipótese, é possível desagregar exatamente as retiradas e substituições proporcionais sem simular uma fila de indivíduos.

Se `f_j` é o piso efetivamente recebido de um bem e `x_j` são as retiradas opcionais, uma pessoa do grupo com parcela `s` recebe, em unidades per capita da loja única, `f_j + 5 s x_j`. Com proteção integral e insuficiência, a parte opcional daquele bem se esgota. A igualdade de falta entre os cinco grupos nesse caso decorre da divisão do piso. Não é descoberta empírica sobre desigualdade.

### Formação dos pedidos

No valor relativo `r_j = p_j / w_j`, o pedido livre de cada produto é proporcional a `(1 − F_j) gosto_j r_j^(−ε_j)`, com normalização para gastar a verba livre no pedido inicial. O preço só sinaliza a parcela comercializada além do piso. Acima de três vezes o valor de referência, a disposição relativa a comprar diminui linearmente até zero em oito vezes. É uma hipótese introduzida ao verificar que quantidades minúsculas podiam absorver quase toda a verba no ensaio à vista. Há controles com limite de quatro e 16 vezes e com a curva original sem limite. Um pico extremo de preço no controle sem limite indica sensibilidade à especificação da procura.

Com preços ou valores em vales anunciados, a loja atende os pedidos possíveis. Uma rodada de substituição tenta usar até metade do gasto frustrado entre itens dos grupos de carnes e peixes, derivados de cereais e combustíveis. A estimativa da procura considera a fração do dia de exposição, em passos de uma hora. Sem exposição, não se inventa uma venda. O sinal do balcão compara pedidos estimados e piso entregue com a chegada. A velocidade básica é 0,20, limitada a 10% por dia em qualquer direção. O código reutiliza a [loja do projeto](../convergence-br/convbr/shop.py).

Na reserva adicional de loja, a oferta livre parte do excedente do fluxo de hoje acima do piso entregue e libera um quarto da diferença entre o saldo de estoque e o estoque desejado. O alvo é a margem de segurança original multiplicada pelo menor entre 1 e a chegada corrente. A oferta não ultrapassa a disponibilidade nem fica abaixo da metade do fluxo excedente. No leilão diário, a mesma oferta é liquidada pelos valores que igualam quantidades ofertadas e pedidos sob o orçamento conjunto. Não inferimos que a produção e os estoques futuros estejam em equilíbrio. A variante com leilão de vales serve para separar o mecanismo de balcão da instituição que produz.

## 3. Produção, investimentos e balanços

### Revisão conjunta

O Cibcom usa a função `update_basket` do [simulador original](../convergence-br/convbr/simulation.py) e o [planejador físico](../convergence-br/convbr/planner.py). Primeiro restaura a viabilidade da ordem anterior com os limites do mês. A razão entre os vales efetivamente cancelados e as quantidades retiradas na parcela livre alimenta a revisão. Os bens sem registro útil ficam na ordem viável. A regra procura uma combinação conjunta por segmentos de valor marginal decrescente e percorre uma fração do ajuste. O ganho de referência é 0,50.

Aplicar essa regra à cesta total com o sinal observado apenas na parte livre é uma hipótese deste confronto. A sensibilidade da demanda livre e a do total com garantia podem diferir. A cadência do projeto usa uma janela de observação de 90 dias e revisão de 180. A versão mensal usa 30 dias para ambas. Ao desligar o piso adicional, a expansão e o limite de disposição a pagar, com capacidade inicial de 1,50 e verba fixa, os testes comparam os 69 bens, dia a dia, ao simulador original em quatro cenários.

### Empresas e leilão de fatores

Há três fornecedores por bem, 207 ao todo. Cada um prevê o mercado de seu setor com base na última produção, na procura observada, no estoque de segurança e na velocidade de correção. A velocidade básica recebe fatores de 0,7, 1 e 1,3. As sensibilidades recebem fatores de 0,9, 1 e 1,1. Um fornecedor mais cauteloso e outro mais rápido não têm informação privilegiada sobre o futuro. Na rede híbrida eles também observam a fila de remessas já contratadas.

Os fornecedores oferecem valores marginais decrescentes para blocos da quantidade adicional. Um livro de ofertas comum escolhe os blocos aceitos e as técnicas necessárias para produzi-los. A função maximiza o valor dos blocos menos o custo de reserva do trabalho, com salário de reserva de 0,75. Impõe a entrega dos contratos de fabricação possíveis e os tetos de trabalho, insumos e capacidade. O salário de mercado adiciona ao piso o preço de escassez do trabalho. Os demais multiplicadores dão os preços de escassez dos insumos. A conferência verifica folgas, preço da técnica de menor custo e ausência de lucro marginal positivo em blocos recusados às cotações de liquidação.

O leilão simultâneo resolve uma alocação de fatores para ofertas recebidas. As empresas tomam preços nesse leilão. Não há poder de mercado estratégico, redes bilaterais de crédito nem equilíbrio geral intertemporal. As lojas agrupam receitas de cada bem e distribuem vendas na proporção das remessas vencidas por fornecedor. Assim, partilham o risco de estoque dentro do setor. A unidade comercial anuncia o preço, sem escolha independente de margem por firma. O termo “mercado” no caderno sempre se refere a uma dessas economias simuladas.

### Capacidade e financiamento

A capacidade instalada inicial é de 1,15 por bem, com teto de 1,50. Ampliar uma unidade diária requer o equivalente a 30 dias de produção de referência, incluindo insumos. A expansão só é considerada com uso de pelo menos 94% da instalação e sem teto físico externo mais apertado. No plano, a pressão de pedidos ou do valor em vales motiva o projeto. Para as empresas, a margem passada ponderada deve justificar o custo em 360 dias e há uma trava de caixa. A expansão conjunta consome até 2,5% da dotação de cada recurso. Os custos de troca de operador são separados desse teto.

A produção em trânsito recebe adiantamento das famílias proprietárias e amortiza o principal no vencimento, com juros simples de 0,3% ao mês de prazo. O caixa inicial de cada firma equivale a 45 dias do seu fluxo de referência. O excedente sobre esse caixa é distribuído como dividendos depois das despesas e do investimento. Um saldo negativo leva à recapitalização por outro operador, que assume a instalação e os contratos. A troca exige o equivalente a um dia de trabalho da parcela de referência do fornecedor no mês seguinte. Trocar operador não constrói uma fábrica. Uma troca no último mês deixa compromisso para além do horizonte.

As parcelas da renda de propriedade são 2,5%, 5%, 10%, 22,5% e 60%. Os salários seguem as parcelas de renda inicial. A compra pública do piso e a folha específica da rota são cobradas dos grupos. Na versão de renda controlada, transferências reconstituem as parcelas definidas. A versão de renda variável distribui a verba de compra segundo rendimentos brutos do mês anterior, mantendo o mesmo total. A poupança inicial de 365 dias cobre variações de caixa. Nenhuma família pode encerrar o período com saldo negativo. Essa estrutura isola a coordenação produtiva com gasto agregado fixo. A demanda agregada não advém de uma macroeconomia completa.

O programa exige que o saldo combinado de caixas e depósitos se conserve. Pagamentos de juros, aluguéis dos insumos, salários, dividendos, transferências e recapitalizações têm contrapartida. A entrega inicial em trânsito é um compromisso herdado, avaliado pelos custos da base. Para o plano, o uso dos vales é contabilizado separadamente dos custos físicos. [Código das contas](duelo/firms.py) · [Ofertas e recursos](duelo/market.py) · [Meses da primeira sequência](results/meses.csv).

## 4. Dois bairros

A rede local roda por 540 dias e agrega as duas lojas nas contas produtivas. As lojas têm a mesma população e composições de renda inversas. Em A, os quintos correspondem a 30%, 20%, 20%, 20% e 10% dos moradores. Em B, as parcelas se invertem. Assim, 75% do quinto inicial mais pobre moram em A. O piloto anterior tinha domicílios distintos. Aqui os perfis são agregados e a necessidade por pessoa é uniforme.

No corte concentrado em A, chegam 40% das quantidades devidas de sete alimentos a A e 100% a B, antes do desvio. A oferta total é a mesma do corte agregado. O estoque de cada loja conserva a idade dos lotes. Apenas cargas do próprio dia podem mudar de destino. A travessia termina antes da abertura da loja e tem capacidade de 30% do fluxo diário de referência dos sete alimentos de um bairro, ponderado pelo trabalho da base. Se os pedidos de desvio excedem o limite, são reduzidos na mesma proporção.

- Sem remanejamento, não se reservam recursos para a rota de emergência.
- No contrato por unidade, só pode sair o que excede o piso informado da origem, até cobrir a falta do destino. A operadora maximiza unidades de piso atendidas antes de embarcar produto que já serviria ao piso local.
- No contrato por cobertura e no plano com remanejamento, a equipe tenta igualar a fração dos direitos atendidos nos dois locais, respeitando as quantidades embarcáveis, as perdas e o teto da rota. A igualdade pode não ser alcançada.

Para a rota aberta durante o corte, a equipe de informação usa 0,05% do trabalho e o transporte, 0,20%. A despesa é de disponibilidade, mesmo se não houver viagem. Uma variante multiplica ambas por dez. O pagamento de salários da rota tem uma contribuição correspondente no mercado. Não há custo adicional presumido de ler o manifesto do dia na versão com conferência parcial. A informação pode estar atrasada em sete dias. Os embarques são limitados fisicamente pela carga presente mesmo quando o boletim está errado.

As outras variantes invertem o bairro atingido, fecham a rota por 30 dias, perdem 10% no transporte, fazem A declarar 30% a mais no pedido de desvio, alternam o corte a cada dez dias, trocam as preferências por dois pares de substitutos ou incluem as restrições produtivas do choque combinado. O mercado por cobertura e o Cibcom por cobertura usam a mesma regra de rota. O efeito de retirar a rota inclui a liberação do trabalho reservado. [Modelo local](duelo/local.py) · [Série de exemplo](results/rota_diaria.csv).

## 5. Como ler as métricas

### Falta alimentar

Para cada alimento com mínimo positivo `m_j`, calculamos `máx(0, m_j − recebido_j) / m_j`. A média atribui o mesmo peso aos 11 alimentos e aos dias. A oferta além do mínimo de um produto não cobre o déficit de outro. Nesta medida, receber 8 de um mínimo de 10 significa 20% de falta daquele produto. As variáveis `d20_60`, `d20` e `d20_long` nos ensaios de 900 dias correspondem ao quinto de menor renda inicial em 60, 360 e 720 dias a partir do dia 180.

As variantes `d20_weight` e `d20_sub` usam os 60 dias. A primeira pondera pelo trabalho. A segunda permite compensação plena dentro dos dois grupos alimentares de substitutos, tratando as unidades normalizadas como equivalentes no grupo. Essa alteração ocorre só na avaliação. A variável `incidence_60` mede a fração de observações de alimento, grupo inicial e dia abaixo do piso. Não mede a porcentagem de moradores com insegurança alimentar. A média de todos os quintos está em `gap_all_60`. Na rede local, `worst` mede a média do pior bairro de cada dia. A ordem dos bairros pode mudar.

### Cesta e trabalho

Para todos os 69 bens, o avaliador reserva o mínimo e distribui o restante conforme os gostos do dia, normalizando a cesta para custar 1.000 aos pesos de referência. Para cada grupo e cada bem, toma o menor entre o recebido e o alvo. O atendimento é a soma ponderada pelo trabalho, dividida por 1.000, com pesos populacionais. O excedente de um grupo não compensa a falta em outro.

- `service_60`, `service`, `service_full` e `service_end` indicam a cobertura média em 60 dias, 360 dias, horizonte inteiro e últimos 90 dias. `service20` destaca o quinto inicial nos 360 dias. `service_taste` usa um alvo alternativo definido só pelos gostos e pelos pesos da base, sem reservar o mínimo. `gross` inclui volumes acima do alvo.
- `effort` mede a parcela do trabalho disponível de fato mobilizada ao longo do horizonte. O índice `labor_per_service` é o trabalho mobilizado, em dias da capacidade de referência, menos a variação de estoques e da produção em trânsito aos pesos iniciais, dividido pela soma da cobertura diária em frações de cesta. Uma retirada líquida do estoque aumenta o numerador. A identidade é conferida contra consumo, perdas, investimento, transição, custos locais e trabalho adicional das técnicas alternativas. A capacidade construída no fim do teste não ganha valor de revenda.
- `spoil` mede vencimento. `lost` inclui perdas de remessa. Ambos usam os pesos do trabalho de referência e a dotação diária como denominador. O indicador de gasto livre sem uso é `unspent`. O custo da cesta protegida de fato entregue é `public_bill`.
- `recover` conta dias até o início dos primeiros sete dias seguidos com falta média de no máximo 5%, a partir do fim definido para o choque. O marco é 240 no corte simples, 360 na safra, 480 no combinado e no erro de previsão, 600 no último corte repetido. `back90` e `back99` variam o critério. Um campo vazio pode significar cenário sem término aplicável ou retorno não observado. As médias de tempo usam os casos observados e mostram quantos são.

A cobertura resume correspondência com uma cesta de referência. Não mede satisfação declarada, utilidade individual, qualidade, privacidade, representação política, tempo de fila ou bem-estar social total.

### Exercícios adicionais

- [Fronteira física](duelo/frontier.py). Reconstruir o estoque de cada loja protegida no dia 180, inclusive a idade dos lotes. Primeiro, congelar as chegadas e liberar apenas o piso possível pelo método de lotes mais antigos. Depois, permitir reforço ideal na encomenda do dia 180. A produção de prazo curto pode cobrir `0,8 / 0,7` no despacho. Os bens lentos dependem da fila herdada até o fim do corte. A construção verifica se essa encomenda cabe nos tetos praticando os mínimos nos outros bens. A fronteira maximiza exclusivamente a entrega dos mínimos por pessoa em loja única, mantendo as mesmas condições prévias. Não impõe a manutenção da cesta ampla nem do balanço comercial das firmas. As 450 reconstruções reutilizam episódios já calculados.
- [Reposição](duelo/response.py). No ensaio de 540 dias, mudar a data de início do corte, sua gravidade ou sua duração. Só a variável externa de entrega usa o calendário. Para agir, a loja lê a perda do dia anterior. Se mais de 5% se perderam, a variante de estoque fecha temporariamente as compras adicionais daquele bem. Na variante produtiva, a ordem mínima na próxima revisão passa a ser o piso dividido pela taxa observada de chegada. Há uma trava numérica de 1% na taxa e o teto continua sendo a capacidade. Na cautelosa, a reserva requer chegada abaixo do piso e a revisão exige dois dias consecutivos de perda e insuficiência. Nas tabelas de resposta e calendário, `d20` cobre os primeiros 60 dias desde o início do corte e `event`, sua duração efetiva. `after` cobre os 60 dias seguintes ao fim. `service`, `service20`, `unspent`, `lost` e `spoil` usam 120 dias desde o início. O índice de trabalho cobre 540 dias.
- [Componentes da crise](duelo/decompose.py). Em 540 dias, cruzar quatro combinações de restrições e gostos com dois momentos do corte. O choque produtivo e a preferência, quando presentes, mudam no dia 180. O corte logístico pode começar nesse dia ou sete dias antes. `order_fast` é a encomenda média no dia 180 dos seis alimentos atingidos de prazo curto. `output` pondera a encomenda dos 69 bens pelo trabalho. `d20_60` e `service_60` acompanham os 60 dias desde o início logístico. `service` usa os dias 180 a 539.
- [Ajustes de produção](duelo/adjust.py). Uma segunda tentativa do plano mantém cada encomenda já feita e usa a folga apenas para pedidos observados acima da ordem vigente, trazidos ao valor de referência com a elasticidade estimada e ponderados pela exposição. Em outro teste, tanto empresas quanto plano multiplicam o passo de ajuste pelo menor entre 1 e 30 dividido pelo prazo de produção. No plano, a ordem volta a ser projetada nos limites conjuntos, se necessário. A análise mede a encomenda adicional no instante da decisão. Ela não garante o mesmo aumento líquido no futuro. A regra de referência não foi substituída.

## 6. Amostras, comparações e auditoria

| Ensaio | Sementes | Desenho | Registros de trajetória |
|---|---|---|---:|
| Calibração | 11, 23, 37 | 4 cenários, 9 combinações, 2 sistemas | 216 |
| Principal | 2001 a 2030 | 8 cenários, 18 regras | 4.320 |
| Sensibilidade | 2001 a 2010 | 11 variantes com 10 sementes e uma sem ruído com uma semente, 8 regras | 888 |
| Bairros | 2001 a 2030 | 11 condições, 8 regras | 2.640 |
| Reação | 4001 a 4030 | 9 episódios, 2 sistemas, 5 respostas | 2.700 |
| Calendário | 5001 a 5030 | 30 datas, 2 sistemas, 3 respostas | 5.400 |
| Componentes | 6001 a 6030 | 4 ambientes, 2 datas, 3 tratamentos, 2 sistemas | 1.440 |
| Ajustes | 7001 a 7030 | 8 cenários, 7 variantes | 1.680 |

A calibração mensal usa a grade comum de ganhos de produção 0,25, 0,50 e 0,85 e de balcão 0,08, 0,20 e 0,35. A função de escolha minimiza a falta média dos dias 180 a 539 em quatro cenários, com a cobertura da cesta como desempate. Os dois sistemas selecionaram 0,85 e 0,35. A calibração dá o mesmo número de alternativas a cada lado, sem garantir a melhor especificação possível. As regras principais mantêm 0,50 e 0,20 para mostrar quanto a escolha de parâmetros altera o resultado. As variantes motivadas pelos achados anteriores são exploratórias mesmo quando usam sequências inéditas.

Cada diferença é calculada dentro de uma semente. Para falta e custo, o ganho é o resultado da direita menos o da esquerda. Para cobertura, a ordem se inverte. O sinal positivo favorece sempre a primeira regra. As diferenças de percentuais estão em pontos percentuais. As de trabalho estão em unidades do índice. O intervalo usa os percentis 2,5 e 97,5 de 4.000 reamostragens pareadas com reposição, com semente 20261213. Os mesmos pesos se aplicam a todas as regras e cenários de igual conjunto de sementes. No calendário, fazemos primeiro a média das 30 datas dentro de cada semente. São 30 blocos, não 900 observações independentes.

Os arquivos de pares incluem média, mediana, extremos, média dos 10% piores pares e contagem de vitórias, empates e derrotas. A tolerância numérica de empate é `10⁻⁷` na unidade publicada. Não é uma margem social de equivalência. Com uma só trajetória determinística não há intervalo. Os intervalos não corrigem múltiplas comparações nem quantificam incerteza sobre instituições, dados ou hipóteses. Não extrapolar frequências de vitórias para a economia brasileira.

### Onde conferir

- [Desenho](duelo/design.py), [grade experimental](duelo/study.py), [motor](duelo/engine.py), [lojas](duelo/retail.py) e [métricas](duelo/metrics.py).
- [Calibração](results/calibracao.csv), [trajetórias](results/trajetorias.csv), [médias](results/medias.csv), [pares](results/pares.csv), [variantes](results/variantes.csv) e [sensibilidade pareada](results/robustez.csv).
- [Curvas diárias médias](results/curvas.csv) e [médias por bem](results/bens_medias.csv). Os arquivos [meses](results/meses.csv) e [bens](results/bens.csv) detalham a semente 2001. O recorte [diário](results/dias.csv) traz essa semente no corte e no combinado. O painel agrega as curvas em intervalos de cinco dias.
- [Bairros](results/bairros.csv), [pares de bairros](results/pares_bairros.csv), [informação](results/informacao.csv), [resposta](results/resposta.csv), [pares de resposta](results/pares_resposta.csv), [calendário por semente](results/por_semente.csv), [pares do calendário](results/pares_calendario.csv), [componentes](results/pares_componentes.csv) e [ajustes](results/pares_ajustes.csv).
- [Código estatístico](duelo/evidence.py), [gerador do painel](duelo/report.py), [conferência independente](conferir.py) e [testes](tests/test_producao.py). A geração recusa pares incompletos, assinatura divergente dentro do par, números não finitos e violações de balanço. Os resíduos máximos admitidos são `10⁻⁵` no balanço físico e `10⁻⁴` no financeiro. A verificação adicional reconstrói os indicadores por outras tabelas.

Cada etapa de `rodar.py` pode ser chamada com `--suite` e a mesma pasta em `--out`. A ordem completa é `calibrar`, `principal`, `stress`, `fronteira`, `bairros`, `resposta`, `calendario`, `componentes`, `ajustes` e `relatorio`. A opção `tudo` faz essa sequência. O modo `rapido` roda um único corte com as 16 regras de referência, sem as duas selecionadas pelo treino.
