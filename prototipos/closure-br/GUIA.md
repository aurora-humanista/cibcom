# Guia em linguagem simples: o fechamento do Cibcom com os dados do Brasil de 2015

*English version: [GUIDE.md](GUIDE.md).*

O **Cibcom** é uma proposta de economia planejada sem dinheiro, descrita nos documentos deste
repositório: a população vota o que produzir, um sistema de computadores calcula como, e as pessoas
recebem vales pelas horas que trabalham. Cada **protótipo** da pasta `prototipos/` é um programa
pequeno que testa, com números, uma afirmação desses documentos.

Este guia explica, sem pressupor formação em economia, o que o protótipo closure-br calcula, de onde
vêm os dados, o que cada letra significa e como ler os resultados. A versão técnica, com todas as
fórmulas, está no [README.md](README.md), e os números completos estão no [RESULTS.md](RESULTS.md) e
na pasta `results/` (os três em inglês).

Algumas fórmulas aparecem em caixas cinzas, para quem quiser conferir. O texto em palavras ao lado
basta para entender. Os números usam vírgula decimal neste guia (0,644); nos arquivos de resultado,
ponto (0.644).

## 1. A pergunta

No Cibcom, quem trabalha recebe **vales-trabalho** (VT): um vale por hora trabalhada. Os vales
servem para retirar bens e se destroem ao ser usados. Como uma hora vale um vale, renda, vales e
horas são a mesma medida: "uma fração da renda" e "uma fração das horas" querem dizer a mesma coisa.

Uma parte das horas trabalhadas não vira vale no bolso de quem trabalhou: é a **taxa de dedução
social**, a letra **d**. Se d = 0,40, de cada 10 horas trabalhadas, 4 vão para um fundo comum e 6
viram vales que a pessoa usa como quiser.

O fundo comum paga o que é de todos:

- o **investimento**: máquinas, prédios, estradas, e a reposição do que se desgasta;
- os **Mínimos**: o piso que todo mundo recebe de graça (saúde, educação, alimentação básica,
  moradia e outros);
- a **administração** e os serviços coletivos;
- um **fundo de reserva** para imprevistos;
- e a **renda social básica**, a letra **B**: uma quantia de vales que todo cidadão recebe, trabalhe
  ou não.

O [Parametros.md](../../Parametros.md) propõe valores de referência para duas dessas grandezas. B
seria de 30% a 50% da renda mediana de quem trabalha; essa fração é a letra **b** (b = 0,3 a 0,5). E
d ficaria entre 35% e 50%.

A pergunta do protótipo é: **com a economia brasileira como ela era em 2015, essas duas faixas cabem
juntas?** Dá para pagar uma renda básica desse tamanho, mais o investimento, os Mínimos, a
administração e a reserva, retendo no máximo metade das horas?

A conta se chama **fechamento** porque é a que tem de fechar: o que o fundo comum paga tem de ser
igual ao que entra nele. Ela está na seção 5 do [Algoritmos.md](../../Algoritmos.md) e na seção 6
dos [Planos de Produção](../../Planos%20de%20Producao.md).

**Por que isso importa.** O [Programa de Verificação](../../Programa%20de%20Verificacao.md) do
projeto lista **critérios de refutação**: resultados que, se aparecerem, mostram que uma parte da
proposta está errada. O critério 1 diz que o desenho da distribuição (a dedução d e a renda básica
B) cai se o fechamento só fechar com um d que a população não aceitaria, ou com um B abaixo de
qualquer piso decente. O critério 5 diz que os Mínimos são incompatíveis com a economia atual se não
couberem no d resultante sem sacrificar demais o consumo individual. O protótipo é um primeiro teste
desses dois critérios com dados reais.

## 2. Uma imagem para começar

Pense numa família grande em que só uma parte das pessoas trabalha fora. Quem trabalha põe uma
parte do que ganha num caixa comum. O caixa paga as despesas da casa (o conserto do telhado, a conta
de luz) e uma mesada igual para todos os membros: as crianças, os avós e também quem trabalha.

