# Afirmações a Verificar

O catálogo reúne afirmações do Cibcom que podem ser testadas. Entre elas estão a compatibilidade das contas, o tempo de convergência dos algoritmos e o comportamento das regras de votação. A numeração das linhas remete à documentação consultada em 27 de novembro de 2026. Quando a regra mudou, a análise distingue a formulação examinada da especificação atual.

Cada problema encontrado traz um grau de evidência. **Textual**: duas passagens discordam como estão escritas. **Derivada**: o problema só aparece quando se trabalha a regra; as hipóteses usadas fazem parte do achado. **Ambígua**: existe uma leitura sob a qual as duas passagens concordam. Os lugares são citados como `Arquivo.md:linha`. Os critérios de refutação são numerados pela ordem da tabela de [Programa de Verificação](Programa%20de%20Verificacao.md) §4.

O protótipo [labval-gpu](prototipos/labval-gpu/README.md) já levou o cálculo de [Algoritmos](Algoritmos.md) §1–§2 à escala de milhões de setores. Por isso as afirmações de escala de `SACCI.md:45` e `SACCI-Core.md:80` não são repetidas aqui. As partes de §1–§2 que ele não cobre estão em #01 e #02. O protótipo [closure-br](prototipos/closure-br/README.md) calculou o fechamento com os dados do IBGE de 2015 (itens #10–#13; resultados em [RESULTS](prototipos/closure-br/RESULTS.md)). O protótipo [equilibrium-cost](prototipos/equilibrium-cost/README.md) simulou a regra do custo de equilíbrio com ruptura de estoque, um bem por vez e com demanda sintética (itens #17, #18 e #30; resultados em [RESULTS](prototipos/equilibrium-cost/RESULTS.md)). O [convergence-br](prototipos/convergence-br/GUIA.md) testa a interação entre a loja e a produção de 69 bens sob limites de trabalho, materiais e capacidade.

## Questões centrais

### Fechamento, procura, votação e reprodutibilidade

**a) Fechamento.** A dedução d paga B·N. Com cerca de 2 cidadãos por pessoa ocupada e renda mediana próxima da média, d ≈ 2b + f na leitura bruta de B (fração da renda mediana bruta) e d = (2b + f)/(1 + 2b) na líquida, com f a parte das horas que vai para os demais fundos. O protótipo [closure-br](prototipos/closure-br/RESULTS.md) fez a conta com os dados do IBGE de 2015: f = 0,406 (com reserva de 4%) e 2,235 residentes por pessoa ocupada. Na leitura bruta, d = 1,076 já com b = 0,3, o que viola 0 ≤ d < 1 (`Algoritmos.md:84`). Na líquida, d = 0,644 com b = 0,3 e 0,719 com b = 0,5. Mesmo somando todas as hipóteses que reduzem d, d líquido fica em 0,518 com b = 0,3: com o emprego de 2015, as faixas d = 0,35–0,50 e b = 0,3–0,5 do Parametros.md não convivem. Elas só convivem com muito mais gente ocupada e hipóteses favoráveis ao mesmo tempo: com 1,8 residente por pessoa ocupada (cerca de 55% da população trabalhando, contra 45% em 2015), d líquido cai a 0,471 com b = 0,3; com b = 0,5 fica acima de 0,50 em todos os cenários. A compatibilidade das faixas depende do emprego e das hipóteses sobre os fundos. Um d alto não é a carga líquida. B volta a todos, trabalhadores incluídos, e a carga líquida média é o próprio f. A do trabalhador mediano é d − b na leitura bruta e d − b(1 − d) na líquida. Há mais dois problemas. O ΔS de [Algoritmos](Algoritmos.md) §5 conta a poupança vencida como gasta, e d sai alto demais; com d fixo, Q é superplanejado. E os VT do prêmio ao inovador (`Inovacao e Entrada.md:61`) e os de pré-compromisso (`Inovacao e Entrada.md:27–28`) não têm termo na equação. Ver #10–#13.

**b) Procura e ruptura de estoque.** Se todo o pão acaba ao meio-dia, as retiradas deixam de informar a procura da tarde. O [ajuste da loja](Replanejamento%20do%20Consumo.md) extrapola a partir do tempo com estoque. É preciso medir o erro quando há horários de pico, desistências e substituições. O [equilibrium-cost](prototipos/equilibrium-cost/RESULTS.md) testa quanto a estimativa informa sobre a falta de um bem e quando disparam os alarmes. O [convergence-br](prototipos/convergence-br/GUIA.md) mede o ajuste da cesta sob prazos e elasticidades diferentes. Ver #17, #18 e #30.

**c) Regras de votação.** A cláusula a' valida a opção que todos põem em segundo lugar, justamente a que [Quórum Mínimo](Quorum%20Minimo.md) diz bloquear (#37). A regra usada após 2R rodadas se chama "Copeland ponderado", mas pela fórmula é Borda, manipulável por clones (#39). No sorteio ponderado, cada extração é proporcional, mas a chance de ser financiado não é (#45). A semente pública pode ser enviesada por quem testa muitas contribuições (grinding) ou pelo último a revelar (#46).

**d) Reprodutibilidade entre implementações.** A tolerância de 0,1% não serve para LPs degeneradas (vários vértices ótimos e vários duais), para apurações (que exigem igualdade exata) nem para Gauss–Seidel em GPU com reduções paralelas. Ver #54.

### Incentivos, privacidade e escala

- **A resposta a Kornai**: metas por comparação, teste de MAD, verificação de capacidade, e o indicador de folga declarada. Esse indicador cai justamente quando um nó subdeclara capacidade; por isso o critério de refutação 3 não enxerga a estratégia que pretende pegar. Ver #26–#28 e #33–#35.
- **Privacidade**: as três chaves e o teto de poupança baseado na renda; a prova de soma não impede trabalhadores fantasmas. Ver #48–#51.
- **A LP de [Algoritmos](Algoritmos.md) §3 em escala**, incluindo o erro formal de escrever (I − A)x ≥ y com várias colunas por bem. Ver #01 e #03.

### Evidência disponível e limites dos testes

