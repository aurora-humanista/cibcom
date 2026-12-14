# Guia em linguagem simples: os cálculos do planejamento na placa de vídeo

*English version: [GUIDE.md](GUIDE.md).*

O **Cibcom** é uma proposta de economia planejada sem dinheiro, descrita nos documentos deste
repositório: a população vota o que produzir, um sistema de computadores calcula como, e as pessoas
recebem vales pelas horas que trabalham. Cada **protótipo** da pasta `prototipos/` é um programa
pequeno que testa, com números, uma afirmação desses documentos.

Este guia explica, sem pressupor formação em economia ou em computação, o que o protótipo
labval-gpu calcula, como mede o tempo, o que cada termo significa e como ler os resultados. A versão
técnica está no [README.md](README.md), e os números completos estão no [RESULTS.md](RESULTS.md) e
na pasta `results/` (os três em inglês, assim como os gráficos).

Algumas fórmulas aparecem em caixas cinzas, para quem quiser conferir. O texto em palavras ao lado
basta para entender. Os números usam vírgula decimal neste guia (0,18%).

## 1. A pergunta

No Cibcom, um sistema de computadores, o SACCI (Sistema Automatizado de Coleta e Computação de
Informação), faz as contas do plano. Duas delas estão no [Algoritmos.md](../../Algoritmos.md) e
precisam ser refeitas sempre que o plano muda:

- **Quantas horas de trabalho cada produto contém** (a letra **H**), contando o trabalho direto e o
  de todos os insumos. É a base do custo de cada bem em vales-trabalho.
- **Quanto produzir de cada produto** (a letra **x**) para entregar o que a população consome,
  contando os insumos que a própria produção consome no caminho.

Uma economia real tem milhões de produtos diferentes. A pergunta do protótipo é prática: **essas
contas cabem num computador, e quanto tempo levam, com milhões de produtos?**
O teste separa o tempo de cálculo na GPU do tempo de transferência dos dados.

Um aviso desde já: as tabelas usadas não trazem horas de trabalho, e sim salários. Por isso o
protótipo faz as contas com salários no lugar de horas. Ele mede se a conta é possível e rápida,
e não quantas horas um produto real contém; para medir o tempo de cálculo, tanto faz.

Há uma segunda parte. **Paul Cockshott**, cientista da computação britânico que há décadas defende
que o planejamento em tempo de trabalho é calculável por computador, publicou um programa chamado
`LabVal.java`. Ele faz uma conta parecida com a tabela de insumo-produto do Reino Unido (a tabela
de quem compra de quem, explicada na seção 3). O protótipo mede esse programa, refaz a mesma conta
na placa de vídeo e confere se a resposta é a mesma.

## 2. Uma imagem para começar: poucos trabalhadores rápidos ou milhares de trabalhadores simples

Um computador comum faz as contas no **processador** (a CPU). A CPU desta máquina tem 12
**núcleos**: são como 12 trabalhadores muito rápidos e versáteis, que fazem qualquer tarefa, uma
depois da outra.

A **placa de vídeo** (a GPU) foi feita para desenhar imagens em jogos, e hoje também é usada em
inteligência artificial. Ela tem milhares de trabalhadores mais simples, que rendem quando todos
fazem o mesmo tipo de conta ao mesmo tempo, cada um com um pedaço dos dados.

A GPU só ajuda quando o trabalho pode ser dividido em pedaços independentes. Se cada conta precisa
esperar o resultado da anterior, os milhares de trabalhadores ficam parados na fila. Grande parte
do protótipo é sobre isso: reorganizar as contas para que possam ser feitas ao mesmo tempo, sem
mudar a resposta.

Há também um custo de entrada: os dados ficam na memória do computador e precisam ser **copiados
para a memória da placa** antes de a GPU começar. Para contas pequenas, essa cópia demora mais do
que a conta inteira feita na CPU.

## 3. O que é calculado

### O cálculo do Cibcom: H e x