Duas coisas decidem quanto do salário vai para o caixa: o tamanho das despesas da casa e o tamanho
da mesada multiplicado pelo número de pessoas que cada trabalhador sustenta. O protótipo faz essa
conta para o Brasil inteiro. As despesas da casa são o investimento, os Mínimos, a administração e
a reserva. A mesada é B. E em 2015 havia **2,235 residentes para cada pessoa ocupada**.

## 3. Os dados

Tudo vem de fontes públicas do IBGE, e o programa `scripts/fetch.py` baixa os arquivos sozinho.

| Fonte | O que ela diz | Para que serve aqui |
|---|---|---|
| Matriz de Insumo-Produto de 2015 (MIP) | Quem compra de quem: quanto cada uma das 67 atividades econômicas usa de cada um dos 127 produtos, e quanto de cada produto vai para as famílias, o governo, o investimento e as exportações. Separa o que é produzido no país do que é importado. | Seguir o trabalho de setor em setor até chegar ao que é consumido |
| Tabelas de Recursos e Usos de 2015 (TRU) | Quanto cada atividade produz e quantas ocupações ela tem | Saber quanto trabalho cada atividade usa |
| Estimativa da população de 2015 (SIDRA, tabela 6579) | 204.450.049 residentes | O número de pessoas que recebem B (a letra **N**) |
| PNAD Contínua de 2015 (SIDRA, tabela 4093) | 91.479.000 pessoas ocupadas, média dos quatro trimestres | O número de pessoas que trabalham (a letra **E**) |

**A unidade de trabalho é a ocupação-ano:** uma ocupação durante um ano. O IBGE conta ocupações,
não horas, e o protótipo usa essa contagem. Quem tem dois empregos conta duas vezes, e é por isso
que as ocupações (101.945.076) passam das pessoas ocupadas (91.479.000). Contar ocupações equivale a
contar horas só se todas as atividades tiverem a mesma jornada por ocupação, o que é uma das
limitações (seção 7).

O dinheiro aparece só para ler a matriz: valores em milhões de reais de 2015. No resultado final
tudo é trabalho, e todas as grandezas importantes são frações do trabalho total.

## 4. Passo a passo

### Passo 1. Quanto trabalho cada atividade usa diretamente

Para cada uma das 67 atividades, o programa divide as ocupações pela produção. O resultado é o
**coeficiente de trabalho** (a letra **l**): quantas ocupações-ano a atividade usa para produzir um
milhão de reais. Uma atividade com 1.000 ocupações que produz R$ 100 milhões usa 10 ocupações-ano
por milhão.

### Passo 2. O trabalho embutido, direto e indireto

Um pão não leva só o trabalho do padeiro. Leva o do agricultor que plantou o trigo, o do moinho, o
do motorista que transportou a farinha, o da usina que gerou a energia do forno, e o trabalho
contido nas máquinas de cada um deles, e assim por diante.

A matriz de insumo-produto diz quanto cada atividade compra das outras para produzir um real
(essa tabela é a letra **A**). Seguindo a cadeia para trás, etapa por etapa, e somando o trabalho de
todas as etapas, chega-se ao **trabalho embutido** (a letra **H**): todo o trabalho, direto e
indireto, contido em um milhão de reais de produção de cada atividade. Há uma fórmula que faz essa
soma de todas as etapas de uma vez; ela se chama **inversa de Leontief**. É a mesma conta das "horas
embutidas" do [Glossário](../../Glossario.md).

```
H = l · (I − A)⁻¹        lê-se: trabalho embutido = coeficiente de trabalho × inversa de Leontief
```

(Não é preciso entender a notação; ela só registra a conta descrita acima.)

Exemplos do resultado: os serviços domésticos embutem 102,93 ocupações-ano por milhão de reais, a
pecuária 52,66, as atividades imobiliárias 1,43.

### Passo 3. Quanto trabalho vai para cada uso final

