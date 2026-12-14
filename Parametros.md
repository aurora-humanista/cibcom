# Parâmetros

Todos os parâmetros quantitativos do modelo são votados de uma vez, na **lei de parâmetros**, em pacote único com o plano de curto prazo, com valores padrão herdados do período anterior ([Democracia Direta Digital](Democracia%20Direta%20Digital.md), 7.1). Esta tabela é a lista canônica: símbolo, significado, quem o fixa, valor de referência para simulação e documento em que é usado. Os valores de referência **não são recomendações**: são pontos de partida para o [Programa de Verificação](Programa%20de%20Verificacao.md). Quando uma regra pede um número que nenhuma fonte dá, o parâmetro entra como votado e sem valor de referência (—); isso é deliberado, porque o modelo fixa quem decide e por qual regra, e não o número. **Anterioridade:** uma mudança votada nas regras de renda (os multiplicadores mᵢ e as tabelas de prêmio, o cuidado por titularidade, B e a sua regra de crescimento, a fração d quando é votada, os tetos e prazos de poupança) só vigora a partir do plano seguinte ao da votação; o que muda a cada plano são as quantidades (metas finais, limites, total de investimento, Mínimos e tabela de equipe) e os valores que o SACCI calcula pelas regras em vigor, como d quando é a variável de fechamento.

## Distribuição

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| d | Taxa de dedução social | Calculado pelo SACCI dados m, B, Q — ou votado, com Q/B ajustados | 0,35–0,50 (a medir com dados reais) | Planos de Produção §6 |
| B (= b · renda mediana) | Renda social básica por cidadão | Votado (b) | b = 0,3–0,5 | Tokens de Valor §3 |
| Suplementos de B | Para idade e deficiência, por avaliação | Votado (tabela) | — | Tokens de Valor §3 |
| mᵢ | Multiplicador de renda | 1 por padrão; prêmios tabelados | penosidade 1,1–1,5; escassez 1,1–1,3; criticidade 1,2 | Tokens de Valor §2 |
| Prêmio por alteração | Por tipo (hora extra, turno, antecipação, intensificação) | Votado (tabela) | 1,25–1,5 sobre as horas afetadas | Verificação e Incentivos §3 |
| s_max | Teto de poupança finalista (× renda anual) | Votado | 0,5 | Tokens de Valor §4 |
| T_s | Prazo máximo de cada parcela poupada | Votado | 24 meses | Tokens de Valor §4 |
| Cuidado por titularidade | Horas fixas por dependente, por faixa/avaliação | Votado (tabela) | — | Tokens de Valor §6 |

## Custos sociais

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| FAAⱼ | Fator de Ajuste Ambiental por classe de impacto, normalizado | Votado (classes) | classes de 0,8 a 1,5 antes da normalização | Planos de Produção §5.2 |
| Ganho g do custo de equilíbrio | Resposta à diferença relativa entre procura estimada e entrega efetiva | Votado | 0,1–0,3 por dia, com 0,2 nos testes | Planos de Produção §5.3 |
| Limite de variação (Δ_max) | Variação máxima do pedido em VT por bem | Votado | ±10% por dia | Algoritmos §4 |
| η | Fração do avanço estimado vantajoso na revisão conjunta da cesta, com `0 < η ≤ 1` | Votado | 0,5 | [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) §2 |
| Limiar de replanejamento setorial | Variação de proporções setoriais que exige decisão por exceção | Votado | 5% | Planos de Produção §7 |

