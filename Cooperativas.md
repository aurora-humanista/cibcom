# 3.5. Cooperativas: mandato e integração ao plano

## Definição
Cooperativa é unidade produtiva com **direito de uso** sobre meios de produção sociais, **autogerida** por seus membros e **integrada** ao plano econômico por meio do **SACCI** (Sistema Automatizado de Coleta e Computação de Informação). As decisões operacionais são locais; **metas, prioridades e limites físicos** são definidos antecipadamente pela população e operacionalizados pelo SACCI. **Não há preços de mercado, trocas, crédito ou equivalentes de troca** entre unidades produtivas.

---

## Documentos relacionados
[SACCI](SACCI.md) · [Planos de Produção](Planos%20de%20Producao.md) · [Tokens de Valor](tokens-valor.md) · [Verificação e Incentivos](Verificacao%20e%20Incentivos.md) · [Inovação e Entrada](Inovacao%20e%20Entrada.md) (entrada de novas cooperativas pela esteira de portões)

---

## Mandato funcional
1. **Capilaridade e variedade.** Atender demandas de proximidade e pequena escala (padaria de bairro, reparos, costura, cuidados padronizáveis), garantindo diversidade e tempos de resposta curtos.  
2. **Complementaridade ao setor coletivo.** Suprir elos finais e cadeias curtas **sem** substituir infraestruturas estratégicas, insumos críticos ou serviços universais.  
3. **Disciplina de plano.** Produzir **para o uso** conforme metas e limites ecológicos; **não** negociar, **não** precificar e **não** trocar entre unidades.  
4. **Direito de uso condicionado.** A manutenção do direito de uso depende de conformidade técnica, social e ambiental.

---

## Integração ao SACCI (operacional)

### Entradas obrigatórias
- **Estado de recursos:** estoques, capacidade instalada, disponibilidade de equipes, tempos de processo, paradas e incidentes.  
- **Execução:** ordens recebidas, início e fim de operações, conformidade de qualidade.  
- **Impactos físicos:** consumo de energia, água e materiais; emissões e resíduos.

### Sinais vinculantes do plano
- **Metas de produção:** quantidades, especificações de qualidade e níveis de serviço.  
- **Janelas de entrega:** intervalos temporais e tolerâncias.  
- **Prioridades:** ordenação de atendimento (por exemplo, escolas antes do varejo).  
- **Substitutos técnicos:** listas autorizadas de materiais/processos alternativos com ajustes operacionais definidos.  
- **Limites físicos:** tetos de emissões, de uso de água e de materiais por período.

> **Sem “crédito” interno.** O SACCI **despacha** insumos e capacidade com base nas metas e restrições; a cooperativa **não compra** nem **vende** insumos. A unidade **recebe** o necessário e **registra** o que entrega. O balanço material é garantido por: (i) **LM** (Lista de Materiais), (ii) reservas de capacidade, (iii) controle de estoques e (iv) auditoria de conformidade.

### Fluxo de suprimento e ordens (sem troca)
- **Planejamento ascendente:** necessidades derivadas das metas e da **LM**.  
- **Alocação direta:** o SACCI emite **ordens de suprimento** para os nós a montante e **ordens de produção** para a cooperativa.  
- **Confirmação local:** a cooperativa define sequenciamento, turnos e mix **dentro** das janelas e limites.  
- **Rastreamento físico:** cada retirada/entrega gera **registro técnico** de material. Não há recebimento de “créditos”; há **entrada e saída física**.

**Exemplo sintético.** Padaria recebe: (i) ordem “1.200 pães integrais/dia, entrega 06:30–07:00”; (ii) despacho automático de farinha, embalagens e energia conforme **LM** e limites; (iii) substituto de farinha previamente autorizado quando abaixo de limiar. A padaria apenas programa turnos e registra saídas.

### Resposta a choques
- **Detecção:** interrupção de nó (falha de máquina, insumo, logística) é sinalizada.  
- **Replanejamento:** o SACCI recalcula impactos, **propõe realocações de carga** e **ativa substitutos**; redespacha insumos e capacidade.  
- **Decisão local:** a cooperativa escolhe o sequenciamento e o uso de substitutos **dentro** das janelas e limites.  
- **Estabilização:** monitoramento de **nível de atendimento** e limites físicos até retorno ao regime.

