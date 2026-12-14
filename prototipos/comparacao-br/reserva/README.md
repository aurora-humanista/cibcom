# Quanto tempo a reserva dá às famílias?

[Abrir o painel offline](painel.html) · [Protocolo anterior à rodada](PROTOCOLO.md) · [Médias](dados/medias.csv) · [Diferenças e intervalos](dados/pares.csv) · [Conferir os arquivos](#como-reproduzir)

**No corte logístico, a primeira falta de um alimento básico passou de 9,1 para 31,6 dias depois da interrupção.** O Cibcom mensal cobriu 64,86% da cesta dos 20% de menor renda inicial em 900 dias. A proposta cobriu 65,42%. O índice de trabalho por cesta caiu 0,86%. São médias de 30 simulações no cenário com 95% das horas disponíveis.

Há uma razão para manter a proposta em teste. Com apenas 90% das horas, o grupo de menor renda recebeu menos da cesta completa durante os 60 dias iniciais em todos os cenários, mesmo quando faltaram menos alimentos básicos. E, quando o mercado por leilão recebeu a mesma proteção, a proposta passou nos quatro critérios de comparação em apenas um dos oito cenários com 95% das horas.

O [estudo seguinte](../transicao/README.md) distingue os 60 dias após a implantação dos dias 180 a 239 usados aqui. Testa uma parcela igual na emissão dos novos vales, preserva os estoques e as encomendas anteriores à troca e oferece a mesma regra aos mercados. O [painel da transição](../transicao/painel.html) mostra os cinco grupos e o que muda depois do fim da parcela.

## A decisão da loja

Imagine que a loja tenha recebido 0,69 unidade de carne, para um compromisso diário de 0,80. A reserva cobre a diferença de 0,11. A entrega básica continua enquanto o estoque alcançar. Na [sequência 86201](dados/dias.csv), esse é o dia 195 do corte logístico. A carne começa a faltar no dia 212 na proposta e no dia 192 na regra mensal. O leite na origem começa a faltar nos dias 222 e 189, respectivamente.

O cálculo usa unidades próprias de cada produto. Um dia de referência vale uma unidade. O alvo de proteção é o menor entre 15% do mínimo por dia de reposição e a quantidade que pode ser consumida antes do vencimento. Esse percentual é uma escolha do ensaio. A validade de sete dias para todos os alimentos é uma convenção do protótipo.

| Produto do modelo | Prazo de reposição | Alvo de reserva | Dias do mínimo de 0,80 |
|---|---:|---:|---:|
| Carne bovina e mais sete itens | 30 dias | 3,60 | 4,5 |
| Leite na origem, aves e ovos, pesca e aquicultura | 120 dias | 4,80 | 6 |

Uma reserva de 4,5 mínimos pode durar mais de 4,5 dias quando continuam chegando entregas parciais. As duas regras partem dos mesmos estoques e lotes a caminho. A [loja](../duelo/retail.py) serve o básico de hoje antes de guardar qualquer unidade e vende os lotes mais antigos primeiro. A cada dia limita o que guarda pela idade dos lotes. Se não houver procura para a sobra liberada, a perda por vencimento entra na conta.

## A decisão de produção

1. A [previsão por saldo](regras.py) usa os pedidos observados, a fração de dias em que houve oferta, o custo em vales ou o preço observado e a última encomenda. Uma prateleira vazia não revela a procura adicional.
2. Para cada bem, à quantidade diária prevista somamos o desvio entre o saldo desejado e o disponível, dividido pelo prazo de reposição mais 30 dias. O saldo desejado inclui o estoque técnico da base e o consumo durante a reposição. O disponível inclui o estoque na loja e a produção em trânsito. A revisão percorre metade da distância da última encomenda até esse novo pedido. O estoque técnico da previsão e a reserva protegida da loja têm funções distintas.
3. O [plano](../../convergence-br/convbr/planner.py) assegura os compromissos viáveis e realoca os recursos restantes entre parcelas adicionais de valor marginal decrescente. A parte já protegida fica fora da procura livre. O peso de uma hora adicional é 0,40, escolhido no desenvolvimento. Também ensaiamos 0,75 nos dois arranjos. O [leilão protegido](../duelo/market.py) usa a mesma projeção e os lances das firmas, com crédito e custos de produção.
4. Se a remessa de ontem chegou abaixo de 95% do previsto, a [reposição](../duelo/response.py) eleva a encomenda mínima ao piso dividido pela fração recebida, respeitando a capacidade. Uma queda de 30% pede ao menos 0,80 ÷ 0,70 ≈ 1,143 unidade por dia. A incapacidade de produzir não reduz o direito usado para medir a falta.

Os fornecedores do leilão têm compromissos técnicos e alimentares. No [mercado com compra voluntária](../lucro/README.md), as empresas escolhem pelo lucro esperado, podem parar e podem recusar a compra pública. Ele também muda a formação de preços, o crédito e a gestão das lojas. A comparação com ele não isola o efeito de uma única instituição.

## O que mudou nos oito cenários

A referência é o Cibcom mensal com teto de 95% das horas. A falta mede a parcela média dos 11 mínimos alimentares que o primeiro quinto deixou de receber nos dias 180 a 239. A cesta soma 69 bens até o alvo de cada produto, ponderados pelo trabalho de referência. Um excedente de arroz não compensa a falta de leite. O primeiro quinto recebe 12% dos recursos para as compras adicionais. A parte protegida é repartida igualmente.

| Cenário | Falta no Cibcom mensal | Falta na proposta | Cesta do 1º quinto em 60 dias | Cesta do 1º quinto em 900 dias | Cesta geral em 900 dias | Trabalho por cesta |
|---|---:|---:|---:|---:|---:|---:|
| Sem choque estrutural | 0,00% | 0,00% | −0,29 | +0,39 | +0,70 | −0,58% |
| Interrupção logística | 6,09% | 3,73% | +0,23 | +0,56 | +0,87 | −0,86% |
| Quebra de safra | 2,08% | 1,47% | +0,08 | +0,30 | +0,81 | −0,77% |
| Mudança de preferências | 0,00% | 0,00% | −0,27 | +0,40 | +0,89 | −0,93% |
| Nova técnica sob escassez | 0,00% | 0,00% | +0,90 | +0,59 | +1,05 | −0,75% |
| Choques combinados | 5,78% | 3,66% | +0,88 | +0,67 | +0,98 | −0,88% |
| Erro de previsão | 5,89% | 3,65% | +0,83 | +0,48 | +0,83 | −0,96% |
| Interrupções repetidas | 6,09% | 3,73% | +0,23 | +0,82 | +0,84 | −0,50% |

As três colunas de cesta mostram **mudança em pontos percentuais**. A última mostra a variação relativa do índice de trabalho por cesta. A tabela usa as médias sem arredondamento antes de subtrair ou dividir. A janela inicial de referência é a mesma nos cenários sem corte. Para comparar custo e atendimento usamos 900 dias completos em ambos, inclusive os primeiros 180 dias. O [caderno anterior](../README.md) usa 360 dias para algumas coberturas.

O índice divide o trabalho total, descontada a variação do estoque e dos lotes em trânsito em trabalho de referência, pela soma das cestas atendidas. Na interrupção, a proposta usou 95,00% das horas contra 94,87% no mensal. A cobertura geral foi de 87,87% contra 87,00%. A perda por vencimento caiu de 0,502% para 0,051% da base de trabalho. A redução de 2,36 pontos da falta tem intervalo pareado de 95% de 2,32 a 2,40 pontos.

## Quanto do ganho vem da proteção?

Os [controles com prazo de entrega](dados/medias.csv) mostram a diferença entre proteger e antecipar. Para um corte de 30% nos sete primeiros alimentos, do dia 180 ao 239, a encomenda do dia 180 já saiu quando chega a notícia. A resposta do dia 210 alcança a loja no dia 240 para bens de prazo curto e no dia 330 para os de prazo longo.

| Regra com 95% das horas | Falta inicial | Cesta do 1º quinto em 900 dias | Cesta geral em 900 dias | Índice de trabalho por cesta |
|---|---:|---:|---:|---:|
| Cibcom mensal | 6,09% | 64,86% | 87,00% | 1,09450 |
| Mensal com reserva e reposição | 1,75% | 64,79% | 86,83% | 1,09629 |
| Previsão por saldo simples | 7,30% | 65,42% | 87,94% | 1,08406 |
| Saldo com realocação | 6,77% | 65,45% | 87,96% | 1,08418 |
| Realocação e só reserva | 3,73% | 65,46% | 87,92% | 1,08441 |
| Realocação e só reposição | 6,77% | 65,38% | 87,88% | 1,08538 |
| **Proposta completa** | **3,73%** | **65,42%** | **87,87%** | **1,08510** |
| Leilão com a mesma proteção | 3,76% | 65,40% | 87,85% | 1,08500 |
| Firmas com compra voluntária | 12,93% | 63,19% | 85,11% | 1,09456 |

O saldo simples é mais econômico por cesta e deixa mais alimentos em falta. A regra mensal com proteção reduz ainda mais a falta e sacrifica parte do atendimento total. No corte que começa no dia 180, a reposição aumenta o custo sem mudar a falta inicial. Foi a reserva que fez a diferença nesse período.

Quando variamos [o começo do corte](dados/datas.csv) entre 30 datas, a reposição também ajudou. A média da falta ficou em 5,86% no mensal, 3,68% com realocação e reserva, 1,97% na proposta e 2,01% no leilão protegido. Na véspera da revisão a proposta teve 0,36% de falta. No dia da revisão teve 3,70%. São outras sequências, por isso esse último número difere dos 3,73% da tabela. Em um [corte severo](dados/duracao.csv) de 70% a partir do dia 179, a proposta ainda deixou 33,49% do mínimo descoberto.

## O confronto com as alternativas

Contamos quantos cenários passam nos quatro critérios. A falta inicial do piso não pode crescer e a cobertura do primeiro quinto em 900 dias não pode cair. A cobertura geral precisa aumentar e o trabalho por cesta precisa cair. Não há pontuação média que permita trocar uma piora de acesso por eficiência. O quadro conta cenários, não probabilidades de sucesso.

| Referência | Teto de 90% | Teto de 95% | Teto de 100% | Mesmas horas usadas, a partir de 95%¹ |
|---|---:|---:|---:|---:|
| Cibcom mensal | 8 de 8 | 8 de 8 | 8 de 8 | 8 de 8 |
| Leilão protegido | 0 de 8 | 1 de 8 | 2 de 8 | 1 de 8 |
| Compra voluntária | 8 de 8 | 6 de 8 | 0 de 8 | 8 de 8 |
| Saldo simples | 0 de 8 | 0 de 8 | 0 de 8 | Sem teste |

¹ Diagnóstico posterior descrito abaixo. Nos três tetos, os quatro critérios contra o Cibcom mensal continuam atendidos pelos limites inferiores dos intervalos pareados. Veja o [placar por cenário](dados/decisao.csv) e as [trajetórias](dados/principal.csv). Nas médias dos 11 alimentos a 95%, nenhum dos [produtos](dados/produtos.csv) teve aumento de falta inicial contra o mensal. No teto de 100% com interrupções repetidas, o quinto de maior renda perdeu 0,004 ponto da cesta em 900 dias.

No corte a 95%, o leilão protegido exigiu ligeiramente menos trabalho por cesta que a proposta. As diferenças entre ambos são pequenas o bastante para o [custo de coordenação](dados/custos.csv) mudar a leitura. Se apenas a proposta paga uma hora adicional por mil, ela passa nos quatro critérios em zero de oito cenários. Se só o leilão paga, passa em seis. Se ambos pagam uma hora, passa em um. São custos hipotéticos. Não medimos despesas administrativas reais.

## Dois diagnósticos feitos depois da rodada

### A eficiência depende de trabalhar mais?

Para cada referência, repetimos o ensaio de 95% e demos à proposta no máximo as horas que a referência efetivamente usou naquele mês. A proposta não recebe a sequência futura na previsão. Em todos os [21.600 registros mensais](dados/limites.csv), as horas usadas coincidiram com o teto dentro da precisão dos dados. O exercício é retrospectivo. Não supõe que um plano real conheça de antemão o que as empresas fariam.

No corte com as horas do Cibcom mensal, os dois usaram 94,87% da base. A cobertura geral passou de 87,00% a 87,81%, a do primeiro quinto de 64,86% a 65,35% e o índice de trabalho por cesta de 1,09450 a 1,08442. Mantivemos a redução da falta de 6,09% a 3,73%.

Com as horas das empresas que podem recusar a compra, ambos usaram 91,84% da base no corte. A falta foi de 12,93% com as firmas e 3,93% com a proposta. A cesta do primeiro quinto passou de 63,19% a 63,85%. Nos oito cenários esse grupo ganhou em média ao longo de 900 dias. Em 20 dos 240 pares individuais perdeu cobertura. Na janela curta houve perda média em três cenários. Contra o mensal, em quatro. Consulte [trajetórias sob o novo limite](dados/horas.csv) e [intervalos pareados](dados/horas_pares.csv).

### O que aconteceu durante a espera?

No teto de 90%, no corte de entregas, a falta do mínimo caiu de 5,61% para 4,16%, mas a cobertura da cesta do primeiro quinto em 60 dias caiu de 59,18% para 59,00%. Dentro dessa diferença de −0,18 ponto, o movimento de bens em trânsito contribuiu com −0,61. O uso dos estoques, a menor perda de transporte, a parcela igual do básico e o menor excedente atenuaram a queda. A [decomposição](dados/janela.csv) fecha em cada sequência.

O primeiro quinto recebe 60% da média por pessoa das compras adicionais, além do básico igual para todos. Por isso a conta da cesta pode ser reescrita como 60% do total retirado, mais 40% do básico e menos o que passou do alvo desse grupo. O que saiu da loja se decompõe em produção menos variações de fila e de estoque, perdas logísticas e vencimentos. Todos os termos são ponderados pelo mesmo trabalho de referência.

Nesse corte o saldo de cobertura acumulado desde o dia 180 levou 119 dias na mediana para deixar de ficar negativo até o fim. O indicador não atribui equivalência social a uma privação hoje e uma entrega posterior. Nos testes exploratórios de desenvolvimento, usar o volume produzido no mês anterior para limitar a projeção do fluxo em trânsito também não eliminou a perda inicial. Mantivemos a regra do protocolo.

**Decisão recomendada.** Preservar a regra padrão e manter esta variante disponível para pesquisa. Antes de uma troca geral, repetir o teste com proteção explícita da cesta completa do primeiro quinto durante a transição. Medir o atraso que as famílias aceitam, os custos de conferir entregas e o que ocorre com as perdas em cada produto. A proximidade com o leilão protegido impede atribuir à forma de coordenação toda a vantagem de uma reserva que ambas as instituições podem adotar.

## Como reproduzir

O [painel](painel.html) funciona sem servidor. Os controles usam os dados incorporados ao HTML. Os links para documentação e tabelas abrem os arquivos da pasta. Em PowerShell, entre em `prototipos/comparacao-br`. Para conferir o manifesto, as contas físicas, a distribuição, os pareamentos e o placar, basta a biblioteca padrão do Python.

```powershell
py -3.12 -B -X utf8 reserva/conferir.py
```

Para refazer o estudo, use o ambiente do protótipo vizinho ou crie um ambiente com `py -3.12 -m venv .venv` e instale `requirements.txt`. Os testes foram feitos com Python 3.12, NumPy 2.3.5 e SciPy 1.16.3.

```powershell
$python = "../convergence-br/.venv/Scripts/python.exe"
& $python -B -X utf8 -m unittest discover -s reserva/tests
& $python -B -X utf8 -m reserva --etapa repetir
$destino = Join-Path ([System.IO.Path]::GetTempPath()) ("Cibcom-reserva-" + [guid]::NewGuid())
& $python -B -X utf8 -m reserva --etapa tudo --jobs 6 --out $destino
& $python -B -X utf8 reserva/conferir.py --out $destino
```

Sem argumentos, `-m reserva` só confere os arquivos. `repetir` recalcula um subconjunto das trajetórias, dos extratos e dos limites de horas. `tudo` grava os dados, o painel e o manifesto no destino. Em pasta nova, inclui também os dois textos do caderno e o verificador. Os links para os demais protótipos exigem a estrutura do repositório. Para refazer partes, use `principal`, `calendario`, `duracao`, `custos`, `janela` ou `horas` e depois `relatorio` com o mesmo destino. O padrão de saída é a pasta deste caderno. O parâmetro `--out` permite preservar os arquivos de referência.

| Bloco | Material que acompanha o estudo |
|---|---|
| Principal | [5.520 trajetórias](dados/principal.csv), [18.480 registros por alimento](dados/alimentos.csv) e [5.064 registros diários](dados/dias.csv) de dois cenários com seis regras e dois bens |
| Calendário | [4.500 trajetórias de 300 dias](dados/calendario.csv), agregadas primeiro por sequência para os intervalos |
| Duração e custos | [450 trajetórias](dados/duracao.csv) de três interrupções e [960 trajetórias](dados/custos.csv) com trabalho administrativo |
| Diagnósticos | [720 decomposições](dados/janela.csv) e [720 limites por trajetória](dados/horas.csv) com seus perfis mensais |

Os quatro blocos previstos no protocolo contêm 11.430 trajetórias. Contar as mesmas 30 sequências várias vezes não amplia a amostra. Para os intervalos, reamostramos 4.000 vezes a diferença entre sequências pareadas, usando o [mesmo cálculo dos demais ensaios](../duelo/evidence.py). A função de ganho em `pares.csv`, `decisao.csv` e `horas_pares.csv` orienta cada sinal a favor da regra à esquerda. Para falta e índice de trabalho, um número positivo indica redução. O arquivo `janela.csv` conserva os sinais de contribuição para a cobertura. O [manifesto SHA-256](SHA256SUMS) cobre as 15 tabelas e o painel.

As hipóteses de ruído, renda, curvas de procura, tipos de empresas, capacidade e transporte vêm do [modelo de produção](../METODO.md). Os pesos usam a base brasileira dos protótipos. O estudo não incorpora todos os custos de governança, não mede as preferências das famílias reais e não identifica o efeito de substituir uma economia nacional. Os intervalos refletem apenas os sorteios neste modelo.