Tudo o que a economia produz num ano acaba num **uso final**:

- o consumo das famílias;
- o consumo do governo;
- o consumo das instituições sem fins lucrativos (associações, sindicatos, igrejas; o IBGE as chama
  de ISFLSF);
- o investimento em capital fixo (a FBCF, formação bruta de capital fixo: máquinas, prédios, obras);
- a variação de estoques (o que foi produzido e ficou guardado, ou o que saiu dos depósitos);
- as exportações.

Multiplicando o trabalho embutido pelo que cada uso final compra, o programa reparte as 101,9
milhões de ocupações entre os usos. As partes somam exatamente o total, e isso é verificado. Em
2015, o trabalho feito no país foi assim: 55,6% para o consumo das famílias, 15,9% para o
investimento em capital fixo, 15,1% para o consumo do governo e 11,4% para as exportações.

### Passo 4. As importações viram trabalho de exportação

No Cibcom, todo o comércio com o exterior é operado pelo Corpo Executivo (o órgão que executa as
decisões votadas), e um importado custa as horas de exportação necessárias para pagá-lo
([Comércio Exterior](../../Comercio%20Exterior.md)). O programa calcula a letra **e**: quanto o
Brasil recebeu de fora, em termos líquidos, por ocupação-ano de trabalho exportador. Em 2015 foram
**R$ 54.864**. Então um importado de R$ 54.864 custa uma ocupação-ano de exportação.

"Líquido" quer dizer que as próprias exportações contêm peças importadas, e essas peças são
descontadas antes da divisão. Assim nenhuma importação é contada duas vezes.

Cada uso final passa a custar o seu trabalho feito no país **mais** as suas importações convertidas
em trabalho de exportação. O trabalho exportador que sobra depois de pagar todas as importações é o
**saldo externo**. Em 2015 ele foi negativo (−0,012 do trabalho total): as importações custaram mais
trabalho exportador do que as exportações forneceram.

### Passo 5. As categorias do Cibcom

O arquivo `categories.csv` leva cada uso final para uma categoria do Cibcom:

| Categoria do Cibcom | O que entra nela (aproximação com os dados de 2015) | Parte do trabalho |
|---|---|---|
| Consumo individual, pago com vales | Consumo das famílias | 0,634 |
| Mínimos | Saúde, educação e assistência social públicas, mais o consumo das ISFLSF | 0,111 |
| Administração e serviços coletivos | O resto do consumo do governo | 0,076 |
| Investimento | FBCF e variação de estoques | 0,192 |
| Saldo externo | O que sobra (ou falta) do trabalho exportador | −0,012 |

Os números desta tabela são maiores que os do Passo 3 (0,634 para as famílias contra 55,6%, 0,192
para o investimento contra 15,9%) porque agora cada uso inclui as suas importações, convertidas em
trabalho de exportação no Passo 4.

A letra **c** é a parte do consumo individual, e a letra **f** é todo o resto (f = 1 − c): o que o
fundo comum precisa pagar antes da renda básica. Pela tabela, c = 0,634 e f = 0,366.

**A reserva sai do consumo individual.** O fundo de reserva (4% do trabalho no cenário base) é
separado depois: o consumo individual cai para c = 0,594, e os usos comuns sobem para f = 0,406. É
esse f = 0,406, já com a reserva, que entra no fechamento. A soma continua dando 1 (0,594 + 0,406).

Uma variante põe também a saúde e a educação privadas entre os Mínimos. Os Mínimos vão a 0,168 e o
consumo individual cai a 0,577, antes da reserva. Isso só reclassifica o consumo de 2015: as pessoas
consomem os mesmos serviços, que agora vêm de graça em vez de serem pagos com vales.

### Passo 6. Os ajustes