**Exemplo sintético.** Falta de profissionais na unidade central da cooperativa de barbeiros → o SACCI desloca agendas para a unidade sul, abre “janela de treinamento” de 2 horas diárias para aprendizes e ajusta insumos (lâminas substitutas). A cooperativa confirma escalas e executa.

### Conformidade operacional
Cumprimento de metas e janelas; respeito aos limites físicos; rastreabilidade material; Segurança e Saúde no Trabalho; manutenção preventiva. Reincidência de não conformidade pode levar à **suspensão do direito de uso** e **redistribuição** de meios. A revisão é publicada pelo CDT da esfera dos que dependem da produção do nó quando os registros mostram a condição cumprida: o limiar de reincidência L_r de registros falsos ou de descumprimento, ou coeficientes ainda piores que os comparáveis depois do prazo para convergir T_cv ([Verificação e Incentivos](Verificacao%20e%20Incentivos.md) §5). O CDT confere a condição e não julga além dela. A revisão é uma decisão por exceção ([Democracia Direta Digital](Democracia%20Direta%20Digital.md) §7.2): só produz efeito se, no prazo T_c, o nó não a contesta e a fração f_c não pede votação; contestada, só depois de decidida a contestação ([Governança e Privacidade](Governanca%20e%20Privacidade.md) §1.3). Os meios passam, por decisão dessa esfera, a um nó que produz o mesmo bem e está à frente na comparação ou, se nenhum os quer, a um conselho novo aberto por vagas publicadas. Quem trabalha no nó pode ficar no posto, como membro do conselho que recebe os meios, ou sair, com prioridade de realocação e horas de formação remuneradas ([Tokens de Valor](tokens-valor.md)); ninguém perde renda. O conselho antigo é dissolvido, e quem tinha nele mandato eleito fica inelegível no nó pelo prazo T_i (parâmetro votado).

---

### 3.5.1 Custos, renda e fechamento contábil — resumo técnico (MD)

**Definições**
- **VT (vales-trabalho pessoais):** direito individual de consumo; intransferível; não acumulável; destruído no consumo. Não é dinheiro: não circula.
- **LM (Lista de Materiais):** insumos físicos e coeficientes do item/serviço.
- **Horas embutidas (Hⱼ):** horas diretas + horas indiretas dos insumos (via LM), incluindo a reposição dos meios de produção desgastados.
- **d (taxa de dedução social):** fração do trabalho total retida para os fundos comuns, conforme Marx (Gotha): ampliação dos meios de produção, fundo de reserva, administração, serviços universais gratuitos (saúde, educação etc.) e sustento de quem não pode trabalhar. É definida pelo plano de produção votado.
- **FAA (Fator de Ajuste Ambiental):** multiplicador de custo decidido democraticamente para bens de alto impacto ecológico. **Normalizado** (ver abaixo).
- **B (renda social básica):** dotação em VT recebida por todo cidadão, trabalhe ou não (crianças via responsáveis; suplementos por avaliação para pessoas idosas ou com deficiência). Fixada pelo plano como fração da renda mediana do trabalho; financiada por d. N = número de cidadãos. Ver [Tokens de Valor](tokens-valor.md).
- **S (poupança finalista):** saldo de VT com teto (fração da renda anual) e prazo máximo, após o qual expira. ΔS = poupança líquida do período, projetada pelo SACCI a partir dos saldos e vencimentos registrados.
- **mᵢ (multiplicador de renda):** por padrão **1** para todos. Prêmios tabelados só para **penosidade**, **escassez temporária** de uma função e **criticidade** (nós em regime especial, ver [Verificação e Incentivos](Verificacao%20e%20Incentivos.md)), decididos democraticamente e revisáveis. Não há prêmio por qualificação: a formação é custeada integralmente pela sociedade (estudo remunerado), então não há custo privado de educação a compensar. Quando mais gente qualificada quer uma função do que o plano pede, a escolha entre os candidatos é por **sorteio entre os qualificados**, com prioridade a quem vem de setor que encolhe; a fila de cada função é publicada, e quem não é sorteado continua no posto ou se forma para outro e entra no sorteio seguinte. Mudança votada nos multiplicadores e nas tabelas de prêmio só vigora a partir do plano seguinte ([Parâmetros](Parametros.md), anterioridade).

