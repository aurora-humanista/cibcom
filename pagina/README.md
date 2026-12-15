# Site do Cibcom

Abra [a página inicial](../docs/index.html) no navegador ou extraia o site portátil e abra o `index.html` da pasta extraída. O site funciona também sob o prefixo `/cibcom/`. As fontes, os gráficos e os dados dos controles ficam no próprio site. Não é preciso instalar um servidor.

## O que há no site

- O [passo a passo](../docs/passo-a-passo.html) começa com quatro etapas de formação dos conselhos técnicos. Compare a distribuição de vagas, faça uma prova, examine um recurso e sorteie os titulares e suplentes. Seguem-se seis etapas de elaboração do plano central e oito de execução e revisão. O município divide a energia entre padarias e lavanderia, protege as cestas e as roupas do abrigo, examina uma emenda e vota. A padaria recebe uma ordem, enfrenta mudanças de rota e presta contas. A simulação usa dados fictícios e o mesmo método de apuração da Assembleia. Sem JavaScript, as 18 etapas formam uma leitura contínua.
- A [Central de acompanhamento](../docs/passo-a-passo.html#central) fica sob a etapa em exibição. Cada ciclo do percurso dura um ano. O painel fica em modo de consulta até o fim da etapa 18. Depois, recebe o balanço, calcula os efeitos das decisões e devolve a minuta que abre o ano seguinte. O [caso da lavanderia](../docs/passo-a-passo.html#triagem) abre diretamente a conferência de horas e entregas.
- A [Mesa de planejamento](../docs/index.html#mesa) apresenta sete pautas, com duas hipóteses em cada uma. A cédula é um exercício individual. Cada escolha fica na memória da página até a recarga. A cor pode ficar salva no navegador.
- A [Assembleia do pão](../docs/assembleia.html) simula uma escolha entre planos de abastecimento. É possível [ir direto à cédula](../docs/assembleia.html#votar), [recontar o exemplo](../docs/assembleia.html#apuracao) e explorar os [organogramas de decisão e fiscalização](../docs/assembleia.html#organogramas).
- O [guia](../docs/como-funciona.html) reúne oito capítulos escritos a partir da documentação do projeto. O [glossário](../docs/glossario.html) permite procurar termos e definições com ou sem acentos.
- No capítulo sobre trabalho, a [conta da padaria](../docs/trabalho.html#contabilidade-social-geral) compara o plano e a apuração, calcula o tempo médio social e permite testar uma emenda. A [planilha](../docs/dados-contabilidade.csv) reúne as três padarias e as sete hipóteses de transporte. Os dados são fictícios. A coluna de horas poupadas compara a minuta e a emenda, antes de avaliar o cumprimento dos prazos.
- O [balanço dos experimentos](../docs/experimentos.html#sintese) explica o que foi testado e por quê. A página reúne sete perguntas, os resultados de seis testes, os dois painéis e o [caderno de dados](../docs/dados.zip). As tabelas originais conservam os nomes, os campos e as escalas de cada experimento.
- A [comparação com mercados simulados](../docs/comparacao.html) apresenta uma pergunta separada. A [planilha de comparação](../docs/dados-comparacao.csv) identifica a origem das médias e dos intervalos em cada rodada.
- A [planilha da Mesa](../docs/dados-da-mesa.csv) usa UTF-8, ponto e vírgula entre campos e vírgula decimal. As contas de minério e pão são exemplos aritméticos. Os demais cenários usam resultados dos protótipos.

## Guia durante a simulação

No primeiro ano, o guia acompanha as 18 etapas e as quatro abas da Central. Na [distribuição das vagas](../docs/passo-a-passo.html#edital), alterne entre **Iguais por setor** e **Proporcionais**. A dica compara as vagas da Lavanderia. Altere o número de pessoas em outro setor para ver como a regra se aplica a ele.

**Ocultar guia** recolhe as dicas no percurso e na Central. **Mostrar guia** permite consultar a orientação da tela atual. A partir do segundo ano, o guia só se abre automaticamente para assuntos novos. Uma decisão já conhecida pode ter efeitos diferentes conforme o plano em vigor.

A preferência e o primeiro ano de cada assunto ficam na aba, separados dos votos, sorteios e balanços. Recomeçar limpa os assuntos vistos e preserva a preferência. Se o navegador bloquear o armazenamento, o guia funciona enquanto a página estiver aberta.

## Como conferir a formação do CDT

No [edital](../docs/passo-a-passo.html#edital), a hipótese de vagas iguais atribui três a cada setor. A hipótese proporcional distribui as doze vagas pelo número de trabalhadores, com maiores restos e desempate na ordem do edital. Os números, as funções e as duas alternativas servem para comparar composições. A escolha de uma delas não altera o voto da população. A [prova](../docs/passo-a-passo.html#prova) usa dados distintos dos empregados no plano.

Após os recursos, o exemplo segue a [ordem dos sorteios por função](../Algoritmos.md#12-sorteio-dos-conselhos-técnicos-setoriais). A página simula três contribuições locais, sem participantes externos. Uma entrada direta nas etapas do plano carrega um sorteio de exemplo. A ata fica na memória da página e pode ser conferida em **Conferir listas, semente e resultado**. A conferência exige Web Crypto, disponível no site em HTTPS e em navegadores compatíveis com a versão portátil.

Para reproduzir a versão `cdt-v1` fora da interface, concatene em ordem as três contribuições hexadecimais de 32 caracteres e calcule SHA-256 do texto UTF-8. Use a semente hexadecimal em minúsculas. Cada bloco é o SHA-256 de `cdt-v1|semente|edicao|setor|fase|bloco` em UTF-8. A edição começa como `inicial` e usa `reposicao` se faltar gente na primeira seleção. Os setores são `A`, `E`, `T` e `L`. Os titulares de todos os setores precedem os suplentes. As fases se chamam `titulares` e `suplentes`. A rotação dos primeiros mandatos usa `cdt-v1|semente|edicao|rotacao|bloco` depois de preenchidos os postos.

Em cada permutação, ordene os códigos restantes e aplique Fisher–Yates do fim para o início. Numere os blocos a partir de zero e leia cada um como oito inteiros sem sinal de 32 bits, do byte mais significativo ao menos significativo. Para escolher entre `n` posições, descarte valores a partir de `2^32 - (2^32 mod n)` e use o resto da divisão por `n`. Na reposição, preserve os já sorteados e preencha apenas as vagas abertas.

Na [simulação de revogação](../docs/passo-a-passo.html#sorteio), a petição exige 2% dos 600 eleitores. A votação exige 50% de presença. Todos os presentes dão votos válidos nessa consulta. O empate mantém a composição. Em uma troca individual, o primeiro suplente assume e o sorteio recompõe a fila de suplentes. Na coletiva, o setor refaz a seleção sem os titulares destituídos. As substituições conservam os prazos das vagas. A [revisão anual](../docs/passo-a-passo.html#revisao) renova seis titulares e todas as suplências. Supõe-se uma turma de dez novos habilitados por setor.

Para reproduzir as mudanças, leia a edição indicada na ata. Ela usa `individual-N`, `coletiva-N` ou `anual-N`, em que `N` é a posição do evento, a partir de 1 e incluindo os sorteios da seleção inicial. Se a lista se esgotar, o exemplo habilita mais dez pessoas nos setores com vagas abertas e acrescenta `-complemento` à edição do mesmo evento. Os códigos com hífen identificam o setor, o evento e o número da pessoa naquela turma.

## Como conferir a mesa dos conselhos

Na [etapa 5](../docs/passo-a-passo.html#diretrizes), abra **Simular outra procura ou votação**, selecione o moinho já ampliado para 108 kg e vote em M. Na [minuta](../docs/passo-a-passo.html#minuta), mantenha oito famílias e o limite de 72 kWh para os fornos. Cada família pede dez peças e o abrigo tem oito lotes de dez peças garantidos. A rede fornece 80 kWh. Os valores abaixo descrevem um dia do plano, antes da emenda.

| Proposta | Pães | Peças lavadas | Famílias em espera | Horas das padarias | Horas da lavanderia | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A, cargas separadas | 1.600 | 160 | 0 | 64 | 4 | 68 |
| B, cargas separadas | 1.700 | 120 | 4 | 63,5 | 3 | 66,5 |
| B, dois pares | 1.700 | 140 | 2 | 63,5 | 3,8 | 67,3 |
| B, quatro pares | 1.700 | 160 | 0 | 63,5 | 4,6 | 68,1 |

Cada ciclo de máquina usa 1 kWh e incorpora 0,02 h de desgaste e 0,08 h de insumos. Cada lote atendido exige 0,15 h de trabalho direto. Cada par compatível acrescenta 0,25 h de triagem. Só se juntam pedidos familiares quando isso aumenta o atendimento. Em B, abrir mais cedo no Norte acrescenta uma hora de frete e poupa três horas de trabalho na padaria. As horas são estimativas com coeficientes fictícios. A execução acompanha o lote da padaria do Norte. A lavanderia chega à revisão como compromisso do plano escolhido.

## Como conferir os seis anos

Em [Plano de seis anos](../docs/passo-a-passo.html#central), cada ano tem 300 dias de operação. Uma equipe dispõe de 600 horas por ano para a infraestrutura. Ampliar o moinho ou reforçar a rede exige duas etapas anuais. Uma pausa conserva as etapas prontas. O recurso só entra no ano seguinte à conclusão. As horas de obras aparecem separadas das horas de produção. Os números ilustram os [horizontes de planejamento](../Planos%20de%20Producao.md#1-horizontes).

Na [consulta de seis anos](../docs/passo-a-passo.html#diretrizes), o CDT apresenta dois planos. Com o moinho de 96 kg, M amplia primeiro o moinho e fixa as metas diárias de 1.600, 1.600, 1.700, 1.700, 1.800 e 1.800 pães. R começa pela rede e fixa 1.600 nos quatro primeiros anos e 1.700 nos dois últimos. Os tetos dos fornos são de 72 e 68 kWh por dia, respectivamente. Cada plano consome 2.400 h de obra se concluído. Se o moinho já fornece 108 kg, resta só ampliar a rede, o que exige 1.200 h.

A procura depende das cestas e dos avulsos. O acréscimo anual no Sul pode ser 0, 20 ou 40 pães por dia em qualquer proposta. A consulta do Norte pode rever os avulsos. A meta é o limite votado para a oferta, que também respeita os pedidos e as restrições físicas. O saldo ante a meta equivale à produção anual menos 300 vezes a meta diária. A falta equivale à soma dos pedidos diários, inclusive os confirmados durante o ano, menos a produção anual. Uma pausa nas obras altera a capacidade futura e preserva as metas.

No [exemplo com triagem](../docs/passo-a-passo.html#central-exemplo), o Norte pede 1.000 pães por dia. O Sul começa em 700 e acrescenta 20 por ano. A equipe autoriza até quatro pares de pedidos de roupa e o teto dos fornos é 72 kWh. A comparação abaixo isola a ordem das obras e conserva as metas de M nas três linhas, sem imprevistos ou correções.

| Prioridade | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 | Ano 6 | Total em seis anos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Moinho | 1.600 | 1.600 | 1.700 | 1.700 | 1.780 | 1.800 | 3.054.000 |
| Rede | 1.600 | 1.600 | 1.600 | 1.600 | 1.780 | 1.800 | 2.994.000 |
| Sem obras | 1.600 | 1.600 | 1.600 | 1.600 | 1.600 | 1.600 | 2.880.000 |

A Central acompanha as 18 etapas. O voto de seis anos libera a projeção. Antes da votação anual, a projeção usa a cédula anual simulada. A falta de quórum, uma entrega divergente ou uma autorização pendente interrompe a projeção e indica a etapa a resolver. O gráfico, o histórico e o CSV permitem consultar os anos sem avançar o calendário. Os exemplos com triagem também são de consulta.

Ao concluir a [revisão](../docs/passo-a-passo.html#revisao), siga para a Central. A proposta aprovada define o investimento do ano 1. As escolhas do percurso ficam fixas enquanto você examina os ajustes da execução e decide o investimento do ano seguinte. No ano 6, resta encerrar o balanço. A prévia compara os pedidos das duas vilas, a fila e as instalações com os valores que entrarão na minuta seguinte. Confirmar o ano registra o balanço e renova seis mandatos. O CDT recebe a nova minuta na etapa 7. A distribuição de recursos volta à mesa e ao voto. Depois do ano 6, o histórico reúne os seis resultados.

O gráfico mantém a hipótese atual de triagem e retoma a prioridade votada nos anos sem decisão de obra. Já a minuta que chega à mesa começa com cargas separadas até que a equipe decida sobre os pares. A comparação sem obras recalcula o mesmo percurso sem ampliar as instalações. O histórico e o CSV distinguem demanda, meta e produção.

A sessão da aba guarda o percurso, as atas fictícias e as decisões anuais. Se o navegador impedir o armazenamento, o progresso dura até a recarga. Recomeçar exige confirmação e apaga o conjunto. O CSV usa vírgula decimal, separa os campos por ponto e vírgula e distingue os anos encerrados das projeções.

A lavanderia leva a fila de cada dia para o próximo, inclusive entre anos. Pedidos de pão sem atendimento são contabilizados no dia em que faltaram. A partir do segundo ano, a minuta considera a procura confirmada do Norte e reserva energia para os pedidos regulares de roupa e até dois pedidos atrasados por dia, respeitando as cestas. O teto dos fornos, a capacidade do moinho e a demanda ainda limitam a produção.

No [caso da triagem](../docs/passo-a-passo.html#triagem), compare o atendimento de 160 peças com a entrega de 140. No dia 2, reservar a energia de 100 pães avulsos libera 4 kWh. A simulação supõe que esse ajuste de um dia está no mandato. Para continuar, uma variação relativa superior a 5% na parcela de energia destinada ao pão requer publicação e 15 dias de contestação. A partir de 12 assinaturas em 600 eleitores, há uma votação de 20 dias. A mudança autorizada entra no dia 18 ou 38, respectivamente. Durante a espera vale a escala anterior. Trabalho adicional exige anuência da equipe. Esses parâmetros dão um exemplo de [replanejamento contínuo](../Planos%20de%20Producao.md#7-replanejamento-contínuo).

## Balanço dos seis anos

Ao encerrar o ano 6, a Central abre **Histórico**. No gráfico, selecione um ano para rever a votação anual, a obra, as respostas a imprevistos e o atendimento das duas vilas. Alterne entre a média diária de pão, a fila no fim do ano, o trabalho anual e a capacidade inicial do moinho e da rede. A meta aprovada pode ficar abaixo da procura. Por isso é possível cumprir a meta e ainda faltar pão.

A hipótese escolhida repete os pedidos, as metas e as decisões anuais do percurso. **Sem novas obras** conserva as instalações iniciais. **Moinho primeiro** e **Rede primeiro** executam as duas etapas de cada obra sem pausas. Se o moinho já começa ampliado, resta apenas a rede. **Sem intervir nos imprevistos** preserva o calendário de obras e desativa as respostas aos mesmos episódios. Só aparece quando houve intervenção.

A cada comparação, o simulador recalcula a produção viável, a fila e a reserva de farinha. As ordens registradas não crescem automaticamente com a capacidade. Uma recusa continua valendo. Se a hipótese exigir uma autorização que não foi dada, o ajuste fica limitado ao que já estava autorizado. O histórico anual em CSV continua com as decisões do plano. **Baixar comparação em CSV** guarda em outro arquivo os totais, as cinco séries anuais e as diferenças em relação à hipótese selecionada.

A falta de pão soma o que deixou de ser produzido em cada dia. Um pedido de lavagem entra uma vez, mesmo que passe por vários anos. Os pedidos atendidos correspondem às entradas menos a fila final. As peças incluem o abrigo. O total de trabalho soma as horas de produção, obras e plantões. Na comparação, a diferença é o valor do plano menos o da hipótese.

## Como reproduzir os imprevistos

Na etapa 18, marque o sorteio ou entre na Central e escolha **Imprevistos**. Abra o [exemplo de queda na oferta de energia](../docs/passo-a-passo.html#central-imprevistos) para consultar a comparação sem alterar o seu plano.

O sorteio é opcional e dá a mesma probabilidade aos três casos. A escolha e a resposta ficam na sessão anual. As projeções não sorteiam o futuro. Até o fechamento, é possível trocar de caso, comparar respostas ou voltar ao ano sem imprevisto. Clicar na opção já marcada preserva a votação e a resposta ao imprevisto. Mudar o ajuste do início do ano exige rever a resposta. Decidir a próxima obra mantém a resposta dada. O registro fechado é somente para leitura.

A tabela abaixo usa o ano 1, moinho de 96 kg, plano M, proposta anual B, oito famílias, emenda de 100 avulsos para o Norte e nenhum ajuste no dia 2. Antes do imprevisto, a demanda é de 1.700 pães por dia e a oferta de 1.600. A comparação conserva os 150 primeiros dias, o estoque de entrada, as autorizações e a fila inicial.

| Caso no dia 151 | Sem intervenção | Com a resposta proposta | Efeito posterior |
| --- | --- | --- | --- |
| Farinha limitada a 90 kg durante 30 dias | Produção de 477.000 pães no ano | O conselho libera 180 kg e recupera 3.000 pães | Dos 360 kg iniciais restam 180 kg, sem reposição automática |
| Rede com 8 kWh a menos durante 30 dias | 240 pedidos de lavagem pendentes | A equipe aceita 40 h de plantão e o reparo leva cinco dias | A fila de 40 pedidos entra na nova minuta |
| Mais 100 pedidos de pão por dia no Sul | Faltam 45.000 pães no Sul | Após 20 dias de votação, 13.000 avulsos mudam de destino. Faltam 13.000 no Norte e 32.000 no Sul | A demanda do Sul incorpora os 100 pedidos nas duas alternativas |

As cestas e os oito lotes do abrigo têm prioridade. A proposta A tenta preservar 16 kWh para lavar depois de assegurar os pisos. B mantém as fornadas dentro da nova capacidade. As horas de plantão ficam separadas da produção e das obras. O CSV registra evento, origem, resposta, estoques de farinha, horas de plantão, remanejamento e faltas por bairro. As ofertas de energia e farinha indicam a capacidade do dia 1. As entregas e faltas anuais já incluem a interrupção. A demanda anual inclui apenas os dias em que os novos pedidos já existiam.

Com 12 famílias e autorização para até dois pares em B, a reserva de farinha também afeta a lavanderia. Na mesma falha do moinho, poupar a reserva permite lavar 54.600 peças e deixa 540 pedidos na fila. Usar 180 kg recupera 3.000 pães, consome a energia de mais fornadas e reduz a lavagem a 54.000 peças. A fila termina com 600 pedidos.

A mesa verifica os limites de cada forno e o limite conjunto. Para 800 pedidos no Norte e 940 no Sul, mesmo com farinha e energia de sobra, o forno do Sul só pode atender 900. Sobram 40 pedidos por dia, ou 12.000 em 300 dias.

## O que editar

| Parte | Fonte |
| --- | --- |
| Marca Plenária (11B) e ícone da aba | [Assinatura vetorial](../docs/assets/cibcom.svg) e [ícone para tamanhos pequenos](../docs/assets/sinal.svg) |
| Cabeçalho, menu principal e rodapé | [Modelo comum](base.html.in), [gerador do guia](guia.py), [estilo](../docs/assets/comum.css) e [navegação](../docs/assets/site.js) |
| Apresentação e Mesa | [Página inicial](index.html.in), [cálculos e CSV](mesa.py), [interações](../docs/assets/mesa.js) e [estilo](../docs/assets/mesa.css) |
| Formação do CDT | [Quadros e bancadas](formacao.html.in), [regras da seleção](../docs/assets/selecao.js), [revogação e renovação](../docs/assets/mandatos.js), [interações](../docs/assets/formacao.js) e [estilo](../docs/assets/formacao.css) |
| Como nasce o plano | [Etapas](passo-a-passo.html.in), [município](municipio.html.in), [bairro](vila.html.in), [contas](../docs/assets/percurso.js), [interações](../docs/assets/vila.js), [guia do percurso e da Central](../docs/assets/dicas.js) e [estilo](../docs/assets/percurso.css) |
| Mesa dos conselhos | [Balanço de energia](balanco-setorial.html.in), [cálculos](../docs/assets/percurso.js), [interações](../docs/assets/conciliacao.js) e [estilo](../docs/assets/conciliacao.css) |
| Balanço dos seis anos | [Contas, gráfico e comparação](../docs/assets/balanco.js), [estilo](../docs/assets/balanco.css) e [testes](test_balanco.cjs) |
| Imprevistos | [Comparação diária e respostas](../docs/assets/imprevistos.js) e [estilo](../docs/assets/imprevistos.css) |
| Central de acompanhamento | [Painel](central.html.in), [plano de seis anos](../docs/assets/horizonte.js), [passagem de ano](../docs/assets/ciclos.js), [interações e gráfico](../docs/assets/central.js) e [estilo](../docs/assets/central.css) |
| Assembleia do pão | [Página](assembleia.html.in), [moinho](moinho.html.in), [organogramas](organizacao.py), [apuração](../docs/assets/votacao.js), [interações](../docs/assets/assembleia.js) e [estilo](../docs/assets/assembleia.css) |
| Contabilidade Social Geral | [Cálculos, tabelas e CSV](contabilidade.py), [controle da rota](../docs/assets/contabilidade.js) e [proposta](../Contabilidade%20Social%20Geral.md) |
| Guia e glossário | [Capítulos em Markdown](conteudo/), [esquema do pão](fluxo.html.in), [gerador do guia](guia.py) e [estilo de leitura](../docs/assets/leitura.css) |
| Resultados | [Modelo dos experimentos](experimentos.html.in), [estilo](../docs/assets/pagina.css) e [gráficos](../docs/assets/pagina.js) |
| Comparação | [Texto e tabelas](comparacao.html.in), função `comparacao` em [gerar.py](gerar.py) e [dados de origem](../prototipos/comparacao-br/instituicoes/dados/) |
| Geração, dados e pacote público | [Gerador principal](gerar.py) e [apresentação do caderno](LEIA-ME.md) |

A Plenária tem duas fileiras de bancadas, com seis pontos ligados ao centro. O gerador incorpora a assinatura do Cibcom nos cabeçalhos das páginas e dos painéis do site. Para atualizar a marca, edite os dois SVGs indicados na tabela e gere o site de novo. As classes `simbolo` e `letreiro` fazem a marca acompanhar as cores da página. O ícone da aba tem traços mais grossos e acompanha o tema do navegador.

Os capítulos são adaptações editoriais. O campo `origens` em [guia.py](guia.py) identifica os documentos usados em cada um. Ao mudar a proposta, revise também os capítulos correspondentes. O primeiro bloco de cada capítulo contém o título e o segundo, a abertura. Os demais admitem parágrafos, subtítulos de nível 2, ênfase, links entre capítulos e exemplos iniciados por `>`. A tabela do capítulo de democracia fornece os votos das comparações. O [diagrama de esferas](esferas.html.in) fica na seção sobre quem participa da decisão. No capítulo sobre trabalho, o gerador insere as contas após a abertura das seções `contabilidade-social-geral` e `como-emendar-o-plano`. O gerador lê os horizontes diretamente de [Planos de Producao.md](../Planos%20de%20Producao.md).

O [glossário geral](../Glossario.md) determina os termos. O [arquivo de leitura](conteudo/glossario.md) contém versões mais acessíveis de algumas definições. Se um verbete não tem adaptação, o site usa a definição original.

Para refazer os experimentos, siga [Como rodar](../prototipos/COMO-RODAR.md). O gerador lê os resultados já calculados e prepara cópias dos painéis com um link de volta ao site. Edite os originais nos respectivos protótipos. As notas do caderno recebem ajustes de contexto e de caminhos durante a exportação. Os arquivos de origem permanecem nas pastas de cada protótipo.

## O que a Assembleia simula

Os [mínimos do exemplo de abastecimento](../Provas%20de%20Aptidao.md#exemplo-de-prova-de-abastecimento) delimitam as divisões possíveis. O CDT acolhe uma divisão nova dentro desses limites como variante de B. Esta resposta, as escolhas dos demais cidadãos e a recomendação do minipúblico são hipóteses didáticas. As demais condições do plano são mantidas iguais. O exercício não executa a economia inteira nem implementa o protocolo de uma eleição real.

A [apuração](../Algoritmos.md#6-apuração-de-votações) compara cada par e distingue branco, abstenção registrada e ausência. Cada cenário fornece as cédulas das demais pessoas. A última escolha do visitante completa o conjunto. No caso do guia, votar B, C, A recompõe as 100 preferências. Se a iniciativa popular não foi admitida, a simulação retira C das preferências dos outros participantes. As opções que já entraram por iniciativa popular permanecem na rodada seguinte.

O [procedimento de impasse](../Quorum%20Minimo.md#2-rodadas-e-dissolução) admite duas séries de três rodadas no exemplo. Repetir o cenário conserva a mesma distribuição de votos. Se a soma das margens e a contagem das primeiras escolhas ainda empatarem, a regra não especifica outro desempate. O simulador mostra essa lacuna.

## Gerar e testar

Execute na raiz do projeto com Python 3.12 e a biblioteca padrão.

```powershell
py -3.12 -B pagina/gerar.py
py -3.12 -B pagina/gerar.py --check
py -3.12 -B -m unittest discover -s pagina -p test_pagina.py
```

Execute também os testes de [votação](test_votacao.cjs), [seleção do CDT](test_selecao.cjs), [mandatos](test_mandatos.cjs), [conciliação](test_conciliacao.cjs), [planejamento e execução](test_percurso.cjs), [plano de seis anos](test_horizonte.cjs), [ciclos anuais](test_ciclos.cjs), [guia](test_dicas.cjs) e [balanço](test_balanco.cjs) com Node.js, sem instalar pacotes.

```powershell
node --test pagina/test_votacao.cjs pagina/test_selecao.cjs pagina/test_percurso.cjs pagina/test_conciliacao.cjs pagina/test_mandatos.cjs pagina/test_horizonte.cjs pagina/test_ciclos.cjs pagina/test_dicas.cjs pagina/test_balanco.cjs
```

O modo `--check` confere os arquivos gerados sem regravá-los. Os testes validam as páginas, os destinos internos, os exemplos numéricos, a planilha, o conteúdo do caderno e a lista de arquivos públicos. Se as hipóteses mudarem, revise a interpretação dos números e os valores de referência dos testes.

Para transportar o site completo, escolha um nome novo para o arquivo ZIP.

```powershell
py -3.12 -B pagina/gerar.py --check --zip ../Cibcom-GitHub-Pages.zip
```

### Conferência no navegador

A [verificação do percurso e da Central](verificar_central.cjs) abre as páginas geradas em abas isoladas, sem acesso à rede. Ela cobre o guia nas 18 etapas e na passagem de ano, a navegação no celular e por teclado, os limites dos fornos, a relação entre farinha e lavagem e a volta dos exemplos para uma decisão pendente ou um plano encerrado. Para rodá-la com Node.js, use o pacote `playwright` com o Chromium instalado. A variável `CHROMIUM_PATH` permite indicar outro executável do Chromium. O site e a suíte acima funcionam sem Playwright.

```sh
node --test pagina/verificar_central.cjs
```

- Na etapa 5, compare M e R para o ano 6 com o mesmo crescimento de 20. Ambas recebem 1.800 pedidos. M prevê 1.800 pães e R, 1.700. Simule 240 participantes e repita a votação com quórum. Experimente também começar com o moinho de 108 kg e apenas uma obra pela frente. Teste a falta de quórum, uma recusa de horas adicionais, a conferência do peso e o retorno à minuta com 90 dias de observação.
- Inicie um percurso com o moinho de 96 kg e vote em M. Na etapa 18 do primeiro ano, siga para a Central. Selecione o moinho para o ano 2. Em **Execução e ajustes**, simule dois pedidos tardios. Selecione 1.550 pães no dia 2. Sem a resposta da equipe, o ano 2 continua bloqueado. A recusa deixa dois pedidos na fila e uma nova minuta de 1.550 pães por dia. O aceite zera a fila e permite 1.600. Confira a passagem para a etapa 7 e a divisão da energia na etapa 8.
- Ao encerrar o ano 6, alterne entre as hipóteses no Histórico. Selecione um ano, confira o efeito sobre as horas e abra o registro. Recarregue a página e confira se a tabela anual continua igual.
- Na Mesa, troque a previsão da ferrovia. A indicação deve passar de esperar para concluir. Experimente os votos e os links para o guia e para cada resultado.
- Na Assembleia, distribua 55 e 45 kg e varie entre duas e três assinaturas. Ordene B, C, A com os três planos. Confira os resultados de 58 a 42 e 77 a 23 e simule a falta de 2 kg na entrega.
- Teste “Um voto pode decidir” com A em primeiro e depois com B. Em “Maiorias em círculo”, use o exemplo B, C, A e repita o cenário. Na terceira rodada, muda o CDT. Na sexta, B recebe um mandato provisório.
- Confira os dois organogramas e alterne os três casos no [diagrama de esferas](../docs/democracia.html#quem-participa-da-decisao). Sem JavaScript, o exemplo completo, as explicações das funções e o diagrama de esferas continuam disponíveis.
- Na emenda da padaria, escolha 3 h de transporte adicional e confira o empate em 35 h. Ao escolher 4 h, o resultado deve passar a 36 h. Marque o atraso e confira o aviso. Com os scripts desligados, o exemplo inicial e o CSV devem continuar disponíveis.
- No guia, avance pelos oito capítulos e confira o sumário no celular. No glossário, pesquise `quorum` e confirme que encontra “Quórum mínimo”.
- Nos experimentos, abra o exemplo de produção fixa. Ao passar de 100 para 101 unidades de minério, o trabalho deve cair de 750 para 749,5 horas.
- Em **Estabilidade**, mantenha 90 dias e alterne entre 0,5%, 1% e 2% de tolerância. Devem passar 0, 87 e 110 casos de um total de 135.
- Confira o retorno pela marca de cada painel e os dois downloads da página inicial. O guia, o glossário e os resultados de referência permanecem legíveis com os scripts desativados.

## Publicação

O gerador reúne as páginas e os recursos definidos em [gerar.py](gerar.py). O ZIP contém apenas os arquivos dessa lista.

Para publicar por branch no GitHub Pages, confira se as páginas HTML em `docs/`, `.nojekyll`, `dados-da-mesa.csv`, `dados-contabilidade.csv`, `dados-comparacao.csv`, `dados.zip`, `assets/` e `ensaios/` estão versionadas na mesma revisão. Revise `git ls-files -- docs`. Use a pasta `/docs` do branch escolhido como origem do site. Consulte as [instruções do GitHub Pages](https://docs.github.com/pt/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Tipografia

EB Garamond, Public Sans, IBM Plex Mono e Unbounded são distribuídas localmente. As licenças SIL Open Font License acompanham os arquivos em [fontes](../docs/assets/fontes/).