- **Reposição (a letra φ, "fi").** Parte do investimento só repõe máquinas e prédios que se
  desgastaram. O [Algoritmos.md](../../Algoritmos.md), na seção 2, conta essa reposição dentro do
  custo dos próprios bens: quem retira um bem paga, com os vales, também o desgaste das máquinas que
  o fizeram. Então a reposição sai do fundo comum (f diminui) e passa a ser paga pelo consumo (c
  aumenta). φ é a fração do investimento em capital fixo que é reposição. O cenário base usa φ = 0,
  como se todo o investimento ficasse no fundo comum; por isso ele dá um f, e um d, mais altos do que
  os verdadeiros. Outros cenários testam φ = 0,3, 0,5 e 0,7, de dois jeitos:
  - **espalhada** (`spread` nas tabelas): a reposição é dividida entre todos os usos finais, na
    proporção do trabalho de cada um, e parte dela continua nos usos comuns;
  - **toda no consumo individual** (`limit` nas tabelas): toda a reposição sai do fundo comum. É o
    caso que mais baixa d.

  A variação de estoques fica fora dessa conta, porque estoque não se desgasta.
- **Reserva.** 4% do trabalho no cenário base; 3% e 5% em outros.
- **Emprego.** Alguns cenários supõem mais gente trabalhando: 2,0, 1,8 ou 1,6 residentes por pessoa
  ocupada, em vez de 2,235. Isso ajuda de dois jeitos. Cada trabalhador sustenta menos pessoas na
  renda básica (o N/E do próximo passo cai). E, como o investimento, os Mínimos e a administração
  mantêm o tamanho de 2015 enquanto o trabalho extra vai para o consumo individual, os usos comuns
  passam a ser uma fração menor do total (f diminui).

### Passo 7. A conta do fechamento

Agora entra a renda básica, e com ela duas noções de renda "típica":

- a **renda média** é a renda de todos os trabalhadores somada e dividida pelo número de
  trabalhadores;
- a **renda mediana** é a do trabalhador do meio da fila, quando todos são postos em ordem de renda.

No Cibcom as rendas diferem por prêmios (por trabalho penoso, por exemplo), e a mediana costuma
ficar abaixo da média. A letra **μ** ("mi") é a mediana dividida pela média. O cenário base usa
μ = 1, como se as duas fossem iguais.

**Quanto custa a renda básica.** Cada um dos N cidadãos recebe B = b × (renda mediana). Somando
todos, a renda básica custa b × (renda mediana) × N. A renda de todos os trabalhadores juntos é E ×
(renda média). Dividindo uma pela outra, a renda básica consome esta parte de toda a renda do
trabalho:

```
β = b × μ × N/E          (β é a letra grega "beta")
```

Com b = 0,3, μ = 1 e N/E = 2,235, β = 0,3 × 1 × 2,235 = 0,67: só a renda básica levaria 67% de toda a
renda do trabalho.

**Por que a renda básica entra na dedução.** Os vales de B são gastos no consumo individual, junto
com os outros. Mas quem os paga é o fundo comum: as horas retidas pela dedução viram os vales de B.
Por isso a dedução precisa cobrir as duas coisas, os usos comuns (f) e a renda básica (β).

O texto dos documentos admite duas leituras de "fração da renda mediana", e o protótipo calcula as
duas:

- **Leitura bruta:** B é uma fração da renda mediana *antes* da dedução. Então d = f + β. Com
  b = 0,3: d = 0,406 + 0,670 = 1,076. Uma dedução acima de 100% é impossível, e o
  [Algoritmos.md](../../Algoritmos.md) exige que d fique entre 0 e 1.
- **Leitura líquida:** B é uma fração do que o trabalhador leva para casa, a renda depois da
  dedução, (1 − d). A renda básica passa a custar β × (1 − d), e a conta fica d = f + β × (1 − d).
  Resolvendo para d: d = (f + β) / (1 + β). Com b = 0,3: d = 1,076 / 1,670 = 0,644. Essa leitura
  sempre dá d abaixo de 1, mas tem um efeito circular: quanto maior d, menor a renda que o
  trabalhador leva para casa e, com ela, menor o próprio B.