**Renda (em VT)**
- Renda bruta do trabalhador i: mᵢ × hᵢ (1 VT por hora, salvo prêmio).
- Renda líquida (VT efetivamente emitidos): (1 − d) × mᵢ × hᵢ.
- A dedução d é única e proporcional, visível na "folha" de cada trabalhador; é o equivalente ao "após as deduções" de Marx.

**Custo social (em VT)**
- **Custo de plano (valor-trabalho):** P*ⱼ = FAAⱼ × Hⱼ, calculado antecipadamente pelo SACCI a partir da LM.
- **Normalização do FAA:** Σⱼ FAAⱼ·Hⱼ·Qⱼ = Σⱼ Hⱼ·Qⱼ, onde Qⱼ é a quantidade planejada do bem j. O FAA **reordena custos relativos** (bens sujos ficam mais caros, bens limpos mais baratos), mas **não cria nem destrói poder de compra** no agregado.
- **Custo de equilíbrio e produção.** O SACCI ajusta diariamente os VT pedidos na loja pela diferença entre a procura estimada no tempo com estoque e o que chegou ao ponto de distribuição. Na revisão da cesta, compara trocas simultâneas entre bens sob os limites de trabalho, materiais e capacidade, seguindo o [Replanejamento do Consumo](Replanejamento%20do%20Consumo.md). Pⱼ/P*ⱼ é um indicador público. A unidade produtiva não recebe os vales cancelados.

**Equação de fechamento (substitui a identidade anterior)**

(1 − d) · Σᵢ mᵢ·hᵢ  +  B·N  −  ΔS  =  Σⱼ FAAⱼ·Hⱼ·Qⱼ  =  valor-trabalho dos bens de consumo do plano

- Lado esquerdo: VT disponíveis para consumo no período — renda do trabalho líquida, mais renda social básica, menos a poupança líquida. Lado direito: VT necessários para retirar tudo o que o plano destina ao consumo individual.
- B·N é o piso de consumo individual de quem está fora da produção; é a forma operacional do "sustento dos incapazes de trabalhar" de Gotha e é votado, não implícito. Os bens e serviços dos [Mínimos Cibercomunistas](M%C3%ADnimos%20Cibercomunistas/introducao.md) são providos in natura, como consumo coletivo, e não passam por esta equação.
- ΔS é conhecido com erro pequeno porque todo saldo tem prazo registrado; o erro de projeção é absorvido pelo fundo de reserva.
- Com FAA normalizado, o lado direito é simplesmente Σⱼ Hⱼ·Qⱼ.
- **Nem todos os parâmetros são livres.** Dados os mᵢ, B e o vetor Qⱼ do plano votado, o SACCI **calcula d**. Alternativamente, se a população vota d (a "taxa de acumulação social"), o SACCI ajusta Qⱼ ou B. O plano submetido a voto exibe as leituras alternativas; a [lei de parâmetros](Parametros.md) diz qual variável é livre.
- Consistência com Gotha: d · Σᵢ mᵢ·hᵢ = horas destinadas aos fundos comuns, incluindo B·N, o cuidado por titularidade e os Mínimos.
- Se Σⱼ Pⱼ·Qⱼ (custos de equilíbrio) diferir de Σⱼ P*ⱼ·Qⱼ (custos de plano) no curto prazo, a diferença é absorvida pelo fundo de reserva e corrigida no replanejamento seguinte. A convergência do ajuste conjunto da loja e da produção depende dos parâmetros e dos choques e continua em [verificação](Afirmacoes%20a%20Verificar.md) (#17).

**Consequências operacionais**
- VT expirados sem uso deixam de ser um "imposto invisível": se a emissão fecha com o plano, a expiração só captura consumo voluntariamente não realizado.
- Bens encalhados deixam de ser lidos pelo SACCI como queda de demanda quando, na verdade, faltava poder de compra: com a equação fechada, um estoque que não gira é sinal genuíno de preferência.

**Separação produção–consumo**
- No consumo, os VT do indivíduo são destruídos.
- A cooperativa não recebe VT; insumos e ordens fluem por despacho técnico do SACCI com base na LM e nas metas.
- Mantém-se "produção para uso", sem mercado nem lei do valor: o ajuste de custos dos bens de consumo é um instrumento de leitura de preferências, não de alocação de meios de produção, que continua feita in natura pelo plano.
