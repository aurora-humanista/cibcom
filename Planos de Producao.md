# Planos de Produção

O plano de produção é o principal objeto de votação macroeconômica. Este documento especifica sua estrutura, seu cálculo, seus custos sociais, sua equação de fechamento e seu replanejamento.

## 1. Horizontes

| Horizonte | Conteúdo | Frequência de voto |
|---|---|---|
| Longo prazo (5–10 anos) | Direção estrutural: infraestrutura, energia, transição tecnológica, limites ecológicos de longo prazo, redundância de nós críticos | A cada ciclo, com revisão anual |
| Médio prazo (2–3 anos) | Investimento por setor, capacidade a instalar, formação de força de trabalho | Anual |
| Curto prazo (1 ano, referência) | Metas de produção por setor e produto, alocação de horas e insumos, renda básica, lei de parâmetros | Anual, com replanejamento contínuo pelo SACCI |

Os planos de horizonte menor são decompostos do de horizonte maior e devem ser consistentes com ele; uma inconsistência detectada pelo SACCI é publicada.

## 2. Estrutura do plano de curto prazo

O [CDT elabora a minuta](Elaboracao%20Democratica%20do%20Plano.md) a partir das necessidades e capacidades informadas. Antes de apresentar as opções completas à votação, publica as emendas das assembleias, o efeito de cada uma na rede e a resposta fundamentada. Cada opção especifica as metas e restrições a seguir.

- **Vetor de produção final** y: quantidades de cada bem e serviço destinadas ao consumo individual (Qⱼ), ao consumo coletivo gratuito (saúde, educação, cultura), ao investimento (ampliação e parcela da reposição de meios de produção ainda não incluída em A), à reserva e à exportação.
- **Restrições de mínimos**: níveis de atendimento mínimos por domínio dos [Mínimos Cibercomunistas](M%C3%ADnimos%20Cibercomunistas/introducao.md) (alimentação, moradia, saúde, educação, acesso digital, cultura, mobilidade), expressos em quantidades físicas e indicadores (por exemplo, kcal/pessoa/dia e prevalência de insegurança alimentar). Um plano que não os satisfaz é inválido; o CDT só pode submeter opções que os cumpram, e o SACCI verifica isso antes da publicação.
- **Restrições físicas**: tetos por período de emissões, uso de água, materiais críticos, uso do solo, por esfera.
- **Restrição de trabalho**: Σᵢ hᵢ ≤ horas socialmente disponíveis, com desagregação por qualificação e região.
- **Restrição de atenção**: número esperado de votações por cidadão por mês ≤ V_max.
- **Parâmetros distributivos**: d, B, FAA, multiplicadores, orçamento de experimentação (ver [Parâmetros](Parametros.md)).

## 3. Cálculo do plano

Dado o vetor de produção final y, o SACCI calcula ([Algoritmos](Algoritmos.md) §1–§3) a produção bruta necessária x pelo modelo de Leontief, x = (I − A)⁻¹ y, resolvido por métodos iterativos (Gauss–Seidel, Jacobi) que exploram a esparsidade de A, e as horas embutidas por unidade de cada bem, H = l (I − A)⁻¹, onde l é o vetor de horas diretas por unidade. Na parte divisível do plano, quando há escolha entre técnicas alternativas ou restrições físicas ativas, usa-se programação linear para minimizar as horas totais (ou outra função objetivo votada) sujeito a (I − A)x ≥ y e às restrições físicas. Os multiplicadores das restrições ativas (valores duais) são publicados: eles medem o efeito marginal de relaxar cada limite físico, nas unidades da função objetivo, e informam o CDT sobre onde a folga é mais valiosa.

A função objetivo é um **parâmetro votado**, publicado com o plano. Opções típicas: minimizar horas totais; minimizar horas ponderadas por penosidade; minimizar emissões sujeito a nível de atendimento; combinações com pesos.

