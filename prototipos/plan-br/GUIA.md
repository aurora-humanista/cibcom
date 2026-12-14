# O que muda quando os bens dividem o mesmo orçamento?

Se as famílias gastam mais vales com alimentos, sobram menos para roupas e móveis.
O plan-br estuda como essa ligação afeta o plano e a dedução d, a parcela da
renda do trabalho que financia os usos comuns e a renda básica.

## 1. A pergunta

Cada produto pode atingir a quantidade prevista para o seu custo de plano e,
ainda assim, o conjunto pedir mais trabalho do que há disponível? O plan-br
calcula o trabalho exigido por cada cesta. Para experimentar a escolha das
quantidades sob esses limites, veja o [convergence-br](../convergence-br/GUIA.md).

## 2. O que é simulado

- **Os bens.** Os 69 bens de consumo que se estocam (comida, roupa, combustíveis, eletrodomésticos,
  carros, móveis...), da tabela de insumo-produto do IBGE de 2015. Cada um leva a sua parte da margem do
  comércio (atacado e varejo: no Cibcom, a distribuição faz parte da entrega de um bem) e as importações
  de que precisa.
- **O que fica parado.** Os serviços (trabalho doméstico, alimentação fora de casa, saúde e educação
  privadas, transporte...) são 44% do trabalho contido no que as famílias consomem e não se estocam; ficam
  no nível de 2015, e também a energia, a água, o investimento, os serviços públicos e o saldo externo.
- **Os vales.** As famílias gastam um orçamento em vales nos 69 bens. O que gastam num bem não fica
  disponível para os outros: é assim que os bens se afetam.
- **O plano.** Todo dia o custo de cada bem é ajustado; uma vez por ano (ou a cada seis meses) o plano de
  cada bem é revisto. A cada plano novo, a tabela de insumo-produto dá quanto cada um dos 67 setores
  precisa produzir e quantos trabalhadores isso exige, e o fechamento dá o d.
- **Dez anos, dia a dia**, em 288 combinações de estoques, orçamentos e cenários.

## 3. Como lidar com o estoque e fechar as contas

Testamos duas políticas de estoque do [equilibrium-cost](../equilibrium-cost/GUIA.md).
Ambas simulam uma fila que registra metade da procura que ficou sem atendimento.

- **Faixa de estoque.** Quando o estoque passa do limite, a loja pede menos vales para
  ajudar a escoar o excedente.
- **Por classe.** A loja usa a faixa para os perecíveis. Nos bens que duram, o plano
  reduz a produção por um tempo enquanto as pessoas retiram o que está guardado.

No [fechamento](../closure-br/GUIA.md), testamos dois ajustes do orçamento.

- **Com d calculado**, a quantidade de vales acompanha o valor da produção
  planejada e d varia com as necessidades do plano.
- **Com d fixo**, o orçamento em vales se mantém no valor de 2015 e as quantidades
  propostas são ajustadas para caber nele.

Um terceiro ensaio considera cada bem separadamente, sem orçamento compartilhado.

## 4. Os cenários

- **Só ruído:** a demanda oscila 5% ao dia, nada mais.
- **Uma mudança na demanda:** as pessoas passam a querer 20% menos dos perecíveis e 20% mais dos duráveis.
- **Um corte de oferta:** as entregas de carnes e laticínios caem 30% por 60 dias.
- **Um plano errado:** metade dos bens começa planejada 20% abaixo, a outra metade 20% acima.

Os tipos de produto e o quanto a demanda reage ao custo (as elasticidades) são valores ilustrativos numa
tabela, `goods.csv`, rodada também com todas as elasticidades pela metade e em dobro.

## 5. O que os resultados dizem

**Um plano pode se estabilizar e pedir trabalho demais.** No cenário de mudança
da procura, com a faixa de estoque, d calculado, revisão anual, elasticidades da
tabela e ruído de 5%, o valor do plano termina 6,5% acima do de 2015. O consumo
médio fica 4,9% acima da referência. O plano chega a exigir 2,24% mais trabalho.
A dedução termina em 0,6396. Com d fixo, o total é limitado por construção.

**O que as famílias retiram também importa.** Nas 288 simulações, todos os bens
passaram no teste de estabilização deste protótipo. Mesmo quando a loja atende
os pedidos pelo custo do dia, pode haver gente que levaria mais ao custo de
plano. A parcela que faltou em relação a essa referência chegou a 2,7%.

**As contas dos vales e o estoque físico são medidas diferentes.** Nos testes com
orçamento, a maior diferença anual em módulo entre vales gastos e custo de plano
do que saiu da loja, dividida pelas ocupações de 2015, foi de 0,42% com a faixa
e 2,2% por classe. Para conhecer o saque físico, é preciso acompanhar os estoques.

O gráfico acompanha d quando os pedidos iniciais alternam entre 20% acima e
20% abaixo da referência.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/charts/d-path-dark.svg">
  <img alt="A dedução de cada plano anual com faixa de estoque e por classe fica perto do valor de 2015." src="results/charts/d-path-light.svg" width="900">
</picture>

## 6. O que o protótipo não diz

- **É a estrutura de um ano só,** 2015, um ano de recessão numa economia capitalista.
- **A demanda é inventada,** com elasticidades ilustrativas; os tipos também são ilustrativos.
- **O trabalho exigido é medido após a escolha da cesta.** Aqui os setores
  continuam funcionando, sem racionamento de insumos nem substituição entre bens.
- **A estabilidade é local a este teste.** Mede se a quantidade de cada bem se
  aproxima da referência. O modelo conjunto também verifica se as trocas cabem
  nos recursos e se ainda há uma mudança vantajosa.

## 7. Como rodar (só para quem quer reproduzir os números)

Precisa dos dados do closure-br. Da pasta `prototipos`:

```bash
cd closure-br && python scripts/fetch.py && cd ../plan-br
python -m unittest discover -s tests -t .   # roda os testes (cerca de meio minuto)
python scripts/run.py                       # roda as 288 economias
```

As tabelas ficam em `results/summary.md`.

Consulte as [definições técnicas](README.md), os [resultados](RESULTS.md) ou
as [instruções de instalação](../COMO-RODAR.md).
