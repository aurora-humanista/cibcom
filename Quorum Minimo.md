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

- Se não há decisão, o Corpo Deliberativo Técnico (CDT) revisa as opções à luz dos resultados publicados (distribuição de preferências, recomendações dos minipúblicos, contestações) e convoca nova rodada. A nova rodada repete os passos 1 a 5 do fluxo de [VoteSystem](VoteSystem.md) §4.1: publicação das opções revistas com as suas simulações, nova janela para opções populares, novo minipúblico e votação. Uma opção popular que já esteve na cédula continua nas rodadas seguintes sem reunir assinaturas de novo, e o grupo proponente pode revisá-la; opções populares novas entram com as assinaturas.
- Após **R rodadas** sem decisão (parâmetro; valor de referência R = 3), o CDT responsável é **dissolvido automaticamente** e novas eleições ou sorteio são convocados na esfera. A esfera escolhe o novo CDT pelo método que já usa ([Democracia Direta Digital](Democracia%20Direta%20Digital.md) §4.1), no prazo T_e, contado da dissolução (parâmetro votado, sem valor de referência); vencido o prazo sem escolha, um sorteio entre os habilitados completa o corpo.
- O novo CDT delibera e formula novas opções. Se, decorridas novamente R rodadas, ainda não houver decisão, a opção **mais próxima do consenso** é validada provisoriamente e novas eleições para o CDT são convocadas de qualquer modo, no mesmo prazo T_e.

"Mais próxima do consenso" é definida como a opção que maximiza a soma, sobre todas as demais opções, das margens de vitória em confronto par a par (critério de Copeland ponderado). A opção implícita o₀ ("nenhuma das opções") entra nesses confrontos, mas não concorre à validação provisória: enquanto não há decisão, o plano vigente já continua (§4), e validá-la não mudaria nada. A definição é pública e computada pelas implementações independentes do SACCI ([Algoritmos](Algoritmos.md) §6).

## 3. Validação provisória

Uma decisão validada provisoriamente vigora com as mesmas consequências de uma decisão válida, mas é obrigatoriamente resubmetida a voto na rodada seguinte de plano, com o novo CDT.

## 4. Prazos

O processo é digital. A janela de votação de uma rodada dura T_r dias (parâmetro; referência 5 a 10 dias), e a rodada inteira, com os 15 dias de preparo de [VoteSystem](VoteSystem.md) §4.1, de 20 a 25 dias. R rodadas levam de 60 a 75 dias, e o caminho de 2R rodadas, de 120 a 150 dias, mais o prazo T_e da escolha do novo CDT entre as duas séries de rodadas (§2). O passo 1 da primeira rodada ocorre com antecedência suficiente para que R rodadas caibam antes do fim do período do plano vigente. Durante a ausência de decisão sobre um novo plano, o plano vigente continua a ser executado e replanejado pelo SACCI dentro dos seus próprios limites; se o impasse passa do fim do seu período, o SACCI decompõe as ordens do período seguinte do plano de médio prazo vigente ([Planos de Produção](Planos%20de%20Producao.md) §1), com as metas finais, os limites e as tabelas do último plano de curto prazo votado.

## 5. Efeito sobre a deliberação

A regra cria incentivo para que os ramos do CDT façam concessões entre si e incorporem a opinião popular já na elaboração: o custo de apresentar opções que a população rejeita é a perda do mandato. As recomendações dos minipúblicos e a publicação das distribuições de preferência a cada rodada fornecem ao CDT a informação para convergir.