As duas contas partem da **matriz de insumo-produto** (a letra **A**): uma tabela que diz quanto de
cada produto é usado para fazer uma unidade de cada outro produto. Uma economia com n produtos tem
uma tabela de n linhas por n colunas.

- **Horas embutidas, H** ([Algoritmos.md](../../Algoritmos.md), seção 2). As horas de um pão são as
  horas do padeiro, mais as horas contidas na farinha, no gás do forno e no desgaste das máquinas;
  e as horas da farinha incluem as do trigo, as do moinho, e assim por diante. O cálculo começa com
  o trabalho direto de cada produto (a letra **l**, ele minúsculo) e, a cada rodada, soma o trabalho
  dos insumos com os valores da rodada anterior. Cada rodada vai uma etapa mais para trás na cadeia.
- **Produção necessária, x** ([Algoritmos.md](../../Algoritmos.md), seção 1). Para entregar 100
  pães à população (o **consumo final**, a letra **y**), é preciso fazer também a farinha desses
  pães, o trigo dessa farinha, o óleo diesel do trator que colheu o trigo, e assim por diante. x é
  o total a produzir de cada produto, contando tudo isso.

```
H = l + H·A        as horas de um produto = suas horas diretas + as horas dos seus insumos
x = A·x + y        a produção de um produto = o que os outros usam dele + o consumo final
```

As duas contas são feitas por **passadas** (rodadas): começa-se com um palpite, refaz-se a conta
com o resultado da passada anterior, e repete-se. A cada passada o resultado muda menos. Quando ele
praticamente para de mudar, diz-se que a conta **convergiu**. A conta para quando a mudança de uma
passada para a outra fica abaixo de uma **tolerância** (a letra **ε**, "épsilon"), medida em
proporção do próprio valor:

- nas medições de tempo, ε é um milionésimo: a conta para quando nenhum valor muda mais que uma parte
  em um milhão (é o valor de referência que o Algoritmos.md dá para x);
- nas verificações, ε é um trilionésimo, para que as respostas de dois métodos possam ser comparadas
  com folga.

**O trabalho direto, l.** Como as tabelas trazem salários e não horas, o trabalho direto de um
produto são os salários pagos por unidade, mais as importações por unidade. As importações entram
por uma taxa fixa (**e** = 2,0, gravada no arquivo de dados): cada real importado conta como meio
real de salário. Essa taxa é uma escolha do protótipo; o Algoritmos.md não diz como as importações
entram.

### O cálculo de Cockshott

O programa de Cockshott calcula duas coisas para cada coluna da tabela:

- o **valor-trabalho**: quanto trabalho a produção contém, medido em dinheiro a partir dos salários,
  com uma **reescala** a cada passada: todos os valores são multiplicados por um mesmo fator para que
  o valor total fique igual à produção total da tabela, também em dinheiro;
- o **preço de produção**: um conceito de Marx, o preço que daria a cada setor a mesma taxa de lucro
  sobre o capital empregado. Para isso o programa usa também uma tabela de capital (a letra **K**:
  quanto capital, em máquinas, prédios e estoques, cada setor emprega, em dinheiro) e a taxa de lucro
  (a letra **r**).

Ele para depois de exatamente 11 passadas, tenha a conta convergido ou não.

### Por que os dois cálculos são diferentes

As fórmulas se parecem, mas os resultados não são comparáveis número a número, e o protótipo nunca
os compara:

| | Cockshott (`LabVal.java`) | Cibcom (Algoritmos.md) |
|---|---|---|
| O que sai | Valor-trabalho e preço de produção por coluna, e a taxa de lucro | Horas por unidade de cada produto (H) e quantidades a produzir (x) |
| Unidade | Dinheiro, reescalado a cada passada | Horas (aqui, salários por unidade, sem reescala) |
| Importações | Pelo valor das exportações, que a própria conta calcula | Pela taxa fixa e |
| Usa capital e lucro | Sim | Não |
| Quando para | Depois de 11 passadas | Quando a mudança fica abaixo de ε |

