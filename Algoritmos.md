# Algoritmos

Definições operacionais dos algoritmos referidos na documentação. Notação em [README](README.md). Toda implementação do núcleo ([SACCI-Core](SACCI-Core.md)) deve reproduzir estes resultados a partir dos mesmos dados públicos; as implementações independentes são comparadas sobre eles.

## 1. Balanço material (produção bruta)

Dado o vetor de produção final y (n bens) e a matriz de coeficientes técnicos A (a_ij = quantidade do bem i por unidade do bem j), a produção bruta x satisfaz x = Ax + y, isto é, x = (I − A)⁻¹y.

**Condição de existência.** A economia é produtiva (Hawkins–Simon): o raio espectral ρ(A) < 1. O SACCI verifica ρ(A) a cada atualização de A; ρ(A) ≥ 1 significa que algum ciclo produtivo consome mais do que produz e é publicado como anomalia estrutural.

**Gauss–Seidel esparso.**
```
x ← y                                  # chute inicial
repita
    para i = 1..n:
        s ← y_i
        para cada (j, a_ij) na linha i de A (apenas não nulos):
            s ← s + a_ij · x_j         # usa x_j já atualizado nesta iteração se j < i
        x_i ← s
até max_i |x_i − x_i^anterior| / max(1, x_i) < ε_x
```
Custo por iteração: O(nnz(A)). Convergência garantida para A ≥ 0 com ρ(A) < 1. Referência: ε_x = 10⁻⁶; iterações típicas < 50.

## 2. Horas embutidas (valores-trabalho)

Com l o vetor de horas diretas por unidade, as horas embutidas H satisfazem H = l + HA (H é vetor-linha), isto é, H = l(I − A)⁻¹.