As obras indivisíveis que disputam recursos são escolhidas em conjunto. O plano compara o custo dos serviços durante e depois das obras, os prazos, os usos alternativos dos meios e as opções de adiar, adaptar ou encerrar cada etapa. A previsão de carga futura pode orientar a decisão de hoje. A carga de amanhã só pode mudar a decisão depois de observada. A [regra de cálculo](Algoritmos.md#31-investimentos-em-várias-etapas) vale para o conjunto de opções com os mesmos compromissos de entrega.

## 4. Decomposição em ordens

O plano aprovado é decomposto pelo SACCI em **ordens de produção** para cada nó e **ordens de suprimento** para os nós a montante, com quantidade, especificação, janela de entrega, prioridade de atendimento e substitutos técnicos autorizados. As ordens são a operacionalização do plano votado; o SACCI não decide o plano, ele o despacha. A execução (sequenciamento, turnos, mix dentro das janelas) é do conselho da unidade ([SACCI](SACCI.md), seção 4).

## 5. Custos sociais

### 5.1 Custo de plano

Para cada bem de consumo j:

P*ⱼ = FAAⱼ · Hⱼ

onde Hⱼ são as horas embutidas (diretas + indiretas, via LM, incluindo a reposição dos meios de produção desgastados) e FAAⱼ é o Fator de Ajuste Ambiental.

### 5.2 Normalização do FAA

Os FAA são decididos democraticamente por classe de impacto e **normalizados** de modo que

Σⱼ FAAⱼ · Hⱼ · Qⱼ = Σⱼ Hⱼ · Qⱼ.

O FAA reordena custos relativos — bens de alto impacto ficam mais caros, bens de baixo impacto mais baratos — sem criar nem destruir poder de compra no agregado. A normalização é recomputada a cada replanejamento.

### 5.3 Custo de equilíbrio

O SACCI compara diariamente a procura estimada de cada bem com as entregas utilizáveis nos pontos de distribuição. Se o bem acaba, estima a procura pelo ritmo de retirada enquanto havia estoque. O plano previa 100 pães. Chegaram 70 e o último saiu na metade do expediente. Se a procura se distribui de modo uniforme, a estimativa para o dia é de 140 pães. Com ganho 0,2 e limite diário de 10%, o pedido em VT por pão sobe 10%. O consumo registrado continua em 70. Sem entrega ou sem tempo de observação, o custo fica como estava e o SACCI sinaliza a ruptura. O desvio entre entrega e encomenda continua registrado em separado ([Algoritmos](Algoritmos.md) §4).

A **revisão da cesta** compara mudanças de vários bens em conjunto. A razão Pⱼ/P*ⱼ continua disponível para diagnóstico. Um valor acima de um, por si só, não determina quanto produzir.

- Na janela de observação, o SACCI divide os VT cancelados pelas unidades efetivamente retiradas de cada bem. Aplica o FAA vigente na comparação, estima como o pedido muda com a quantidade e busca uma cesta que respeite os mínimos, as capacidades, as horas e todos os insumos disponíveis.
- O SACCI calcula até onde a troca traz vantagem estimada, executa a fração η desse avanço e refaz as técnicas, a normalização e o fechamento. Sem observação suficiente de um item, preserva a quantidade viável e investiga a causa. A fórmula, os prazos e o exemplo de dois usos do minério estão em [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md).

O sinal é usado para **replanejar**, nunca para remunerar a unidade produtiva. Os custos de equilíbrio existem apenas para bens e serviços de consumo individual. **Não há custos de troca nem preços entre unidades produtivas**: meios de produção e insumos são alocados *in natura* pelo plano.

## 6. Equação de fechamento

Os vales disponíveis para consumo no período devem igualar o valor-trabalho dos bens de consumo individual do plano:

**(1 − d) · Σᵢ mᵢ·hᵢ + B·N − ΔS = Σⱼ FAAⱼ · Hⱼ · Qⱼ**

- (1 − d) · Σᵢ mᵢ·hᵢ: renda do trabalho líquida da dedução social.
- B·N: renda social básica (ver [Tokens de Valor](tokens-valor.md)).
- ΔS: variação líquida da poupança finalista, projetada pelo SACCI a partir dos saldos e vencimentos registrados.
- Lado direito: com FAA normalizado, é simplesmente Σⱼ Hⱼ · Qⱼ.

A dedução social financia: reposição não embutida e ampliação dos meios de produção, fundo de reserva, administração, os bens e serviços gratuitos dos Mínimos Cibercomunistas (consumo coletivo, sem custo em VT), a renda social básica e o cuidado por titularidade. Os Mínimos são providos *in natura* e não passam pela equação de fechamento; a renda básica B cobre o consumo individual além deles. Consistência: d · Σᵢ mᵢ·hᵢ = horas destinadas a esses fundos, inclusive B·N.

**Graus de liberdade.** Dados mᵢ, B e Qⱼ votados, o SACCI **calcula d** e o publica com o plano. Alternativamente, a população vota d (a "taxa de acumulação social") e o SACCI ajusta Qⱼ ou B. O plano submetido a voto exibe as leituras alternativas; a lei de parâmetros diz qual variável é livre.

**Curto prazo.** Se Σⱼ Pⱼ·Qⱼ (custos de equilíbrio) diferir de Σⱼ P*ⱼ·Qⱼ (custos de plano) dentro do período, a diferença é absorvida pelo **fundo de reserva** e corrigida no replanejamento. A [análise de estabilidade](Replanejamento%20do%20Consumo.md#5-o-que-significa-estabilizar) examina o tempo de recuperação, as faltas e as trocas ainda vantajosas aos pedidos observados.

O fundo de reserva é uma fração das horas totais do plano do período (Σᵢ hᵢ) e entra em y como uma linha da produção final (§2), paga por d e mantida em espécie ([SACCI](SACCI.md) §5); entra no fechamento por d, entre as horas dos fundos comuns, sem termo próprio na equação. Os erros do fechamento (projeção de ΔS, diferença entre P e P*) aparecem como estoque de bens de consumo acima ou abaixo do plano: a parte da reserva mantida nesses bens cobre as retiradas acima do plano, e a recomposição entra no plano seguinte. A fração da reserva é votada com cada plano; cada versão publica ao lado dela a diferença medida nos planos anteriores entre os VT gastos e o custo de plano do que foi retirado, os saques de poupança acima do previsto (o erro de ΔS) e o que a reserva cobriu. Os 3–5% são uma referência inicial. É preciso testar sua suficiência levando em conta a composição material do fundo. Em dois experimentos de estoque com orçamento do [plan-br](prototipos/plan-br/RESULTS.md), a maior diferença anual em módulo, dividida pelo total de ocupações de 2015, chega a 0,0042 com uma faixa de estoque e a 0,0222 com tratamento por classe. Essa diferença contábil não mede o saque físico da reserva. O acompanhamento consta de [Afirmações a Verificar](Afirmacoes%20a%20Verificar.md) (#17 e #19).

## 7. Replanejamento contínuo

O SACCI ajusta a execução a cada choque ou mudança de disponibilidade ([SACCI](SACCI.md) §5). A revisão regular da cesta segue o calendário votado. Uma mudança operacional entre revisões preserva o último pedido de produção na medida em que ainda for viável.

- Alterações **dentro** das janelas e limites do plano são despachadas automaticamente.
- Alterações que exigem de um nó **mudança de intensidade ou tempo de trabalho** exigem aprovação do conselho do nó, com prêmio tabelado ([Verificação e Incentivos](Verificacao%20e%20Incentivos.md)).
- Alterações que mudam as **proporções setoriais** além de um limiar (parâmetro) são submetidas à esfera por decisão por exceção ([Democracia Direta Digital](Democracia%20Direta%20Digital.md), 7.2).
- Todos os replanejamentos, com suas causas, são públicos.

## 8. Publicação

Cada plano é publicado com: o vetor y e as restrições; a matriz A e o vetor l usados; as horas embutidas H; os FAA e sua normalização; d, B e a equação de fechamento com seus termos; a função objetivo; os valores duais das restrições ativas; a carga de atenção prevista; as simulações de cada opção votada; e os resultados das implementações independentes.

Qualquer nó, conselho ou grupo pode registrar previsões em faixas com suas probabilidades. Publicam-se a fonte, a data de corte, os interesses declarados, os critérios de combinação e a pontuação nos casos anteriores já conferidos. Uma previsão sobre o caminho executado pode ser confrontada com os registros. O que outra obra teria poupado continua sendo uma estimativa.

Cada investimento tem datas de revisão e uma unidade responsável. A cada período, o SACCI atualiza as previsões e compara as combinações que ainda cabem nos recursos disponíveis. Guarda as opções, a recomendação e os fundamentos da decisão na data em que foi tomada. Depois publica as entregas, as divergências e a devolução dos meios. A independência das previsões, os casos de contestação e a revisão do direito de uso seguem [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md).

Na execução, a [Contabilidade Social Geral](Contabilidade%20Social%20Geral.md) liga cada versão às quantidades aceitas, às horas apuradas e às entregas no prazo. Publicam-se a cobertura, as pendências e a versão das horas usadas para avaliar os insumos. A minuta seguinte identifica quais resultados observados tomou como referência e quais premissas alterou.