## 4. Duas maneiras de fazer uma passada

**Em fila (Gauss–Seidel).** Os produtos são calculados um depois do outro, e cada um já usa os
valores novos dos que vieram antes na mesma passada. É como preencher uma planilha em que cada
linha consulta as linhas de cima já atualizadas. Chega ao resultado em menos passadas, mas cada
produto espera o anterior: é uma fila, e uma fila não se divide entre milhares de trabalhadores.
É assim que o programa de Cockshott funciona, e também a conta de x no Algoritmos.md.

**Todos ao mesmo tempo (Jacobi).** Cada produto é calculado só com os valores da passada anterior.
Ninguém espera ninguém, e todos podem ser calculados ao mesmo tempo. Costuma precisar de mais
passadas (para x, 20 contra 13 da fila), mas cada passada pode ser dividida entre milhares de
trabalhadores. É o jeito das versões que usam todos os núcleos e a GPU.

Para o cálculo do Cibcom as duas maneiras chegam ao mesmo resultado. Para o de Cockshott, não. Na
fila, parte dos valores que um produto usa já é da passada nova e parte ainda é da anterior, e a
reescala só é aplicada no fim da passada; essa mistura depende da ordem e muda o ponto final. Por
isso o protótipo refaz a conta dele de duas formas:

- **Os mesmos passos, em blocos:** as colunas são divididas em blocos. A maior parte das somas de uma
  coluna usa valores de blocos já terminados, e essas somas podem ser feitas todas ao mesmo tempo; só
  dentro de cada bloco as colunas esperam umas pelas outras. Dá a mesma sequência de valores do
  programa dele, passada por passada, com as mesmas 11 passadas.
- **O mesmo ponto de chegada (`jgs`, de Jacobi e Gauss–Seidel):** uma passada "todos ao mesmo
  tempo" em que os valores que a fila dele já teria atualizado entram corrigidos pela reescala. Chega
  aonde o programa dele chegaria se continuasse rodando, em vez de parar nas 11 passadas.

Cada uma dessas versões é um **modo** do protótipo. O [RESULTS.md](RESULTS.md) tem a lista completa
dos modos, e as tabelas e gráficos nunca misturam o cálculo de Cockshott com o do Cibcom.

## 5. Os dados

Nas tabelas, cada linha e cada coluna é um **setor**, que aqui faz o papel de um produto: "10
milhões de setores" é uma tabela de 10 milhões de linhas e 10 milhões de colunas.

Não existe uma tabela real de insumo-produto com milhões de setores. O protótipo então **gera
economias sintéticas**: tabelas inventadas, com números sorteados, no mesmo formato da tabela do
Reino Unido que Cockshott usa. O sorteio é sempre o mesmo para o mesmo tamanho, de modo que as
medições podem ser repetidas.

- **Densas:** todo setor compra de todos os outros; a tabela está toda preenchida. Vão de 128 a
  16.384 setores.
- **Esparsas:** cada setor compra de poucos outros, como nas tabelas reais: em média 18 nas tabelas
  menores e 28 nas maiores. Vão de 10 mil a 10 milhões de setores. Nelas o programa guarda só as
  casas diferentes de zero, o que economiza memória e tempo.

Além das sintéticas, há a **tabela real do Reino Unido** que Cockshott usa, com 128 setores. O
programa dele não roda com os arquivos publicados no próprio repositório: a tabela de capital tem
duas colunas a menos que a de insumo-produto, e duas linhas têm nomes diferentes dos que o código
procura. O protótipo usa uma cópia corrigida: tira o setor e a coluna que só uma das tabelas tem e
acerta os dois nomes.

## 6. Como se mede

A máquina tem um processador Ryzen 9 5900X (12 núcleos), 32 GB de memória e uma placa RTX 3080 com
10 GB. O protótipo mede três tempos:

- **As passadas:** só o tempo das contas, com os dados já no lugar. A parte do programa que repete
  as contas de cada passada se chama **laço**.
- **As passadas mais a cópia para a GPU:** o tempo de levar os dados até a memória da placa, somado
  às passadas.
- **Ponta a ponta:** o programa inteiro, do início ao fim: abrir o programa, ler o arquivo, preparar
  os dados, copiar, calcular e devolver o resultado.

As comparações com a CPU usam um núcleo só ou os 12 núcleos de uma vez. Os resultados são ditos como
"X vezes mais rápido": 3× quer dizer que um lado leva um terço do tempo do outro; 0,5× quer dizer que
leva o dobro, ou seja, que é mais lento.

## 7. As verificações: é o mesmo resultado?

Fazer rápido não adianta se a resposta for outra. O protótipo confere:

- **A GPU faz exatamente a conta de Cockshott.** Na mesma economia, com os mesmos parâmetros, a
  versão na GPU concorda com o programa dele em cerca de 14 algarismos significativos: os números só
  diferem lá pelo décimo quarto dígito, por causa da ordem em que as parcelas são somadas. Isso foi
  conferido em cada passada até 4.096 setores e na passada final até 16.384. E o que o programa dele
  imprime é o mesmo que o resultado da GPU imprime, na tabela do Reino Unido e nas economias de 512 e
  4.096 setores.
- **Os cálculos do Cibcom na GPU dão o que o Algoritmos.md manda.** Eles foram comparados com a
  conta feita do jeito escrito no documento e, até 4.096 setores, com uma **resolução direta**: um
  método que resolve a equação de uma vez, sem passadas, mas que só cabe na memória em tabelas
  pequenas. Com 10 milhões de setores, onde a conta de comparação não cabe na memória do computador,
  o protótipo confere que a resposta da GPU satisfaz a equação, com erro abaixo da tolerância.
- **As versões que usam todos os núcleos dão as mesmas respostas que as de um núcleo só.**

## 8. Glossário dos termos

| Termo | Em palavras simples |
|---|---|
| CPU (processador) | A parte do computador que faz as contas; aqui, com 12 núcleos |
| Núcleo | Cada um dos "trabalhadores" da CPU, que faz uma tarefa depois da outra |
| GPU (placa de vídeo) | Milhares de trabalhadores simples que rendem quando todos fazem o mesmo tipo de conta ao mesmo tempo |
| Cópia para a GPU | Levar os dados da memória do computador para a memória da placa, antes de calcular |
| Laço | A parte do programa que repete as contas de cada passada |
| Ponta a ponta | O tempo do programa inteiro, do início ao fim |
| Setor | Uma linha e uma coluna da tabela; aqui faz o papel de um produto |
| Matriz de insumo-produto (A) | Tabela que diz quanto de cada produto entra em uma unidade de cada outro |
| l (ele minúsculo) | Trabalho direto por unidade de cada produto (aqui, salários e importações por unidade) |
| H | Horas embutidas: trabalho direto mais o de todos os insumos, por unidade |
| y | Consumo final: o que a população recebe de cada produto |
| x | Produção necessária de cada produto para entregar y, contando os insumos |
| Passada | Uma rodada da conta, que melhora o resultado da rodada anterior |
| Convergir | Chegar ao ponto em que novas passadas quase não mudam o resultado |
| ε (tolerância) | A mudança, em proporção do valor, abaixo da qual a conta para; um milionésimo nas medições de tempo |
| Gauss–Seidel ("em fila") | Passada em que cada produto usa os valores já atualizados dos anteriores; não se divide |
| Jacobi ("todos ao mesmo tempo") | Passada em que cada produto usa só a passada anterior; divide-se entre milhares de trabalhadores |
| `jgs` | Passada "todos ao mesmo tempo" corrigida para chegar ao ponto final do cálculo de Cockshott |
| Resolução direta | Método que resolve a equação de uma vez, sem passadas; só cabe na memória em tabelas pequenas |
| Modo | Cada versão do cálculo no protótipo (em fila, em blocos, todos ao mesmo tempo; num núcleo, em todos, na GPU) |
| Densa / esparsa | Tabela toda preenchida / tabela com poucas casas diferentes de zero, como as reais |
| Economia sintética | Tabela inventada, com números sorteados, no formato da tabela do Reino Unido |
| Valor-trabalho (Cockshott) | O trabalho contido na produção, medido em dinheiro e reescalado a cada passada |
| Preço de produção | O preço que daria a cada setor a mesma taxa de lucro sobre o capital (conceito de Marx) |
| K, r | A tabela de capital e a taxa de lucro, usadas só no cálculo de Cockshott |
| Reescala | O fator que Cockshott aplica a cada passada para que o valor total iguale a produção total |
| e | Taxa fixa (2,0) que converte as importações em salário equivalente, no cálculo do Cibcom deste protótipo |
| Algarismos significativos | Os dígitos que contam num número; concordar em 14 é diferir só lá pelo décimo quarto |