- O [closure-br](prototipos/closure-br/RESULTS.md) verifica o fechamento com dados do IBGE. Falta a sensibilidade às horas por setor da PNAD, porque o protótipo conta ocupações, e d sai um pouco subestimado se os setores de jornada curta abastecem sobretudo o consumo das famílias.
- O [equilibrium-cost](prototipos/equilibrium-cost/RESULTS.md) simula o custo de equilíbrio com ruptura de estoque, um bem por vez e com demanda sintética. O [plan-br](prototipos/plan-br/RESULTS.md) junta vários bens ao fechamento (#10–#13) sobre a matriz do IBGE. O [convergence-br](prototipos/convergence-br/results/summary.md) inclui substituição simulada entre bens e testa a revisão conjunta da cesta. Falta medir as substituições e elasticidades observadas e calibrar os choques com dados de cadeias reais.
- A análise das regras de votação identifica casos que exigem testes de propriedade, entre eles as condições de adesão (#37) e a inclusão de alternativas semelhantes na cédula (#39).

## Contradições entre documentos

Pontos verificáveis em que dois documentos, ou duas partes do mesmo documento, discordam. O número entre parênteses remete ao catálogo.

### Textuais

1. «Custo de equilíbrio» designa o pedido em VT na loja ([Algoritmos](Algoritmos.md) §4). O nome pode sugerir que o ajuste já alcançou um equilíbrio. A estabilidade é uma hipótese que o [programa de verificação](Programa%20de%20Verificacao.md) testa com dados da loja e da produção. (#17)
2. A identidade dos fundos é "=" em `Planos de Producao.md:76` e `Cooperativas.md:89`, e "≥" em `Algoritmos.md:84`. (#13)
3. O exemplo de `Quorum Minimo.md:15` (a opção que "todos a colocam em segundo" é bloqueada) contradiz a cláusula a' = 0,5 das duas primeiras preferências, em `Quorum Minimo.md:11` e `Parametros.md:43`. (#37)
4. `tokens-valor.md:72` afirma que o fechamento garante que a soma emitida iguala o custo social do consumo individual. Nenhum termo da equação (`Planos de Producao.md:69`, `Cooperativas.md:82`, `Glossario.md:57`, `Algoritmos.md:82`) cobre os VT do prêmio ao inovador (`Inovacao e Entrada.md:61`) nem os VT destruídos por pré-compromisso, na entrega de bens fora de Q (`Inovacao e Entrada.md:27–28`). Suplementos, cuidado e devoluções têm leitura conciliadora. (#10)
5. O nome "Copeland ponderado" (`Quorum Minimo.md:23`) não corresponde à fórmula de `Algoritmos.md:99`, que equivale a Borda. (#39)
6. As listas do que d financia diferem. `Planos de Producao.md:76` inclui "reposição não embutida"; `Algoritmos.md:84` diz "investimento líquido"; `Cooperativas.md:64` omite o cuidado (inclui B como "sustento de quem não pode trabalhar", ver `Cooperativas.md:85`); `Cooperativas.md:89` acrescenta cuidado e Mínimos. Nenhuma lista o orçamento de experimentação E, o tempo protegido, a remuneração dos minipúblicos, o prêmio ao inovador ou as auditorias.
7. `Algoritmos.md:51` admite várias colunas por bem, e então a desigualdade (I − A)x ≥ y de `Algoritmos.md:45` precisa de uma matriz de produtos no lugar de I. Em §1–§2, A é quadrada porque `SACCI-Core.md:26` agrega os coeficientes por item (média ponderada pela produção); o mesmo símbolo A serve às duas matrizes. (#01, #03)
8. Conflitos de símbolos, que importam porque equipes independentes leem a mesma especificação:
   - ρ designa o raio espectral (`Algoritmos.md:9`). A razão P/P* é um indicador de custos ([Algoritmos](Algoritmos.md) §4).
   - E: eleitorado (`Algoritmos.md:90`, `Quorum Minimo.md:7`) e orçamento de experimentação (`Parametros.md:72`).
   - O limiar de esfera ε (`Parametros.md:52`) e as tolerâncias numéricas ε_x e ε_H (`Parametros.md:67`) têm usos distintos.
   - m: multiplicador de renda, períodos m (`Parametros.md:73`) e vetor de níveis mínimos (`Algoritmos.md:48`).
   - r: redundância (`Parametros.md:35`) e vetor de limites (`Algoritmos.md:46`).
   - n: número de bens e número de períodos.
   - h: horas por trabalhador e vetor de horas disponíveis.
   - k: implementações e opções de voto.

### Derivadas

9. b = 0,3–0,5 contra d = 0,35–0,50 (`Parametros.md:9–10`). Com os dados do IBGE de 2015 ([closure-br](prototipos/closure-br/RESULTS.md)): com o emprego de 2015, d = 1,076–1,523 na leitura bruta de B e 0,644–0,719 na líquida; com todas as hipóteses favoráveis juntas, d líquido ainda é 0,518–0,610. Com emprego bem maior e hipóteses favoráveis, d líquido chega a 0,436–0,471 com b = 0,3, mas não com b = 0,5. (#12)
10. O ΔS de `Algoritmos.md:86` contra `Cooperativas.md:93–94`. A fórmula trata a poupança vencida como gasta: a emissão fica curta, d sai alto demais, o gasto fica abaixo do planejado pelo montante vencido, e o estoque que sobra não é sinal de preferência. (#11)
11. Um ponto que ficou sem estoque o dia inteiro carece de observação para o ajuste de P. O diagnóstico que depende de P atingir um limite pode deixar passar a interrupção ([Algoritmos](Algoritmos.md) §4 e §9). A loja precisa comunicar a falha diretamente. (#18)
12. O indicador de folga declarada (`Verificacao e Incentivos.md:57`, `:64`; `Programa de Verificacao.md:36`) contra a subdeclaração de capacidade. (#35)
13. A emissão central "a cada cidadão" (`tokens-valor.md:11`) contra um centro que só recebe totais (`Governanca e Privacidade.md:41`). O teto de poupança baseado na renda (`tokens-valor.md:45`) diante de chaves não vinculáveis (`Governanca e Privacidade.md:56`) é uma lacuna, não um choque fechado: o dispositivo vê os VT que chegam, mas falta dizer qual renda é a base e como verificar o teto sem ligar as chaves. (#49)
14. A recomputabilidade a partir de dados públicos (`SACCI-Core.md:81`) contra Σmᵢhᵢ privada (`NodeClient.md:58–62`, `:71`). (#55)
15. A privacidade de `SACCI.md:32` diante das horas totais públicas por nó (`Governanca e Privacidade.md:35`). Num nó de um trabalhador, o total revela a todos as horas da pessoa; num de dois, cada um vê as horas do outro. Isso frustra a intenção de `SACCI.md:32`, embora o número continue sendo um "total". (#51)
16. VT ponderados por prêmios contra horas não ponderadas na identidade dos fundos. A forma "=" (`Planos de Producao.md:76`, `Cooperativas.md:89`) exige Σ(mᵢ − 1)hᵢ = ΔS; a forma "≥" (`Algoritmos.md:84`) vale quando Σ(mᵢ − 1)hᵢ ≥ ΔS. (#13)

### Ambíguas

17. Os Mínimos "não passam pela equação de fechamento" (`Planos de Producao.md:76`, `Cooperativas.md:85`), mas `Distribuicao.md:39` cobra a P_j as retiradas acima do direito. Concordam se essas unidades extras forem consumo individual planejado em Q. (#10)
18. O orçamento de experimentação E é uma fração fixa de 3–10% (`Inovacao e Entrada.md:9`, `Parametros.md:72`) e é "a folga que o SACCI já conhece" (`Inovacao e Entrada.md:10`). Lido como "fração votada tirada da folga conhecida", só há choque quando a folga conhecida é menor que a fração. (#23)
19. "probabilidade proporcional" (`Inovacao e Entrada.md:55`) e a extração sequencial sem reposição de `Algoritmos.md:107` (ambígua e derivada). Cada extração é proporcional a wᵢ, como diz o texto; a chance de ser financiado não é. (#45)
20. Choques absorvidos "em poucos instantes" (`SACCI.md:66`) e T_a = 48 h com silêncio contando como recusa (`Verificacao e Incentivos.md:33`). Concordam se "poucos instantes" se refere à recomputação: o passo 3 age sem consentimento (`SACCI.md:70`), e só o silêncio custa um T_a inteiro. (#21)
21. Na [apuração](VoteSystem.md#44-recall-e-dissolução), `Series` identifica a primeira ou a segunda série e `Round` varia de 1 a R dentro de cada uma. Verificar o reinício após a primeira dissolução e a escolha provisória depois de 2R rodadas sem decisão. Uma revisão de emendas não reinicia o contador. (#40)
22. Delegação: `Algoritmos.md:101` ("cada voto delegado … é substituído pelo voto do delegado") e `VoteSystem.md:62` ("cada voto não emitido pelo delegante … é substituído"). (#43)
23. Veto: `Inovacao e Entrada.md:22` ("submetido a voto por decisão por exceção") e `VoteSystem.md:70` (`DefaultDecision` invertida: "o veto só se sustenta se votado"). Concordam se a forma invertida é a pretendida, mas não fica claro quem dispara a votação.
24. Comparação por hashes (`SACCI-Core.md:76`, `:81`) e tolerância numérica de 0,1% (`Parametros.md:59`). (#54)
25. Ordem de iteração fixada (`SACCI-Core.md:82`) e execução em [GPU](prototipos/labval-gpu/RESULTS.md). Gauss–Seidel em GPU exige reordenar, e reduções paralelas mudam a ordem das somas. (#54)
26. O calendário de [VoteSystem](VoteSystem.md) §4.1 prevê a repetição dos passos 1–5 a cada rodada. Com os prazos de referência de [Quórum Mínimo](Quorum%20Minimo.md), são 20–25 dias por rodada e 60–75 dias por três rodadas, além do tempo de revisão da minuta, eventuais retificações e recomposição por sorteio. (#40)
27. Alcance de V_max: "por cidadão por mês na esfera" (`Algoritmos.md:126`) e "por cidadão por mês" (`Glossario.md:29`, `Parametros.md:50`). (#44)
28. "limite superior" de P (`Algoritmos.md:118`) e "teto de variação" (`tokens-valor.md:64`). O protótipo [equilibrium-cost](prototipos/equilibrium-cost/RESULTS.md) testou as duas leituras. (#18)
29. A conversão em poupança finalista dos saldos monetários acima do teto (`Comercio Exterior.md:21`) e o teto s_max (`tokens-valor.md:45`). Pode ser uma exceção de transição.
30. Os coeficientes que alimentam A. `SACCI-Core.md:26` tem os campos `Declared` e `Observed`, e os dois entram ("derivada das Listas de Materiais e atualizada pelos coeficientes observados", `SACCI.md:38`; também `Glossario.md:35`, `SACCI-Core.md:72`). Falta a regra que os combina. (#24)

## Catálogo

### Bancadas comuns

As bancadas abaixo descrevem os métodos propostos para cada grupo de hipóteses. Os resultados já disponíveis têm links para os experimentos correspondentes.

- **BT1. Leontief e LP.** Estende o gerador do labval-gpu com técnicas alternativas, regiões e células, e usa HiGHS, PDLP e Clp. Usada por #01–#06, #09 e #24.
- **BT2. Modelo estoque-fluxo dos vales e calculadora de fechamento**, alimentada pela MIP 2015 do IBGE e pela PNAD. Todo canal de emissão e destruição de VT é explícito. Usada por #08 e #10–#16.
- **BT3. Simulação do consumo**. Demanda com elasticidades, ruptura, estoques, defasagens de produção, ajuste da loja e revisão conjunta da cesta. Medir o atendimento durante o choque e a estabilidade após o choque. Usada por #17–#20, #22, #23, #25 e #30.
- **BT4. Economia de nós baseada em agentes**: capacidade verdadeira privada; estratégias de reporte (honesta, subdeclaração de capacidade, superdeclaração de insumos, pares em conluio, recusa estratégica); auditorias; `ChangeRequest`s com T_a; confirmações de serviço. Usada por #21, #26–#29 e #32–#36.
- **BT5. Biblioteca de apuração e simulação de população e pauta**: cédulas ordenadas, Condorcet com quórum e adesão, a regra usada após 2R rodadas, delegação, decisão por exceção, custos de atenção, e um modelo do CDT revisando suas opções. Usada por #06 e #37–#47.
- **BT6. Protótipos criptográficos e simulação de ataques.** Usada por #46 e #48–#53.
- **BT7. Duas ou três implementações pequenas e independentes, mais um comparador.** Usada por #54–#56.

Cada entrada identifica a afirmação e a fonte, os valores de referência, as consequências para o modelo, o teste proposto e o grau de evidência. “Lacuna” indica uma definição ausente. “Nenhum” indica que a leitura não revelou um problema. Mesmo nesse caso, a hipótese admite teste.

### Escala computacional

**#02. Parada do Gauss–Seidel.** `Algoritmos.md:20`, `:22`. Gauss–Seidel com parada por incremento relativo abaixo de ε_x converge em menos de 50 iterações, e a regra de parada dá precisão suficiente.
- Números de referência em `Parametros.md:67` e `Algoritmos.md:22`. As tolerâncias ε_x e ε_H valem 10⁻⁶. Para Gauss–Seidel, a estimativa típica é de menos de 50 iterações.
- O que depende disso: a tolerância de 0,1% entre implementações (#54) e [SACCI-Core](SACCI-Core.md) §5. Se falhar, as implementações divergem ou param longe da solução.
- Teste (BT1): tabelas reais (MIP do IBGE; EXIOBASE, ~9,8 mil setores, com os coeficientes de depreciação que `Algoritmos.md:37` prescreve) e A sintéticas com ρ entre 0,9 e 0,99. Registrar as iterações e o resíduo verdadeiro ‖(I − A)x − y‖ contra a regra de incremento.
- Um incremento pequeno pode coexistir com erro apreciável perto do limite de produtividade. Para o cálculo de H por iteração simultânea (`Algoritmos.md:30–35`), comparar duas iterações distintas, incluir um bem de custo zero e medir o resíduo H − l − HA. Conferir também Hy = lx em redes fechadas e o erro em relação a uma solução de referência. O raio espectral por si só não fornece um limite geral para o erro relativo de cada componente.

**#03. LP em escala.** `Algoritmos.md:41–53`, `SACCI-Core.md:70`, `:80`. A LP sobre milhões de bens, com duais, resolve dentro de um ciclo horário a diário, e uma vez por opção de voto em cada implementação. Ela tem técnicas alternativas, linhas de trabalho por região (L x ≤ h), limites físicos por esfera (R x ≤ r) e níveis mínimos (M x ≥ m).
- Números: a escala ("milhões de itens, centenas de milhares de nós") e o ciclo; não há meta de tempo para a LP.
- O que depende disso: escolha de técnica e duais publicados ([Planos de Produção](Planos%20de%20Producao.md) §3); substitutos após choques ([SACCI](SACCI.md) §5); uma simulação por opção, em todas as implementações (`Democracia Direta Digital.md:62`, `SACCI-Core.md:61`); os testes de [Inovação e Entrada](Inovacao%20e%20Entrada.md) §2; a explicação das ordens (#04). Se falhar, o plano recua para Leontief com técnica fixa, e perdem-se duais e explicações.
- Teste (BT1): LPs com 1–3 técnicas por bem, linhas de trabalho regionais, centenas de linhas de limite físico e linhas de Mínimos. Resolver com HiGHS (simplex e pontos interiores) e com PDLP (que roda em GPU), para n de 10⁴ a 10⁷. Medir tempo, memória e qualidade dos duais.
- Problema (textual, formal): `Algoritmos.md:51` admite várias colunas por bem, e então (I − A)x ≥ y (`Algoritmos.md:45`) precisa de uma matriz de produtos no lugar de I. Derivada: ótimos e duais muitas vezes não são únicos (ver #54).

**#21. Choques em poucos instantes.** `SACCI.md:66`. Alterações drásticas de oferta ou demanda "são absorvidas por recomputação em poucos instantes".
- Números: T_a = 48 h para choques (`Verificacao e Incentivos.md:33`, `Parametros.md:61`).
- O que depende disso: [SACCI](SACCI.md) §5; "Resposta a choques" em [Cooperativas](Cooperativas.md); o "tempo até novo plano" (`SACCI-Core.md:94`); o teste de remoção de um nó do [Programa de Verificação](Programa%20de%20Verificacao.md) §1, item 4.
- Teste (BT4): simulação por eventos discretos do incêndio na fábrica de borracha. Remove-se um nó; a recomputação leva segundos; depois saem `ChangeRequest`s, em série e em paralelo, cada um com prazo de 48 h e uma probabilidade de recusa ou silêncio. Medir o tempo até cobrir o déficit contra os dias de estoque a jusante, e a demanda não atendida.
- Problema (ambígua): a recomputação é imediata, mas o consentimento corre em passos de T_a. "Em poucos instantes" pode referir-se só à recomputação, e o passo 3 age sem consentimento de ninguém (`SACCI.md:70`). Só o silêncio custa um T_a inteiro; a recusa explícita devolve a demanda na hora (`Verificacao e Incentivos.md:33`). Os plurais de `SACCI.md:71` e `:75` indicam ofertas em paralelo.

### Incentivos

**#26. Metas por comparação.** `Verificacao e Incentivos.md:35` (também `Glossario.md:83`). Derivar a meta seguinte da comparação com nós semelhantes e do mínimo técnico da LM, e não do histórico do próprio nó, "remove o incentivo a produzir abaixo da capacidade para proteger a meta futura".
- Números: nenhum; não há fórmula para a meta por comparação.
- O que depende disso: o núcleo da resposta a Kornai (`Verificacao e Incentivos.md:3–5`); [Programa de Verificação](Programa%20de%20Verificacao.md) §2 e o critério de refutação 3 (`Programa de Verificacao.md:36`); o simulador do NodeClient. Se falhar, cai o principal argumento do desenho contra a escassez.
- Teste (BT4): agentes em competição por comparação (yardstick). Variar o número de pares (3–50), a heterogeneidade técnica, a possibilidade de comunicação ou conluio entre pares e a probabilidade de auditoria. Medir a folga oculta (capacidade verdadeira menos produção) ao longo do tempo.
- Problema (derivada): esquemas de comparação falham, como se sabe, com conluio entre pares e com poucos pares, e a comparação por MAD exige pelo menos 3 nós (`Algoritmos.md:116`).

**#27. Barganha sobre alterações.** `Verificacao e Incentivos.md:30–34`. Prêmios tabelados, um prazo em que silêncio é recusa e r ≥ 2 fornecedores por insumo crítico retiram dos conselhos o poder de barganha.
- Números: prêmios de 1,25–1,5 (`Parametros.md:13`); T_a de 48 h ou 10 dias; r = 2.
- O que depende disso: o princípio de consentimento de [SACCI](SACCI.md) §1; [SACCI](SACCI.md) §5; [Planos de Produção](Planos%20de%20Producao.md) §7. Se falhar, conselhos de insumos críticos retêm cadeias inteiras.
- Teste (BT4): conselhos com preferência por tempo livre, em jogos repetidos; com r = 2, testar a recusa conjunta tácita. Medir a demanda não atendida, as taxas de recusa e o prêmio implícito que seria preciso para obter o aceite.
- Problema (derivada): com prêmios fixos, recusar não custa ao conselho nada além do prêmio que deixa de receber. As taxas de recusa são publicadas (`Verificacao e Incentivos.md:58`), mas nada decorre delas, e não há penalidade para um duopólio que recusa em conjunto.

**#28. Custo da auditoria.** `Verificacao e Incentivos.md:23`. Auditorias físicas abertas a jusante, com o custo "imputado a quem estiver errado", inibem a folga do fornecedor.
- Números: nenhum.
- O que depende disso: é o principal controle sobre capacidade e horas, que não têm contraparte na partida dobrada (`Verificacao e Incentivos.md:17`, `:26`).
- Teste (BT4): jogo de inspeção. Achar a folga de equilíbrio em função da probabilidade de auditoria, do custo da auditoria e da penalidade.
- **Custo e abertura de auditoria.** A dedução cobre as horas de administração da auditoria (`Verificacao e Incentivos.md:23`). Nenhuma das partes paga pela verificação. O registro falso conta para o limiar de reincidência do nó auditado. O sorteio de uma fração a_s dos nós por período estabelece uma probabilidade mínima de auditoria no jogo de inspeção. A fração e o limiar dependem de votação. Para abrir a auditoria a pedido de um nó, os registros precisam mostrar falta de entrega confirmada nas duas pontas, ordem limitada pela capacidade declarada do fornecedor ou desvio acima do limiar de comparação. Denúncias e apontamentos de meios parados seguem o procedimento de `Verificacao e Incentivos.md:24`.

**#29. Prêmio ao inovador.** `Inovacao e Entrada.md:61`. Um prêmio único em VT, proporcional às horas sociais economizadas que o SACCI mede pela queda dos coeficientes técnicos, recompensa inovação real sem ser manipulado.
- Números: 10%; teto de 2 × a renda anual mediana (`Parametros.md:78`).
- O que depende disso: [Inovação e Entrada](Inovacao%20e%20Entrada.md) §8. Os VT do prêmio também não têm termo na equação de fechamento (#10).
- Teste (BT4 com #33): um nó infla seus coeficientes até pouco abaixo de k_c·MAD e depois "inova" de volta. À parte, coeficientes ruidosos com inovações simultâneas. Medir os prêmios manipulados e espúrios contra os genuínos.
- **Atribuição da economia.** O prêmio é pago uma vez no fim de uma janela de J períodos contados da entrada da técnica na matriz (`Inovacao e Entrada.md:61`). A referência é a média dos coeficientes dos nós antes da mudança, ponderada pela produção (`SACCI-Core.md:26`). Um nó que infla seu coeficiente altera a média na proporção de sua participação. O tratamento dos coeficientes declarados e observados afeta essa referência (#24). Para um produtor único, vale o coeficiente anterior ao registro da proposta, limitado ao mínimo técnico da LM mais a tolerância τ_u. Para duas técnicas com janelas sobrepostas, a economia da primeira vai da referência até a média dos nós que usam só ela. A segunda recebe a diferença entre essa média e os coeficientes observados no nó. Se nenhum nó usar apenas a primeira, a divisão segue a economia de cada uma na tiragem-piloto. J e τ_u são votados e não têm valor de referência. Quem aponta um meio parado também pode receber o prêmio pelas horas poupadas em J, com confirmação da auditoria quando houver. Quem trabalha no nó ou nos fornecedores fica excluído desse prêmio.

**#30. Mercado informal.** `tokens-valor.md:18`, `:64`. Vales intransferíveis e com prazo impedem que a troca informal se acumule como capital ("Não se formam fortunas em VT"), e o custo de equilíbrio "elimina a principal fonte de arbitragem".
- Números: nenhum; `Programa de Verificacao.md:39` diz só "fração relevante".
- O que depende disso: [Tokens de Valor](tokens-valor.md) §1 e §7; o critério de refutação 6; [Programa de Verificação](Programa%20de%20Verificacao.md) §3.
- Teste (BT3 com agentes): famílias com preferências heterogêneas, bens duráveis, ruptura de estoque e escambo, deixando surgir um dinheiro-mercadoria. Medir a fração da troca informal e a concentração de riqueza guardada em bens.
- O monitor de `tokens-valor.md:64` depende de observar a procura. Quando faltam entregas ou tempo com estoque, a loja mantém P e sinaliza a interrupção. Essa situação pode escapar a um alarme baseado na alta do custo (#18).
- O [equilibrium-cost](prototipos/equilibrium-cost/RESULTS.md) distingue a falta de entrega de um plano insuficiente. Um alarme por rupturas persistentes apesar de entregas em dia pode orientar a investigação. Os testes não observam revenda nem medem a participação das trocas informais.

**#36. Confirmação de serviços.** `Verificacao e Incentivos.md:13`. A confirmação de quem recebe impede serviços falsos: "Uma consulta ou um conserto só existem para o SACCI quando quem recebeu registrou".
- Números: nenhum.
- O que depende disso: [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §1; os serviços de [Distribuição](Distribuicao.md) §7.
- Teste (BT4): pares prestador–destinatário em conluio, para serviços com custo em VT e para serviços gratuitos dos Mínimos.
- **Risco de conluio.** A confirmação de um serviço gratuito dos Mínimos não custa vales a quem o recebe (`tokens-valor.md:37`, `Distribuicao.md:10`). Se a remuneração dependesse do número de confirmações, o conluio poderia inflar as horas. A regra de [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) usa uma tabela de equipe por nível de cuidado ou por unidade de capacidade, como consultório por turno ou turma por período letivo. Confirmações falsas ainda podem inflar a ocupação, que afeta a comparação de insumos por leito-dia e de resultados. O teste de conluio também se aplica aos serviços pagos em VT.

### Detecção e estatística

**#01. Raio espectral como alarme.** `Algoritmos.md:9` (semanal, `SACCI-Core.md:72`). O raio espectral da matriz inteira pode ser calculado a cada atualização e usado como sinal: "ρ(A) ≥ 1 … é publicado como anomalia estrutural".
- Números: cadência semanal; limiar 1.
- O que depende disso: a garantia de convergência de `Algoritmos.md:22`, o componente Matriz de [SACCI-Core](SACCI-Core.md), e todo H e x. Se falhar, a convergência de Gauss–Seidel e Jacobi fica sem verificação, ou o sinal dispara por ruído.
- Teste (BT1): Arnoldi ou iteração de potência na escala de 10⁷, com tempo medido (o labval-gpu não faz isso). Taxa de falsos ρ ≥ 1 quando A é montada a partir de coeficientes observados ruidosos, nó a nó.
- Problema (textual, formal): `SACCI-Core.md:26` agrega A por item (média ponderada pela produção), então A é quadrada em §1–§2 e P* usa a mistura de técnicas ponderada pela produção. Mas `Algoritmos.md:45` escreve (I − A)x ≥ y com A retangular (várias colunas por bem, `Algoritmos.md:51`), o que pede uma matriz de produtos no lugar de I, e o mesmo símbolo A serve às duas matrizes. Os documentos não dizem se os pesos são a produção observada ou a planejada pela LP.

**#05. Testes automáticos de entrada.** `Inovacao e Entrada.md:15–22`. Quatro testes automáticos admitem propostas experimentais sem gatekeeper. O teste 3 diz "Nenhum insumo é retirado de uma cadeia cujo nível de atendimento está abaixo da meta"; "Se passa, o direito de uso é emitido automaticamente".
- Números: nenhum para os testes; T_v = 15 dias.
- O que depende disso: o núcleo "verificação em vez de autorização" de [Inovação e Entrada](Inovacao%20e%20Entrada.md) §2; o portão 2 (`Inovacao e Entrada.md:40`); [VoteSystem](VoteSystem.md) §4.5. Se o teste 3 sempre falhar (ligações indiretas) ou sempre passar (só ligações diretas), a esteira bloqueia tudo ou não verifica nada.
- Teste (BT1): rede derivada de insumo-produto, com faltas estocásticas e propostas sintéticas. Comparar as taxas de aprovação lendo "cadeia" como fornecedores diretos e como todo o montante (Leontief).
- Problema (ambígua): "cadeia" não é definida.

**#07. Nós críticos por articulação.** `Algoritmos.md:111`; `Verificacao e Incentivos.md:39` ("O SACCI identifica esses nós por construção"). Pontos de articulação filtrados pela ausência de substitutos identificam os produtores únicos com poder de retenção.
- Números: r = 2 (`Parametros.md:35`); prêmio de criticidade de 1,2 (`Parametros.md:12`).
- O que depende disso: o regime de [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §4 (arbitragem no lugar do direito de recusa); o prêmio de [Tokens de Valor](tokens-valor.md) §2; `Node.Critical` em [SACCI-Core](SACCI-Core.md); `Planos de Producao.md:9`. Falsos positivos dão prêmio e arbitragem aos nós errados; falsos negativos deixam a retenção sem regra.
- Teste (BT1): redes de suprimento sintéticas e calibradas. Precisão e revocação do conjunto de pontos de articulação contra a verdade "único fornecedor de um insumo", item a item, e contra uma árvore de dominadores no grafo dirigido.
- Problema (derivada): ser ponto de articulação não é necessário para o poder de retenção (um porto único num grafo denso pode não ser) nem suficiente, já que `Verificacao e Incentivos.md:39` identifica nós críticos só pelo teste de articulação. Um nó é ponto de articulação sempre que tem um fornecedor cuja única ligação no grafo é com ele, quaisquer que sejam os substitutos do próprio nó. Além disso, r = 2 é definido por insumo crítico (`Verificacao e Incentivos.md:34`), mas o regime se aplica por ponto de articulação, e os dois critérios podem discordar.

**#18. Medição da procura e diagnóstico de escassez.** O tempo com estoque permite estimar a procura durante uma ruptura? O custo no limite com estoque zero por dois períodos distingue subplanejamento de perda de entregas? Ver [Algoritmos](Algoritmos.md) §4 e §9.
- Números: ≥ 2 períodos; Δ_max = ±10%.
- O que depende disso: a contenção do mercado informal (`tokens-valor.md:64`); `Distribuicao.md:48`; `Cooperativas.md:94`; os critérios de refutação 2 e 6.
- Teste (BT3): acrescentar ruptura de estoque e entregas abaixo do planejado. Traçar a trajetória de P e a frequência com que o diagnóstico dispara.
- A estimativa por tempo de atendimento depende da distribuição da procura ao longo do dia. Sem tempo de atendimento ou entregas, o PD sinaliza a interrupção e mantém P. É preciso separar um teto para a variação de P, que existe em [Parâmetros](Parametros.md), de um teto para seu nível, que permanece indefinido em [Algoritmos](Algoritmos.md) §9.
- No [ensaio de um bem](prototipos/equilibrium-cost/RESULTS.md), com ε de 0,2, estoque inicial de três dias, ruído de 5% e revisão anual da previsão, o corte de 30% nas entregas por 60 dias provocou 45 dias de ruptura. P subiu em 38 deles. A leitura de um teto de nível de 1,5 vez o custo de plano produziu 42 dias de alarme sem que o plano fosse curto. Exigir entregas em dia para o alarme de rupturas persistentes evitou esses falsos alarmes. No cenário de plano 20% curto com os mesmos parâmetros, esse alarme detectou apenas 6,14% dos dias de subplanejamento. A presença de troca informal continua sem medição.

**#20. Previsão de ΔS.** `Cooperativas.md:86` ("ΔS é conhecido com erro pequeno porque todo saldo tem prazo registrado"); `Algoritmos.md:86` ("S_nova e S_usada são projetadas por série temporal"). A poupança líquida pode ser prevista com erro pequeno.
- Números: s_max = 0,5 × renda anual; T_s = 24 meses; "erro pequeno" não é quantificado.
- O que depende disso: o fechamento (#10) e o fundo de reserva (#19).
- Teste (BT3 ou BT2): poupadores com bens-alvo, horizontes mistos e saques motivados por choques. Ajustar previsões ARIMA ou ETS e medir o erro em % de Σmh contra uma reserva de 3–5%.
- Problema (derivada): só S_vencida é conhecida pelo calendário; S_nova e S_usada são comportamentais. O estoque de poupança pode chegar a meio ano de renda por pessoa, e saques coordenados ficam grandes diante da reserva.

**#32. Partida dobrada.** `Verificacao e Incentivos.md:11` ("a discrepância aparece sozinha"; também `Algoritmos.md:115`). A partida dobrada faz as discrepâncias entre nós aparecerem automaticamente.
- Números: nenhum; tolerância e prazo de confirmação não definidos.
- O que depende disso: [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §1; o livro (ledger) de [SACCI-Core](SACCI-Core.md); [Governança e Privacidade](Governanca%20e%20Privacidade.md) §2.1; [Programa de Verificação](Programa%20de%20Verificacao.md) §2.
- Teste (BT4 com #56): pares em conluio, partições e atrasos, ruído de medição. Medir as taxas de detecção e de falso alarme em função da tolerância e do prazo.
- Problema (derivada): uma mentira consistente das duas pontas é invisível para a partida dobrada, por construção; pegá-la cabe a #33.

**#33. Comparação de coeficientes por MAD.** `Algoritmos.md:116`; `Verificacao e Incentivos.md:14` ("1,2 kg … quando os demais usam 1,0 é imediatamente visível"). A regra de MAD sobre pelo menos 3 pares torna visível o insumo inflado.
- Números: k_c = 3; pelo menos 3 nós.
- O que depende disso: [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §1, §3 (regra 4) e §5; [Inovação e Entrada](Inovacao%20e%20Entrada.md) §8; [Programa de Verificação](Programa%20de%20Verificacao.md) §2; o simulador do NodeClient.
- Teste (BT4): curvas ROC para dispersão técnica (CV de 2–30%), de 3 a 100 pares, e frações e tamanhos variados de fraude.
- Problema (derivada): com dispersão normal, 3·MAD ≈ 2,02σ, e cada nó pode inflar cerca de 2σ sem ser visto. Com 3 pares a MAD é instável. Pode ser 0, e então todo nó fora da mediana é sinalizado. Uma maioria em conluio desloca a mediana: os conluiados passam e o honesto é sinalizado. Exemplo: {1,0; 1,2; 1,2} tem mediana 1,2 e MAD 0, e só o 1,0 é sinalizado. "Nós comparáveis" é definido em `Algoritmos.md:116` (mesmo bem, ≥ 3 nós); fica de fora a heterogeneidade de tecnologia e de região.

**#34. Capacidade declarada.** `Algoritmos.md:117`. Comparar a capacidade declarada com o máximo observado detecta erro de declaração: "Capacidade declarada < máximo observado … → anomalia; … > 1,5 × máximo observado … → sinalização".
- Números: 1,5×; p períodos, com p não definido.
- O que depende disso: `Verificacao e Incentivos.md:26` e [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §6.
- Teste (BT4): nós que produzem abaixo da capacidade verdadeira e declaram seu máximo observado.
- Problema (derivada): o máximo observado é fixado pelo próprio nó. Um nó que opera a 70% da capacidade e declara seu máximo observado não dispara nada.

**#35. Indicador de folga declarada.** `Verificacao e Incentivos.md:57`, `:64` (também `Programa de Verificacao.md:36`). Uma folga declarada agregada (capacidade declarada − produção) que cresce sinaliza que as regras contra o efeito catraca falham.
- Números: nenhum.
- O que depende disso: o critério de refutação 3, único teste quantitativo da resposta a Kornai.
- Teste (BT4): acompanhar a folga declarada contra a verdadeira sob cada estratégia.
- Problema (derivada): a estratégia de Kornai é subdeclarar capacidade, o que reduz a folga declarada. O indicador pode cair enquanto a folga oculta cresce; é cego ao comportamento que visa.

### Votação e escolha social

**#06. Atribuição de esferas por fluxos.** `Algoritmos.md:122` ("marca as células cujos nós têm |Δx_j| / x_j > ε"); `Democracia Direta Digital.md:26` ("menor esfera que contém todas as células identificadas"). A atribuição por fluxos dá eleitorados que correspondem à população afetada e resiste a manipulação.
- Números: ε = 1% (`Parametros.md:51`).
- O que depende disso: o princípio 3 (`Democracia Direta Digital.md:9`) e [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §3; o eleitorado E de todo quórum.
- Teste (BT1 e BT5): modelo de insumo-produto regionalizado, com células. Varrer ε de 0,1% a 5% e ver a distribuição dos níveis de esfera. Testar se dividir uma proposta em várias partes baixa sua esfera (ataque de fatiamento).
- Problema (derivada): na leitura literal a regra é calculável, mas usa a variação nacional de cada bem: marca todo produtor de j ou nenhum, em vez dos nós que de fato receberiam a mudança.

**#25. Limiar de replanejamento setorial.** `Planos de Producao.md:88`. O limiar de 5% ("Alterações que mudam as proporções setoriais além de um limiar (parâmetro) são submetidas à esfera por decisão por exceção") manda à esfera só um número administrável de alterações.
- Números: 5% (`Parametros.md:26`).
- O que depende disso: [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7.2 e a carga de atenção (#44).
- Teste (BT3 a BT5): contar as travessias do limiar por ano sob ruído de demanda realista e alimentar o modelo de atenção.
- Problema (lacuna, sem contradição textual): a métrica "proporções setoriais" não é definida (ver [Parâmetros sem definição operacional](#parâmetros-sem-definição-operacional)).

**#37. Adesão e a opção de segundo lugar.** `Quorum Minimo.md:15`. A condição de adesão impede a validação de uma opção Condorcet-vencedora que todos põem em segundo lugar.
- Números: a = 0,3; a' = 0,5 (`Parametros.md:43`).
- O que depende disso: [Quórum Mínimo](Quorum%20Minimo.md) §1, [Algoritmos](Algoritmos.md) §6, a apuração (`Tally`) do [VoteSystem](VoteSystem.md).
- Teste (BT5): teste de propriedade, mais Monte Carlo das taxas de validação sob perfis de cultura imparcial, espaciais e de Mallows, para 2 a 8 opções. Testar também "Há no máximo uma opção validada" (`Algoritmos.md:99`).
- Problema (textual): `Quorum Minimo.md:11` também valida a opção que está entre as duas primeiras de pelo menos a' dos votantes. Uma opção que todos põem em segundo está entre as duas primeiras de 100% ≥ 0,5 e passa.

**#38. Fragmentação das alternativas.** `Democracia Direta Digital.md:63`; `Quorum Minimo.md:15`. Cédulas ordenadas com exigência de Condorcet impedem que o quórum seja manipulado "pela fragmentação das alternativas".
- Números: q = 0,5; a = 0,3; a' = 0,5.
- O que depende disso: [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §6, porque o CDT escreve as opções (`Democracia Direta Digital.md:59`); [Quórum Mínimo](Quorum%20Minimo.md) §5.
- Teste (BT5): agentes que acrescentam opções estrategicamente e agentes que se abstêm.
- Problema (derivada): a condição de Condorcet resiste a clones; a de adesão nem sempre. Um quase-clone de X divide as primeiras preferências, mas a cláusula a' salva X quando pelo menos 50% põem X e o clone nas duas primeiras. O clone só bloqueia X se a fração de X entre as duas primeiras cai abaixo de a' (por exemplo, X era a primeira de 30–50% antes do clone e tinha pouco apoio em segundo). Então não há decisão e, após 2R rodadas, vale a regra de #39. Quebra de quórum: sem decisão, o plano vigente continua (`Quorum Minimo.md:31`), e quem apoia o status quo pode se abster para deixar |V| abaixo de q·|E|.

**#39. "Copeland ponderado".** `Quorum Minimo.md:23` ("critério de Copeland ponderado"); `Algoritmos.md:99` ("copeland(o) = Σ_{b≠o} (pref[o][b] − pref[b][o])"). A regra usada após 2R rodadas é Copeland ponderado.
- Números: a fórmula.
- O que depende disso: a validação provisória após 2R rodadas ([Quórum Mínimo](Quorum%20Minimo.md) §2–§3).
- Teste: prova algébrica e teste de propriedade.
- Problema (textual, nome contra fórmula; e derivada, exata): com ordenações completas, Σ_b (N_ob − N_bo) = 2·Borda(o) − |V|·(k − 1), com k opções. A regra é Borda, manipulável por equipes e clones. Não é Copeland, que conta vitórias par a par.

**#40. Duração de um ciclo.** [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §10 e [Quórum Mínimo](Quorum%20Minimo.md) §4. O calendário de emendas, votação e recomposição do CDT permite concluir o ciclo a tempo do próximo plano anual?
- Números de referência de cada rodada após a publicação oficial: T_r = 5–10 dias e R = 3, de T−15 d a T+T_r. A duração T_m da revisão e o prazo T_e do novo sorteio são votados separadamente.
- O que depende disso: a cadência anual do plano (`Planos de Producao.md:11`).
- Teste (BT5): reproduzir os eventos de cada rodada e medir o tempo de espera por respostas, correções e reposição de vagas. Incluir casos em que a lista de habilitados se esgota e em que o CDT introduz um compromisso novo.
- **Duração do ciclo.** Cada rodada repete os passos 1–5 de [VoteSystem](VoteSystem.md) §4.1. São 15 dias de preparo e 5–10 de votação. Com R = 3, as rodadas ocupam 60–75 dias por série ou 120–150 dias em duas séries. Somam-se as janelas T_m efetivamente abertas, eventuais atrasos de retificação e o tempo de recomposição entre séries. T_e limita o prazo para realizar o sorteio e não garante o preenchimento das vagas. A opção popular já na cédula dispensa novas assinaturas. A revisão inicia-se com antecedência suficiente para acomodar R rodadas antes do fim do plano vigente. Depois do vencimento, o plano de médio prazo orienta as ordens. A opção o₀ não concorre à validação provisória ([Quórum Mínimo](Quorum%20Minimo.md) §2).

**#41. Pacote de parâmetros.** `Democracia Direta Digital.md:67`, `:71`. Votar todos os parâmetros "de uma vez, junto com o plano, em um pacote" reduz o número de decisões "sem devolver o poder a representantes".
- Na versão examinada, a tabela de [Parâmetros](Parametros.md) tinha 48 linhas. A contagem chegava a 53 ao separar os símbolos em pares e a 63 ao incluir os dez parâmetros adicionais agrupados em linhas existentes.
- O que depende disso: `Parametros.md:3`; [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7.1.
- Teste (BT5): eleitores com preferências separáveis sobre 10–40 parâmetros e alguns pacotes escritos pelo CDT. Medir a distância do resultado às medianas questão a questão e ao ponto ideal do CDT.
- Problema (derivada): vale o paradoxo das eleições múltiplas: um pacote vencedor pode perder questão a questão.

**#42. Decisão por exceção.** `Democracia Direta Digital.md:75`. A regra de que a proposta "entra em vigor por padrão após um prazo T_c, salvo se uma fração mínima f_c … pedir votação" reduz a carga sem abrir caminho à captura.
- Números: T_c = 15 dias; f_c = 2% (`Parametros.md:47`).
- O que depende disso: [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7.2; `Governanca e Privacidade.md:10` (mudanças de código seguem esse procedimento); [VoteSystem](VoteSystem.md) §4.2; #44.
- Teste (BT5, #43, #44 e #47): custos de atenção heterogêneos e minorias mobilizadas. Medir a frequência de contestação, a fração que entra em vigor por padrão e o quanto os resultados se afastam da preferência da maioria.
- Problema: nenhum.

**#43. Teto de delegações.** `Democracia Direta Digital.md:83` ("Há um teto D_max … para o número de delegações"); `Algoritmos.md:101` ("Votos delegados contam em |V|"). O teto impede a concentração do poder delegado.
- Números: 50 por célula, 500 por município (`Parametros.md:48`).
- O que depende disso: o critério de refutação 4 (`Programa de Verificacao.md:37`).
- Teste (BT5): redes de delegação (ligação preferencial) sob o teto. Medir os coeficientes de Gini e de Nakamoto do peso de voto, e quanto os votos delegados ajudam a atingir q·|E|.
- Problema (ambígua): `Algoritmos.md:101` diz "cada voto delegado … é substituído pelo voto do delegado"; `VoteSystem.md:62`, "cada voto não emitido pelo delegante … é substituído". Concordam se "voto delegado" quer dizer "não emitido diretamente", mas quem implementa pode ler a linha 101 como delegação que se sobrepõe ao voto direto. D_max para região e país não é definido.

**#44. Teto de atenção.** `Democracia Direta Digital.md:93` (também `Algoritmos.md:126`, `VoteSystem.md:84`, `Planos de Producao.md:23`). As votações esperadas por cidadão por mês podem ser calculadas antes e mantidas em até 4: "Um plano que exceda o teto V_max … é inválido".
- Números: V_max = 4; fórmula em `Algoritmos.md:126`.
- O que depende disso: a validade do plano e o desenho de carga de [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7; o critério de refutação 4.
- Teste (BT5): contar as votações por cidadão em todas as esferas e no conselho do local de trabalho, incluindo até 2R rodadas por plano.
- Problema: ambígua quanto ao alcance: "por cidadão por mês na esfera" (`Algoritmos.md:126`) contra "por cidadão por mês" (`Glossario.md:29`, `Parametros.md:50`); um cidadão pertence a pelo menos 4 esferas. Derivada: a validade do plano depende de prever contestações, recalls e iniciativas, e no começo não há histórico de onde prever.

**#45. Sorteio ponderado da fila.** `Inovacao e Entrada.md:55` ("cada proposta aprovada tem probabilidade proporcional ao total de vales comprometidos (com um piso…)"); `Algoritmos.md:107` (extrações sequenciais sem reposição). A seleção da fila é proporcional ao compromisso, mais um piso. Os projetos seguintes de inovadores premiados entram antes do sorteio, dentro de f_p, e as aprovadas não sorteadas têm segunda chance no fundo geral f_g (`Inovacao e Entrada.md:9`, `:55`; `Algoritmos.md:107`); a chance de ser financiado se calcula sobre o orçamento que sobra de f_p.
- Números: wᵢ = w_min + VT comprometidos; w_min = 5% do maior compromisso (`Parametros.md:66`). O compromisso soma também, em horas, o pedido registrado de nós a jusante (`Algoritmos.md:107`, `Inovacao e Entrada.md:55`), equivalente ao pré-compromisso segundo o §3 de Inovação e Entrada. O pedido é decisão do conselho do nó, limita-se à quantidade do insumo substituído que o plano já lhe destina no período da tiragem e, sorteada a proposta, entra nas suas ordens (`Inovacao e Entrada.md:31`).
- O que depende disso: a equidade alegada em [Inovação e Entrada](Inovacao%20e%20Entrada.md) §7; [Programa de Verificação](Programa%20de%20Verificacao.md) §2 ("viés do sorteio ponderado").
- Teste: probabilidades de inclusão por Monte Carlo, comparadas com um esquema proporcional ao tamanho, como a amostragem de Sampford.
- Problema (ambígua e derivada, exata): `Inovacao e Entrada.md:55` diz que o sorteio fixa a ordem, e cada extração tem probabilidade exatamente wᵢ/Σw, como faz `Algoritmos.md:107`. A não proporcionalidade é real, mas está na chance de ser financiado: com pesos 0,5/0,25/0,25 e duas extrações, as chances são 0,83/0,58/0,58, contra 1/0,5/0,5 proporcionais. Atrelar w_min ao maior compromisso deixa um único compromisso grande elevar todos os pisos.

### Contabilidade

**#08. Custo do importado em horas.** `Comercio Exterior.md:13`, `:16`. O custo de importação pode entrar em H como horas de trabalho de exportação ("um bem importado ao preço mundial p custa p / e horas"), com e observado ("receita de exportação por hora embutida nas exportações").
- Números: só a fórmula.
- O que depende disso: H e P* dos bens que dependem de importação; a regra de produzir ou importar (`Comercio Exterior.md:15`); o balanço externo (`Parametros.md:84`).
- Teste (BT2): MIP brasileira com vetores de comércio. Iterar o ponto fixo H ↔ e e verificar existência, unicidade e convergência, e com que frequência a regra muda de lado quando e se move.
- Problema (derivada): e depende do H das exportações e H depende de e, o que é circular; e a regra usa o e médio, não o marginal.

**#10. Emissão contra fechamento.** `tokens-valor.md:72` (equação em `Planos de Producao.md:69`). "A equação de fechamento garante que a soma emitida iguala o custo social dos bens de consumo individual do plano."
- Números: a fórmula completa (`Planos de Producao.md:69`; `Algoritmos.md:82`).
- O que depende disso: [Tokens de Valor](tokens-valor.md) §8; `Cooperativas.md:93–94` (a expiração não é imposto oculto; estoque encalhado é sinal genuíno de preferência); a interpretação da razão P/P* como sinal de procura (`Planos de Producao.md:60`); d. Se falhar, P/P* deriva em todos os bens por excesso ou falta de poder de compra.
- Teste (BT2): verificação estoque-fluxo, período a período, de todos os canais de emissão e destruição.
- Problema (textual): `tokens-valor.md:69` emite "(1 − d)·mᵢ·hᵢ + B (+ suplementos, + cuidado por titularidade)", e o lado esquerdo do fechamento tem só (1 − d)Σmh + B·N − ΔS. Suplementos e cuidado têm leitura conciliadora: cuidado dentro de hᵢ, pago "a mᵢ = 1" (`tokens-valor.md:59`), e B·N como ΣBᵢ com os suplementos. As retiradas de Mínimos acima do direito (`Distribuicao.md:39`) se conciliam se essas unidades forem planejadas em Q, pois são consumo individual. A diferença entre P e P* é tratada fora da equação, pelo fundo de reserva (`Planos de Producao.md:80`, `Cooperativas.md:90`). As devoluções (`Distribuicao.md:13`) cabem numa leitura em que o bem volta ao estoque e a restituição se anula com ele; os documentos não dizem o que acontece com o bem devolvido. Ficam sem termo os VT do prêmio ao inovador (`Inovacao e Entrada.md:61`) e os VT destruídos por pré-compromisso, na entrega de bens fora de Q (`Inovacao e Entrada.md:27–28`).

**#11. Sinal da poupança vencida.** `Algoritmos.md:86` ("ΔS = S_nova − S_vencida − S_usada"); `Cooperativas.md:93` ("a expiração só captura consumo voluntariamente não realizado"). Este ΔS é o termo certo do fechamento.
- Números: a fórmula.
- O que depende disso: o fechamento, d, a reserva.
- Teste (BT2): teste de unidade.
- Problema (derivada): os VT gastos são renda − S_nova + S_usada, mas "−ΔS" dá renda − S_nova + S_usada + S_vencida: a poupança vencida é contada como gasta. A emissão fica curta em S_vencida, e d sai alto demais; com d fixo, Q é superplanejado. Exemplo: renda bruta 100, B·N = 20, consumo planejado 100, S_nova = 10, S_usada = 5 e S_vencida = 3 dão d = 0,18 contra 0,15 correto, e o gasto fica em 97 < 100; o excedente encalhado é então lido como preferência baixa. Leitura alternativa: se "vencida" quisesse dizer "liberada para gasto", a fórmula estaria certa, mas `tokens-valor.md:46` diz que a parcela não usada expira no prazo.

**#12. Faixas de d e b.** `Parametros.md:9–10` (d "0,35–0,50 (a medir com dados reais)"; b "0,3–0,5"; também `tokens-valor.md:34`, `Programa de Verificacao.md:11`, `:34`). O fechamento fecha com d = 0,35–0,50 quando b = 0,3–0,5, e com magnitudes plausíveis em dados reais.
- Números: as faixas e `Algoritmos.md:82`.
- O que depende disso: os critérios de refutação 1 e 5; [Tokens de Valor](tokens-valor.md) §3; [Planos de Produção](Planos%20de%20Producao.md) §6 (a "taxa de acumulação social" votada).
- Teste (BT2): calculadora de fechamento a partir da MIP 2015 do IBGE, das horas da PNAD e da estrutura etária, com o consumo do governo como aproximação dos Mínimos. Varrer b, as frações dos fundos e s_max.
- Problema (derivada, sob hipóteses): B vai a todos os N cidadãos, trabalhadores incluídos (`tokens-valor.md:32`), e é financiada por d (`Planos de Producao.md:76`). Suponha N ≈ 2 × ocupados (aproximadamente o Brasil), renda mediana ≈ média (1 VT/h, m ≈ 1) e demais fundos f ≈ 0,3 de Σmh. Se B é fração da renda mediana bruta, d ≈ 2b + f: 0,90 com b = 0,3 e 1,30 com b = 0,5, o que viola 0 ≤ d < 1 (`Algoritmos.md:84`). Se é fração da líquida, d = (2b + f)/(1 + 2b): 0,5625 e 0,65; d ≤ 0,50 exatamente quando f ≤ 0,5 − b (f ≤ 0,2 com b = 0,3). Grande parte de B volta aos próprios trabalhadores (ver [Questões centrais](#questões-centrais)), mas as faixas de referência parecem incompatíveis entre si.
- Resultado: o protótipo [closure-br](prototipos/closure-br/RESULTS.md) confirmou com a MIP 2015 e as ocupações do IBGE (f = 0,406, 2,235 residentes por pessoa ocupada). d = 1,076 (bruta) e 0,644 (líquida) com b = 0,3; 1,523 e 0,719 com b = 0,5. Com todas as hipóteses que reduzem d, d líquido é 0,518 e 0,610. Com o emprego de 2015 as faixas não convivem; d só fica em 0,50 ou menos com b de 0,1, ou 0,2 nos casos mais favoráveis. Com mais gente ocupada (os investimentos, os Mínimos e a administração mantendo o tamanho de 2015 e o trabalho extra indo ao consumo individual), a estrutura de 2015 ainda dá 0,528 com 1,6 residente por pessoa ocupada; com hipóteses favoráveis, 0,471 com 1,8 e 0,436 com 1,6 (b = 0,3). Com b = 0,5, nenhum cenário fica em 0,50 ou menos.

**#13. Identidade dos fundos.** `Planos de Producao.md:76` ("d · Σᵢ mᵢ·hᵢ = horas destinadas a esses fundos, inclusive B·N"; "=" também em `Cooperativas.md:89`); `Algoritmos.md:84` ("d · renda_bruta ≥ horas dos fundos comuns"). A dedução sobre a renda ponderada por prêmios iguala, ou cobre, as horas dos fundos.
- Números: as fórmulas.
- O que depende disso: a verificação de factibilidade do plano (`Algoritmos.md:84` devolve o plano ao CDT).
- Teste (BT2): mᵢ heterogêneos.
- Problema: textual, "=" contra "≥". Derivada: somando o fechamento à identidade, Σmᵢhᵢ = ΣHQ + F + ΔS, onde F são as horas dos fundos fora B·N. Isso iguala VT ponderados por prêmios a horas não ponderadas, pois H vem de l (`Algoritmos.md:26`). A folga d·Σmh − (F + B·N) vale Σ(mᵢ − 1)hᵢ − ΔS. A forma "≥" vale sempre que os prêmios somam pelo menos ΔS; a falha atinge só a forma "=" (`Planos de Producao.md:76`, `Cooperativas.md:89`), que exige Σ(mᵢ − 1)hᵢ = ΔS.

**#14. Neutralidade do FAA.** `Algoritmos.md:65` ("Propriedade: Σ_j FAA_j H_j Q_j = Σ_j H_j Q_j"); `Planos de Producao.md:52` ("sem criar nem destruir poder de compra no agregado"). A normalização do FAA é neutra para o poder de compra agregado.
- Números: a fórmula de λ; classes de 0,8 a 1,5.
- O que depende disso: pouco; só a simplificação de `Planos de Producao.md:74`.
- Teste (BT2): comparar a soma dos custos ponderados por FAA com a soma de referência para a cesta planejada e para as retiradas efetivas.
- Problema (derivada): vale por construção ex ante, sobre o Q planejado a P*. Ex post, as retiradas são D a P, e a neutralidade falha sempre que a composição da demanda difere da do plano.

**#15. Mínimos no plano.** `Programa de Verificacao.md:14` ("custo em horas de garantir os Mínimos … e sua compatibilidade com o d resultante"); `alimentacao.md:19`, em [Mínimos Cibercomunistas](M%C3%ADnimos%20Cibercomunistas/alimentacao.md) ("adotam-se 2.100 kcal por pessoa/dia"). Os Mínimos cabem em d e podem ser escritos como restrições lineares M x ≥ m (`Algoritmos.md:48`).
- Números: só 2.100 kcal, e essa é a cifra "para planejamento populacional em emergências", "ajustável" (`alimentacao.md:19`), não um padrão dos Mínimos.
- O que depende disso: a validade do plano (`Planos de Producao.md:20`: "Um plano que não os satisfaz é inválido"); o teste 4 de [Inovação e Entrada](Inovacao%20e%20Entrada.md) §2; d; o critério de refutação 5.
- Teste (BT2): LP de dieta sobre alimentos brasileiros (consumo da POF, tabela TACO de nutrientes), com cada alimento custeado em horas embutidas. Os outros domínios estão bloqueados por falta de especificação.
- Problema: derivada: `Planos de Producao.md:20` cita a "prevalência de insegurança alimentar", que é distributiva e não pode ser restrição linear sobre x. Textual: `README.md:47` promete métricas para 7 domínios, mas só existe `alimentacao.md`, e sua linha 37 remete todas as quantidades aos relatórios da FAO.

**#16. Bens de custo alto.** `tokens-valor.md:43–48` ("poupança finalista (consumo diferido para um bem de custo alto)"; "s_max … 0,5"; "Não há crédito"). Poupança com teto e sem crédito ainda permite obter bens de custo alto.
- Números: s_max = 0,5; T_s = 24 meses.
- O que depende disso: [Tokens de Valor](tokens-valor.md) §4; `Comercio Exterior.md:21`. Peso baixo a moderado.
- Teste (BT2): H dos bens duráveis pela MIP contra a renda anual em VT.
- Problema (derivada): a maior retirada possível fica em cerca de 0,5–0,6 da renda anual; um bem que custe mais é inalcançável para uma pessoa.

### Privacidade e criptografia

**#46. Semente pública dos sorteios.** `Algoritmos.md:105`. Os sorteios são imparciais e reproduzíveis por qualquer pessoa: a semente é o "hash da concatenação de contribuições publicadas com antecedência por várias partes …, revelada após o fechamento das inscrições".
- Números: nenhum.
- O que depende disso: os minipúblicos ([Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7.4), a fila de experimentação ([Inovação e Entrada](Inovacao%20e%20Entrada.md) §7), o sorteio de corpos técnicos (`Democracia Direta Digital.md:34`).
- Teste (BT6): modelo do protocolo com adversários que testam muitas contribuições (grinding) ou retêm a sua; medir o viés alcançável. Comparar com uma função de atraso verificável (VDF) ou um beacon por limiar.
- Problema (ambígua e derivada): se as contribuições são publicadas antes, a semente é calculável antes do fechamento das inscrições, e os inscritos podem testar variações. Se são compromisso seguido de revelação, o último a revelar pode desistir para enviesar o resultado.

**#48. Voto sem recibo, revoto e delegação.** `Democracia Direta Digital.md:99`, `:101` ("sem poder provar a terceiros como votou (ausência de recibo)"; "vale o último voto"); `VoteSystem.md:34` (lista pública de delegações por delegado, "quantidade e temas"), `:63` ("Os votos dos delegados são públicos"), `:80` ("o voto em papel é o último"). O sistema obtém tudo ao mesmo tempo: verificabilidade de ponta a ponta, ausência de recibo, resistência à coerção pelo revoto, delegação com votos públicos do delegado, e alternativa em papel.
- Números: nenhum; o protocolo fica para depois (`VoteSystem.md:18`).
- O que depende disso: [Democracia Direta Digital](Democracia%20Direta%20Digital.md) §8; [VoteSystem](VoteSystem.md) §1; [Governança e Privacidade](Governanca%20e%20Privacidade.md) §4.
- Teste (BT6): modelo formal em Tamarin ou ProVerif de um protocolo candidato (do tipo JCJ/Civitas, com revoto e delegação), mais uma simulação do que um adversário aprende dos dados públicos em esferas pequenas.
- Problema (derivada): na leitura de `Algoritmos.md:101`, as contagens públicas por delegado deixam um delegado coator confirmar que a delegação coagida não foi revogada, o que funciona como recibo. Na de `VoteSystem.md:62`, o delegante pode manter a delegação e votar direto, sobrepondo-se a ela sem que se veja, a menos que se publique o peso efetivo de cada delegado por cédula. Marcar a credencial de quem votou em papel exige que a célula ligue a pessoa presente à sua credencial. Substituir os votos do delegado exige saber, sob cifragem, quais delegantes não votaram. "Vale o último voto" exige ligar cédulas sucessivas a uma credencial; é um requisito que protocolos do tipo JCJ/Civitas atendem, não um conflito.

**#49. Três chaves e o teto de poupança.** `Governanca e Privacidade.md:48` ("três identidades … emitidas pela célula e não vinculáveis entre si nem pelo sistema central"); `tokens-valor.md:11` ("emitido pelo sistema central a cada cidadão"); `tokens-valor.md:45` ("teto s_max · (renda anual do titular)"). Três chaves não vinculáveis convivem com a renda recebida na chave de trabalho, o gasto e a poupança na chave de consumo, e um teto de poupança que depende da renda.
- Números: nenhum.
- O que depende disso: [Governança e Privacidade](Governanca%20e%20Privacidade.md) §2.3; `Democracia Direta Digital.md:103`; `tokens-valor.md:20`; `NodeClient.md:194`; [Distribuição](Distribuicao.md).
- Teste (BT6): protótipo com credenciais anônimas emitidas às cegas (BBS+, Idemix ou Coconut) que carregam provas sobre um atributo de renda, mais um ataque de ligação por horários e valores.
- Problema (derivada): a célula vê a pessoa nas três emissões, e a emissão às cegas não é especificada. Passar a renda da chave de trabalho à de consumo exige uma transferência não vinculável (dinheiro eletrônico), também não especificada. O dispositivo do titular vê os VT que chegam (`tokens-valor.md:20`, `:69`), e o teto pode ser calculado ali se "renda" quer dizer VT recebidos; falta dizer qual renda é a base, já que `Governanca e Privacidade.md:52` põe o "recebimento de renda" na chave de trabalho, e como verificar o teto sem ligar as chaves. A emissão central "a cada cidadão" (`tokens-valor.md:11`) contraria "o sistema central recebe apenas totais" (`Governanca e Privacidade.md:41`).

**#50. Prova de soma das horas.** `Governanca e Privacidade.md:41` ("provas de que as parcelas individuais somam o total declarado … (compromissos homomórficos e provas de conhecimento nulo, técnica corrente)"); `:63` ("Verificação e privacidade só competem se o desenho as confundir"). Compromissos de soma permitem ao centro verificar a renda do trabalho sem ver as parcelas.
- Números: nenhum.
- O que depende disso: [Governança e Privacidade](Governanca%20e%20Privacidade.md) §2.2–§2.3; o Σmh do fechamento; [Tokens de Valor](tokens-valor.md) §2; o formato de sincronização do NodeClient (`NodeClient.md:72`, `:153`).
- Teste (BT6): compromissos de Pedersen, provas de intervalo Bulletproofs por trabalhador e anuladores por período para unicidade entre nós. Medir o desempenho com 10⁵ nós e simular fraude com trabalhadores fantasmas, com e sem essas provas.
- Problema (derivada): uma prova de soma não mostra que cada parcela é não negativa e limitada, que pertence a uma pessoa real e distinta, nem que uma pessoa não é remunerada por dois nós pelas mesmas horas. As horas não têm contraparte (`Verificacao e Incentivos.md:17`), e trabalhadores fantasmas inflam a emissão de VT sem que a partida dobrada ou a prova de soma os detecte. Restam a comparação de horas por unidade entre pares, as auditorias e os denunciantes (`Verificacao e Incentivos.md:26`).

**#51. Agregação mínima e contas públicas.** `Governanca e Privacidade.md:42` ("nenhuma célula com menos de 100 pessoas é reportada isoladamente"); `SACCI.md:32` ("Os dados individuais nunca saem do nó…"); `Governanca e Privacidade.md:35` (horas totais por nó, públicas). Agregar a pelo menos 100 pessoas, com contas públicas dos nós, protege as pessoas.
- Números: 100 pessoas (`Parametros.md:60`).
- O que depende disso: [Governança e Privacidade](Governanca%20e%20Privacidade.md) §2.2; `Distribuicao.md:34`; [SACCI](SACCI.md) §3; `README.md:77`.
- Teste (BT6): microdados sintéticos de consumo (do tipo POF) e quadros de pessoal dos nós. Aplicar as regras de publicação e rodar ataques de diferença e de reconstrução (programação inteira); comparar com ruído de privacidade diferencial.
- Problema (derivada): limiares de tamanho de população não impedem ataques por item raro, por diferença ou por reconstrução. As horas totais públicas de um nó de um trabalhador revelam a todos as horas da pessoa, com granularidade horária (`NodeClient.md:145`); num nó de dois, cada um vê as horas do outro. Isso frustra a intenção de `SACCI.md:32`, embora o número continue sendo um "total". A regra de granularidade só é definida para o consumo.

**#52. Saldo no dispositivo.** `Distribuicao.md:44` ("A conta do titular, no dispositivo, é a fonte de verdade do saldo; conflitos (dupla destruição) são resolvidos a favor do menor saldo"). Saldos guardados no dispositivo, com pontos de distribuição offline, são seguros contra gasto duplo.
- Números: nenhum.
- O que depende disso: `tokens-valor.md:17` (destruídos no consumo); [Distribuição](Distribuicao.md) §3 e §5; o fechamento (#10).
- Teste (BT6): protótipo de carteira e PD com partições e gastos duplos encenados (restauração de backup).
- Problema (derivada): "menor saldo" exige um saldo de referência que ninguém guarda. O dinheiro eletrônico offline clássico detecta o gasto duplo reidentificando quem gastou, o que se choca com a não vinculação da chave de consumo.

**#53. Anonimato do denunciante.** `Verificacao e Incentivos.md:24`. O denunciante tem "anonimato perante o nó".
- Números: nenhum.
- O que depende disso: [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §2 (canal interno); `Governanca e Privacidade.md:45`.
- Teste: tamanhos do conjunto de anonimato sobre uma distribuição de tamanhos de nós (por exemplo, os tamanhos de estabelecimento da RAIS).
- Problema (derivada): o conjunto de anonimato é no máximo o tamanho do nó, e o momento da auditoria o estreita ainda mais.

### Estabilidade e dinâmica

**#17. Estabilidade da loja e da cesta.** O [replanejamento do consumo](Replanejamento%20do%20Consumo.md) combina o ajuste diário da loja com a revisão periódica das quantidades. Em que condições os desvios diminuem e o plano continua atendendo à população?
- Referências atuais de `Parametros.md`. Ganho diário g de 0,1 a 0,3, Δ_max de ±10%, η de 0,5 como fração do avanço, revisão da cesta a cada 180 dias e janela de 90 dias. P começa em P* na entrada do item.
- O que depende disso: [Tokens de Valor](tokens-valor.md) §5; a alocação de E (`Inovacao e Entrada.md:11`); o replanejamento (`Algoritmos.md:74`); o critério de refutação 2.
- Teste (BT3). Cruzar formas de observar a procura com métodos de revisão das quantidades. Variar elasticidades estimadas, ganho, defasagens, estoque, substituição, duração da janela e intervalo de revisão. Verificar também se uma cesta estável ainda admite remanejamentos vantajosos.
- Para um bem, entrega fixa e procura de elasticidade constante ε, sem ruptura e perto do equilíbrio, o fator linear do erro diário é 1 − g·ε. A aproximação local indica contração para 0 < g·ε < 2. A conta não cobre o efeito de atrasos, estoques e substituições sobre a cesta.
- Nos [testes dos 69 bens](prototipos/convergence-br/results/summary.md), os seis cenários sem ruído se estabilizaram. Com ruído de 5%, janela de 90 dias e variações de ganho, prazos e erro de elasticidade, 87 de 135 passaram. Dos 48 restantes, 25 excederam o limite de variação das quantidades e 23 ficaram quase imóveis com possibilidade de melhoria acima da tolerância. São resultados condicionais a choques sintéticos. A [comparação com mercados](Replanejamento%20do%20Consumo.md#5-o-que-significa-estabilizar) exige hipóteses e indicadores comuns. Permanecem em aberto a calibração com dados de procura e a distribuição das faltas entre famílias.

**#19. Fundo de reserva.** `Parametros.md:36` ("Fundo de reserva | Fração das horas para reserva material e absorção de erro | 3–5%"; também `Planos de Producao.md:80`, `Algoritmos.md:86`, `SACCI.md:70`). Uma reserva de 3–5% absorve o erro de ΔS, a diferença entre P e P* e os choques materiais.
- Números: 3–5%.
- O que depende disso: a robustez do fechamento; o passo 3 da resposta a choques em [SACCI](SACCI.md) §5; `Cooperativas.md:86`, `:90`.
- Teste (BT3 ou BT2, #17 e #20): Monte Carlo dos saques combinados contra 3% e 5%.
- **Base e uso da reserva.** A base é o total de horas do plano do período (Σᵢ hᵢ), como no protótipo closure-br. A reserva compõe a produção final y, é financiada por d e fica em espécie por insumo. O fechamento a contabiliza em d, sem termo separado (`Parametros.md:36`, `Planos de Producao.md:80`). O saque acompanha a duração prevista da falta quando custa menos horas que a substituição. Preserva um piso p_r, liberado apenas diante de correção da previsão. O prazo de recomposição é T_rep. Ambos são votados e não têm valor de referência (`SACCI.md:70`). Desvios no fechamento aparecem como estoques de bens de consumo acima ou abaixo do plano. A reserva nesses bens cobre as faltas e o plano seguinte recompõe o estoque. A votação da fração considera os desvios anteriores, os saques de poupança acima do previsto e o uso efetivo da reserva. A referência inicial é de 3–5%. O [plan-br](prototipos/plan-br/RESULTS.md) mediu a maior diferença anual em módulo entre os VT gastos e o valor de plano do que foi retirado, dividida pelas ocupações de 2015. Na grade com orçamento, ela chega a 0,0042 com a faixa e 0,0222 por classe. O [convergence-br](prototipos/convergence-br/GUIA.md) acompanha o saque e a reposição de um insumo sob choque sintético. A suficiência do fundo e os saques de poupança (#20) seguem em aberto. `Planos de Producao.md:80` conserva 3–5% como referência a testar com a revisão conjunta (#17).

**#22. Prêmio de escassez.** `tokens-valor.md:27` (escassez temporária "ativado por regra quando a mão de obra requerida supera a disponível …, desativado quando a diferença some"). Um prêmio de escassez liga-desliga estabiliza a alocação do trabalho. É também a única alavanca para falta de mão de obra qualificada, já que não há prêmio por qualificação (`tokens-valor.md:15`).
- Números: 1,1–1,3 (`Parametros.md:12`).
- O que depende disso: as linhas de trabalho da LP; o Σmh do fechamento.
- Teste: modelo de escolha de ocupação com defasagem de requalificação.
- Problema (derivada): há gatilho (mão de obra requerida > disponível), e o mesmo limiar liga e desliga o prêmio. Uma regra liga-desliga sem histerese é propensa a oscilar; se oscila de fato depende da velocidade da resposta e do ruído.

**#23. Orçamento de experimentação onde há escassez.** `Inovacao e Entrada.md:11`. Aumentar E nos setores em que P/P* "permanece acima de 1 por mais de n períodos" dirige a folga à inovação valiosa sem agravar a escassez.
- Números: n = 3, m = 6 (`Parametros.md:73`); E = 3–10%. A "fórmula votada" em si não aparece.
- O que depende disso: [Inovação e Entrada](Inovacao%20e%20Entrada.md) §1; o portão 2.
- Teste (BT3): medir a disponibilidade de bens sob escassez ao variar E, distinguindo a fração dos recursos do setor da fração da folga disponível.
- Problema (derivada, sob duas leituras): se E é fração das horas e insumos do próprio setor (`Inovacao e Entrada.md:9`), aumentá-lo tira capacidade de bens já escassos, uma realimentação positiva. Se E é a folga conhecida (`Inovacao e Entrada.md:10`), um setor em escassez tem pouca folga de onde um E maior possa sair. As duas leituras formam um dilema. Ambígua: lidas como "fração votada tirada da folga conhecida", as linhas 9 e 10 só se chocam quando a folga conhecida é menor que a fração.

**#24. Atualização semanal dos coeficientes.** `SACCI-Core.md:26`, `:74–75` (coeficientes por item, revisão semanal com as últimas contas fechadas e apuração mensal das horas). Atualizações semanais a partir dos coeficientes observados mantêm H e P* estáveis e com sentido.
- Números: semanal.
- O que depende disso: H e P* ([Planos de Produção](Planos%20de%20Producao.md) §5); #01, #23, #29, #33.
- Teste (BT1): ruído de medição de 5–20% e sazonalidade. Medir a volatilidade semana a semana de H e P*, os falsos ρ ≥ 1 e os falsos sinais de "melhora".
- Problema (ambígua): os dois tipos de coeficiente alimentam A: "derivada das Listas de Materiais e atualizada pelos coeficientes observados" (`SACCI.md:38`; também `Glossario.md:35`, `SACCI-Core.md:74`). Cabe testar como combinar coeficientes declarados e observados quando muda a técnica entre dois fechamentos.

**#31. Comércio em tempo de trabalho.** `Comercio Exterior.md:31` ("trocas contabilizadas em horas embutidas, com saldos compensados por período"). O texto afirma só que esse comércio entre economias afins reduz a dependência do mercado mundial e é compatível, no limite, com o fim do dinheiro.
- Números: nenhum.
- O que depende disso: pouco.
- Teste: modelo ricardiano de duas economias.
- Problema (derivada): supondo que cada lado avalie os bens pelas próprias horas nacionais, trocar horas embutidas iguais transfere os ganhos ao parceiro menos produtivo, e um parceiro mais produtivo em todos os bens não ganha nada em relação à autarquia. Ele pode não ter razão para aderir.

**#47. Convergência do CDT.** `Quorum Minimo.md:35`. Quórum mais dissolução levam o CDT a convergir em poucas rodadas: "A regra cria incentivo para que os ramos do CDT façam concessões … informação para convergir".
- Números: R = 3.
- O que depende disso: [Quórum Mínimo](Quorum%20Minimo.md) §2 e §5; [Programa de Verificação](Programa%20de%20Verificacao.md) §2 ("frequência de dissoluções").
- Teste (BT5): agentes do CDT que revisam opções a partir das distribuições de preferência publicadas.
- Problema: nenhum.

### Reprodutibilidade

**#54. Tolerância entre implementações.** `Governanca e Privacidade.md:14` ("divergência acima de tolerância é alerta público e suspende a decomposição em ordens"); `SACCI-Core.md:82` ("mesma entrada, mesmo resultado, em todas as implementações (aritmética com tolerância declarada; ordem de iteração fixada)"). Três implementações concordam dentro de 0,1% em x, H, resultados da LP, d, ordens e apurações, e a divergência sinaliza erro com segurança.
- Números: k = 3; 0,1% (`Parametros.md:58–59`).
- O que depende disso: a distribuição de ordens, bloqueada em caso de divergência (`SACCI-Core.md:76`, `:89`); as simulações por opção (`Democracia Direta Digital.md:62`); a contagem de votos (`Democracia Direta Digital.md:100`; `VoteSystem.md:16`).
- Teste (BT7): pilhas independentes (SciPy com HiGHS, Julia com Clp, o núcleo do labval) sobre uma economia e uma LP. Medir a distribuição das divergências e a taxa de falso alarme; testar a canonicalização (desempate lexicográfico, arredondamento antes do hash).
- Problema (derivada): LPs degeneradas dão vértices e duais diferentes e igualmente ótimos, e as ordens podem diferir muito além de 0,1%. Os modelos de previsão não são especificados (`Algoritmos.md:86`; `SACCI.md:47`). [Algoritmos](Algoritmos.md) §1–§2 fixa Gauss–Seidel para x e Jacobi para H, cada um com laço fixo; na [execução em GPU](prototipos/labval-gpu/RESULTS.md), Gauss–Seidel exige reordenação e as reduções paralelas mudam a ordem das somas. Apurações exigem igualdade exata, não tolerância. Ambígua: o comparador compara "hashes" (`SACCI-Core.md:76`), e a tolerância é numérica; também se publicam resumos (`SACCI-Core.md:38`, `:89`), e a especificação precisa dizer o que se compara.

**#55. Recomputação a partir de dados públicos.** `SACCI-Core.md:81` ("toda `PlanVersion` é recomputável a partir do ledger público e dos parâmetros"). Os planos podem ser recomputados a partir de dados públicos.
- Números: nenhum.
- O que depende disso: [Governança e Privacidade](Governanca%20e%20Privacidade.md) §1.2; a auditabilidade (`SACCI.md:83`).
- Teste (BT7): montar a `PlanVersion` só com os schemas públicos e listar os campos que não se podem calcular.
- Problema (derivada): d precisa de Σmᵢhᵢ (`Algoritmos.md:81`), mas os nós publicam `TotalHours` sem ponderação (`NodeClient.md:71`, `:151`), e mᵢ fica na tabela privada `Worker` (`NodeClient.md:58–62`). B precisa da renda mediana, que é privada. ΔS precisa de dados privados de poupança e de previsões não especificadas.

### Outros

**#04. Explicação das ordens.** `SACCI.md:54` ("Toda ordem é explicável: o nó pode consultar a cadeia de restrições, prioridades e demandas que a produziu"). Toda ordem pode levar uma explicação compacta.
- Números: nenhum.
- O que depende disso: a contestação de ordens ([Governança e Privacidade](Governanca%20e%20Privacidade.md) §1.3); `NodeClient.md:99`; o componente Distribuição de [SACCI-Core](SACCI-Core.md).
- Teste (BT1): alocar x em ordens por nó e explicar cada uma por rastreamento a montante (Leontief) mais os duais das restrições ativas. Medir o tamanho da explicação (os poucos contribuintes que cobrem 90%) e seu custo.
- Problema (lacuna): [Algoritmos](Algoritmos.md) ("Definições operacionais", `Algoritmos.md:3`) não tem algoritmo de decomposição em ordens.

**#09. Resultado de Dapprich.** `Programa de Verificacao.md:12` ("reproduzir com dados brasileiros o resultado de Dapprich (2023)"). Valorar por custo de oportunidade dá mais peso a objetivos ambientais que o valor-trabalho puro.
- Números: nenhum.
- O que depende disso: a relação entre FAA e duais da LP ([Planos de Produção](Planos%20de%20Producao.md) §5.2; [Algoritmos](Algoritmos.md) §3–§4).
- Teste (BT1 e BT2): MIP brasileira com contas de emissões, comparando os duais da LP sob tetos com FAA·H para classes de 0,8 a 1,5.
- Problema (lacuna): os documentos mantêm os dois separados: P* = FAA·H, e os duais só informam o CDT (`Planos de Producao.md:28`, `Algoritmos.md:53`). Nada diz como um resultado à maneira de Dapprich mudaria o FAA ou P*.

**#56. Sincronização offline.** `NodeClient.md:11` ("os lançamentos ficam em fila local e são sincronizados depois, sem perda de ordem"). A sincronização offline preserva a ordem e não gera discrepâncias espúrias.
- Números: nenhum; o prazo de confirmação não é definido.
- O que depende disso: a partida dobrada (#32); [Distribuição](Distribuicao.md) §5; `SACCI.md:79`.
- Teste (BT7): testes de partição e de relógio defasado, ao estilo Jepsen, sobre um protótipo. Verificar a integridade da cadeia de hashes e as falsas discrepâncias em função do prazo.
- Problema: nenhum.

## Parâmetros sem definição operacional

As linhas de [Parâmetros](Parametros.md) foram percorridas uma a uma. As que não aparecem abaixo estão definidas o bastante para calcular: d, o prêmio por alteração, T_s, q, a, a', R, T_r, as assinaturas, T_c, f_c, o mandato, k, os períodos de apuração, k_s, ε_x e ε_H, T_v, o prazo do pré-compromisso e o tempo protegido. Também o ganho g e Δ_max (o período é o diário, `SACCI-Core.md:71`, `Parametros.md:62`; a consequência está em #17), w_min (o problema de desenho está em #45) e e (a circularidade está em #08).

- **B = b · renda mediana**: a base não é explícita. `Glossario.md:47` define a renda do trabalho como líquida, (1 − d)·mᵢ·hᵢ; "do trabalho" aponta para os trabalhadores; o período é o mensal de apuração (`Parametros.md:62`). Na leitura líquida do Glossário, B fica circular com d.
- **Suplementos de B**: "—". Não há tabela nem procedimento de avaliação.
- **mᵢ**: as classes de tarefa da penosidade não são definidas. O prêmio de escassez tem gatilho (mão de obra requerida > disponível nos dados do SACCI, `tokens-valor.md:27`); faltam histerese e o modo de medir a mão de obra por "função".
- **s_max**: o teto é definido, mas falta dizer qual renda é a base de "renda anual do titular" e como verificar o teto sem ligar as chaves (#49). Não está claro se os VT pré-comprometidos contam no teto.
- **Cuidado por titularidade**: "—". Não são definidas as horas por dependente, nem se os VT de cuidado sofrem a dedução d e entram no fechamento.
- **FAA, classes de 0,8 a 1,5**: não há critério para atribuir bens a classes (só existe o campo `Item.ImpactClass`).
- **η**. Fração do avanço viável em cada revisão da cesta. O valor de referência é 0,5. A resposta da procura é estimada separadamente por bem. P começa em P* na entrada do item e é preservado entre revisões.
- **k_s, 3 dias**. Um só limite para todos os bens pode gerar alertas mesmo com produção adequada. No [ensaio de estoques](prototipos/equilibrium-cost/RESULTS.md), um bem durável com sete dias de estoque de segurança dispara o alarme de três dias em condições normais. O protótipo também testa limites por classe, a custo de plano e com registros de perdas.
- **Limiar de replanejamento setorial, 5%**: "proporções setoriais" não tem métrica, base nem classificação setorial em nenhum documento.
- **Função objetivo**: o valor de referência, "horas ponderadas por penosidade" (`Parametros.md:32`; c = l ∘ w em `Algoritmos.md:52`), exige pesos de penosidade que nenhum documento define. Não é calculável.
- **Limites físicos "por esfera"**: não há regra de como os limites por esfera entram em R x ≤ r quando x é nacional, por bem.
- **Mínimos "por domínio"**: só alimentação existe, e só com 2.100 kcal, a cifra de planejamento em emergências (#15); não há vetor m.
- **r = 2**: "insumo crítico" não é definido (só o nó crítico é), nem "capacidade substituta autorizada".
- **Fundo de reserva, 3–5%.** A base é Σh, o saque preserva p_r e a recomposição tem prazo T_rep. A fração é votada com cada plano diante do erro medido. A suficiência da faixa de referência é a hipótese do teste #19.
- **D_max**: não há valores para região e país.
- **n_p**: a seleção é sorteio entre as credenciais de voto da esfera, com semente pública (`Democracia Direta Digital.md:89`; `VoteSystem.md:37`, `:46`). Faltam como a semente vira amostra, a estratificação e como se escolhe n_p dentro de 50–200.
- **V_max**: o alcance é ambíguo, e a estimativa de contestações exige um histórico que não existe no começo (#44).
- **ε (esfera)**: calculável na leitura literal; falta a alocação ao nível do nó (#06).
- **Tolerância de divergência, 0,1%**: a métrica não é definida (por entrada? qual norma? quais saídas?), não faz sentido para ordens e apurações, e a comparação é por hashes (#54).
- **Granularidade mínima de agregação, 100 pessoas**: definida só para o consumo.
- **T_a**: existem o campo `PlanVersion.Cause` (voto | replanejamento | choque, `SACCI-Core.md:31`) e exemplos em `SACCI.md:66`; falta o critério do que conta como choque.
- **k_c**: o conjunto comparável é o mesmo bem, com ≥ 3 nós (`Algoritmos.md:116`); faltam o caso MAD = 0 e a heterogeneidade de tecnologia e região (#33).
- **E, 3–10%**: a "fórmula votada" de alocação nunca é dada, e a definição de E é ambígua (#23).
- **n, m**: "estagnação de coeficientes" (o que conta como melhora) não é definida.
- **T_p, n_e**: "demanda sustentada" e "nível de atendimento ≥ meta" para um bem novo não são definidos.
- **Prêmio ao inovador**: faltam o método de atribuição e o horizonte (#29).
- **Balanço externo e teto de conversão**: os dois têm sentido claro; o "—" só indica que não há valor de referência. A lacuna operacional está na regra de conversão de saldos monetários em VT (`Comercio Exterior.md:21`, "regra votada").

### Constantes usadas nos documentos e ausentes de Parametros.md

- De [Algoritmos](Algoritmos.md):
  - o período de retrospecto p da capacidade (`Algoritmos.md:135`);
  - o fator 1,5 da capacidade (`Algoritmos.md:135`);
  - a tolerância de quantidade da partida dobrada e o prazo de confirmação (`Algoritmos.md:133`);
  - "≥ 3 nós" (`Algoritmos.md:134`);
  - "≥ 2 períodos" (`Algoritmos.md:136`).
- [Parâmetros](Parametros.md) classifica como sujeitos a votação os valores para os quais não há referência empírica. É o caso de p_r e T_rep (reserva), J e τ_u (inovação), T_e (novo sorteio do CDT), T_m (revisão da minuta), a_s (auditoria), T_i (inelegibilidade no nó) e da tabela de equipe por nível de cuidado ou unidade de capacidade para os serviços gratuitos. A ausência de um valor de referência, por si só, não caracteriza lacuna operacional.
- Prazos que os documentos chamam de "prazo fixo" sem dar valor:
  - arbitragem de nó crítico (`Verificacao e Incentivos.md:42`);
  - reivindicação de inclusão em esfera (`Democracia Direta Digital.md:26`);
  - contestação de ordens (`Governanca e Privacidade.md:19`). Um painel sorteado propõe a decisão, que vigora por padrão. A votação ocorre por exceção.
- O prazo de convergência dos nós com coeficientes piores que os comparáveis é T_cv (`Verificacao e Incentivos.md:51`, `Parametros.md:61`), votado e sem valor de referência.
- A janela da opção popular (`VoteSystem.md:45`).
- As horas de auditoria são cobertas pela dedução. O sorteio de auditorias depende do parâmetro a_s (`Verificacao e Incentivos.md:23`, #28).
- O limiar de reincidência para suspender o direito de uso é L_r, votado e sem valor de referência (`Parametros.md:61`). A regra de [Cooperativas](Cooperativas.md) define o destino dos meios e a situação dos trabalhadores. Cabe ao CDT publicar a revisão, com decisão por exceção.
- As quantidades dos direitos dos Mínimos (`Distribuicao.md:10`).
- O tamanho da "primeira tiragem", que define o limiar do pré-compromisso (`Inovacao e Entrada.md:28`; `Glossario.md:89`).
