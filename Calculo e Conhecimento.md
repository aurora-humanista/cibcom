# Cálculo e conhecimento no Cibcom

[Abrir os experimentos](docs/experimentos.html) · [Conferir os dados](docs/dados.zip) · [Programa de verificação](Programa%20de%20Verificacao.md)

Uma comunidade quer transportar a colheita e secar os grãos. Tem aço para os trilhos ou para o secador, e as mesmas equipes fariam as duas obras. **Como saber o que custa escolher uma delas?** Suponha agora que uma oficina conheça um traçado mais curto, ausente do plano. **Como essa ideia pode mudar a escolha?**

A primeira pergunta exige comparar os usos de um recurso. A segunda exige descobrir e corrigir as próprias alternativas que entram na comparação. Encerramos esta etapa de simulações com uma resposta de alcance diferente para cada pergunta.

## 1. Quanto custa destinar o aço à ferrovia?

No [ensaio de 1920, seções 2 a 4](https://mises.org/online-book/collectivist-economic-planning/iii-economic-calculation-socialist-commonwealth), Ludwig von Mises pergunta como decidir se uma ferrovia deve ser construída e qual traçado escolher sem preços monetários dos meios de produção. Em [*Ação humana*, XXVI, §5](https://mises.org/online-book/human-action/chapter-xxvi-impossibility-economic-calculation-under-socialism/5-quasi-market), ele insiste na escolha entre ramos. Mesmo uma fábrica bem administrada pode ocupar recursos que fariam mais falta em outra atividade.

### Por que contar horas exige conhecer também os limites físicos

Na [conta do minério](prototipos/convergence-br/PILOTO.md), P e Q exigem dez horas de trabalho cada um. P consome duas unidades de minério e Q, uma. As famílias oferecem mais vales por P. A que produto dar prioridade quando o minério acaba?

Na cesta inicial, descontado o trabalho, uma unidade de minério rende o equivalente a 1,5 hora em P e a 2 horas em Q. Compensa deslocar minério para Q. O cálculo inclui as dez horas adicionais que precisam sair de outro uso para trocar um P por dois Q. Quando mudam as quantidades, a resposta pode mudar. [A conta completa](docs/experimentos.html#escassez) mostra como as escolhas na loja entram nessa comparação.

A regra atribui uma importância numérica à escassez. Ela usa limites físicos, trabalho direto e indireto e alternativas viáveis. Pode-se chamar esse índice de preço-sombra. A distinção institucional é que sua obtenção dispensa a compra e venda do minério entre proprietários. No balcão há uma quantidade variável de vales por bem. A matriz brasileira de 2015 usada em outros ensaios contém fluxos monetários. Cada uma dessas referências tem uma função diferente.

### Por que comparar a obra com a melhor alternativa

No [ensaio de investimento](prototipos/investimentos/GUIA.md), exigimos os mesmos serviços por seis anos. Cada plano precisa respeitar o aço disponível, as equipes e os prazos de cada ano. O trabalho inclui a operação durante a obra, a manutenção e a desmontagem. As horas futuras são trazidas ao início do plano à taxa de 2% ao ano.

| Opções disponíveis no início | Menor trabalho esperado |
| --- | ---: |
| Caminhões e secador antigo | 1.168,36 h |
| Também se pode trocar o secador | 1.114,51 h |
| Também se pode construir a ferrovia | 981,85 h |

A possibilidade de construir a ferrovia poupa **132,66 horas** diante do melhor plano sem ela. Atribuir à ferrovia toda a diferença em relação aos equipamentos antigos incluiria o ganho de trocar o secador.

Depois de iniciada a obra, a pergunta muda. As 90 horas gastas no leito já passaram. Preservá-lo permite esperar pela encomenda. Diante de uma sondagem desfavorável, esperar poupa 32,69 horas em média. Se a carga se revelar alta, concluir logo teria poupado 151,79 horas a mais. O [painel](prototipos/investimentos/results/painel.html) permite decidir antes de revelar o desfecho. A alternativa recusada continua sendo uma estimativa.

**O que respondemos a Mises.** Para serviços especificados, o Cibcom consegue calcular o custo de oportunidade e rever a alocação entre atividades sem que as unidades negociem o aço. O exemplo torna essa possibilidade verificável. Quem preferir outras metas precisa comparar os serviços que cada plano entrega e sacrifica. Nenhuma soma de horas decide sozinha quantas viagens valem uma escola.

## 2. Quem descobre um caminho que o plano desconhece?

Em [*The Use of Knowledge in Society*, seções III a VI](https://www.econlib.org/library/Essays/hykKnw.html), Friedrich Hayek pergunta como usar um conhecimento disperso entre pessoas que percebem circunstâncias diferentes. Um operador conhece a máquina ociosa. Outra equipe sabe que a próxima carga mudou. Para agir, cada uma precisa saber também quais compromissos dos demais seriam afetados.

### Dar iniciativa à oficina

No desenho do Cibcom, a [oficina pode testar uma ideia](Inovacao%20e%20Entrada.md) com uma parte reservada do seu tempo. O conselho organiza a execução local. Se o projeto exigir recursos comuns, o proponente pode pedir um ensaio e contestar uma recusa. A rede devolve os compromissos de entrega, os limites e as consequências para outros setores. Uma mudança de prioridade fora do mandato exige nova deliberação.

No exemplo da ferrovia, a oficina propõe um ramal curto que liberaria equipes para o secador. Fixamos a encomenda alta em 100 lotes e variamos a baixa. Testar a ideia custa seis horas e a chance de sucesso é de 50%. Se a encomenda baixa for de 20 lotes, o ramal bem-sucedido poupa 20,68 horas em média. A economia esperada líquida do ensaio é de **4,34 horas** (0,50 × 20,68 − 6). Se a encomenda baixa for de oito lotes, o ramal não melhora a escolha e o teste consome seis horas. [As duas linhas da tabela](prototipos/investimentos/results/iniciativa.csv) mostram por que o valor da ideia depende do restante do plano.

A simulação começa quando alguém já apresentou o traçado. A existência de uma pessoa disposta a propor a ideia, a aceitação do teste e a liberdade de contrariar a chefia são questões institucionais que esse cálculo deixa em aberto.

### Conferir a notícia e agir a tempo

| O que poderia dar errado | Como examinamos a falha | O que aprendemos |
| --- | --- | --- |
| A loja confunde falta de produto com queda da procura | [Variamos o horário em que o estoque acabou](docs/experimentos.html#consumo), mantendo 70 retiradas no exemplo do pão | O horário altera a estimativa. Dobrar as retiradas se acabou ao meio-dia exige supor um ritmo uniforme. Um dia inteiro sem produto exige outro sinal. |
| A produção demora a reagir ou parece estável apesar de uma troca vantajosa | [Variamos prazos e observação da procura](docs/experimentos.html#estabilidade) sob limites comuns | Com 5% de variação aleatória, histórico de 90 dias e tolerância de 1%, 87 de 135 casos passaram. Em 25 a produção ainda oscilava ou mudava demais. Em 23 mudava pouco, mas restava uma troca melhor. A regra não garante convergência geral. |
| O proponente exagera a carga para obter a obra | [Comparamos previsões nos mesmos 320 corredores sintéticos](docs/experimentos.html#iniciativa) | O trabalho adicional médio caiu de 21,99 h para 3,13 h com dois avaliadores independentes. Com viés comum, ficou em 17,81 h. O custo de verificar ficou fora da conta. |

**O que respondemos a Hayek.** A proposta distribui poder de decisão e especifica como a iniciativa local pode rever o plano. Os ensaios mostram efeitos da informação ausente, tardia ou enviesada. Receber uma mensagem no mesmo dia pressupõe que alguém percebeu e registrou o fato. A rapidez da rede, sozinha, deixa sem resposta quem o descobriria e por que o comunicaria.

Um [controle com dois tipos de crise](docs/comparacao.html#limites) torna o problema concreto. Quando a rede registra só 20% das tentativas frustradas e subestima as quantidades em 15%, a falta alimentar do primeiro quinto sobe de 0,48% para 7,70%. As duas falhas foram impostas juntas. A conta mede a consequência de receber informação incompleta e deixa em aberto a frequência dessa falha em condições reais.

## 3. O que poderia impedir a aplicação?

Há dois controles adicionais. Cada um testa uma condição necessária à execução da proposta.

- **Tempo de cálculo.** [Medimos duas operações](docs/experimentos.html#escala) numa matriz sintética de dez milhões de setores. Na máquina do ensaio, calcular o trabalho incorporado levou 3,31 segundos e a produção bruta, 5,19. Escolher entre técnicas, validar dados e decidir prioridades acrescenta outras tarefas.
- **Recursos para os direitos prometidos.** [Refizemos a conta distributiva](docs/experimentos.html#distribuicao) com a base brasileira de 2015. Nas hipóteses de referência, uma renda básica de 30% da mediana líquida exigiu uma dedução de 64,4%, acima do teto de 50% ensaiado. Esse desenho precisa de revisão antes de sustentar a promessa.

## 4. Onde termina esta etapa

A demonstração mais forte é a comparação de planos conhecidos sob restrições explícitas. A proposta para aproveitar o conhecimento de quem trabalha nas unidades requer outra evidência. No [programa de verificação](Programa%20de%20Verificacao.md), as observações decisivas incluem uma ideia recusada, uma falta que ninguém registrou, o tempo até a correção e o serviço que chegou de fato.

A [pesquisa comparativa](avaliacoes/mercado/README.md) trata de outra pergunta. Para avaliar qual instituição atende melhor as famílias, precisamos explicitar quem recebe o produto, que proteção existe, como contar o trabalho e o que resta para amanhã. Uma vantagem de cobertura pode nascer da distribuição. Mesmo uma derrota em cobertura deixaria de pé a conta da ferrovia. Demonstrar superioridade econômica geral exigiria evidência muito mais ampla.