Duas despesas que d também paga não aparecem nos dados de 2015, e o
[Parametros.md](../../Parametros.md) não lhes dá valor:

- o **trabalho pago que não produz bens**, como o estudo pago e o **cuidado por titularidade** (o
  cuidado de crianças, idosos ou pessoas com deficiência da família, pago por um número fixo de horas
  por dependente registrado). A letra **σ** ("sigma") mede esse trabalho como fração do trabalho que
  produz bens;
- os **suplementos de B** por idade e deficiência (a letra **s**, como fração do total pago em renda
  básica).

O cenário base usa zero para as duas, e outros cenários testam σ de 5%, 10% e 15% e s de 10% e 20%.
Elas entram nas fórmulas completas do [README.md](README.md).

### Passo 8. Por que um d alto não é o mesmo que uma carga alta

A renda básica volta para todos, inclusive para quem trabalha. Por isso d não mede quanto cada um
perde. O protótipo calcula duas medidas de **carga líquida**:

- **Carga média:** a parte de todo o trabalho que vai para os usos comuns, descontado o que volta
  como B. É o próprio f, 0,406 no cenário base, qualquer que seja b.
- **Carga do trabalhador mediano:** o que ele paga de dedução menos o que recebe de volta como B,
  como fração da sua renda antes da dedução. Na leitura líquida é d − b × (1 − d). Com b = 0,3:
  0,644 − 0,3 × 0,356 ≈ 0,538 (a tabela usa os valores sem arredondar).

O trabalhador mediano carrega mais que a média (0,538 contra 0,406) porque, além da sua parte nos
usos comuns, paga o B de quem não trabalha: há 2,235 residentes para cada pessoa ocupada.

### Passo 9. Os cenários

O programa roda 24 cenários, cada um com b de 0 a 0,6 e com as duas leituras. Cada cenário muda uma
coisa em relação ao base, salvo os combinados. Entre parênteses, o nome que aparece nas tabelas.

| Cenário | O que muda |
|---|---|
| Base (`baseline`) | Nada: a estrutura de 2015 como ela é, φ = 0, reserva de 4%, μ = 1, N/E com pessoas ocupadas |
| Mediana 0,9 ou 1,1 da média (`median income 0.9 / 1.1 of mean`) | μ = 0,9 ou 1,1 |
| E contado em ocupações (`N/E with occupations as E`) | E conta ocupações em vez de pessoas (2,005 residentes por ocupação) |
| Reposição 0,3, 0,5 ou 0,7, espalhada ou toda no consumo individual (`replacement … spread / limit`) | φ = 0,3, 0,5 ou 0,7, de cada um dos dois jeitos |
| Saúde e educação privadas nos Mínimos (`private health and education in Mínimos`) | A variante do Passo 5 |
| Reserva de 3% ou 5% (`reserve 3% / 5%`) | A reserva |
| Trabalho pago que não produz bens, 5%, 10% ou 15% (`paid non-production labour … of L`) | σ = 0,05, 0,10 ou 0,15 (nas tabelas, L é o trabalho que produz bens) |
| Suplementos de B, 10% ou 20% (`B supplements …`) | s = 0,10 ou 0,20 |
| Todas as hipóteses favoráveis (`all favourable combined`) | Tudo o que baixa d ao mesmo tempo: φ = 0,7 toda no consumo individual, reserva de 3%, μ = 0,9, E contado em ocupações |
| Mais emprego, N/E 2,0, 1,8 ou 1,6 (`employment N/E …`) | Mais gente trabalhando, com a estrutura de 2015 |
| Favoráveis com mais emprego, N/E 1,8 ou 1,6 (`all favourable, employment N/E …`) | Mais gente trabalhando e as hipóteses favoráveis |

## 5. Glossário das letras e termos

