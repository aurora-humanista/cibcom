# Inovação e Entrada de Novos Produtores

O SACCI calcula; não imagina. O plano define quantidades de bens que já existem, e um bem novo não tem linha na matriz, não tem demanda registrada e não tem Lista de Materiais validada. Se a única via de entrada fosse a autorização discricionária de um órgão, reinstalar-se-ia o gatekeeper — e gatekeeper com poder discricionário é a definição operacional de burocracia. No planejamento soviético tudo era proibido salvo autorização, e a autorização era negociada. O Cibcom inverte a lógica: **tudo é permitido dentro da folga, salvo veto público**.

O mecanismo resolve três coisas separadamente: de onde saem os recursos antes do voto; quem decide sem ser gatekeeper; como se descobre demanda por algo que ainda não existe.

## 1. Recursos: o orçamento de experimentação

- O plano reserva um **orçamento de experimentação** E: uma fração das horas e dos insumos de cada setor (referência: 3% a 10%; o percentual é parâmetro votado, com uma das opções da cédula sendo o próprio percentual). Uma fração votada f_g de cada orçamento setorial forma um **fundo geral de experimentação**, com sorteio próprio (seção 7), aberto às propostas que não pertencem a nenhum setor ou atravessam vários e às aprovadas que não foram sorteadas no seu setor: é a segunda chance das agências paralelas de Cottrell e Cockshott, sem juiz. Com o orçamento de cada setor publica-se um **placar**: horas sociais economizadas pelas técnicas que saíram dele, por hora gasta, nos períodos anteriores, à vista da votação do percentual.
- O orçamento é a folga que o SACCI já conhece — capacidade ociosa e estoque acima do giro — tornada acessível por regra, sem esperar o replanejamento.
- **Alocação não uniforme**, por fórmula votada: o orçamento cresce nos setores em que a razão P/P* permanece acima de 1 por mais de n períodos (a população quer mais do que o plano dá) e nos setores em que os coeficientes técnicos não melhoram há mais de m períodos (estagnação). Esse critério orienta o orçamento de inovação. Para definir quantidades de consumo, vale a [revisão conjunta da cesta](Replanejamento%20do%20Consumo.md).

## 2. Decisão: verificação em vez de autorização

O direito de uso é concedido **por padrão** quando uma proposta passa em testes objetivos que o SACCI executa sozinho:

1. A Lista de Materiais é fisicamente viável dentro do orçamento de experimentação do setor.
2. Nenhum limite físico da esfera (emissões, água, materiais, solo) é violado.
3. Nenhum insumo é retirado de uma cadeia cujo nível de atendimento está abaixo da meta.
4. Nenhuma restrição de mínimos ([Mínimos Cibercomunistas](M%C3%ADnimos%20Cibercomunistas/introducao.md)) é afetada.

Se passa, o direito de uso é emitido automaticamente, com prazo. Se não passa, o sistema informa qual restrição falhou, e o proponente reformula. Pessoas só entram por **veto fundamentado**, em prazo fixo T_v (referência: 15 dias), pela esfera afetada — e o veto é ele mesmo submetido a voto por decisão por exceção, não decisão de um órgão. **Silêncio vale consentimento.**

## 3. Demanda: pré-compromisso em vales

- O proponente publica no **catálogo** do SACCI um protótipo ou uma descrição, com custo de plano estimado a partir da LM.
- Cidadãos **comprometem vales** antecipadamente. Os vales comprometidos são apenas **reservados** (não destruídos) e só são destruídos na entrega; se a proposta não atinge o limiar, voltam à conta.
- Se o compromisso cobre as horas embutidas da primeira tiragem, isso é **demanda registrada**, com a mesma dignidade de qualquer linha da matriz: o SACCI aloca do orçamento de experimentação e a produção começa.
- Como os vales não acumulam, o compromisso tem prazo curto (referência: 60 dias), o que filtra promessas vagas.
- O pré-compromisso é pseudônimo para o sistema central ([Governança e Privacidade](Governanca%20e%20Privacidade.md)).
- Um **nó a jusante** que queira testar um insumo alternativo é tão proponente quanto um inventor: seu pedido registrado equivale ao pré-compromisso. O pedido é decisão do conselho do nó, vale no máximo a quantidade do insumo substituído que o plano já destina ao nó no período da tiragem e, sorteada a proposta, entra nas ordens do nó no lugar dessa quantidade: o nó recebe a tiragem em vez do insumo habitual e continua obrigado às suas entregas.

## 4. Esteira de entrada por portões

Cada portão tem critérios objetivos e crescentes, prazo definido, e não passar é **reversão automática** ao portão anterior.

| Portão | Recursos | Condição de entrada | Condição de avanço | Prazo |
|---|---|---|---|---|
| **1. Protótipo** | Horas de um pequeno grupo, sem insumos críticos; **tempo protegido** (seção 5) | Automática | Protótipo publicado no catálogo com LM | Livre, dentro do tempo protegido |
| **2. Tiragem-piloto** | Orçamento de experimentação do setor; direito de uso temporário | Testes objetivos (seção 2) + pré-compromisso ou pedido de nó a jusante | Nível de atendimento ≥ meta e demanda sustentada por n_e períodos (referência: 3) | T_p (referência: 12 meses) |
| **3. Entrada no plano** | Linha na matriz do próximo plano, por padrão | Avanço do portão 2 | — | Permanente, sujeito às regras gerais |

No portão 3, a linha entra no plano **sem que o CDT precise incluí-la**; o CDT pode propor sua exclusão, e a população decide.

## 5. Tempo protegido

