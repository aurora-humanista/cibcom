# Cibcom

Modelo de planejamento econômico cibernético sob democracia direta digital, cálculo em unidades físicas e em tempo de trabalho, e distribuição por vales-trabalho.

O **[site do Cibcom](docs/index.html)** apresenta a proposta e a Mesa de planejamento. Em [Como nasce o plano](docs/passo-a-passo.html), compare vagas iguais e proporcionais por setor, faça a prova de aptidão e sorteie os conselhos técnicos. Experimente [revogar um mandato](docs/passo-a-passo.html#sorteio) ou [votar o plano de seis anos](docs/passo-a-passo.html#diretrizes) antes de [repartir a energia](docs/passo-a-passo.html#minuta) entre as padarias e a lavanderia. A [Central de acompanhamento](docs/passo-a-passo.html#central) compara a demanda, a meta votada e a produção. Na etapa 18, leve o balanço à Central e experimente responder a uma falta de farinha, a uma [queda de energia](docs/passo-a-passo.html#central-imprevistos) ou a novos pedidos. A fila, a reserva de farinha e os pedidos confirmados passam ao ano seguinte.

Na [Assembleia do pão](docs/assembleia.html), proponha uma emenda, ordene os planos e confira o resultado. Os [organogramas](docs/assembleia.html#organogramas) mostram quem elabora, decide, executa e fiscaliza. O [guia em oito capítulos](docs/como-funciona.html) acompanha o percurso de uma decisão, da votação à entrega. O [glossário](docs/glossario.html) explica a terminologia. Os [experimentos](docs/experimentos.html) mostram as contas, os resultados e os limites dos testes.

Abra `docs/index.html` no navegador para usar a versão local. Consulte o [caderno de dados](docs/dados.zip) e as [instruções de atualização e publicação](pagina/README.md).

## Proposta geral

O Cibcom propõe a propriedade social dos meios de produção e a decisão democrática sobre o destino do trabalho. A população escolhe quais necessidades atender primeiro e que limites respeitar. Os conselhos técnicos setoriais elaboram as alternativas. Os conselhos de trabalhadores e as células territoriais podem emendar a minuta e têm direito a uma resposta pública antes da votação.

Se duas obras precisam do mesmo aço, como avaliar o que se perde ao escolher uma delas? Se só a oficina conhece uma terceira opção, como ela chega a mudar o plano? Essas perguntas orientaram a primeira etapa de experimentos.

**[Cálculo e conhecimento no Cibcom](Calculo%20e%20Conhecimento.md)** reúne as objeções de Mises e Hayek, a resposta que cada teste permite dar e os limites da evidência. O [resumo no site](docs/experimentos.html#sintese) apresenta os dois problemas por meio da mesma obra.

## Estrutura do modelo

**O que produzir.** O [Corpo Deliberativo Técnico (CDT)](Elaboracao%20Democratica%20do%20Plano.md) reúne os conselhos técnicos de cada setor. Seus membros passam por [prova de aptidão e sorteio público](Provas%20de%20Aptidao.md). A população pode revogar o mandato de um integrante ou de todo o conselho setorial. O CDT apresenta pelo menos duas opções de plano para voto direto, sob a regra do quórum mínimo. Cada plano garante um piso comum de bens e serviços. Para as demais escolhas de consumo, cada pessoa dispõe de vales-trabalho pessoais e intransferíveis, cancelados na retirada.

**Como produzir.** O Sistema Automatizado de Coleta e Computação de Informação (SACCI) mantém a matriz de insumos e produtos, decompõe o plano em ordens de produção e suprimento e recalcula alternativas diante de mudanças. Os conselhos organizam o trabalho nas unidades. Os [mandatos e as regras de consentimento](docs/trabalho.html) definem o que cada conselho pode decidir.

**Como conferir.** O sistema cruza os registros de envio e recebimento. A qualidade de uma entrega e a capacidade que uma unidade deixou de declarar podem exigir verificação local. O [programa de verificação](Programa%20de%20Verificacao.md) explicita o que colocaria cada regra em dúvida.

**Como acompanhar o plano.** A [Contabilidade Social Geral](Contabilidade%20Social%20Geral.md) permite conferir quanto trabalho entrou em cada produto, comparar o previsto com o realizado e calcular o efeito de uma emenda sobre outras unidades. Experimente [mudar a rota da farinha](docs/trabalho.html#como-emendar-o-plano).

## O que testamos e por quê

Encerramos a rodada de simulações sobre cálculo e conhecimento. Os [seis protótipos](prototipos/COMO-RODAR.md) e os exemplos aritméticos podem ser conferidos separadamente.

| Pergunta | Motivo do teste | Resultado e limite |
| --- | --- | --- |
| [Onde empregar o minério?](docs/experimentos.html#escassez) | Dois bens podem custar as mesmas horas e disputar um insumo escasso. | O cálculo distingue os usos pelo que se ganha e se sacrifica na margem. A prioridade depende da cesta. |
| [Quando terminar a ferrovia?](prototipos/investimentos/GUIA.md) | A obra disputa aço com o secador e a demanda futura é incerta. | O [painel](prototipos/investimentos/results/painel.html) compara esperar, concluir e liberar recursos com a informação da época. Uma boa escolha pode ter um desfecho ruim. |
| [Quem pode mudar as opções?](docs/experimentos.html#iniciativa) | Uma oficina conhece uma alternativa e pode também ter interesse na aprovação. | Testamos o valor de experimentar um ramal e o efeito de previsões enviesadas. A iniciativa real e o custo da fiscalização continuam em aberto. |
| [Como reconhecer uma falta?](docs/experimentos.html#consumo) | A procura deixa de aparecer nas retiradas quando acaba o estoque. | O horário da ruptura ajuda a estimar a procura sob hipóteses explícitas. Quem desistiu sem registrar um pedido pode continuar invisível. |
| [A produção se ajusta?](prototipos/convergence-br/GUIA.md) | Uma cesta pode variar pouco e ainda exigir mais trabalho que o disponível. | A [simulação de 69 bens](prototipos/convergence-br/results/painel.html) separa [estabilidade](Replanejamento%20do%20Consumo.md#5-o-que-significa-estabilizar), possibilidade de remanejamento e consumo. Vários casos falharam. |
| [Os direitos propostos cabem na conta?](docs/experimentos.html#distribuicao) | O mesmo trabalho financia usos coletivos e consumo individual. | No cenário de referência a dedução necessária supera o teto ensaiado. |
| [Dá tempo de calcular?](docs/experimentos.html#escala) | A revisão precisa terminar a tempo de orientar decisões. | A medição cobre duas operações em matrizes sintéticas. O tempo da decisão completa ainda precisa ser observado. |

## Pesquisa comparativa

[Quem recebe o que se produz?](docs/comparacao.html) é uma investigação separada. Uma coisa é conseguir calcular o que duas alternativas custam. Outra é mostrar qual forma de coordenação atende melhor as famílias. O [balanço dos estudos comparativos](avaliacoes/mercado/README.md) registra os cuidados necessários para distinguir o efeito da coordenação do efeito de repartir a renda.

- [Reservas alimentares](prototipos/comparacao-br/reserva/README.md) e [painel](prototipos/comparacao-br/reserva/painel.html) acompanham o custo de proteger entregas futuras.
- [Consumo na transição](prototipos/comparacao-br/transicao/README.md) e [painel](prototipos/comparacao-br/transicao/painel.html) mostram quem recebe menos quando a política muda.
- [Informação, propriedade e técnicas](prototipos/comparacao-br/instituicoes/README.md) e [painel](prototipos/comparacao-br/instituicoes/painel.html) permitem variar as instituições. A [comparação com capacidade fixa](prototipos/comparacao-br/instituicoes/REPOSICAO.md) exige que todos paguem pelo desgaste dos equipamentos.

## Documentos

| Documento | Conteúdo |
|---|---|
| [Cálculo e conhecimento](Calculo%20e%20Conhecimento.md) | Fundamentos, evidência e limites das respostas sobre a comparação dos meios de produção e o conhecimento local |
| [Democracia Direta Digital](Democracia%20Direta%20Digital.md) | Células, esferas de decisão, atribuição de esferas, corpos técnico e executivo, recall, enquadramento das opções, carga decisória (lei de parâmetros, decisão por exceção, delegação por tema, minipúblicos), segurança do voto |
| [Elaboração democrática do plano](Elaboracao%20Democratica%20do%20Plano.md) | Conselhos técnicos setoriais, emendas de trabalhadores e bairros, comparação em horas e resposta do CDT |
| [Contabilidade Social Geral](Contabilidade%20Social%20Geral.md) | Desgaste, insumos, trabalho direto, tempo médio social e conferência das entregas |
| [Provas de aptidão](Provas%20de%20Aptidao.md) | Quem escreve, corrige e fiscaliza as provas, como recorrer e quem participa do sorteio |
| [Quórum Mínimo](Quorum%20Minimo.md) | Definição formal do quórum com preferência ordenada, rodadas, dissolução e validação provisória |
| [Planos de Produção](Planos%20de%20Producao.md) | Horizontes, estrutura e decomposição do plano, custo de plano e de equilíbrio, FAA, taxa de dedução d, equação de fechamento, fundo de reserva e [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md) |
| [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md) | Escolha conjunta de obras, revisão por etapa, ensaios, previsões independentes e prestação de contas |
| [Tokens de Valor](tokens-valor.md) | Vales-trabalho: propriedades, remuneração, renda social básica, poupança finalista, cuidado por titularidade, mercado informal |
| [SACCI](SACCI.md) | Arquitetura, coleta, computação, distribuição, plano vinculante e decisão local, resposta a choques |
| [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) | O que o SACCI verifica por construção, o que exige regra, barganha sobre metas, regime de produtores únicos, serviços e qualidade, proteção ao denunciante |
| [Governança e Privacidade do SACCI](Governanca%20e%20Privacidade.md) | Código público, função objetivo votada, implementações independentes, explicabilidade e contestação de ordens, corpo técnico do SACCI, duas contabilidades, chaves separadas |
| [Inovação e Entrada](Inovacao%20e%20Entrada.md) | Orçamento de experimentação, verificação automática, pré-compromisso em vales, esteira de entrada por portões, saída automática, fila por sorteio ponderado, prêmio ao inovador |
| [Cooperativas](Cooperativas.md) | Unidades autogeridas com direito de uso, mandato, integração ao SACCI, resumo técnico de custos, renda e fechamento contábil |
| [Comércio Exterior](Comercio%20Exterior.md) | Monopólio social, custo do importado em horas, moeda estrangeira fora da circulação interna, controles de capital, comércio em tempo de trabalho entre economias afins, limites |
| [Programa de Verificação](Programa%20de%20Verificacao.md) | Simulação com matrizes de insumo-produto reais, simulação de agentes, experimentos em escala reduzida, critérios de refutação |
| [Afirmações a Verificar](Afirmacoes%20a%20Verificar.md) | Afirmações dos documentos que código pode testar, contradições entre documentos, parâmetros sem definição operacional e a ordem recomendada dos testes |
| [Algoritmos](Algoritmos.md) | Definições operacionais: balanço material (Gauss–Seidel esparso), horas embutidas (Jacobi), programação linear e valores duais, normalização do FAA, custo de equilíbrio, fechamento e d, apuração de votações, sorteios auditáveis, nós críticos, detecção de anomalias, atribuição de esferas, teto de atenção |
| [Parâmetros](Parametros.md) | Tabela de todos os parâmetros votados, símbolos, quem os fixa e valores de referência para simulação |
| [SACCI-Core](SACCI-Core.md) | Especificação do planejamento central: componentes, modelo de dados, APIs, ciclos de execução, requisitos, implementações independentes, simulador |
| [Distribuição](Distribuicao.md) | Pontos de distribuição: retirada com VT, entrega dos Mínimos, serviços, devoluções, poupança, pré-compromisso, agregação e privacidade |
| [VoteSystem](VoteSystem.md) | Especificação do sistema de votação: propriedades, papéis, modelo de dados, fluxos (plano, decisão por exceção, delegação, recall, veto), credenciais, voto presencial |
| [NodeClient](NodeClient.md) | Especificação técnica do software do nó produtivo (Electron + Angular, SQLite, sincronização com o SACCI-Core, simulador embarcado) |
| [Glossário](Glossario.md) | Definições de todos os termos do modelo |
| [Mínimos Cibercomunistas](M%C3%ADnimos%20Cibercomunistas/introducao.md) | Piso material universal garantido in natura (alimentação, moradia, saúde, educação, acesso digital, cultura, mobilidade): bases jurídicas, métricas e padrões por domínio; entra no plano como restrição de nível de atendimento mínimo |

## Terminologia

O projeto evita as palavras "preço" e "salário" para o que ocorre dentro do modelo, porque não há mercado nem venda de força de trabalho: fala-se em **custo social** (custo de plano P*, custo de equilíbrio P) dos bens de consumo, e em **renda** em vales-trabalho. "Preço" e "salário" aparecem apenas quando se descreve o capitalismo ou o comércio exterior.

## Notação

| Símbolo | Significado |
|---|---|
| hᵢ | horas trabalhadas pelo trabalhador i no período |
| mᵢ | multiplicador de renda do trabalhador i (1 por padrão; prêmios por penosidade, escassez, criticidade) |
| d | taxa de dedução social (fração das horas destinada aos fundos comuns) |
| B | renda social básica por cidadão, em VT |
| N | número de cidadãos |
| S, ΔS | saldo de poupança finalista; sua variação líquida no período |
| Hⱼ | horas embutidas (diretas + indiretas) na unidade do bem j |
| Qⱼ | quantidade planejada do bem j para consumo individual |
| FAAⱼ | Fator de Ajuste Ambiental do bem j (normalizado) |
| P*ⱼ | custo de plano do bem j = FAAⱼ · Hⱼ |
| Pⱼ | custo de equilíbrio do bem j |
| A | matriz de coeficientes técnicos (insumo-produto) |
| LM | Lista de Materiais de um item |

## Referências teóricas

Marx, *Crítica do Programa de Gotha* e *O Capital*, Livro II, cap. 18; Cockshott e Cottrell, *Towards a New Socialism* (1993), "Calculation, Complexity and Planning" (1993), "Information and Economics: A Critique of Hayek" (1997), "Economic planning, computers and labor values" (1999); Cockshott, "Mises, Kantorovich and Economic Computation" (2007) e "Big Data and Super-Computers" (2017); Kantorovich (1939); Leontief (1941); Kornai, *Economics of Shortage* (1980); Dapprich (2023); Saros (2014).

## Implementação

Os [protótipos executáveis](prototipos/COMO-RODAR.md) permitem reproduzir os experimentos. A arquitetura proposta para uma rede de produção está descrita nas especificações do [NodeClient](NodeClient.md), do [SACCI-Core](SACCI-Core.md), do [sistema de votação](VoteSystem.md) e do [ponto de distribuição](Distribuicao.md).

Os [algoritmos](Algoritmos.md) definem as contas que cada implementação deve reproduzir. As regras de [governança e privacidade](Governanca%20e%20Privacidade.md) mantêm os dados individuais no nó e no dispositivo do titular. O sistema central recebe totais com compromissos criptográficos.

## Licença

Ver [LICENSE](LICENSE).
