# O minério de P e Q

O exemplo pequeno permite resolver duas perguntas separadamente. Em que ponto
não compensa transferir mais minério? A regra de ajuste leva a esse ponto?

## O que fica constante

Reproduzimos a conta da nota 31 de *O cálculo sem preços*, com as quantidades
multiplicadas por cem. Há 5.400 horas e 400 unidades de minério. P e Q custam
dez horas cada. P usa duas unidades de minério e Q usa uma. Um terceiro conjunto
de bens, R, exige uma hora por unidade e nenhum minério. Todo o minério e todo
o trabalho são usados.

$$
q=400-2p,\qquad r=5400-10(p+q)=1400+10p.
$$

Começamos em 100 P, 200 Q e 2.400 R. Ao trocar um P por dois Q, dez horas
saem dos demais bens. O ajuste continua na mesma reta viável.

Para fechar a dinâmica, supomos que as pessoas gastem 1.170, 2.160 e 2.070
certificados em P, Q e R a cada revisão. A loja escoa toda a produção antes
do próximo ajuste. Os pedidos por unidade são

$$
s_P=1170/p,\qquad s_Q=2160/q,\qquad s_R=2070/r.
$$

A partilha fixa dos gastos e o escoamento instantâneo são hipóteses do piloto.
Eles não valem na simulação diária dos 69 bens.

## A conta do último uso atendido

Se x é o custo adicional de uma unidade de minério em horas, a razão média
m entre certificados e custo total das retiradas é

$$
m=\frac{5400}{5400+400x},\qquad
e_P=\frac{s_P/m-10}{2},\qquad e_Q=s_Q/m-10.
$$

Testamos cada uso como marginal. Para um uso que gasta a unidades de minério
e pede s certificados por produto, a equação de margem dá

$$
m=\frac{5400-400s/a}{5400-4000/a}.
$$

A solução precisa satisfazer $m>0$ e $x=\min(e_P,e_Q)\geq0$.
Na cesta inicial, P é o uso marginal. Resultam m = 0,9, x = 1,5, excedente
de 1,5 em P e de 2 em Q. Há motivo para deslocar minério para Q.
O 1,7 citado como possibilidade no artigo não entra como alvo.

## Uma raiz independente da regra

Um P adicional desloca dois Q e libera dez horas para R. Mantidas as parcelas de
gastos, a condição de que a troca marginal não traga ganho é

$$
\frac{1170}{p}-2\frac{2160}{400-2p}
+10\frac{2070}{1400+10p}=0.
$$

O lado esquerdo é estritamente decrescente entre 0 e 200 e muda de sinal.
A bisseção dá $p^*=96{,}520395$, $q^*=206{,}959210$ e
$r^*=2365{,}203949$, com $x^*=1{,}925243$.
Nesse ponto, $e_P=e_Q$ e $s_R=m$. Outra conferência usa o programa linear
para achar uma direção viável e a procura inversa com elasticidade unitária
para escolher o passo. O teste chega à mesma raiz.

## O ganho que separa amortecimento de instabilidade local

Na regra proporcional, definimos $G=e_P-e_Q$ e
$p_{t+1}=p_t+kG(p_t)$. Com k = 4, o primeiro passo é de 100 para 98.
Na regra de passo fixo, o sinal de G basta para deslocar quatro unidades de P.
O primeiro passo vai de 100 para 96. O segundo volta para 100.

No ponto de equilíbrio, o uso marginal muda de Q à esquerda para P à direita.
Por isso calculamos as duas derivadas. Na raiz vale $s_P-2s_Q=-10m$.
Diferenciando a expressão de G de cada lado, obtemos

$$
G'_{\pm}=\frac{(s'_P-2s'_Q)/2+5m'_{\pm}}{m},\quad
s'_P=-1170/p^2,\quad s'_Q=4320/q^2.
$$

$$
m'_-=-\frac{400s'_Q}{5400-4000},\qquad
m'_+=-\frac{200s'_P}{5400-2000}.
$$

Os valores são aproximadamente −0,351624 à esquerda e −0,144786 à direita.
Os fatores de um passo são $1+kG'_-$ e $1+kG'_+$. Para ganhos positivos
pequenos, os dois lados contraem ou o ajuste cruza uma vez para o lado que
contrai. Quando os dois fatores são negativos, cada passo cruza a raiz.
É preciso verificar o produto dos fatores, que mede a volta em dois passos.
Igualando o produto a um, encontramos o limiar positivo

$$
k_{\rm crit}=-1/G'_- -1/G'_+=9{,}750688\ldots
$$

A raiz atrai desvios suficientemente pequenos para $0<k<k_{\rm crit}$.
Acima do limiar, ela é localmente instável. No próprio limiar o teste linear
é inconclusivo. Para k = 8, o fator de dois passos é 0,287. Para k = 10,
é 1,127. Essa conta é local e depende das hipóteses deste exemplo. O ganho k
tem unidades diferentes da fração η da regra de produção dos 69 bens.

## Como ler os resultados

Exigimos $|G|<10^{-6}$ por pelo menos seis observações até o fim. Com k = 4
o critério passa desde a revisão 16 e com k = 8 desde a 21. Com k = 9
a aproximação passa o teste desde a revisão 61 ao estender o horizonte
para 240 revisões. A rodada curta, sozinha, não distingue lentidão de
instabilidade. Para k = 11 e k = 12, o programa encerra a trajetória se a
hipótese de um custo marginal não negativo deixa de servir.

Os [resultados](results/pilot.csv) registram a última observação válida.
As [trajetórias](results/pilot_paths.csv) permitem conferir cada conta.
O [código](convbr/pilot.py) e os [testes](tests/test_pilot.py) incluem
a comparação das derivadas analíticas com diferenças finitas dos dois lados.
