# Quórum Mínimo

É necessário um quórum mínimo para que uma decisão seja validada: se não há consenso substancial, não há decisão. Este documento define formalmente a regra e suas consequências.

## 1. Definição

Seja uma votação com opções O = {o₁, …, oₖ}, votantes V (com preferência ordenada sobre O) e eleitorado E da esfera. Uma opção oᵢ é **validada** se e somente se:

1. **Condição de maioria (Condorcet).** Para toda outra opção oⱼ, o número de votantes que preferem oᵢ a oⱼ é maior que o número que prefere oⱼ a oᵢ.
2. **Condição de quórum.** |V| ≥ q · |E|, onde q é a fração mínima de participação (parâmetro da lei de parâmetros).
3. **Condição de adesão.** A opção oᵢ é a primeira preferência de pelo menos uma fração a (parâmetro) dos votantes, ou está entre as duas primeiras preferências de pelo menos uma fração a' (parâmetro).

Se nenhuma opção satisfaz as três condições, **não há decisão** nessa rodada. Votos delegados contam em |V| pelo delegado (a delegação não é transitiva e não vale para planos, lei de parâmetros, recall e dissolução). Abstenção e voto em branco contam para |V| apenas se o votante registrou participação; um voto em branco expressa preferência por "nenhuma das opções" e é tratado como opção implícita o₀ na condição 1.

A condição 3 impede que uma opção Condorcet-vencedora mas fracamente apoiada (todos a colocam em segundo) seja validada sem adesão real; a condição 1 impede que a fragmentação de opções manipule o resultado.

## 2. Rodadas e dissolução

- Sem decisão, o CDT revisa as opções à luz das preferências, recomendações, emendas e contestações publicadas. Se introduzir compromissos que ainda não passaram por consulta, aplica-se a [revisão dos pontos novos](Elaboracao%20Democratica%20do%20Plano.md#4-calendário-e-responsabilidade). Cada nova rodada repete os passos 1 a 5 de [VoteSystem](VoteSystem.md) §4.1. Uma opção popular já admitida pode ser revista e permanece sem novas assinaturas. Novas opções populares precisam das assinaturas.
- Após **R rodadas** sem decisão (referência de 3), dissolve-se automaticamente o CDT da esfera. O novo sorteio por função, entre habilitados, ocorre no prazo votado T_e a partir da dissolução. A [regra de reposição](Elaboracao%20Democratica%20do%20Plano.md#2-composição-e-mandato) exclui os integrantes da composição dissolvida da reposição imediata. Se a lista se esgotar, a esfera reabre a habilitação para as [vagas descobertas](Provas%20de%20Aptidao.md#6-vagas-descobertas).
- O novo CDT formula as opções da segunda série. Se também decorrerem R rodadas sem decisão, a opção **mais próxima do consenso** é validada provisoriamente. O CDT volta a ser dissolvido e o mesmo processo de sorteio se repete no prazo T_e.

"Mais próxima do consenso" é definida como a opção que maximiza a soma, sobre todas as demais opções, das margens de vitória em confronto par a par (critério de Copeland ponderado). A opção implícita o₀ ("nenhuma das opções") entra nesses confrontos, mas não concorre à validação provisória: enquanto não há decisão, o plano vigente já continua (§4), e validá-la não mudaria nada. A definição é pública e computada pelas implementações independentes do SACCI ([Algoritmos](Algoritmos.md) §6).

## 3. Validação provisória

Uma decisão validada provisoriamente vigora com as mesmas consequências de uma decisão válida, mas é obrigatoriamente resubmetida a voto na rodada seguinte de plano, com o novo CDT.

## 4. Prazos

A [revisão da minuta](Elaboracao%20Democratica%20do%20Plano.md) leva T_m antes da publicação oficial. A partir dessa publicação, cada rodada inclui 15 dias de preparo e T_r dias de votação (referência de 5 a 10 dias). Com R = 3, o tempo das rodadas é de 60 a 75 dias para uma série e 120 a 150 para duas. Somam-se as janelas de revisão efetivamente abertas, os atrasos por retificação e, entre séries, o tempo de recomposição do CDT. O calendário deve prever a revisão inicial e R rodadas antes do fim do plano vigente. Durante o impasse, continua o plano em vigor. Se o período terminar, o SACCI usa o plano de médio prazo vigente ([Planos de Produção](Planos%20de%20Producao.md) §1), com as metas finais, os limites e as tabelas do último plano de curto prazo votado.

## 5. Efeito sobre a deliberação

A regra cria incentivo para que os ramos do CDT façam concessões entre si e incorporem a opinião popular já na elaboração: o custo de apresentar opções que a população rejeita é a perda do mandato. As recomendações dos minipúblicos e a publicação das distribuições de preferência a cada rodada fornecem ao CDT a informação para convergir.
