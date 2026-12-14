# Verificação e Incentivos

Este documento trata do problema que derrubou o planejamento do século XX e que nenhum computador resolve sozinho: a veracidade dos dados e a barganha sobre metas. A leitura de referência é a de Kornai (*Economics of Shortage*, 1980): a economia de escassez decorre da restrição orçamentária mole e do "efeito catraca" — cada empresa subdeclarava capacidade, superdeclarava necessidades e negociava metas folgadas, porque o cumprimento de hoje virava a meta de amanhã. O Gosplan tinha os relatórios; não tinha como distingui-los da verdade.

O Cibcom responde em três camadas: o que o SACCI verifica **por construção**; o que exige **regra explícita**; e o que fica com **atores com interesse direto**, institucionalmente protegidos.

## 1. O que o SACCI verifica por construção

| Grandeza | Mecanismo | Observação |
|---|---|---|
| **Fluxos entre nós** | Partida dobrada: a saída registrada pelo emissor e a entrada registrada pelo receptor são lançamentos independentes; a discrepância aparece sozinha | Cobre insumos, produtos intermediários, energia, serviços intermediários (o nó receptor confirma) |
| **Consumo final** | Registrado no ato pela destruição de VT; não é estimado | Cobre bens e serviços de consumo individual |
| **Serviços** | A destruição do VT pelo destinatário é a confirmação de que o serviço existiu; para serviços intermediários, o nó receptor confirma | Uma consulta ou um conserto só existem para o SACCI quando quem recebeu registrou; nos serviços gratuitos dos Mínimos, o destinatário confirma contra o seu direito, sem destruição de VT ([Distribuição](Distribuicao.md) §1, entrega dos Mínimos) |
| **Coeficientes técnicos** | Comparação entre nós que produzem o mesmo bem: um nó que declara 1,2 kg de farinha por kg de pão quando os demais usam 1,0 é imediatamente visível | A remuneração uniforme por hora torna a ineficiência imputável à organização do trabalho, não a salários baixos |
| **Qualidade** | Confirmação do destinatário com avaliação; registros de devolução e garantia; razão P/P* dos serviços e bens de consumo | Sinal, não medida direta |

Dado público não é dado verificado: publicar muda quem pode olhar, não o que se pode ver. O que escapa aos mecanismos acima são as grandezas **sem contraparte**: a **capacidade declarada**, as **horas registradas** e a **qualidade interna** a um nó.

## 2. Auditores com interesse direto

"O público" não audita milhões de itens. Os auditores reais são dois, e o modelo os institucionaliza; o apontamento de um meio parado e o sorteio de auditorias, descritos nos dois itens, alcançam o que nenhum dos dois traz:

- **Nós a jusante.** Um nó prejudicado pela folga de um fornecedor pode abrir um **canal de contestação**: exigir auditoria física (estoques, máquinas, capacidade) do fornecedor, executada por um corpo técnico da esfera. O pedido só abre a auditoria se aponta, nos registros públicos, o prejuízo: uma falta de entrega registrada dos dois lados (partida dobrada, §1), uma ordem sua cuja explicação traz como restrição ativa a capacidade declarada pelo fornecedor ([Governança e Privacidade](Governanca%20e%20Privacidade.md) §1.3), ou um desvio dele acima do limiar da comparação (k_c, ou τ_u onde não há comparáveis); o pedido que não aponta nada disso fica publicado e não abre auditoria. A denúncia de quem trabalha no nó e o apontamento (item seguinte) não passam por esse teste. As horas da auditoria são administração e saem da dedução; nenhuma das partes carrega custo, e a única consequência para o nó auditado é a contagem do registro falso para o limiar de reincidência ([Cooperativas](Cooperativas.md)). Um sorteio audita, a cada período, uma fração a_s dos nós (parâmetro votado), para alcançar os nós de que ninguém se queixa. A auditoria examina a contabilidade do nó, nunca dados individuais.
- **Trabalhadores de dentro.** Quem está no conselho sabe a verdade. O **denunciante** que reporta divergência entre o registro e o fato tem proteção explícita: anonimato perante o nó, garantia de posto e de renda, e prioridade de realocação se preferir sair. A denúncia dispara auditoria física. Quem não trabalha no nó e vê um meio parado pode **apontá-lo** ([Inovação e Entrada](Inovacao%20e%20Entrada.md) §8): só a diferença entre o que se apontou e o que o nó declarou abre a auditoria, e, se ela confirma a ocultação, a declaração conta como registro falso para o limiar de reincidência.

Capacidade e horas, sem contraparte, são verificadas por esses dois canais, pelo apontamento, pelas auditorias sorteadas e pela comparação com a produção histórica e com o mínimo técnico da Lista de Materiais.

## 3. Barganha sobre metas

O efeito catraca não precisa de dado falso; precisa de poder de retenção sobre a meta. Um conselho que pode recusar uma alteração e negociar seu preço detém, se produz um insumo crítico, poder sobre toda a cadeia. O modelo mantém o consentimento sobre o trabalho e retira dele o caráter de barganha, por quatro regras da lei de parâmetros:

