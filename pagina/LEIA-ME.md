# Cibcom · Caderno de experimentos

Este caderno acompanha a página de resultados do [Cibcom](https://github.com/aurora-humanista/cibcom). Extraia a pasta inteira antes de abrir os arquivos. Os dois painéis funcionam sem conexão com a internet.

## Para que servem os seis experimentos

O aço usado na ferrovia também serviria para um secador. Com os mesmos serviços e prazos, podemos comparar o trabalho que cada alternativa exige sem que as oficinas comprem o aço entre si. Se aparecer um traçado mais curto, é preciso refazer a comparação. O cálculo começa quando alguém apresenta a ideia.

As sete perguntas abaixo mostram onde essa resposta funciona e quais informações ainda podem faltar. Duas usam o mesmo estudo de investimento. A comparação com mercados simulados tem outra pergunta e uma planilha própria no site.

## Comece por uma pergunta

| Pergunta | Para experimentar ou conferir |
| --- | --- |
| Quando compensa terminar a ferrovia? | [Painel da ferrovia](prototipos/investimentos/results/painel.html) e [guia de investimento](prototipos/investimentos/GUIA.md) |
| Se dois bens custam dez horas, a qual destinar o minério? | [Conta de P e Q](prototipos/convergence-br/PILOTO.md) e [painel da produção](prototipos/convergence-br/results/painel.html#inicio) |
| O que a loja consegue observar quando um bem falta? | [Guia das retiradas e dos estoques](prototipos/equilibrium-cost/GUIA.md) e [ensaios](prototipos/equilibrium-cost/results/runs.csv) |
| A produção se ajusta dentro dos limites? | [Cesta e orçamento](prototipos/plan-br/GUIA.md), [ajuste da produção](prototipos/convergence-br/GUIA.md) e [painel dos testes](prototipos/convergence-br/results/painel.html#ruido) |
| A renda básica cabe na dedução proposta? | [Guia de distribuição](prototipos/closure-br/GUIA.md) e [cenários](prototipos/closure-br/results/closure.csv) |
| Como avaliar uma proposta e prestar contas? | [Iniciativa](prototipos/investimentos/results/painel.html#iniciativa), [responsabilidade](prototipos/investimentos/results/painel.html#contas) e [previsões](prototipos/investimentos/results/previsoes.csv) |
| Quanto tempo levam os cálculos? | [Guia de escala](prototipos/labval-gpu/GUIA.md) e [medições](prototipos/labval-gpu/results/measurements.txt) |

## Como ler os resultados

Os arquivos CSV usam vírgula entre campos e ponto como separador decimal. Os relatórios em Markdown explicam as unidades, os critérios e os limites de cada teste. As linhas dos cenários descrevem hipóteses escolhidas para os experimentos. Contá-las não permite estimar a frequência desses casos numa economia real.

Os textos [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md) e [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) descrevem as regras propostas. Para repetir os ensaios com o código, consulte [Como rodar](prototipos/COMO-RODAR.md) e use a versão do repositório que contém a página. As remissões a arquivos fora deste caderno indicam onde encontrá-los no projeto.