Uma fração das horas de cada conselho (referência: 5%) é reservada por regra a experimentação interna, sem autorização de ninguém, registrada como tal e contabilizada no orçamento de experimentação. Cobre o caso mais comum de inovação: o operador que percebe que o processo pode ser melhor. O resultado, se houver, entra pelos portões.

## 6. Saída automática

Uma unidade experimental que não atinge o nível de atendimento no prazo **devolve os meios** ao orçamento de experimentação; seus trabalhadores voltam ao plano geral **sem penalidade** e sem perda de renda. O fracasso de um experimento é custo social previsto, não culpa. Sem saída automática, a experimentação vira privilégio e produz as fábricas que ninguém consegue fechar.

## 7. Fila: sorteio ponderado

Se as propostas aprovadas nos testes excedem o orçamento, a ordem é decidida sem juízo discricionário, por **sorteio ponderado pelo pré-compromisso**: cada proposta aprovada tem peso igual ao compromisso que reúne, contado em horas: os vales comprometidos e, quando um nó a jusante registra o pedido (seção 3), as horas da parte da tiragem que ele se compromete a receber; um piso deixa participar as propostas que ainda não têm compromisso nenhum. O sorteio evita a captura por influência; a ponderação evita ignorar a demanda; a combinação evita a tirania do popular a curto prazo. Antes do sorteio, dentro de uma fração votada f_p do orçamento, entram os projetos seguintes dos inovadores premiados que passaram nos testes (seção 8); o que eles não usam dessa fração vai ao sorteio.

## 8. Socialização e prêmio ao inovador

- Toda técnica, processo ou desenho resultante é **propriedade social**, publicado no catálogo e disseminado pelo SACCI às unidades relevantes. Não há patente nem segredo.
- **Quadros técnicos por tecnologia**: espaços públicos, em escala de toda a economia, onde quem opera uma mesma tecnologia compartilha práticas; o SACCI aponta aos nós com coeficientes piores as práticas dos melhores.
- **Prêmio tabelado**: o inovador (pessoa ou grupo) recebe, uma vez, um prêmio em VT proporcional às **horas sociais economizadas** numa janela de J períodos (parâmetro votado), contada da entrada da técnica na matriz — grandeza que o SACCI mede pela diferença entre os coeficientes da matriz vigentes antes da técnica (média dos nós ponderada pela produção, [SACCI-Core](SACCI-Core.md)) e os coeficientes observados nos nós que a usam (e não pela queda dos coeficientes de cada nó em relação ao seu próprio histórico), ou pela demanda atendida de um bem novo —, limitado por teto e sem renda perpétua. O prêmio é pago quando a janela fecha. Onde o nó que inova é o único a produzir o bem e não há média de outros, a base é o coeficiente que ele próprio registrava antes do registro da proposta, limitado ao mínimo técnico da LM acrescido da tolerância τ_u ([Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §4). Quando duas técnicas do mesmo bem têm janelas que se sobrepõem, cada hora economizada conta uma vez: no nó que usa as duas, a que entrou primeiro na matriz conta dos coeficientes anteriores até a média dos nós que usam só ela (ou até os coeficientes observados no próprio nó, se forem maiores), e a segunda, daí até os coeficientes observados no nó; no nó que usa uma só, vale a regra geral; se nenhum nó usa só a primeira, a queda se reparte na proporção do que cada uma economizou na sua tiragem-piloto. O prêmio vale também para quem **aponta** um uso que não está registrado (um meio parado, um resto que se descarta, uma necessidade que outro nó poderia cobrir): qualquer pessoa pode apontar; o apontamento não acusa ninguém e põe o uso proposto como opção no recálculo; o prêmio é o mesmo, uma vez, tabelado e com teto, proporcional às horas que o uso economiza na janela J, contadas pela norma de comparação e não pelo que o nó declarou; quando o apontamento abriu uma auditoria ([Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §2), só é pago depois que ela o confirma; e não vale para quem trabalha no nó ou nos seus fornecedores, que têm a proteção do denunciante. Uma prática de organização do trabalho que um nó cria, descreve e registra conta como técnica para o prêmio: quando outros nós a adotam e os coeficientes de trabalho caem, o prêmio se mede do mesmo modo.
- **Reconhecimento**: autoria registrada no catálogo; prioridade de acesso ao orçamento de experimentação para o projeto seguinte: se passa nos testes, ele entra antes do sorteio, dentro da fração f_p do orçamento (seção 7).
- A ausência de patente é compensada pela ausência de risco pessoal: quem falha não perde nada; quem acerta ganha prêmio e reputação.

## 9. Limite: inovação de infraestrutura e de longo prazo

Uma nova rede de energia ou um medicamento que exige dez anos de pesquisa não cabem em orçamento de experimentação nem em pré-compromisso. São **decisões de plano** de médio e longo prazo, com o CDT propondo e a população decidindo, como qualquer sociedade que financia ciência básica. A esteira de entrada cobre a inovação incremental e a de produto — a maior parte da inovação, e a que o planejamento do século XX sufocou.

Uma oficina pode usar o tempo protegido para testar um componente de uma obra de longo prazo. O ensaio tem orçamento próprio e resultado verificável. Se funcionar, a nova técnica entra entre as alternativas da próxima comparação. A autorização da obra continua com a esfera do plano. O [exemplo do ramal](prototipos/investimentos/results/painel.html#iniciativa) calcula quanto vale ampliar as opções de construção. A previsão do autor fica registrada à parte quando ele tem interesse direto na aprovação, conforme [Investimento e Responsabilidade](Investimento%20e%20Responsabilidade.md).
