# Quando a produção se estabiliza?

Abra o [painel interativo](results/painel.html) no navegador a partir da cópia local.
Ele funciona sem servidor e sem internet. As [tabelas](results/summary.md) também
podem ser lidas no repositório. A [regra do projeto](../../Replanejamento%20do%20Consumo.md)
explica as decisões da loja e da produção.

## O que a loja consegue observar?

O plano previa cem pães por dia. Chegaram setenta. Na metade do expediente já
não havia pão. As setenta retiradas nos dizem o que as pessoas levaram. Quanto
mais teriam levado se a padaria continuasse abastecida?

Ao ritmo da primeira metade do dia, a procura chegaria a 140 pães. Se os
fregueses costumam ir todos de manhã, a estimativa exagera a falta. A loja
compara a estimativa com os setenta pães que chegaram. Com os parâmetros de
referência, o pedido em vales sobe 10%. Na conta do consumo continuam a constar
setenta pães. Se não chegou pão ou não houve tempo com estoque, a loja mantém
o pedido em vales e comunica a interrupção.

## O que o plano faz com os pedidos em vales?

Se pão e massa disputam a mesma farinha, os dois produtores podem querer
expandir. Para saber quanto cabe fazer de cada um, é preciso contar a farinha
disponível, as horas de trabalho, a capacidade dos fornos e o que se deixaria
de produzir. O plano usa os vales cancelados por unidade retirada para comparar
as trocas possíveis. Estima como mudariam os pedidos se a oferta aumentasse
e avança metade do caminho que ainda parece vantajoso.

## Como comparar as decisões

Cruzamos três formas de medir a procura na loja com dois métodos de revisão
das quantidades. Cada combinação enfrenta os mesmos choques, prazos, limites e
variações de procura. A primeira série usa 30 dias de observação, três ganhos,
três prazos e cinco sequências de procura, com elasticidade estimada corretamente.
Cada célula conta os casos estáveis nos mesmos 45 testes.

| Medição na loja | Trocas simultâneas | Meta pela procura estimada |
|---|---:|---:|
| Tempo com estoque e entregas | 26 | 9 |
| Retiradas e entregas | 26 | 9 |
| Fila e faixa de estoque | 27 | 9 |

