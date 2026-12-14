# Contabilidade Social Geral

A Padaria Norte entregou os mil pães previstos. O plano reservava 32 horas de trabalho para esse lote. A conta fechou em 35. O conselho de trabalhadores quer saber de onde vieram as três horas a mais e se outra rota da farinha resolveria o problema. A equipe de transporte quer saber o que mudaria no resto do percurso. Os moradores querem saber se o pão ainda chegaria a tempo.

A **Contabilidade Social Geral (CSG)** reúne os registros que permitem a cada um buscar essas respostas. Cada unidade responde pelo que informa. O [SACCI](SACCI.md) concilia as movimentações, calcula médias e publica os dados que sustentam cada resultado. Os conselhos podem refazer a conta e [emendar a minuta](Elaboracao%20Democratica%20do%20Plano.md#3-direito-de-emenda). O Corpo Deliberativo Técnico (CDT) continua responsável pela elaboração das opções. A população decide entre elas.

Os números das padarias são fictícios. A [conta interativa](docs/trabalho.html#contabilidade-social-geral) e a [planilha do exemplo](docs/dados-contabilidade.csv) permitem conferir os cálculos. A coleta nas unidades e a fiscalização descritas aqui fazem parte da proposta institucional.

## 1. A conta de um lote

Para um produto de qualidade definida, num período e numa etapa de entrega determinados, medimos todas as parcelas em horas de trabalho.

**T = (F + C) + L**

| Parcela | O que entra | Como conferir na Padaria Norte |
| --- | --- | --- |
| F | Parte dos meios duráveis consumida no lote | Um forno de 400 h de trabalho, com vida útil estimada em 200 lotes equivalentes, transfere 2 h por lote. |
| C | Insumos efetivamente consumidos e serviços recebidos | Farinha sem frete, 60 kg × 0,20 h/kg = 12 h. Energia, 40 kWh × 0,05 h/kWh = 2 h. Outros insumos, 1 h. Transporte, 4 h. Total de 19 h. |
| L | Trabalho direto da própria equipe | As jornadas atribuídas ao lote somam 14 h. Duas pessoas trabalhando uma hora cada acrescentam duas horas. |
| T | Trabalho incorporado ao lote | 2 + 19 + 14 = **35 h**. Para mil pães aceitos, são 0,035 h ou **2,10 minutos por pão**. |

As quantidades vêm dos registros da unidade. Para converter um quilo de farinha ou a fração de um forno em horas, usamos uma tabela comum de horas por unidade, identificada pela versão **b** e fixada antes da comparação. Assim, o leitor pode distinguir uma mudança no uso de farinha de uma revisão do tempo gasto para produzi-la. A conta do período combina quantidades apuradas com estimativas de trabalho indireto nessa base.

A farinha já inclui o trabalho do moinho e do cultivo do trigo. O frete aparece em separado porque a tabela deste exemplo mede a farinha na saída do moinho. Se o dado disponível já incluir a entrega, o mesmo frete sai da conta separada. Se uma viagem abastece várias padarias, o transportador registra o percurso e cada padaria confirma sua parte. A regra de rateio é pública e as parcelas devem somar o trabalho da viagem.

## 2. Do registro ao fechamento

Os [períodos de referência](Parametros.md) são diários para produção e estoques e mensais para horas. Os registros de entrada e saída chegam ao longo do dia. Na [revisão semanal](SACCI-Core.md#4-ciclos-de-execução), o SACCI identifica até que data as horas estão fechadas. Uma estimativa da semana em curso aparece separada da última conta conciliada.

**Durante o período.** O moinho registra a saída de 60 kg e a padaria confirma o recebimento. O saldo de farinha passa de 10 para 70 kg. Ao usar 60 kg no lote, a padaria dá baixa e termina com 10 kg. Só a baixa entra no consumo do lote. Uma transferência entre depósitos muda a localização do estoque.

**Na apuração.** A unidade confere, para cada item, se o estoque inicial mais as entradas e a produção própria igualam o estoque final, as saídas, o consumo interno e as perdas. Identifica em separado o material em trânsito e os produtos em elaboração. Registra quantidades produzidas, aceitas, devolvidas e entregues. Uma entrega fora do prazo continua visível mesmo que todo o pão tenha sido aceito.

**Na conciliação.** Se a padaria confirma apenas 58 kg, ficam 2 kg por explicar. O SACCI conserva os dois registros, marca a conta afetada como provisória e indica a parte da produção coberta pela apuração. Se a padaria começou com 10 kg e usou 60 kg, deveria restar um saldo de 8 kg. O conselho pode conferir a baixa e pesar o estoque. Um dado ausente fica em aberto. Se houver pendências, a média parcial identifica sua cobertura e as quantidades excluídas quando conhecidas. Só se publica a média do conjunto completo depois da conciliação.

**No fechamento.** A unidade publica o total de horas diretas e a sua distribuição entre lotes, serviços comuns, trabalho em curso e paradas. A soma precisa coincidir com as jornadas registradas. Uma atividade compartilhada tem um critério de rateio declarado antes da apuração, e suas parcelas somam 100%. As horas de uma reunião para rever o plano, por exemplo, entram uma vez na jornada e na conta da atividade correspondente.

Uma perda durante a produção pode consumir horas sem gerar produto aproveitável. O lote conserva os custos da perda e só a quantidade aceita entra no divisor. Se a produção aceita for zero, publicam-se as horas e a ocorrência, sem custo unitário. Ao fechar a conta do mesmo produto e período, as perdas atribuíveis permanecem no numerador. Um lote ainda em elaboração conserva o trabalho já incorporado para o período em que for concluído.

O [NodeClient](NodeClient.md) mantém os apontamentos pessoais na unidade. Os totais públicos respeitam as [regras de privacidade](Governanca%20e%20Privacidade.md#21-contabilidade-dos-nós-pública). Uma correção gera outra versão, com motivo, data, vínculo com o lançamento anterior e recálculo das contas atingidas. A versão usada numa decisão permanece disponível.

## 3. O que uma média permite perguntar

No período encerrado, as três padarias entregaram o mesmo tipo e peso de pão, com os mesmos requisitos de qualidade e a mesma etapa de entrega. Todas usaram a base b. As horas das colunas F, C e L correspondem à produção inteira de cada linha.

| Unidade | Pães aceitos | F (h) | C (h) | L (h) | T (h) | Minutos por pão |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Norte | 1.000 | 2 | 19 | 14 | 35 | 2,10 |
| Centro | 1.500 | 3 | 24 | 15 | 42 | 1,68 |
| Sul | 500 | 1 | 8 | 4 | 13 | 1,56 |
| **Conjunto** | **3.000** | **6** | **51** | **33** | **90** | **1,80** |

O **tempo médio social** por unidade é a soma das horas atribuídas ao produto dividida pela quantidade total aceita. São 90 h ÷ 3.000 = 0,03 h, ou **1,80 min por pão**. A padaria do Centro produz três vezes o volume da padaria do Sul. Dar o mesmo peso às médias de cada padaria apagaria essa diferença.

Para mil pães, a média equivale a 30 h. A Norte usou **5 h acima da média** e **3 h acima do seu plano**. São perguntas diferentes. A primeira comparação ajuda a procurar técnicas e condições de produção que merecem exame. A segunda localiza onde a previsão falhou.

| Norte, mil pães | F (h) | C (h) | L (h) | T (h) |
| --- | ---: | ---: | ---: | ---: |
| Plano aprovado para o período encerrado | 2 | 18 | 12 | 32 |
| Apuração do mesmo período | 2 | 19 | 14 | 35 |
| Diferença | 0 | +1 | +2 | +3 |

O conselho pode conferir a rota, as paradas e o método de trabalho das outras padarias. Um forno antigo ou um trajeto longo pode explicar parte da diferença. A média, sozinha, não prova desperdício nem autoriza corte de renda, aumento de meta ou intensificação do trabalho.

## 4. A emenda e a verificação posterior

O CDT prepara a minuta do próximo período repetindo as condições apuradas na Norte. A assembleia propõe antecipar a entrega da farinha. Estima que isso libere três horas na padaria. O transporte estima uma hora adicional para a rota inteira. As outras entregas devem manter quantidade, qualidade e horário.

| Próximo período, mil pães | F (h) | C (h) | L (h) | T (h) |
| --- | ---: | ---: | ---: | ---: |
| Minuta | 2 | 19 | 14 | 35 |
| Emenda, com mais 1 h de transporte | 2 | 20 | 11 | 33 |
| Emenda, com mais 3 h de transporte | 2 | 22 | 11 | 35 |
| Emenda, com mais 4 h de transporte | 2 | 23 | 11 | 36 |

No primeiro caso, a hora adicional de transporte já integra C. A mudança pouparia **duas horas**. Com três horas adicionais, as duas opções empatam. Com quatro, a rede gastaria uma hora a mais. Se a nova rota atrasar outra entrega obrigatória, a proposta precisa de revisão mesmo quando a soma cai.

A economia depende de as três horas da padaria ficarem de fato disponíveis. Se o atraso apenas mudar de lugar ou exigir trabalho de outra equipe, esse efeito entra na comparação. Os totais da tabela atribuem à mudança de rota todo o acréscimo de transporte, mantendo os demais custos constantes. O parecer do CDT identifica a versão da conta, o efeito em cada unidade e a resposta à [emenda da padaria](Elaboracao%20Democratica%20do%20Plano.md#5-a-emenda-da-padaria).

**Depois da decisão**, a assembleia compara as horas e entregas apuradas com a previsão da opção executada. Pode exigir correção de registro ou recálculo. Os bairros conferem quantidades, horários e qualidade. Se a emenda for executada, o custo que a rota antiga teria tido naquele mesmo período continua sendo uma estimativa. A diferença entre antes e depois, por si só, não isola a causa da mudança.

## 5. Como a conta local se liga ao plano inteiro

O trabalho incorporado a um lote, na base b, é a soma de L com as quantidades de cada meio consumido multiplicadas pelas horas unitárias da base. A unidade informa o desgaste físico separadamente dos insumos correntes. Para cada bem, o SACCI divide os totais físicos e o trabalho direto pela produção aceita do conjunto comparável.

- **A** reúne insumos correntes e desgaste por unidade de produto. A coluna do pão inclui a farinha e a fração de forno correspondente.
- **l** reúne as horas diretas por unidade. O trabalho direto da equipe de transporte entra na coluna do serviço de transporte. A padaria registra o uso desse serviço.
- **H** reúne as horas diretas e indiretas por unidade. Para uma matriz quadrada com uma técnica agregada por produto e raio espectral menor que 1, o [cálculo do plano](Algoritmos.md#2-horas-embutidas-valores-trabalho) resolve **H = l + HA**.

**Um passo a mais na cadeia.** Suponha que produzir um quilo de farinha exija 0,175 h nas etapas de cultivo e moagem, mais 0,5 kWh de energia a 0,05 h/kWh. O quilo incorpora 0,175 + 0,025 = 0,20 h. Sem a energia do moinho, a conta dos 60 kg pararia em 10,5 h e a do pão em 33,5 h. Ao incluir essa etapa, chegamos às 12 h da farinha e às 35 h do lote. Os 40 kWh usados na padaria são um consumo distinto.

A média da seção 3 usa as horas dos fornecedores na base b. Com uma rede completa e conciliada, pode-se recalcular H com os coeficientes apurados do período. Uma mudança no moinho pode então alterar as horas do pão. O SACCI publica o recálculo em outra versão. A média na base anterior e o resultado recalculado só coincidem quando a reavaliação dos insumos deixa a conta inalterada.

**Conferência do total social.** Para o mesmo conjunto de coeficientes, numa rede fechada e com o mesmo tratamento de estoques e reposição, a produção bruta x satisfaz x = Ax + y, onde y é a produção final. Então **Hy = H(x − Ax) = lx**. Somar o trabalho incorporado nos bens finais dá o mesmo total que somar apenas o trabalho direto em todos os setores. Somar as horas incorporadas de todos os produtos intermediários às dos finais contaria várias vezes o trabalho da cadeia. A parcela do forno já reposta em A fica fora de y. Ao abrir as contas da sociedade por destino, separam-se o consumo individual, os serviços coletivos, a ampliação dos meios de produção, as reservas e as demais entregas finais do [plano de produção](Planos%20de%20Producao.md#2-estrutura-do-plano-de-curto-prazo).

**Distribuição.** As 35 h do lote incluem trabalho realizado fora da padaria. Só 14 h correspondem à equipe local. Os [vales-trabalho](tokens-valor.md) seguem as regras de renda, dedução social, multiplicadores e renda básica. O [custo de plano](Planos%20de%20Producao.md#5-custos-sociais) combina H com o fator ambiental. A quantidade de vales na retirada também pode variar. Essas decisões deixam intacto o registro físico das horas trabalhadas.

## 6. O que os conselhos podem fiscalizar

O conselho da unidade confere o balanço físico, a distribuição das horas e os critérios de rateio. Cada trabalhador pode conferir o próprio extrato e pedir correção na unidade sem expor sua jornada ao público. Outra unidade pode contestar uma transferência. A célula territorial pode confrontar as entregas declaradas com o atendimento e propor outra distribuição. Cada contestação identifica o lançamento ou compromisso, a divergência e a correção pedida. A unidade responsável responde publicamente. Quando a divergência afeta uma emenda, cabe o [recurso durante a revisão da minuta](Elaboracao%20Democratica%20do%20Plano.md#3-direito-de-emenda).

Uma soma correta pode partir de registros falsos. O acordo entre remetente e destinatário deixa em aberto a qualidade e a possibilidade de conluio. A prova de que as parcelas somam o total tampouco comprova que uma jornada ocorreu. Daí a importância da [fiscalização por trabalhadores e destinatários](Verificacao%20e%20Incentivos.md#2-auditores-com-interesse-direto) e de [testar a proposta em condições reais](Programa%20de%20Verificacao.md#8-contabilidade-social-geral).

## 7. Origem da proposta

O Grupo de Comunistas Internacionalistas (GIC) discute o [tempo médio social de trabalho](https://criticadesapiedada.com.br/2022/01/10/os-principios-fundamentais-da-producao-e-distribuicao-comunista-grupo-de-comunistas-internacionalistas-gic-parte-2/) e a [contabilidade das unidades e das transferências](https://criticadesapiedada.com.br/2022/08/27/os-principios-fundamentais-da-producao-e-distribuicao-comunista-grupo-de-comunistas-internacionalistas-gic-parte-4/). A notação varia entre traduções, inclusive na [edição em inglês](https://aaap.be/Pages/Transition-en-Fundamental-Principles-1930.html). Aqui F, C e L designam as três parcelas da seção 1.

Em [Workers’ Councils](https://www.marxists.org/archive/pannekoe/1947/workers-councils.htm), Anton Pannekoek relaciona o acesso dos trabalhadores às contas da produção com a capacidade de discutir e dirigir o trabalho. O Cibcom traduz essa preocupação no direito de conferir as contas e emendar o plano. A elaboração pelos conselhos técnicos setoriais, o sorteio entre habilitados, o voto da população e as regras de distribuição são escolhas próprias do projeto.