| Símbolo ou termo | Nome | Em palavras simples | Valor no cenário base |
|---|---|---|---|
| VT | Vale-trabalho | Direito de consumo: um vale por hora trabalhada, que se destrói ao ser usado | — |
| d | Taxa de dedução social | Fração das horas que vai para o fundo comum em vez de virar vale no bolso de quem trabalhou | Calculada: 1,076 (bruta) ou 0,644 (líquida) com b = 0,3 |
| B | Renda social básica | Quantia de vales que todo cidadão recebe, trabalhe ou não | b × renda mediana |
| b | Fração da renda básica | B dividido pela renda mediana de quem trabalha | Testado de 0 a 0,6; referência 0,3 a 0,5 |
| N | População | Quantas pessoas recebem B | 204.450.049 |
| E | Pessoas ocupadas | Quantas pessoas trabalham e ganham vales | 91.479.000 |
| N/E | Residentes por pessoa ocupada | Quantas pessoas cada trabalhador sustenta na renda básica, contando ele mesmo | 2,235 |
| renda média | — | A renda de todos os trabalhadores dividida pelo número de trabalhadores | — |
| renda mediana | — | A renda do trabalhador do meio da fila, quando todos são postos em ordem de renda | — |
| μ | Mediana sobre média | Renda mediana dividida pela renda média | 1 |
| β | Peso da renda básica | Parte de toda a renda do trabalho consumida pela renda básica: b × μ × N/E | 0,670 com b = 0,3 |
| ocupação-ano | Unidade de trabalho | Uma ocupação durante um ano | — |
| l | Coeficiente de trabalho | Ocupações-ano que uma atividade usa diretamente por milhão de reais produzido | Um valor por atividade |
| A | Matriz de coeficientes técnicos | Quanto cada atividade compra das outras por real produzido | Da MIP de 2015 |
| inversa de Leontief | — | A conta que soma o trabalho de todas as etapas da cadeia produtiva | Calculada |
| H | Trabalho embutido | Trabalho direto mais indireto por milhão de reais produzido | De 1,43 a 102,93 |
| e | Ganho de exportação por ocupação-ano | Reais obtidos de fora, em termos líquidos, por ocupação-ano de trabalho exportador | R$ 54.864 |
| c | Parte do consumo individual | Fração do trabalho que vai para o que as pessoas retiram com vales | 0,634 antes da reserva; 0,594 depois |
| f | Parte dos usos comuns | Tudo o que não é consumo individual | 0,366 antes da reserva; 0,406 depois |
| φ | Reposição | Fração do investimento em capital fixo que só repõe o desgaste | 0 |
| reserva | Fundo de reserva | Parte do trabalho guardada para imprevistos, tirada do consumo individual | 4% |
| σ | Trabalho pago que não produz bens | Cuidado por titularidade e estudo pago, como fração do trabalho que produz bens | 0 |
| s | Suplementos de B | Acréscimos de B por idade e deficiência, como fração do total pago em renda básica | 0 |
| leitura bruta / líquida | — | B como fração da renda antes ou depois da dedução | As duas são calculadas |
| carga média | — | Parte de todo o trabalho que vai para os usos comuns, descontado o B | Igual a f |
| carga do trabalhador mediano | — | O que a pessoa de renda mediana paga de dedução menos o que recebe de B | 0,538 com b = 0,3 (líquida) |

## 6. O que os resultados dizem

**Com o emprego de 2015, as duas faixas não cabem juntas.** A tabela mostra d na leitura líquida, a
que sempre fica abaixo de 1. A faixa de referência para d vai até 0,50.

| Cenário | d com b = 0,3 | d com b = 0,5 |
|---|---|---|
| Base | 0,644 | 0,719 |
| O melhor dos cenários que mudam uma coisa só (reposição 0,7 toda no consumo individual) | 0,562 | 0,654 |
| Todas as hipóteses favoráveis | 0,518 | 0,610 |
| Favoráveis e 1,8 residente por pessoa ocupada | 0,471 | 0,565 |
| Favoráveis e 1,6 residente por pessoa ocupada | 0,436 | 0,531 |

