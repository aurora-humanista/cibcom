# Quando a entrega falha

Esta [linha de pesquisa comparativa](../../avaliacoes/mercado/README.md) investiga quem recebe os bens e a que custo sob regras diferentes. O [balanço de cálculo e conhecimento](../../Calculo%20e%20Conhecimento.md) trata em separado da possibilidade de decidir entre usos dos recursos e de rever o plano com informação local.

[Abrir o painel da etapa 2](results/painel.html) · [Firmas que só buscam lucro](lucro/painel.html) · [Reserva e trabalho por cesta](reserva/painel.html) · [Consumo na transição](transicao/painel.html) · [Informação, propriedade e técnicas](instituicoes/painel.html) · [Modelo e hipóteses](METODO.md) · [Resultados por sequência](results/trajetorias.csv) · [Etapa 1](../../avaliacoes/mercado/piloto/index.html)

O [primeiro piloto](../../avaliacoes/mercado/piloto/README.md) repartia uma entrega já produzida entre dois bairros. Nesta etapa, o que chega à loja depende também das encomendas, das horas disponíveis, dos insumos disputados e do prazo de produção.

**Com o mesmo piso alimentar, que diferença faz decidir a produção em conjunto?** De um lado, o Cibcom revê o conjunto das encomendas. Do outro, três fornecedores por produto disputam fatores de produção, recebem pelas vendas, pagam custos e podem perder o controle da instalação. Os dois têm acesso às mesmas técnicas. Os bairros continuam no teste, agora com estoques perecíveis, preços locais e uma rota que consome trabalho.

## Até quando o estoque protege o mínimo?

O [ensaio de reserva alimentar](reserva/README.md) acrescenta uma previsão que considera as entregas a caminho, separa os lotes por validade e testa a reposição de perdas. No corte logístico, com 95% das horas, a primeira falta passou de 9,1 para 31,6 dias depois da interrupção. Quando repetimos a simulação com as horas efetivamente usadas pelo Cibcom mensal, a cobertura geral em 900 dias passou de 87,00% para 87,81%. Sob o teto de 90%, a cesta dos 20% de menor renda caiu nos primeiros 60 dias nos oito cenários.

O [painel do ensaio](reserva/painel.html) inclui o leilão com a mesma proteção e firmas livres para recusar a compra pública. Mede o atendimento e o trabalho acumulados ao longo dos mesmos 900 dias.

## Quem perde consumo quando a regra muda?

O [painel da transição](transicao/painel.html) acompanha os 900 dias da implantação e a divisão dos vales entre cinco grupos. Na interrupção com 90% das horas, a reserva reduziu de 68,53% para 65,34% a cobertura da cesta do primeiro quinto no dia da mudança. Repartir parte da nova emissão por igual elevou essa cobertura a 71,20%. O [caderno](transicao/README.md) mede o custo para os outros grupos, a retirada da parcela e o que acontece quando as preferências diferem.

## Quem conhece a falta e quem recebe o produto?

No [laboratório de instituições](instituicoes/README.md), cada economia recebe somente o que poderia observar no momento de decidir. A comparação acompanha os registros do próprio dia no Cibcom, os dados locais das firmas e as cotações com atraso. Há uma versão restrita a sinais de preço em cada um dos dois mercados. Outra dá ao mercado protegido a mesma rede e as mesmas técnicas abertas do Cibcom.

O [painel interativo](instituicoes/painel.html) permite combinar o alcance da rede, o tempo de comunicação e o acesso às técnicas. Um teste separado varia a concentração da propriedade. A conta distingue a fração da renda, a fração de bens efetivamente recebidos e as participações detidas antes e depois da simulação. O caderno detalha as hipóteses de preços, investimento e produção.

## O que chamamos de mercado

No [painel de produção](results/painel.html), os fornecedores disputam trabalho e insumos em leilão e cumprem contratos de produção. Até o tratamento sem piso alimentar conserva um mínimo técnico de 20%. O resultado depende dessas instituições.

O [caderno de decisão por lucro](lucro/painel.html) separa a obrigação técnica do objetivo da firma. Ele repete o leilão sem o mínimo e compara firmas que escolhem os próprios preços, podem parar de produzir e podem recusar a compra pública. [Método, controles de renda e horas de trabalho](lucro/README.md).