## Plano e restrições

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| Função objetivo | Critério do otimizador e pesos | Votado com o plano | minimizar horas ponderadas por penosidade s.a. mínimos e limites | Planos de Produção §3 |
| Horizonte de investimento e g | Datas de revisão, custo terminal e correção de produtividade quando se usam técnicas de hoje | Critério votado com o plano e estimativas publicadas | 6 anos, revisão anual, fim do serviço no ano 6 e 2% ao ano no [exemplo](prototipos/investimentos/GUIA.md) | [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md) |
| Limites físicos | Tetos de emissões, água, materiais, solo, por esfera | Votado | por esfera | Planos de Produção §2 |
| Mínimos; tabela de equipe | Níveis de atendimento por domínio; equipe por unidade de capacidade (leito, consultório-turno, turma) em cada nível dos serviços gratuitos | Votado, com base nos padrões dos Mínimos Cibercomunistas | por domínio; — | Mínimos Cibercomunistas; Verificação e Incentivos §3 |
| r | Redundância mínima de fornecedores de insumos críticos | Votado | 2 | Verificação e Incentivos §3 |
| Fundo de reserva; p_r; T_rep | Fração das horas totais do plano do período (Σᵢ hᵢ) para reserva material e absorção de erro; piso da reserva de cada insumo; prazo de recomposição depois de um saque | Votado (a fração, com cada plano, à vista do erro medido nos anteriores) | 3–5% (partida); —; — | Planos de Produção §6; SACCI §5 |

## Democracia

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| q | Fração mínima de participação para quórum | Votado | 0,5 | Quórum Mínimo §1 |
| a, a' | Adesão mínima (1ª preferência; duas primeiras) | Votado | 0,3; 0,5 | Quórum Mínimo §1 |
| R, T_e | Rodadas sem decisão por série até a dissolução do CDT e prazo para sortear a nova composição a partir da dissolução | Votado | 3 e prazo a definir na esfera | Quórum Mínimo §2 |
| T_r | Duração da janela de votação de uma rodada | Votado | 5–10 dias | Quórum Mínimo §4 |
| Assinaturas para opção popular / iniciativa / recall | Fração do eleitorado da esfera | Votado | 1–2% | Democracia Direta Digital §6, §4 |
| T_c, f_c | Prazo e fração para contestar decisão por exceção | Votado | 15 dias; 2% | Democracia Direta Digital §7.2 |
| D_max | Teto de delegações por pessoa | Votado | 50 (célula) / 500 (município) | Democracia Direta Digital §7.3 |
| n_p | Tamanho do minipúblico | Votado | 50–200 por esfera | Democracia Direta Digital §7.4 |
| V_max | Teto de votações por cidadão por mês | Votado | 4 | Democracia Direta Digital §7.5 |
| ε | Limiar de variação de fluxo para atribuição de esfera | Votado | 1% | Democracia Direta Digital §3 |
| Mandato dos corpos técnicos; T_i | Duração e rotação; inelegibilidade, no nó, de quem tinha mandato eleito no conselho de um nó que perdeu o direito de uso | Votado | 2 anos, rotação de 1/2 por ano; — | Democracia Direta Digital §4; Cooperativas (conformidade operacional) |

## SACCI e verificação

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| k | Implementações independentes do núcleo | Votado | 3 | Governança e Privacidade §1.2 |
| Tolerância de divergência | Entre implementações | Votado | 0,1% | Governança e Privacidade §1.2 |
| Granularidade mínima de agregação | Menor população reportada isoladamente | Votado | 100 pessoas | Governança e Privacidade §2.2 |
| T_a; a_s; L_r; T_cv | Prazo de resposta do conselho a alteração; fração dos nós auditada por sorteio a cada período; limiar de reincidência (registros falsos ou descumprimentos) que dispara a revisão do direito de uso; prazo para um nó convergir aos comparáveis | Votado | 48 h (choque) / 10 dias (ordinário); —; —; — | Verificação e Incentivos §3; §2; Cooperativas (conformidade operacional); Verificação e Incentivos §5 |
| Previsões de obras | Independência, classe de eventos, fonte de confirmação, combinação de notas e tratamento de histórico curto | Regra pública votada | 2 grupos sem interesse direto, 4 observações iniciais de erro 0,25 e fator 10 no [teste](prototipos/investimentos/GUIA.md) | [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md) |
| Períodos de apuração | Estoques/produção; horas/renda | Votado | diário; mensal | SACCI §2.2 |
| k_c | Limiar (em MAD) para anomalia de coeficiente | Votado | 3 | Algoritmos §9 |
| k_s | Períodos de consumo em estoque que caracterizam superprodução | Votado | 3 | Algoritmos §9 |
| ε_x, ε_H | Tolerâncias de convergência dos métodos iterativos | Técnico, publicado | 10⁻⁶ | Algoritmos §1–§2 |
| w_min | Peso mínimo no sorteio ponderado da fila de experimentação | Votado | equivalente a 5% do maior compromisso | Algoritmos §7 |