**Elas só cabem com muito mais gente trabalhando e hipóteses favoráveis ao mesmo tempo.** Em 2015,
cerca de 45% da população estava ocupada. Com 1,8 residente por pessoa ocupada (cerca de 55%
trabalhando) ou 1,6 (cerca de 62%), e as hipóteses favoráveis, d cai abaixo de 0,50 com b = 0,3.
Com b = 0,5, não cai em nenhum cenário.

**A leitura bruta quebra o fechamento na maioria dos casos.** No cenário base, d bruto passa de 1 já
com b = 0,3 (1,076). Com b = 0,3, ele só fica abaixo de 1 quando boa parte do investimento é tratada
como reposição ou quando muito mais gente trabalha. Com b = 0,5, só com todas as hipóteses
favoráveis e 1,6 residente por pessoa ocupada (0,913).

**Um d alto não é uma carga alta na mesma medida.** A carga média é 0,406. O trabalhador mediano
carrega 0,538 com b = 0,3 e 0,579 com b = 0,5 (leitura líquida).

**O que isso diz sobre o critério 1.** O critério pergunta se o d necessário é um d que a população
não aceitaria. A aceitação não foi medida, e um d entre 0,5 e 0,7 pode ou não ser aceito, ainda mais
sabendo que a carga líquida é menor que d. Por isso o resultado não refuta o desenho da
distribuição. Mas mostra que os valores de referência do [Parametros.md](../../Parametros.md) não
convivem, e o documento precisa escolher entre quatro saídas:

- definir B sobre a renda líquida, dizendo que a conta é circular;
- baixar b;
- aceitar um d maior;
- ou declarar como hipótese um emprego muito acima do de 2015.

## 7. O que o protótipo não diz

- **É a economia de 2015, não um plano do Cibcom.** O que se consome, como se produz e o comércio
  com o exterior são os de uma economia capitalista num ano de recessão.
- **Conta ocupações, não horas.** As atividades com mais trabalho por real (serviços domésticos,
  pecuária) vendem sobretudo para as famílias. Se as ocupações delas tiverem jornadas mais curtas
  que a média, o trabalho que vai para o consumo individual está contado a mais, e d, um pouco a
  menos. As horas da PNAD por atividade mediriam isso.
- **Os Mínimos são uma aproximação grosseira.** O consumo das ISFLSF vai sobretudo para associações,
  sindicatos e condomínios, que não são Mínimos.
- **Há erros para os dois lados.** As despesas que faltam (cuidado, suplementos, estudo pago) fazem o
  d verdadeiro ser maior que o calculado. Contar toda a reposição como investimento (φ = 0) faz o d
  calculado ser maior que o verdadeiro. O protótipo não diz qual dos dois efeitos pesa mais.
- **O critério 5 ainda não pode ser testado de verdade.** Os Mínimos aqui são os serviços públicos
  que existiam em 2015, medidos na própria economia de 2015; por isso cabem, por definição. Para
  testar de verdade, é preciso fixar um nível de Mínimos mais alto que o atual (quanta saúde, quanta
  educação por pessoa) e ver se ele cabe. Até agora os documentos só fixam esse nível para a
  alimentação.

## 8. Como rodar (só para quem quer reproduzir os números)

Esta seção pode ser pulada. É preciso Python 3.12 ou mais novo e numpy. No Git Bash, dentro da
pasta do protótipo:

```bash
python scripts/fetch.py                      # baixa os quatro arquivos do IBGE para data/
python -m unittest discover -s tests -t .    # roda os testes
python scripts/run.py                        # escreve as tabelas em results/
```

O resultado é sempre o mesmo para os mesmos dados. As tabelas ficam em `results/structure.md` (a
estrutura do trabalho), `results/closure.md` (d contra b e os cenários) e `results/closure.csv`
(todos os números).

Se você nunca usou um terminal ou ainda não tem o Python instalado, o passo a passo completo, da
instalação ao resultado, está em [COMO-RODAR.md](../COMO-RODAR.md).