## 9. O que os resultados dizem

**Como ler os gráficos.** Os dois eixos são logarítmicos: cada linha de grade vale 10 vezes a de
baixo, de modo que a distância vertical entre duas curvas mostra quantas vezes uma é mais lenta que
a outra. Curvas mais altas são mais lentas. Os rótulos estão em inglês; as cores são estas:

- **laranja:** o código de Cockshott, como ele escreveu (no gráfico denso, à esquerda, o programa
  inteiro; à direita, só o laço);
- **círculos verdes:** a CPU, num núcleo (no gráfico denso, o laço dele reescrito para ler a tabela
  na ordem);
- **quadrados verdes:** a CPU, nos 12 núcleos;
- **azul:** as passadas na GPU, com os dados já na placa;
- **amarelo:** as passadas na GPU mais a cópia dos dados para a placa.

**A GPU faz exatamente a conta de Cockshott e chega à resposta dele** (seção 7).

**Contra o programa dele, a GPU é de 1,5 a 13 vezes mais rápida, ponta a ponta**: a vantagem cresce
com o tamanho, de 1,5 vez com 512 setores a 13 vezes com 8.192. E a GPU roda com 16.384 setores,
onde o programa dele termina com erro depois de uns 3 minutos (a causa não foi registrada).

**Mas a maior parte desse ganho não vem da GPU.** Vem de duas coisas do programa dele:

- **Ele lê os arquivos de dados devagar.** Só a leitura dos arquivos leva mais de 15 segundos com
  8.192 setores.
- **Ele percorre a memória numa ordem ruim.** A tabela fica guardada linha por linha, e o laço dele
  a lê coluna por coluna, pulando de um lugar para outro da memória a cada número. É como ler um livro
  pegando a primeira palavra de cada página, depois a segunda de cada página, e assim por diante. O
  protótipo reescreveu esse laço para ler a tabela na ordem em que ela está guardada, sem mudar
  nenhuma conta: ele ficou 16 vezes mais rápido num núcleo só, com 4.096 setores.

Contra esse laço bem escrito, a GPU é mais lenta até 512 setores, fica parelha em 1.024 e 2.048 e só
ganha de 4.096 a 16.384: de 2,4 a 7,4 vezes nas passadas, ou de 1,6 a 3,1 vezes contando a cópia para
a placa (a vantagem também cresce com o tamanho).

