# A cesta chega? Protocolo para comparar o Cibcom com mercados

Protocolo exploratório, sem registro prévio. O estudo trata do abastecimento de alimentos. A [avaliação](README.md) identifica os testes já executados e os limites dos resultados. As hipóteses de campo ainda dependem de observação direta.

## Pergunta de pesquisa

**Com as mesmas horas, os mesmos insumos e a mesma proteção material, o Cibcom consegue reduzir a privação das famílias mais expostas durante um choque, sem transferir a conta para filas, trabalho extra, menor liberdade de escolha ou falta em outro bairro?**

O [programa de verificação](../../Programa%20de%20Verificacao.md) distingue consumo registrado e necessidade. Um registro de saída do ponto de distribuição não permite reconstruir a necessidade de quem nem tentou retirar o produto. Por isso, a análise de acesso exige dados complementares aos registros do [nó produtivo](../../NodeClient.md).

A hipótese favorável merece uma explicação causal. Um piso protegido antes das escolhas adicionais pode reduzir a exclusão por renda. Uma rede com registros comuns pode localizar ao mesmo tempo estoques parados, rotas disponíveis e famílias mal atendidas. A revisão conjunta pode então transferir produto ou capacidade com menos atraso. Cada elo deve poder falhar separadamente. Uma rede de mercado pode incorporar vários deles.

### Um problema que já podemos observar