Uma [segunda série](results/summary.md#validação-com-outras-sequências-de-procura)
fixou os prazos por classe, o passo de produção em 0,5 e a janela em 90 dias.
Todas as seis combinações passaram nas vinte novas sequências de procura.
Esse teste isolado distingue pouco as alternativas. Durante uma ruptura severa,
porém, a diferença entre os métodos de observação se torna visível nas retiradas
e nos vales sem uso.

## Um plano parado pode estar errado

No fim de cada período, mantemos fixas as médias de vales cancelados por
unidade dos últimos 30 dias. Buscamos a cesta que alcançaria a maior soma
desses valores, com as mesmas horas, insumos, capacidades e pisos. A diferença
entre esse máximo e o valor do plano executado, dividida pelo máximo, é a
**distância até o melhor plano com os sinais atuais**. Ela indica a oportunidade
de uma mudança aos pedidos observados. Os pedidos podem mudar com a nova oferta.
O indicador, por si só, não mede a satisfação ou o bem-estar das pessoas.

No painel, escolha *Choques simultâneos* e compare *Razão com duais* e *Cibcom (90 dias)*. A primeira quase para de alterar as quantidades, mas termina a 11,957%
do máximo. Ela incorpora custos de limites da cesta que venceria a comparação
mesmo quando a cesta em execução ainda tem capacidade livre. O Cibcom
testa as trocas viáveis diretamente e termina a 0,026% nesse cenário sem ruído.

O teste exige pelo menos quatro revisões completas consecutivas até o fim,
depois da última mudança externa e do maior prazo de entrega. Em cada uma delas,

- a maior mudança da produção de qualquer bem, em logaritmo, deve ficar em até
  0,05, cerca de 5%,
- a raiz da média dos quadrados das variações logarítmicas dos pedidos em
  vales, ponderada pelo trabalho de cada bem, deve ficar em até 0,05,
- a soma das mudanças absolutas de estoque, ponderada pelo trabalho, deve
  representar no máximo 1% de uma cesta de referência por dia,
- a distância até o melhor plano com os sinais atuais deve ser de até 1%.

Os dados da loja precisam permitir a comparação. O dia indicado no painel
marca o início da sequência que satisfaz os critérios até o fim do ensaio.

## Até onde vai o resultado

O Cibcom passou nos seis cenários sem ruído. No choque combinado,
as revisões aprovadas começaram no dia 1.080. As retiradas médias dos 3.600
dias equivaleram a 99,113% da cesta de 2015, ponderada pelo trabalho.
Foram sacados e depois repostos 6,525 dias do fluxo de referência de minério.

Com ruído de 5%, variamos o ganho, o atraso, o erro na elasticidade e a
sequência de procura. Mantivemos o avaliador nos últimos 30 dias, mesmo quando
o planejador consultou um histórico maior.

| Histórico consultado | Trocas simultâneas | Fila e faixa |
|---|---:|---:|
| 30 dias | 66 de 135 | 21 de 135 |
| 90 dias | 87 de 135 | 34 de 135 |
| 180 dias | 88 de 135 | 8 de 135 |

Escolhemos 90 dias como referência inicial. Consultar o dobro do histórico
acrescentou um acerto em 135 e manteve informações mais antigas na decisão.
Com o ganho de referência de 0,5, o Cibcom passou em 38 dos 45 casos
com janela de 90 dias. Quando tanto o atraso quanto a elasticidade estimada
dobraram, falhou nas cinco sequências desse recorte.

O critério também importa. Na série de 90 dias, reduzir a distância admitida
de 1% para 0,5% levou a contagem de 87 para zero. Admitir 2% elevou a contagem
a 110. Os outros três critérios permaneceram iguais. São contagens de ensaios
escolhidos, sem interpretação de probabilidade para uma economia real.

Na ruptura severa, só 30% das entregas afetadas chegaram durante 60 dias.
Comparada à leitura simples de retiradas frente a entregas, a correção pelo
tempo com estoque reduziu de 13,849% para 3,708% a parcela mediana de vales
sem uso. As retiradas da cesta inteira caíram de 85,915% para 84,209% da
referência. Uma alta no pedido por unidade pode reduzir o saldo em vales
mesmo quando se leva menos produto.

## Um mercado sempre chega ao equilíbrio?

Pode existir um preço que iguale oferta e procura sem que as negociações levem
o mercado a esse preço. Nos [leilões estudados por Vernon Smith](https://www.nobelprize.org/uploads/2018/06/advanced-economicsciences2002.pdf#page=4),
os preços se aproximaram do equilíbrio. Em [experimentos com a economia de
Scarf](https://authors.library.caltech.edu/records/pvhqy-8kz29), os pesquisadores
observaram tanto convergência quanto oscilações, conforme as condições de troca.
Não se pode extrapolar desses experimentos a frequência de cada caso nos
mercados reais.

Se a colheita de trigo cai antes que a produção se ajuste, também pode mudar
a quantidade de pão que equilibraria o mercado. Mesmo quando os preços variam,
as famílias podem continuar conseguindo pão. E, a um preço constante, pode
faltar pão toda tarde.

A mesma distinção vale para o plano. Em *Quando a procura varia*, selecione
90 dias, trocas simultâneas e tolerância de 1%. Entre os 135 casos com os três
ganhos, 87 passaram. Em 25 a produção ainda mudava demais. Nos outros 23,
as mudanças eram pequenas, mas o plano ainda admitia uma melhoria acima
da tolerância. A mediana das retiradas médias foi de 99,14% da cesta de 2015
entre os que passaram e 99,06% nos demais.

O teste de estabilidade observa o fim de cada trajetória. A medida de consumo
cobre o período inteiro. Um valor alto pode esconder a falta prolongada de
um bem ou a exclusão de um grupo de pessoas. É por isso que medimos as
[duas coisas separadamente](results/summary.md#estabilidade-e-consumo).
Os dados daqui não comparam o desempenho de uma economia de mercado com o do
Cibcom. A [regra do projeto](../../Replanejamento%20do%20Consumo.md#5-o-que-significa-estabilizar)
explica como formular essa comparação.

## Que parte vem do Brasil?

O [plan-br](../plan-br/README.md) fornece a cesta, o trabalho direto e indireto,
a margem de distribuição e o trabalho de exportação que paga as importações.
A matriz de 2015 do IBGE registra valores monetários. Construímos dois índices
de exposição a insumos, um de minério de ferro e outro do conjunto de água,
esgoto, reciclagem e resíduos. Nenhum dos dois mede toneladas ou metros cúbicos.
A reserva em espécie é expressa em dias do primeiro índice. Os limites,
atrasos, preferências, estoques, substituições e técnicas alternativas são
hipóteses. As compras de serviços e os demais usos externos à cesta ficam
na estrutura de referência.

O exemplo de P e Q tem uma [verificação matemática própria](PILOTO.md).
Os dados de partida, as regras de cada cenário e as colunas dos arquivos estão
no [README técnico](README.md).

## Como reproduzir

No PowerShell, a partir desta pasta, crie o ambiente apenas se ainda não existir.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Com o ambiente pronto, rode os testes e os seis cenários da regra atual.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t .
.\.venv\Scripts\python.exe scripts/run.py
```

Os seis casos ficam em `scratch/project/`. Para rodar uma combinação por conta
própria, use `--suite custom`. Para trocar apenas a loja, altere `--shop`.
Para trocar apenas a produção, altere `--rule`.

```powershell
.\.venv\Scripts\python.exe scripts/run.py --suite custom --scenario combined --shop timed --rule curves --window 90 --noise 0.05 --seed 101
```

Para refazer a grade completa, o painel e as tabelas em uma pasta separada, rode

```powershell
.\.venv\Scripts\python.exe scripts/run.py --suite all --jobs 4 --out scratch/reproducao
```

Sem `--out`, a grade completa atualiza `results/`. Para reconstruir só o painel
e as tabelas a partir dos CSVs, rode `scripts/report.py` com o mesmo Python.
O painel usa dados embutidos e pode ser aberto diretamente como arquivo local.

## Outra pergunta sobre o plano

O [painel da ferrovia](../investimentos/results/painel.html) trata de obras que disputam aço e equipes por vários anos. Usa um exemplo sintético independente da matriz de 69 bens. O [guia de investimentos](../investimentos/GUIA.md) permite refazer a decisão e a prestação de contas.