1. **Prêmios tabelados.** O prêmio por alteração de intensidade ou de tempo de trabalho é fixado por tipo de alteração (hora extra, turno adicional, antecipação, intensificação), como os demais multiplicadores, e **não é negociado caso a caso**.
2. **Prazo de resposta.** O conselho tem T_a (referência: 48 h para choques; 10 dias para replanejamento ordinário) para aceitar ou recusar. Silêncio conta como recusa; a recusa devolve a demanda ao SACCI para redistribuição a outros nós.
3. **Redundância mínima de fornecedores.** O plano de médio prazo mantém, para cada insumo crítico, pelo menos r fornecedores (referência: r = 2) ou capacidade substituta autorizada, precisamente para que nenhum conselho seja indispensável.
4. **Metas por comparação, não por histórico.** A meta do período seguinte de um nó é derivada da comparação com nós semelhantes e do mínimo técnico da LM, não do desempenho passado do próprio nó. Isso remove o incentivo a produzir abaixo da capacidade para proteger a meta futura. Nos serviços gratuitos dos Mínimos (internação, consulta, aula), o que o plano pede ao nó é capacidade disponível com a equipe de uma tabela votada por nível de cuidado ou de ensino (o leito-dia, o consultório-turno, a turma por período letivo, cada um com a sua equipe), e é ela que tem custo em horas; a ocupação é confirmada pelo destinatário contra o seu direito, e só os totais sobem, de modo que uma confirmação em conluio infla a ocupação, e não as horas do prestador. Nós do mesmo nível são comparados pelos insumos por unidade de capacidade ocupada e pelos resultados, em totais por perfil dos atendidos, nunca por horas por pessoa atendida, e a comparação não reduz a equipe da tabela.

## 4. Regime especial de nós críticos

Para o **produtor único** — um porto, uma hidrelétrica, a única fábrica de um componente — não há redundância imediata nem par com que comparar, e o poder de retenção é máximo. O SACCI identifica esses nós por construção: são os **pontos de articulação do grafo produtivo**, cuja remoção desconecta cadeias. A lista é pública. Para eles:

- O conselho conserva a autonomia sobre a execução (sequenciamento, turnos, mix).
- O direito de recusar alterações é substituído por **arbitragem vinculante** da esfera afetada, em prazo fixo, com o prêmio limitado pela tabela.
- Os trabalhadores do nó recebem um **prêmio permanente de criticidade** (multiplicador tabelado).
- A comparação é feita contra o **mínimo técnico** da LM e contra referências de engenharia, com tolerância τ_u (parâmetro votado).
- O plano de médio prazo assume o compromisso de **construir redundância** e o nó sai do regime quando ela existir.
- O regime é de exceção: lista pública, prazo, revisão a cada plano, saída automática.

## 5. Incentivo ao trabalho e à unidade

- **Individual**: a renda é proporcional às horas e ao tipo de trabalho ([Tokens de Valor](tokens-valor.md)). A hora registrada não mede intensidade nem qualidade; o que responde ao esforço individual é a autogestão — o conselho tem a informação e o interesse para distribuir tarefas e reconhecer contribuições. O modelo aposta na pressão dos pares e na ausência de um patrão a quem enganar, não em vigilância do trabalhador.
- **Da unidade**: a remuneração uniforme torna as diferenças de produtividade entre unidades visíveis e imputáveis à organização do trabalho. Um nó com coeficientes piores que os comparáveis recebe do SACCI as práticas dos melhores (quadros técnicos por tecnologia, ver [Inovação e Entrada](Inovacao%20e%20Entrada.md)) e um prazo para convergir (T_cv, parâmetro votado); a reincidência leva à revisão do direito de uso, publicada por regra quando o prazo vence, como decisão por exceção ([Cooperativas](Cooperativas.md)).

Em obras com várias etapas, a prestação de contas separa a previsão, a decisão tomada com os dados disponíveis, a execução e a devolução dos meios. Um desvio da previsão atualiza o histórico. Uma omissão comprovada ou o descumprimento confirmado segue o procedimento de revisão do direito de uso. O [teste do operador único](prototipos/investimentos/results/painel.html#contas) calcula o custo de um atraso. As responsabilidades e o direito de contestação estão em [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md).

## 6. Indicadores de vigilância do sistema

O SACCI publica, por plano, os indicadores que diriam se a resposta a Kornai está falhando:

- Folga declarada agregada (capacidade declarada − produção) por setor, e sua tendência.
- Taxa de recusa de alterações por nó e por setor; tempo médio de resposta.
- Discrepâncias de partida dobrada por período (número e volume).
- Dispersão de coeficientes técnicos entre nós comparáveis.
- Número de nós em regime especial e prazo médio de permanência.
- Diferença entre a data prometida e a devolução confirmada de meios, entregas afetadas e custo de manter a obra.
- Previsões sem conferência, erro por classe de evento e decisões que se alteram ao excluir partes interessadas.
- Contestações abertas, auditorias realizadas e resultado.

Uma folga declarada que cresce apesar destas regras é o sinal de que elas são insuficientes ([Programa de Verificação](Programa%20de%20Verificacao.md)).
