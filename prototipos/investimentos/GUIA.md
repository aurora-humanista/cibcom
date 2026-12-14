# A ferrovia, o secador e a responsabilidade por uma escolha

Abra o [painel interativo](results/painel.html) no navegador. A página funciona localmente e contém os dados dos controles. O [resumo](results/resumo.md) traz as tabelas. A regra do Cibcom está em [Investimento e Responsabilidade](../../Investimento%20e%20Responsabilidade.md). O caso é sintético e independente da matriz brasileira de 69 bens.

## Uma experiência de dois minutos

1. Em **Carga real**, selecione **Ainda desconhecida**. O gráfico se limita aos dois primeiros anos. A sondagem desfavorável já chegou. Abra **Como o plano escolheu**. Compare conservar o leito e concluir a linha. A primeira escolha custa 573,54 h de agora em diante. A segunda custa 606,23 h.
2. Em **Decisão a executar**, escolha **Concluir a linha**. Revele a carga alta. Em relação a esperar, a decisão acaba poupando 151,79 h. Troque para baixa. Agora dá prejuízo. A desvantagem esperada de 32,69 h na data da escolha é a mesma nos dois casos.
3. Deixe a carga baixa e mude a sondagem para favorável. O plano recomenda concluir a linha. A economia final é de −205,66 h, embora o custo adicional da decisão na época seja zero. Abra os dados anuais para ver quando a linha foi desmontada e o aço voltou a ficar disponível.
4. Restaure o exemplo. Escolha **20 ou 100 lotes** e desmarque e marque **Permitir ramal**. Com o ramal disponível, uma sondagem desfavorável permite combinar a nova linha curta e o secador. A seção [Iniciativa](results/painel.html#iniciativa) desconta o custo de descobrir se o ramal é viável.
5. Em [Responsabilidade](results/painel.html#contas), compare os cinco registros, mude o prazo de devolução e veja quando compensa ao autor exagerar uma estimativa. Esses testes usam hipóteses próprias, independentes dos controles da primeira seção.

## O que se exige em todos os caminhos

Transportar a carga inteira, no ano correspondente, e secar a mesma quantidade de grãos. No começo há estrada e um secador antigo. Não há ferrovia. Os seis anos são um contrato fechado sem outra utilização ou valor residual ao fim. O painel compara trabalho para essas entregas. Não atribui valor aos serviços entre si.

No começo de cada ano há seis equipes de construção e até 500 horas de trabalho ao todo. Equipe é uma restrição de disponibilidade de especialidade, separada do tempo total. Começam livres seis lotes de aço, sem reposição externa. A tabela indica o uso durante a construção. As horas anuais incluem o serviço e a manutenção.

| Ação | Equipes | Aço novo | Trabalho da obra | Consequência |
|---|---:|---:|---:|---|
| Preparar o leito | 6 | 3 | 90 h | Cria a base para uma das linhas |
| Conservar o leito | 0 | 0 | 6 h | Adia em um ano a escolha do traçado |
| Terminar a linha sobre a base | 6 | 2 | 110 h | Transporta até 100 lotes por ano e exige 46 h anuais de manutenção |
| Fazer o ramal sobre a base | 3 | 1 | 42 h | Transporta até 42 lotes por ano e exige 12 h anuais de manutenção |
| Trocar o secador | 3 | 2 | 31 h | A secagem cai de 30 h para 12 h por ano |
| Desmontar base, ramal ou linha | 1 | 0 | 12 h | Interrompe o uso imediatamente e devolve, respectivamente, 2, 3 ou 4 lotes de aço no fim do ano |

Cada lote exige 3 h por estrada e 1 h de trem. A carga acima da capacidade ferroviária segue por estrada. Obras novas só prestam serviço no ano seguinte. Pode-se construir o secador junto com uma etapa ferroviária se couberem todas as restrições. Nunca se reutiliza no próprio ano o aço recuperado no fim dele. Depois de desmontar pode-se recomeçar com o que restou. Uma linha ativa tem dois regimes possíveis, operar com manutenção ou desmontar. O modelo não contém uma terceira técnica de armazenar a linha pronta sem manutenção. Uma base ainda em aberto ao final do contrato exige desmontagem.

## Qual informação chega quando

- **Ano 1.** A carga é de quarenta lotes neste ano e no próximo. A chance inicial de cem lotes por ano do terceiro em diante é de 65%. A outra hipótese é de oito lotes anuais.
- **Ano 2.** Uma sondagem distingue as duas hipóteses com 80% de acerto condicional em cada uma. Conjuntamente, sondagem ruim e carga baixa têm massa 0,28. Ruim e alta, 0,13. Boa e baixa, 0,07. Boa e alta, 0,52. A chance de carga alta passa a 0,13 / 0,41 = 31,71% ou a 0,52 / 0,59 = 88,14%, conforme a sondagem.
- **Do ano 3 ao 6.** Chega a primeira encomenda do contrato de quatro anos. A quantidade se repete até o fim e independe da obra. Perde-se essa possibilidade de conferência se a demanda depender do transporte escolhido.

As comparações usam a soma de horas anuais divididas por (1 + g) elevado ao número de anos desde o início. Adota-se g = 2% como correção ilustrativa de produtividade com coeficientes de hoje. O gráfico mostra as horas de cada ano antes dessa correção. No painel a escolha manual muda apenas o ano 2. A partir do ano seguinte, o cálculo escolhe outra vez a melhor continuação viável.

## Três comparações que vale distinguir

| Conjunto de alternativas no início | Custo médio esperado |
|---|---:|
| Só estrada e secador antigo | 1.168,36 h |
| Estrada e possibilidade de trocar o secador | 1.114,51 h |
| Todas as opções | 981,85 h |

A economia do conjunto é de 186,50 h. A contribuição de permitir a ferrovia diante do melhor plano que a exclui é de 132,66 h. Se a única restrição for adiar o começo da ferrovia para depois do primeiro ano, a melhor escolha inicial é aguardar, com custo de 1.035,29 h. Portanto, adiar custa em média 53,43 h no início. Cada conta refaz as escolhas restantes. Os cálculos usam os valores sem arredondamento.

O custo de terminar a linha depois da sondagem desfavorável também pode ser verificado sem programação. Se vierem cem lotes, ela poupa 151,79 h em relação a conservar a base. Se vierem oito, gasta 118,34 h a mais. Com as probabilidades atualizadas, (28 × 118,34 − 13 × 151,79) / 41 ≈ 32,69 h. Uma vez conhecido o resultado, a diferença entre os dois caminhos continua sendo uma comparação de modelo. Apenas uma das obras poderia ter sido executada no mundo real.

## O que entra na prestação de contas

A [recorrência](../../Algoritmos.md#31-investimentos-em-várias-etapas) calcula o custo Q de escolher cada ação hoje e seguir a melhor continuação. O menor Q é V. Para a trajetória realizada, a conta, em horas trazidas ao primeiro ano, é

```text
economia final = economia prevista − custo das escolhas + efeito das notícias − trabalho adicional
```

- A economia prevista compara a estrada e a secagem antiga com o melhor plano completo, antes de chegar qualquer notícia.
- O custo das escolhas soma Q − V nas datas em que se decidiu. Pode haver um motivo legítimo para a divergência, inclusive uma informação local que faltou registrar.
- O efeito das notícias é a revisão do custo da referência sem obras menos a soma das revisões do custo futuro do plano. Para cada transição, compara-se V depois da notícia com o V esperado para o mesmo estado físico antes dela. A identidade resulta de cancelar as parcelas sucessivas de continuação. As revisões têm média zero sob as probabilidades adotadas quando se usa só informação disponível.
- O trabalho adicional registrado na execução pressupõe entregas e estoques preservados. Se ultrapassa o teto de horas ou altera o estado físico, exige novo despacho. As dezoito horas adicionais do exemplo do segundo ano valem 18 / 1,02 na conta.

Os cinco [casos de conferência](results/revisao.csv) incluem uma surpresa, uma decisão que deu sorte, trabalho além da ordem, registros em conflito e dois descumprimentos confirmados. Neste ensaio o limiar de revisão é dois. A confirmação é uma entrada externa, após ouvir a unidade. Uma divergência de expedição e recebimento suspende a nota e o saldo. O [atraso do operador único](results/retencao.csv) é medido contra a desmontagem no terceiro ano, com a mesma sondagem favorável e baixa carga. No atraso de três anos a devolução só pode servir no ano 7, fora do horizonte.

## O que acontece quando há interesse na obra

O primeiro teste dá aos três autores a mesma estimativa de 40%. O autor da proposta pode declarar qualquer porcentagem inteira. Quanto mais se afasta de sua estimativa, mais perde na nota esperada. A perda é 100 × (p − 0,40)². Supõe-se que o prestígio de começar a obra lhe valha b pontos pessoais. Ele escolhe a declaração que maximiza b se a obra começa, zero em caso contrário, menos a perda de nota. São preferências hipotéticas, sem pagamento pelo plano. No empate declara o mais próximo do que acredita.

Com b = 4, quando decide sozinho declara 46%. Se entrar na média dos três, declara 56%. A média usada então é 45,33%. Nos dois casos a decisão muda e o custo médio, calculado com 40%, aumenta 13,95 h. Sem peso direto para o interessado, ele declara 40%. São [303 declarações](results/incentivos.csv) para um caso controlado, mantendo fixos os dois outros informes. O teste não cobre pressão sobre terceiros.

O segundo teste acompanha [320 corredores sintéticos](results/previsoes.csv) sucessivos gerados com semente 20261212. A chance real de carga alta é sorteada uniformemente entre 15%, 25%, …, 85%, e a carga baixa entre 8 e 20. Cada grupo vê doze observações preliminares independentes condicionadas à chance daquele corredor. A estimativa é (1 + sucessos) / 14. A carga final é sorteada à parte. Todas as regras recebem os mesmos casos e a mesma sondagem. O resultado de cada corredor é conhecido antes da previsão seguinte.

Nas quatro primeiras regras, o proponente acrescenta 25 pontos percentuais à sua estimativa com teto de 95%. Comparam-se seu informe isolado, a média simples, a média ponderada pelo histórico e a média ponderada dos dois outros grupos. Na quinta regra os dois outros também exageram e o autor segue excluído. Na sexta, as três estimativas originais entram com seu histórico.

Para n casos encerrados e soma S de erros quadráticos, o peso bruto é exp(−10 × (1 + S) / (4 + n)). A parcela inicial equivale a quatro erros de 0,25. Os pesos dos grupos elegíveis somam um depois de normalizados. Os três pesos, previsões e informações de cada caso estão no CSV. A nota é o quadrado do erro da probabilidade do evento binário. A [propriedade da pontuação](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf) se refere à nota em si.

O avaliador conhece a probabilidade que gerou o caso e compara o custo médio das decisões nos quatro desfechos com o do melhor plano que conhece essa probabilidade. Nenhum deles usa a realização antes da data. O excesso é de 21,99 h por corredor com o proponente sozinho, 3,13 h com dois independentes e 17,81 h quando esses dois também exageram. A comparação ignora o custo de obter as verificações. Esses resultados dependem das hipóteses sobre informação, comportamento e independência. Não estimam a frequência de conluio, nem indicam qual regra vence em todo ambiente.

## Como reproduzir e verificar

Use Python 3.12, sem bibliotecas de terceiros. A partir de `prototipos/investimentos`, no Windows, rode

```powershell
py -3.12 -B -W error -m unittest discover -s tests -t .
py -3.12 -B scripts/run.py --out scratch/reproducao
```

Em Linux ou macOS, substitua `py -3.12` por `python3.12`. Sem `--out`, o programa atualiza `results/`. O painel reproduzido é autônomo. O atalho para o painel de consumo pressupõe a posição de `results/` no repositório.

- [Trajetórias](results/trajetorias.csv) contém os caminhos anuais a 65% para as duas cargas baixas e com ou sem ramal. Agrupe por `case`, `signal`, `high` e `intervention`. Some apenas os fluxos anuais, como `discounted`. Os totais da trajetória se repetem nas linhas. A coluna `info` indica o que se sabia ao agir, enquanto `high` identifica o desfecho para análise posterior.
- [Cenários](results/cenarios.csv) cruza duas cargas baixas, sete probabilidades iniciais (5%, 20%, 35%, 50%, 65%, 80%, 95%), três precisões da sondagem (50%, 80%, 95%), horizontes de 4, 6 e 8 anos, taxas de 0%, 2% e 5% e estoques de 5, 6 ou 7 lotes. Dos 1.134 casos, 559 começam a terraplenagem no primeiro ano, 424 mudam a segunda escolha conforme a sondagem, 363 ganham com a opção do ramal e 673 combinam economia esperada positiva com alguma possibilidade de perda. Essas classes se sobrepõem e a grade não é uma amostra do mundo.
- [Iniciativa](results/iniciativa.csv) avalia um ensaio anterior às obras, independente da carga, com 50% de sucesso técnico e custo de 6 h do orçamento de experimentação. O painel da primeira seção já recebe o resultado técnico. A conta do ensaio aparece separadamente para não cobrá-lo duas vezes.
- Os [testes por enumeração](tests/test_oracle.py) percorrem caminhos completos com as mesmas regras físicas e agrupam as escolhas pela informação disponível. Comparam esse cálculo com a programação dinâmica. Outros testes conferem estoques, horas, previsões, publicação e decisões antes e depois das notícias.

O [README técnico](README.md) identifica as funções e colunas. Os dados não contêm preços monetários. A experiência trata de um conjunto pequeno de técnicas conhecidas com demanda externa ao mecanismo e um único evento de carga persistente. Testar grandes redes, custos de medição, mudanças de qualidade, procura induzida e decisão coletiva exige outros dados.