**Usar os 12 núcleos ajuda pouco na tabela densa.** O que limita a conta é a velocidade de ler a
tabela da memória, e não a quantidade de contas: um núcleo já lê cerca de 19 GB por segundo, e os 12
juntos chegam a uns 40. Por isso os 12 núcleos são só 1,9 vez mais rápidos que um com 8.192 setores,
e 2,1 vezes com 16.384.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/dense-dark.svg">
  <img alt="Dois gráficos do tempo contra o número de setores, em escala logarítmica. À esquerda, o programa inteiro: o LabVal.java de Cockshott é 13 vezes mais lento que a GPU com 8.192 setores e falha com 16.384. À direita, só as 11 passadas: com 16.384 setores, o laço dele como está escrito leva 187 vezes o tempo da GPU nas passadas, e o laço que lê a tabela na ordem leva 7,4 vezes num núcleo e 3,5 vezes nos 12; abaixo de 4.096 setores esse laço é mais rápido que a GPU nos 12 núcleos, e num núcleo até 512 setores." src="results/charts/dense-light.svg" width="900">
</picture>

**Para o Cibcom, que é a razão deste protótipo, a GPU torna o cálculo com milhões de setores coisa
de segundos, mas só compensa a partir de uns 100 mil.** Nos números abaixo, quando há dois, o
primeiro é de uma das contas (H ou x) e o segundo da outra.

- **10 mil setores:** só a cópia dos dados para a placa já demora mais que a conta inteira num núcleo
  da CPU. Contando a cópia, a GPU perde.
- **100 mil setores:** contando a cópia, a GPU ganha de um núcleo (2,6 vezes em x e 3,9 em H) e perde
  um pouco para os 12 núcleos (0,8 vez nas duas).
- **1 milhão de setores:** nas passadas, a GPU é 14 vezes mais rápida que um núcleo em x e 22 vezes em
  H, e 4,6 a 4,9 vezes mais rápida que os 12 núcleos. Contando a cópia, ainda é de 2,1 a 2,4 vezes
  mais rápida que os 12 núcleos.
- **10 milhões de setores:** a GPU faz as 20 passadas em cerca de 1 segundo, 9,8 vezes mais rápido que
  os 12 núcleos em H e 11 vezes em x. O programa inteiro leva 3,3 segundos para H e 5,2 para x.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/sparse-dark.svg">
  <img alt="Três gráficos do tempo contra o número de setores, de 10 mil a 10 milhões, um para o cálculo de Cockshott e um para cada conta do Cibcom (H e x): as passadas num núcleo, nos 12 núcleos, na GPU, e na GPU somando a cópia dos dados. Com 10 mil setores a cópia sozinha demora mais que a conta inteira num núcleo da CPU. Com 10 milhões, os 12 núcleos levam de 9,8 a 13 vezes o tempo da GPU: de 9,7 a 22,9 segundos contra 1,0 a 1,8." src="results/charts/sparse-light.svg" width="900">
</picture>

**O que é "rápido o bastante"?** O protótipo não define um padrão, e os documentos também não dão um
prazo. Eles falam em recomputar o plano diante de choques. Alguns segundos para 10 milhões de setores
permitem refazer as duas contas muitas vezes por dia, numa só máquina.

**Com 10 milhões de setores, a parte lenta passa a ser a preparação.** Antes de a GPU começar, o
programa lê um arquivo de 7,45 GB e monta a tabela na CPU. Feita num núcleo só, essa preparação
deixava a conta de x em 22,4 segundos, medidos dentro do programa; dividida entre todos os núcleos,
com exatamente o mesmo resultado, ela leva 4,9 segundos.

**Achados pelo caminho.**

- O programa de Cockshott não roda com os dados publicados no próprio repositório dele (seção 5).
- Na tabela do Reino Unido, as 11 passadas dele não chegam a convergir: param a 0,18% do ponto aonde
  a conta chegaria.
- Em tabelas pequenas a GPU não compensa: com os 128 setores do Reino Unido, o laço dele faz as
  11 passadas na CPU em 0,9 milésimo de segundo (0,7 lendo a matriz em ordem) e a GPU em 2,5. Ponta
  a ponta, o programa dele leva 0,4 segundo e a versão da GPU 0,3, quase tudo para abrir o programa.

## 10. Várias placas ou várias máquinas

Nada desta seção foi construído ou medido. Ela explica por que a versão na GPU é um passo para usar
mais de uma placa ou mais de uma máquina.