## Como o estoque e a distribuição afetam o acesso aos alimentos?

No corte logístico, as lojas recebem 70% das remessas de sete alimentos durante 60 dias. Medimos a parcela dos 11 mínimos alimentares que faltou ao quinto de menor renda inicial. Para a cesta completa, contamos os 69 bens e os cinco grupos de renda durante 360 dias. As duas medidas começam no dia 180. Consulte as [médias por cenário](results/medias.csv) e as [diferenças pareadas](results/pares.csv).

1. **A proteção pesa muito.** Sem garantia e com verba desigual, a falta no corte simples foi de 37,82% no mercado. Igualar toda a verba por transferência a reduziu a 6,01%, mesmo sem entrega pública. A encomenda pública com verba livre desigual chegou a 6,40%. Os perfis de gasto são ilustrativos e a composição marginal é igual. O tamanho do efeito depende dessas escolhas.
2. **A gestão de estoque pode ser compartilhada.** Quando as duas lojas guardaram parte do estoque para os próximos dias, a falta foi de 4,55% no Cibcom e 4,59% no mercado com piso. Com a mesma reserva e lances diários pelo saldo, ficou em 4,52% e 4,53%. Comparar uma loja com reserva e outra sem ela atribuiria à organização da produção um efeito do varejo.
3. **Uma regra de remanejamento pode piorar a distribuição.** Quando o corte muda de bairro a cada dez dias, o Cibcom com dados atuais registra 6,53% de falta. Com informes de uma semana atrás, registra 13,93%, acima dos 11,76% sem remanejamento. Conferir a carga do dia, ainda usando o estoque antigo, reduz a falta para 8,51%. O mercado contratado por cobertura apresenta comportamento semelhante. Consulte os [testes locais](results/locais.csv) e os [pares de informação](results/informacao.csv).

## O que vale experimentar

**O aviso da loja aos produtores é a mudança mais promissora para o corte logístico.** A loja detecta a diferença entre carga devida e recebida. Enquanto há perda, suspende escolhas adicionais daquele produto. Na revisão, calcula quanto é preciso despachar para que chegue o piso, sujeito à capacidade. As duas medidas podem ser aplicadas em conjunto ou separadamente em ambos os sistemas.

Cruzamos 30 posições do corte no mês com 30 novas sequências. As datas recebem peso igual. Não conhecemos a frequência real de cada uma.

| Reação | Falta no Cibcom | Falta no mercado protegido |
|---|---:|---:|
| Regra habitual | 6,15% | 6,03% |
| Reagir à primeira perda | 2,59% | 2,59% |
| Exigir insuficiência por dois dias para rever a encomenda | 2,70% | 2,70% |

Na reação imediata, a falta caiu 3,56 pontos no Cibcom e 3,44 no mercado. A diferença de falta entre os dois após a mudança foi de 0,005 ponto a favor do Cibcom, com intervalo de −0,019 a +0,026. O atendimento da cesta em 120 dias aumentou cerca de 0,16 e 0,18 ponto, respectivamente. O índice de trabalho por cesta subiu ligeiramente. [Médias do calendário](results/mes_completo.csv) · [Pares por semente completa](results/pares_calendario.csv).

Se o corte dura um único dia, a encomenda extra pode chegar quando a loja já se recuperou. No corte leve de 10%, bloquear escolhas ainda que a entrega cubra o piso aumentou o descarte e reduziu a cobertura da cesta. Exigir insuficiência efetiva e confirmar a perda evitou esses excessos no teste leve, mas fez perder uma revisão quando a crise começou na véspera. Confira as [intervenções](results/intervencoes.csv).

O [limite físico](results/limites.csv) responde a outra pergunta. Conhecendo o corte simples desde o primeiro instante e dando prioridade absoluta ao mínimo, teria sido possível reduzir a falta do Cibcom mensal a 0,64%, com os estoques e lotes que ele possuía naquele momento. Essa referência sacrifica objetivos e usa informação que os participantes não têm.

## Por que o Cibcom protegeu mais alimentos na crise combinada?