## Inovação e entrada

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| E; f_g; f_p | Orçamento de experimentação (fração das horas e insumos por setor); fração de cada orçamento setorial que forma o fundo geral; fração do orçamento reservada, antes do sorteio, aos projetos seguintes de inovadores premiados | Votado (E é uma das opções da cédula) | 3–10%; —; — | Inovação e Entrada §§1, 7 e 8 |
| n, m | Períodos de P/P* > 1 e de estagnação de coeficientes para elevar E no setor | Votado | 3; 6 | Inovação e Entrada §1 |
| T_v | Prazo de veto | Votado | 15 dias | Inovação e Entrada §2 |
| Prazo do pré-compromisso | | Votado | 60 dias | Inovação e Entrada §3 |
| T_p, n_e | Prazo do piloto; períodos de demanda sustentada | Votado | 12 meses; 3 | Inovação e Entrada §4 |
| Tempo protegido | Fração das horas de cada conselho para experimentação interna | Votado | 5% | Inovação e Entrada §5 |
| Prêmio ao inovador; J; τ_u | Fração das horas economizadas; teto; janela de períodos em que elas se medem; tolerância sobre o mínimo técnico na comparação do nó sem comparáveis e na base do seu prêmio | Votado | 10%; teto = 2 × renda anual mediana; —; — | Inovação e Entrada §8; Verificação e Incentivos §4 |

## Comércio exterior

| Símbolo | Significado | Fixado por | Referência | Documento |
|---|---|---|---|---|
| Balanço externo | Exportações, importações, saldo-alvo, reservas | Votado com o plano | — | Comércio Exterior §1 |
| e | Moeda estrangeira por hora exportada | Observado, publicado | — | Comércio Exterior §2 |
| Teto de conversão | Saldos monetários convertidos em VT na transição | Votado | — | Comércio Exterior §3 |

## Revisão da cesta de consumo

| Parâmetro | Significado | Fixado por | Referência inicial | Documento |
|---|---|---|---|---|
| Intervalo de revisão | Tempo entre revisões regulares da cesta | Votado | 180 dias | [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) §4 |
| W | Período observado até a revisão, até o limite de um intervalo | Votado | 90 dias | [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) §2 |
| ε̂ⱼ | Elasticidade positiva usada para estimar a resposta da procura de cada bem | Estimada e publicada com a fonte | Por bem, com análise de sensibilidade | [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) §2 |

Os valores da grade de [convergence-br](prototipos/convergence-br/GUIA.md) são ilustrativos.
O ajuste diário da loja e o redespacho em caso de choque têm calendários próprios.

## Elaboração do plano e conselhos técnicos setoriais

| Regra | O que a esfera fixa antes do processo | Referência |
| --- | --- | --- |
| T_m | Duração da revisão da minuta, com prazos para emendas, complementação, resposta, contestação e correção. A janela antecede os 15 dias de preparo da cédula | [Elaboração do plano](Elaboracao%20Democratica%20do%20Plano.md#4-calendário-e-responsabilidade) |
| Habilitação | Competências por função, mínimo por competência, critérios de experiência dos avaliadores, prazos de inscrição, impugnação e recurso, validade da lista e prazo de reposição de vagas descobertas | [Provas de aptidão](Provas%20de%20Aptidao.md) |
| Composição | Vagas e suplências por função, ordem dos sorteios e composição das bancas. O painel cidadão segue a regra dos minipúblicos | [Sorteio por função](Algoritmos.md#12-sorteio-dos-conselhos-técnicos-setoriais) |

A população vota essas regras. Os valores ainda sem referência precisam constar do calendário e do edital antes da abertura do processo correspondente. Uma alteração dos critérios de habilitação vale para a edição seguinte.