**Iteração de Jacobi (Cockshott–Cottrell).**
```
H ← l
repita
    anterior ← cópia(H)
    para j = 1..n:
        H_j ← l_j + Σ_i anterior_i · a_ij   # coluna j de A (não nulos)
até max_j (|H_j − anterior_j| / max(H_j, anterior_j)) < ε_H   # 0/0 vale 0
```
O incremento é calculado entre duas iterações distintas, com A e l não negativos. Registra-se também o resíduo H − l − HA. A reposição dos meios de produção desgastados entra em A como coeficiente de depreciação física (unidades de máquina consumidas por unidade de produto), de modo que H já inclui a reposição. A [Contabilidade Social Geral](Contabilidade%20Social%20Geral.md#5-como-a-conta-local-se-liga-ao-plano-inteiro) explicita como agregar as horas e verificar Hy = lx. Horas de formação entram como l de um "bem" formação consumido pelo trabalho qualificado, quando a LM do item o declara.

## 3. Otimização sob restrições (programação linear)

Quando há técnicas alternativas para um mesmo bem, substitutos ou restrições físicas ativas, o plano é o problema:

```
minimizar   c · x
sujeito a   (I − A) x ≥ y            # atende a produção final
            R x ≤ r                  # limites físicos por esfera (emissões, água, materiais, solo)
            L x ≤ h                  # horas disponíveis por qualificação e região
            M x ≥ m                  # níveis mínimos (Mínimos Cibercomunistas)
            x ≥ 0
```
- Cada técnica alternativa é uma coluna própria (o mesmo bem pode ter várias colunas; y é atendido pela soma).
- c é a função objetivo votada: horas totais (c = l), horas ponderadas por penosidade (c = l ∘ w), emissões, ou combinação com pesos publicados.
- Resolução por simplex esparso ou pontos interiores. Os **valores duais** das restrições ativas (custo de oportunidade, em unidades de c, de relaxar cada limite em uma unidade) são publicados com o plano.
- Infactibilidade é resultado válido e público: indica que os mínimos e limites votados não cabem na capacidade; o CDT deve submeter opções que os relaxem ou que ampliem capacidade.

### 3.1 Investimentos em várias etapas

Quando uma obra é indivisível, a escolha inclui decisões discretas. Para um horizonte finito, represente por s o estado de abertura do período t, inclusive o que se sabe nessa data. O conjunto Aₜ(s) contém as combinações de ações que respeitam as entregas, as janelas e todos os limites do período. Cada ação a define o estado físico seguinte, antes da próxima observação z. O cálculo de referência para horas esperadas é

```text
V_T(s)    = custo terminal explicitado para o estado s
Qₜ(s,a)   = horasₜ(s,a) / (1 + g)^t + Σ_z Pr(z | s,a) Vₜ₊₁(s' de s,a,z)
Vₜ(s)     = mínimo de Qₜ(s,a) entre a ∈ Aₜ(s)
```

O primeiro período tem t = 0. As parcelas, inclusive a terminal, estão em horas trazidas a essa data. As horas de cada ação incluem a produção necessária para manter os serviços durante a obra. Se g corrige o crescimento da produtividade em coeficientes de hoje, não se reaplica esse mesmo ganho a coeficientes futuros já corrigidos. No exemplo, o horizonte termina junto com o serviço contratado e o custo terminal é zero.

Só entram na soma ramos de probabilidade positiva. Um ramo obrigatório inviável tem custo infinito. Se faltar continuação admissível, a versão é inviável. A ação antecede a próxima observação, de modo que não se pode escolher uma obra diferente para dois futuros ainda indistinguíveis. Refaz-se o cálculo ao chegar informação nova.

O custo adicional de impor a ação a é Qₜ(s,a) − Vₜ(s). O custo de retirar uma opção é o mínimo sem ela menos Vₜ(s). Uma comparação entre alternativas discretas requer refazer as combinações. Somar ao resultado os valores duais de recursos que já limitaram essas escolhas contaria duas vezes o mesmo sacrifício. Em problemas grandes, publicar o melhor plano viável, o limite conhecido e a diferença entre os dois quando a otimalidade ficar em aberto.

A regra de revisão está em [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md). O [experimento](prototipos/investimentos/GUIA.md) compara a recorrência com uma enumeração dos caminhos completos em instâncias pequenas.

## 4. Custos sociais

**Custo de plano.** P*_j = FAA_j · H_j.

**Normalização do FAA.** Dados os fatores brutos f_j votados por classe de impacto (f_j = 1 para a classe neutra):
```
λ ← (Σ_j H_j Q_j) / (Σ_j f_j H_j Q_j)
FAA_j ← λ · f_j
```
Recomputado a cada replanejamento (Q muda). Propriedade: Σ_j FAA_j H_j Q_j = Σ_j H_j Q_j.

**Custo de equilíbrio na loja.** Para cada bem e dia, A é a entrega utilizável, R a retirada efetiva, f a fração do expediente com estoque e T a parte de R registrada como substituição. Se não houver essa distinção, use T = 0 e publique a limitação. Estime a procura pelo ritmo observado, somando as substituições uma única vez. A estimativa pressupõe chegadas aproximadamente uniformes no período. Só as retiradas efetivas destroem VT.
```
se f = 0 ou A = 0: manter P_j(t), sinalizar ruptura de oferta e omitir o desvio
senão: D_est ← (R − T) / f + T
       Δ ← clamp(g · (D_est − A) / A, −Δ_max, +Δ_max)
       P_j(t+1) ← P_j(t) · (1 + Δ)     # P_j(0) = P*_j na entrada do item
```
**Revisão da cesta.** O SACCI aplica a regra de [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md). Por bem, divide os VT cancelados na janela pelas unidades efetivamente retiradas e pelo FAA vigente. Com as elasticidades estimadas, compara as trocas simultâneas sob as restrições de §3. Entre a cesta viável q e a candidata y, avança até a fração α em que cessa o ganho marginal estimado, no máximo até y. Aplica `Q_proposta = q + η·α·(y − q)`, resolve §3 para essa cesta e refaz a normalização e o fechamento (§5). P/P* fica como indicador. A convergência é objeto do [Programa de Verificação](Programa%20de%20Verificacao.md).

## 5. Fechamento e taxa de dedução

Dados m, h, B, N, ΔS, FAA, H, Q:
```
consumo_individual ← Σ_j FAA_j H_j Q_j
renda_bruta        ← Σ_i m_i h_i
d ← 1 − (consumo_individual + ΔS − B·N) / renda_bruta
```
Validações publicadas: 0 ≤ d < 1; d · renda_bruta ≥ horas dos fundos comuns (investimento líquido, reserva, administração, Mínimos, B·N, cuidado). Se a segunda falha, o plano é infactível no fechamento e volta ao CDT. Se a lei de parâmetros fixa d, resolve-se para Q (escalar o vetor de consumo individual) ou para B, conforme a variável declarada livre.

**Projeção de ΔS.** ΔS = S_nova − S_vencida − S_usada, onde S_vencida é conhecida (calendário de prazos) e S_nova e S_usada são projetadas por série temporal das contas; o fundo de reserva cobre o erro.

## 6. Apuração de votações

**Entrada.** Opções O = {o_1..o_k} mais o_0 ("nenhuma"); votos com preferência ordenada (ordenação parcial permitida: opções não listadas são empatadas abaixo das listadas); eleitorado E; participantes V.

```
para cada par (a, b): pref[a][b] ← nº de votos que colocam a acima de b
condorcet(o) ← ∀ b ≠ o: pref[o][b] > pref[b][o]
quorum ← |V| ≥ q · |E|
adesao(o) ← primeiras(o)/|V| ≥ a  ou  duas_primeiras(o)/|V| ≥ a'
validada(o) ← condorcet(o) ∧ quorum ∧ adesao(o)
```
Há no máximo uma opção validada. Se nenhuma, não há decisão. **Mais próxima do consenso** (usada após 2R rodadas): copeland(o) = Σ_{b≠o} (pref[o][b] − pref[b][o]), com b percorrendo todas as opções, inclusive o_0; vence o maior entre o_1..o_k (o_0 não concorre: sem decisão, o plano vigente já continua); empate resolvido por primeiras(o).

**Delegação.** Antes da contagem, cada voto delegado no tema da cédula é substituído pelo voto do delegado. A delegação **não é transitiva**: um delegado vota com os votos que recebeu diretamente e não pode redelegá-los. Votos delegados contam em |V|. Planos, lei de parâmetros, recall e dissolução não admitem delegação.

## 7. Sorteios auditáveis

Todo sorteio (minipúblicos, fila de experimentação e fundo geral, conselhos técnicos setoriais, bancas e painéis de fiscalização, auditorias, funções com mais candidatos qualificados do que o plano pede) usa uma semente pública verificável: hash da concatenação de contribuições publicadas com antecedência por várias partes (esferas, implementações do SACCI), revelada após o fechamento das inscrições. O sorteio é reproduzível por qualquer pessoa.

**Sorteio ponderado sem reposição** (fila de experimentação): pesos w_i = w_min + C_i, com C_i o compromisso em horas: VT comprometidos_i mais as horas da parte da tiragem que os nós a jusante com pedido registrado se comprometem a receber ([Inovação e Entrada](Inovacao%20e%20Entrada.md) §3, onde esse pedido equivale ao pré-compromisso e é limitado à quantidade do insumo substituído que o plano já destina ao nó no período da tiragem); sorteia-se sequencialmente com probabilidade w_i / Σ w, removendo o sorteado. Antes das extrações, os projetos seguintes de inovadores premiados aprovados nos testes recebem orçamento até a fração f_p, e o que eles não usam entra nas extrações; o fundo geral (fração f_g) faz as suas próprias extrações, pela mesma regra, entre as propostas que atravessam setores e as aprovadas que não saíram no seu setor ([Inovação e Entrada](Inovacao%20e%20Entrada.md) §§1 e 7). **Funções disputadas** ([Cooperativas](Cooperativas.md) §3.5.1): primeiro os candidatos qualificados vindos de setor que encolhe, depois os demais, cada grupo em extrações sem peso e sem reposição até preencher as vagas.

## 8. Grafo produtivo e nós críticos

Grafo G com nós produtivos e arestas de fluxo (i → j se i fornece a j). Nó crítico: **ponto de articulação** do grafo não dirigido subjacente (algoritmo de Tarjan, O(V + E)) **e** sem substituto autorizado nem fornecedor alternativo para o insumo que provê. A lista é recomputada a cada atualização do grafo e publicada; entrada e saída do regime especial seguem [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §4.

## 9. Detecção de anomalias

- **Partida dobrada.** Para cada `Transfer` de saída sem entrada correspondente (ou com quantidade divergente acima de tolerância) após o prazo de confirmação: anomalia, atribuída a ambos os nós até auditoria.
- **Coeficientes.** Para cada bem produzido por ≥ 3 nós e cada insumo: mediana e desvio absoluto mediano (MAD) dos coeficientes observados; nó com |coef − mediana| > k_c · MAD é sinalizado (k_c parâmetro; referência 3). Para o mesmo produto e etapa de entrega, o coeficiente observado é o consumo atribuído à produção concluída no período dividido pela quantidade aceita. Com quantidade aceita zero, o coeficiente fica em aberto e a ocorrência é apurada em separado.
- **Capacidade.** Capacidade declarada < máximo observado nos últimos p períodos → anomalia; capacidade declarada > 1,5 × máximo observado sem alteração de LM ou de equipamento registrada → sinalização para auditoria.
- **Giro.** Estoque acima de k_s períodos de consumo planejado → superprodução; custo de equilíbrio no limite superior com estoque zero por ≥ 2 períodos → subplanejamento (diagnóstico de mercado informal).

## 10. Atribuição de esferas por fluxos

Para uma proposta que altera o vetor y ou A, o SACCI calcula Δx (diferença de produção bruta com e sem a proposta) e marca as células cujos nós têm |Δx_j| / x_j > ε; junta as células do critério territorial; a esfera é a menor que contém todas ([Democracia Direta Digital](Democracia%20Direta%20Digital.md) §3).

## 11. Teto de atenção

Votações esperadas por cidadão por mês na esfera = (votações de plano e lei de parâmetros + contestações esperadas + recalls e iniciativas esperadas) / meses, com as contestações estimadas pela taxa histórica de contestação das decisões por exceção. Publicado com o plano; comparado a V_max.

## 12. Sorteio dos conselhos técnicos setoriais

Cada função tem vagas, uma lista de códigos de [habilitados](Provas%20de%20Aptidao.md) e uma ordem de processamento fixada no edital. A verificação de unicidade abrange todas as funções da mesma seleção. O código de inscrição vale só para esse processo. Os códigos elegíveis e os impedimentos por código são publicados após o encerramento dos recursos e antes da revelação da semente (§7).

1. Para cada função na ordem publicada, retire os códigos já selecionados, ordene os restantes por código e gere uma permutação uniforme sem reposição. Use a semente pública com identificação da edição, função e etapa. Preencha as vagas na ordem obtida.
2. Depois de preencher os titulares de todas as funções, repita o procedimento para os suplentes, observando o limite de suplências publicado por função. Cada pessoa só pode ocupar uma posição nessa seleção.
3. Publique as entradas, a versão do algoritmo, as permutações e o resultado por código. Registre vagas descobertas e convoque nova habilitação. Na substituição individual use a ordem de suplência da função. Aplica-se [novo sorteio](Elaboracao%20Democratica%20do%20Plano.md#2-composição-e-mandato) na destituição coletiva.

Entre os códigos ainda elegíveis na mesma extração a chance é igual. As notas, o local de trabalho e a prioridade de realocação de postos produtivos (§7) não alteram a probabilidade. A ordem de funções pode afetar quem concorre a várias delas, por isso é fixada antes das inscrições.