Na [decomposição em novas sequências](results/decomposicao.csv), só mudar as preferências junto com o corte manteve a diferença de falta em cerca de 0,02 ponto a favor do mercado. Com o aperto de insumos e capacidade, o sinal se inverteu. O Cibcom encomendou 105,69% da referência dos seis alimentos atingidos de prazo curto e as empresas, 100,49%. A produção total ponderada pelo trabalho ficou em 93,71% e 96,91% da referência. O teste localiza a mudança no conjunto de restrições produtivas. Não identifica qual insumo, isoladamente, a causou.

O momento da informação também conta. Antecipando o corte em sete dias e aplicando o aviso e a reposição nos dois lados, a falta nos choques combinados ficou em 1,60% e 1,62%.

## É possível entregar mais com as horas restantes?

O ensaio de [ajustes de produção](results/ajustes_medias.csv) usa 30 sequências novas por cenário. Uma segunda encomenda procura atender pedidos observados com as horas e os insumos que restam, preservando todas as quantidades já decididas. A cobertura média da cesta cresceu nos oito cenários, entre 0,001 e 0,182 ponto percentual. Na crise combinada subiu de 86,64% para 86,79%. O mercado protegido atingiu 87,60% nessas sequências. A melhoria foi insuficiente para eliminar a diferença.

A outra variante reduz o passo de ajuste nos bens que ainda vão levar meses para chegar. Nas interrupções repetidas, a combinação das duas variantes elevou a cobertura de 88,25% para 88,44%. Nos choques combinados, a reduziu de 86,64% para 86,57%. O mercado com ajuste pelo prazo também teve efeitos mistos nas diferentes medidas. As [diferenças por variante](results/pares_ajustes.csv) permitem confrontar o ganho com a mudança de trabalho e o descarte. A encomenda adicional ainda precisa de validação em operação. Os resultados variam demais entre os cenários para recomendar uma redução geral do passo.

## O que falta verificar fora da simulação

A base brasileira dá escala relativa aos fluxos. Os preços, os cortes e as empresas são construções do modelo. O exercício não estima insegurança alimentar no Brasil. Também não resolve a escolha entre instituições políticas, a viabilidade da conta nacional ou a qualidade da informação fornecida por organizações reais.

Uma próxima validação poderia registrar, numa rede parceira, as remessas prometidas e recebidas, o horário da ruptura, o tempo de reposição, os descartes, o que as famílias deixaram de conseguir e o custo de conferir a carga. As duas regras de encomenda poderiam emitir previsões antes da entrega, em paralelo à operação normal. O [protocolo de pesquisa](../../avaliacoes/mercado/protocolo.md) distingue essa validação de uma mudança real na distribuição.

## Reprodução local

O [painel](results/painel.html) abre diretamente no navegador sem servidor. O programa usa Python 3.12 com NumPy 2.3.5 e SciPy 1.16.3, além dos outros protótipos do mesmo repositório. Na pasta `prototipos/comparacao-br`, o PowerShell pode usar o ambiente já instalado do protótipo vizinho.

```powershell
$python = "../convergence-br/.venv/Scripts/python.exe"
& $python -B -X utf8 -m unittest discover -s tests
& $python -B -X utf8 conferir.py --repetir
& $python -B -X utf8 rodar.py --suite rapido
```

Para uma reprodução em pasta nova, sem alterar as tabelas que acompanham o projeto, use o comando abaixo. O processamento completo pode levar vários minutos. A opção `--jobs 1` permite executar em sequência.

```powershell
$destino = Join-Path ([System.IO.Path]::GetTempPath()) ("Cibcom-etapa2-" + [guid]::NewGuid())
& $python -B -X utf8 rodar.py --suite tudo --jobs 6 --out $destino
& $python -B -X utf8 conferir.py --out $destino
```

Em outra instalação, crie um ambiente com `py -3.12 -m venv .venv`, defina `$python = "./.venv/Scripts/python.exe"` e use `& $python -m pip install -r requirements.txt`. Para conferir as tabelas e o painel sem simular novamente, basta `py -3.12 -B -X utf8 conferir.py`. Essa última verificação usa somente a biblioteca padrão. Os caminhos para as fontes, o símbolo e os demais documentos são relativos ao painel na árvore do projeto.

O experimento é separado da regra de produção oficial. As variantes de reação e ajuste foram propostas depois que observamos resultados anteriores. Usamos novas sementes e publicamos os efeitos adversos. A escolha de uma margem socialmente relevante e a validação externa continuam em aberto.