Na [PNAD Contínua 2024, p. 23](https://agenciadenoticias.ibge.gov.br/media/com_mediaibge/arquivos/724f23c52823528787ba0ef28b7940e3.pdf#page=23), a parcela de domicílios em insegurança alimentar moderada ou grave foi de 22,9% no grupo de até ¼ de salário mínimo mensal por pessoa e de 1,2% no de mais de dois. São percentuais dentro de cada faixa. A associação é uma razão para investigar desigualdades de acesso. A pesquisa não identifica a causa institucional da diferença.

Usar a [POF 2017–2018 do IBGE](https://www.ibge.gov.br/estatisticas/sociais/populacao/24786-pesquisa-de-orcamentos-familiares-2.html?edicao=27139) para construir perfis de aquisição domiciliar por renda, região e situação urbana ou rural. Tratar aquisições como comportamento sob condições existentes. As necessidades devem ser definidas separadamente. Os [microdados da PNAD sobre segurança alimentar](https://www.ibge.gov.br/comunicados/44756-microdado-pnad-continua-seguranca-alimentar-2024) permitem conferir desigualdades de acesso. Não se deve converter uma retirada simulada em diagnóstico de insegurança alimentar, unir pessoas de pesquisas diferentes ou tratar a matriz de 2015 como uma fotografia de 2024. Documentar ano, universo, unidade, pesos e correspondência entre produtos.

## Primeiro, separar três efeitos

| Pergunta | Manter igual | Variar | O que se pode concluir |
|---|---|---|---|
| A garantia protege quem tem menos? | Mesmas entregas diárias e recursos líquidos para financiá-las | Orçamentos, transferências, cotas e prioridade em caso de falta | Efeito distributivo sob oferta dada |
| A coordenação acrescenta algo? | Mesmo direito ao piso, dotação inicial, tecnologia, recursos, choques e padrão de qualidade | Como prever, encomendar, formar estoques e redistribuir | Ganho adicional do método de coordenação para aquele serviço |
| As instituições valem o esforço? | Mesmas obrigações e custos contabilizados | Incentivos, poder de decisão, fiscalização, prazos de recurso e inovação | Se o ganho sobrevive ao custo de governar e ao comportamento estratégico |

Com entregas fixas, é possível isolar os efeitos da distribuição. Para avaliar a coordenação da produção, a oferta precisa responder às decisões de cada sistema.

## Etapa 1. Distribuir uma quantidade dada

**Caso mínimo.** Dois bairros, famílias de composições distintas, dois alimentos substituíveis para parte das famílias e um perecível com poucos substitutos. Distinguir a cesta garantida de escolhas adicionais. Reservar o piso primeiro e descontar o seu custo da capacidade disponível para os demais usos. Se a produção não alcançar o compromisso, registrar o direito em falta e aplicar uma regra pública de escassez. Testar pelo menos rateio proporcional, prioridade a maior necessidade e ordem de chegada. São tratamentos, não regras já implementadas.

Gerar uma população fixa por repetição. Na simulação, cada família tem necessidade por domínio, preferências, orçamento, tempo disponível, distância, restrições a substitutos e estoque doméstico. Medir o que efetivamente pôde usar. Considerar transferências, restrições de transporte e cuidados. Não exigir que todos prefiram leite ou definir a necessidade pela preferência do planejador.

**Tratamentos de distribuição.**

1. Compra a preços uniformes com orçamentos desiguais, como diagnóstico simples.
2. Compra com transferência financiada pela mesma população. Testar parcela uniforme e ajustada à necessidade, erro de cadastro, repasse lento, formação de preços e restrições de oferta.
3. Entrega de um piso físico com distribuição complementar por escolha. Comparar cotas iguais, atendimento por necessidade e possibilidade de recusar ou trocar uma opção inadequada.
4. Versão em que um mercado fornece o mesmo piso contratado coletivamente. A garantia pode ser comum aos dois sistemas.

A transferência sai de alguém e não cria mercadorias. A cesta garantida usa recursos escassos e não deve ser contada de novo no orçamento de escolhas. Em um primeiro teste de distribuição, congele a quantidade total antes da partilha e publique a regra de preço. Na etapa seguinte, deixe preço, oferta e compras reagirem. O [estudo sobre transferências em dinheiro e em bens no México](https://www.nber.org/papers/w17456) ilustra por que acompanhar o preço local também.

**Teste de controle.** No exercício de [dez famílias](parecer.html#acesso), oito porções, orçamentos iguais e mínimos idênticos produzem a mesma distribuição por compra ou por divisão uniforme. O programa deve reproduzir esse empate. Quando as necessidades diferem e o orçamento é ajustado proporcionalmente, a compra também reproduz a entrega proporcional, sob as hipóteses daquele bem único. Se o código sempre favorecer a mesma instituição, procurar uma vantagem embutida.

## Etapa 2. Deixar a oferta responder

Simular a mesma rede física, com pelo menos dois fornecedores, dois bairros, um insumo comum disputado, capacidade de transporte e estoque perecível. Incluir deslocamentos e prazos. Fixar recursos e condições iniciais. Deixar estoques posteriores, produção, deslocamentos e perdas evoluírem pela decisão de cada regime.

| Regime | Como funciona | Para que serve |
|---|---|---|
| Mercado descentralizado | Famílias com orçamento e escolhas. Empresas concorrentes observam vendas, preços, estoques e custos, escolhem encomendas e preços, pagam insumos, salários, transporte e financiamento. Permitir encomendas a outro fornecedor, liquidação de excesso e entrada quando viável. | Medir a adaptação descentralizada. Incluir tanto uma referência competitiva eficiente quanto uma implementação com prazos reais. |
| Mercado com proteção | Mesmas empresas. Uma versão financia transferência. Outra contrata o piso comum, com reservas, substituições e prazos equivalentes aos do Cibcom. | Ver se a alternativa mais simples captura o efeito social. A versão com o mesmo piso é o comparador principal da coordenação. |
| Rede híbrida | Piso comum, previsão compartilhada, contratos ou leilão de excedentes entre unidades e decisões locais. Cobrar comunicação, transporte e administração. | Testar a melhor alternativa que combina proteção e informação descentralizada. A [experiência de distribuição entre bancos de alimentos](https://www.aeaweb.org/articles?id=10.1257%2Fjep.31.4.145) é uma referência para esta hipótese. |
| Cibcom | Metas e piso definidos, recursos reservados, ordens coordenadas e revisão conjunta sujeita a limites. Vales pessoais para o adicional. Conselhos informam capacidade, podem contestar e respondem sob as regras publicadas. | Medir o que o conjunto acrescenta e quanto custa. Discriminar quais componentes foram implementados. |
| Referência técnica | Melhor alocação fisicamente viável dados os mesmos objetivos. Calcular à parte um limite com informação perfeita, explicitamente inatingível em tempo real. | Localizar o que ninguém poderia entregar e separar escassez física de erro de coordenação. |

**Faixa de estoque.** Essa regra é um controle de reposição. Por si só, ela não representa as decisões de empresas e consumidores em um mercado. O custo variável em vales também altera os pedidos. A diferença institucional está em quem tem direitos de retirada, quem usa o sinal para decidir, quem arca com perdas e quem controla os recursos.

### Regras do confronto

- Gerar antes de cada rodada choques exógenos de safra, renda, disponibilidade de insumos e preferências. Usar fluxos aleatórios separados por processo, dia e agente. Parear os mesmos sorteios entre os regimes. Sorteio consumido em ordem diferente pode destruir o pareamento mesmo com a mesma semente.
- Dar acesso às mesmas tecnologias e informações primárias. Cobrar coleta, atraso, falhas e compartilhamento. Nenhum regime vê a procura futura, a preferência privada ou a necessidade verdadeira de cada família por definição. A rotina de avaliação conhece a verdade simulada e fica separada das decisões.
- Comparar o mesmo direito de proteção e a mesma possibilidade de financiamento real. Calibrar as regras de cada sistema em trajetórias de treino com o mesmo esforço de ajuste. Registrar a política de encomenda, a formação de preço e os orçamentos. Validar a referência de mercado contra episódios externos de preços, volumes, faltas e reposição, dentro de margens justificadas antes do teste. Uma referência que não reproduz sequer a ordem de grandeza desses dados só sustenta uma comparação teórica.
- Contabilizar estoques inicial e final, transporte, deterioração, horas e insumos consumidos, custo de capital físico, tempo de coleta de dados, auditoria, votação e resolução de disputas. Rastrear salários, benefícios, impostos, lucros e créditos até seus destinatários. Transferências monetárias não são consumo físico de recursos.
- Iniciar o dia com estoques, saldos e entregas que venceram. Processar pedidos, alocação, uso e perdas. Decidir novas encomendas com os dados já conhecidos. Encerrar com balanços físicos e de direitos. Publicar violações em vez de descartar silenciosamente uma trajetória.
- Testar demanda estável, corte de 30% e 70% por 60 dias, bloqueio local, preferência que muda de bairro, choques repetidos, dados atrasados e fornecedores que exageram a necessidade. Alternar cenários em que o conhecimento local é decisivo e outros em que há ganho com coordenação entre unidades. Incluir recuperação e custos de recompor reservas.
- Retirar uma peça de cada vez. Oferecer ao mercado a informação compartilhada, retirar a coordenação entre bairros, manter o piso e trocar só a regra de encomendas. Se um componente removido não altera o resultado, reduzir o alcance da afirmação.

## Indicadores e critérios de comparação

**Medida principal proposta.** Profundidade média da privação entre as famílias do quinto de menor renda por pessoa na situação inicial, durante os 60 dias do corte de 30%. Identificar o grupo uma única vez, antes de aplicar as políticas. A escolha é distributiva e precisa ser explicitada. Registrar também o resultado para todos, inclusive os grupos que pioram.

Fixar um domínio essencial por vez. Para uma família `h` no dia `t`, definir o mínimo `m` e a quantidade utilizável `q` na mesma unidade. O que importa é o que a família consegue usar a tempo, incluindo reservas e substitutos aceitos. Para um domínio cujo consumo é semanal, somar na semana antes de calcular. Impedir o uso duplo de estoque ou substituto. Excluir observações com mínimo zero do denominador e publicar a regra para ausências.

```text
falta(h,t) = max(0, 1 − q(h,t) / m(h,t))
D(grupo)   = soma(peso da família × falta) / soma(peso da família)
ganho      = D(mercado com mesmo piso) − D(Cibcom)
```

Os pesos são os da população representada, repetidos por dia elegível. Se a unidade for pessoa, multiplicar o peso do domicílio pelo número de moradores e relatar também a versão por domicílio. Um excesso em uma família ou domínio não compensa a falta em outro. O quadro das dez famílias usa a fração de porções em falta, que pondera por tamanho da necessidade. Essa medida coincide com a média por família quando os mínimos são iguais. Publicar as duas quando diferirem.

A comparação exige medidas conjuntas de acesso, trabalho e recuperação.

- Incidência abaixo do piso, gravidade média, parcela com menos de metade do mínimo, maior sequência de dias em falta, cobertura do pior grupo e distribuição por território, composição e distância. Fixar os estratos antes. Não escolher o grupo com pior resultado só depois.
- Pedidos ao custo do dia, desejo a um custo comum, retirada efetiva, abandono, espera, deslocamento, substituição recusada ou aceita, perda de variedade e satisfação com as alternativas. Um produto recebido e descartado não satisfaz o piso.
- Horas por unidade utilizável, inclusive logística e administração. Mostrar à parte tempo não remunerado, jornada extrema, trabalho de cuidado, participação, uso de material, perdas ambientais e reposição das reservas. Não somar duas vezes uma hora feita em horário de trabalho. Dar à população as alternativas que essas horas poderiam financiar.
- Recuperação após o corte. Contar dias até o primeiro período de sete dias com cobertura de pelo menos 95% do piso. Mostrar 90% e 99% como sensibilidade. Se não voltar, registrar censura. No teste atual a base é a quantidade de 2015, ainda sem esse piso.
- Em segundo plano, estabilidade do estoque, demanda, preços ou vales e ganho viável. Um sistema pode oscilar e atender melhor. O indicador acima mede a pergunta social diretamente.

**Plano estatístico inicial.** Tratar as comparações desta avaliação como exploratórias. Para o teste futuro, fixar o código, o comparador principal, as métricas e as margens antes de abrir os resultados de validação. Separar episódios usados para calibrar, episódios para escolher as regras e episódios inéditos para comparar. Com poucos choques históricos, reservar pelo menos um local ou episódio completo. Em simulação, começar com um piloto de 30 pares de trajetórias independentes por cenário para estimar a variação. Dimensionar um novo conjunto fechado pela precisão que se quer obter, sem interromper quando aparecer uma vantagem.

Em cada trajetória calcular a diferença entre regimes. Relatar média, mediana, intervalo de 95% por reamostragem de trajetórias pareadas completas, fração de pares em que cada regra vence e pior cauda. Não tratar dias, produtos ou famílias do mesmo episódio como observações independentes. Se uma sequência reaparecer em cenários, reamostrar o bloco completo. Intervalos entre sementes medem incerteza da simulação condicional às hipóteses. Variações de estrutura, elasticidade, horizonte, erros de cadastro e regimes de mercado precisam de tabelas próprias.

**Regra de decisão proposta.** Definir publicamente a menor redução de privação que justificaria mudar a organização e o máximo tolerável de perdas nas outras dimensões. Fazer isso com representantes das famílias e dos trabalhadores antes de testar. Para dar uma escala, uma redução de 2 pontos percentuais na falta média equivale a 1,2 dia de piso por família ao longo de 60 dias, em média. É um exemplo de margem, sem pressupor que seja a escolha dos participantes.

1. Defender vantagem de coordenação naquele contexto apenas se o limite inferior do intervalo de ganho ultrapassar a margem acordada diante do mercado com a mesma proteção e se as perdas de recursos, acesso nos demais grupos, escolha e tempo ficarem dentro das margens. Confrontar também o resultado com a rede híbrida.
2. Se a vantagem aparecer só contra orçamentos desiguais, atribuir o achado à proteção. Se o mercado protegido empatar, avaliar custo de implantação, autonomia e legitimidade de cada alternativa. Um intervalo amplo que inclui zero ainda permite efeitos relevantes nas duas direções. Para falar em equivalência, exigir o intervalo inteiro dentro de uma faixa pequena definida antes.
3. Se a vantagem desaparecer ao cobrar filas e verificação ou for comprada com violação do piso em outro grupo, descrever o conflito e rever as regras. Se a rede híbrida vencer, incorporar o mecanismo que funcionou e limitar a tese.
4. Se as horas, a dedução e os insumos não sustentarem a garantia, refazer a cesta e publicar a falta. Não creditar ao regime um benefício que não foi entregue.

## Etapa 3. Quanto vale decidir em comum?

Há uma razão política para defender o Cibcom mesmo em caso de empate material. A população pode querer decidir prioridades e os trabalhadores podem valorizar o controle sobre a organização do trabalho. Isso requer uma comparação própria com cooperativas e serviços com órgãos participativos.

| Arena | Comparação | Sinal de que a proposta exige revisão |
|---|---|---|
| Deliberação | Mesma pauta, informações e alternativas com voto direto, delegação e procedimento atual | Só participa quem tem tempo, delegações se concentram ou uma minoria suporta a maior perda sem recurso efetivo |
| Trabalho | Mesma tarefa com conselho local e com organização usual, registrando mudanças de turno e contestações | A melhora exige intensificação invisível ou uso frequente da exceção para unidades críticas |
| Investimento | Mesmos projetos, horizonte e informação. Incluir histórico de previsão, avaliação externa, contrato de opção e custo de financiamento | Decisões piores ao excluir informação local ou horas extras de revisão acima da economia esperada |
| Descoberta | Mesmo orçamento para testar ideias. Introduzir técnicas desconhecidas, propostas rejeitadas e erros correlacionados | A inovação útil demora mais para chegar, poucas ideias podem entrar, ou projetos ruins são difíceis de encerrar |
| Informação e privacidade | Capacidade subdeclarada, conluio, dados ausentes, auditoria com atraso e recurso | O custo de controle supera as perdas evitadas ou a solução depende de rastreamento individual desnecessário |

**Piloto em uma cooperativa.** Começar com um ponto de distribuição voluntário e decisões em paralelo. Antes do dia de entrega, registrar previsões e encomendas propostas pelo procedimento vigente e pelo Cibcom, com hora e informação disponível. A operação real segue normalmente. Comparar previsões, viabilidade, horas de manutenção e dados faltantes. Nessa fase só um procedimento determinou a entrega. Estimar resultados do outro em simulação, sem apresentá-los como observados.

Se houver condições, passar a um piloto consentido com várias unidades e cronograma de adoção sorteado por unidade ou rota, sem retirar direitos. Tratar contaminação entre bairros, sazonalidade, seleção de participantes, desistências e reposição de estoque. Dimensionar o estudo pelas unidades independentes. Medir a experiência dos usuários também fora da loja. Manter registros pessoais mínimos e segregados, publicar apenas agregados seguros e permitir contestação. Preservar o procedimento vigente em caso de risco ao abastecimento.

## Condições para interpretar os resultados

O protocolo distingue o que a família precisa, o que escolhe primeiro, o que pede ao custo vigente, as alternativas disponíveis, a entrega e a quantidade utilizável. O avaliador pode consultar essas informações por família sintética, domínio e dia. O mecanismo de decisão só recebe os registros disponíveis no momento de agir.
Os controles incluem conservação física e financeira, o empate no exemplo das dez famílias, a perda causada por erro de cadastro, a escassez física incontornável e a falta de acesso por insuficiência de orçamento. Consumo, custo do piso e dedução devem fechar na mesma conta.

Para interpretar cada cenário, é preciso conhecer as diferenças pareadas e os registros de auditoria, a pior perda observada, quem a sofreu e em quais condições. Os resultados em alimentos valem apenas para esse domínio.