- **O programa de Cockshott só cresce "para cima".** Ele roda num núcleo só, guarda as duas tabelas
  inteiras, com todos os zeros, e faz a conta em fila. Só um núcleo mais rápido e mais memória o
  levam mais longe. Com 1 milhão de setores, as duas tabelas sozinhas ocupariam 16 TB (terabytes).
- **A passada "todos ao mesmo tempo" se divide.** Cada placa ou máquina poderia ficar com uma faixa
  das colunas da tabela. A cada passada, elas trocariam entre si os pedaços do resultado que
  calcularam. Com 10 milhões de setores, isso é trocar 80 MB por passada, e uma passada de H leva uns
  49 milésimos de segundo nesta placa (as 20 passadas somam o cerca de 1 segundo da seção 9).
- **O custo é a troca.** Pelas contas aproximadas do RESULTS, levar 80 MB de uma placa a outra dentro
  do mesmo computador leva de 3 a 7 milésimos de segundo; numa rede de 100 gigabits por segundo,
  uns 7; numa de 10 gigabits, uns 70, mais que uma passada inteira; numa rede de escritório comum, de
  1 gigabit, uns 700. Várias placas num computador, ou máquinas numa rede muito rápida, valeriam a
  pena: duas placas de 10 GB, por exemplo, guardariam cerca de 20 milhões de setores. Numa rede de
  escritório, não.
- **Uma placa maior é o outro caminho.** 100 milhões de setores precisariam de uns 45 GB de memória
  de placa para as contas do Cibcom, o que cabe numa placa de 80 GB.

## 11. O que o protótipo não diz

- **Os dados são sintéticos,** salvo a tabela do Reino Unido. Nas economias sintéticas, os fornecedores
  de cada setor são sorteados, e cada pedaço da conta precisa de quase todo o resultado da passada
  anterior: é o pior caso para dividir entre várias placas. Numa tabela real, os setores compram
  sobretudo dentro do seu grupo (a indústria de alimentos compra da agricultura, por exemplo), e a
  divisão poderia ser feita por grupos, trocando menos dados.
- **As referências de CPU são programas em Java,** medidos com outros programas abertos, que ocupavam
  uma pequena parte do processador. Isso pode ter deixado os tempos da CPU um pouco piores,
  sobretudo nos 12 núcleos, o que favorece um pouco a GPU nessa comparação. Um programa escrito em
  outra linguagem poderia ser um pouco mais rápido, mas na tabela densa quem limita é a memória, e
  não a linguagem.
- **Os tempos mudam de uma rodada para outra.** Entre duas rodadas com um dia de diferença, nas
  tabelas grandes os tempos da CPU mudaram em até cerca de metade e os da GPU quase não se mexeram;
  nas pequenas, os dois mudaram, os da CPU em até várias vezes. Onde a CPU e a GPU estão perto, em
  torno de 1.024 e 2.048 setores na tabela densa, quem ganha pode mudar de uma rodada para outra.
- **Dez milhões de setores estão perto do que cabe numa placa de 10 GB.**
- **O cálculo do Cibcom aqui usa salários no lugar de horas** e uma taxa fixa para as importações
  (seção 3).

## 12. Como rodar (só para quem quer reproduzir os números)

Esta seção pode ser pulada. É preciso uma placa NVIDIA, Rust, Python 3, Java 17 ou mais novo e o Git
Bash, no Windows. A instalação, passo a passo, está em
[COMO-RODAR.md](../COMO-RODAR.md#4-labval-gpu-opcional-e-pesado), e os detalhes técnicos no
[README.md](README.md). Depois:

```bash
bash scripts/build.sh        # compila tudo e baixa o programa original de Cockshott
bash scripts/run-all.sh      # roda todas as verificações e medições (cerca de uma hora)
```

As medições ficam em `results/measurements.txt`, as verificações em `results/checks.txt`, e as
tabelas em `results/tables.md`.
