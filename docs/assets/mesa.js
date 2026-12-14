(() => {
  "use strict";
  // Os dois estados de cada pauta alimentam a tela, o gráfico e a deliberação.
  // Os ensaios e o CSV partem dos mesmos dados em pagina/gerar.py.
  const porId = id => document.getElementById(id);
  const dados = JSON.parse(porId("evidencia").textContent);
  const nBR = (valor, casas = 2) => valor.toLocaleString("pt-BR", {
    minimumFractionDigits: casas, maximumFractionDigits: casas
  });
  const horas = h => nBR(h) + " h";
  const porcento = (x, dec = 2) => nBR(x, dec) + "%";
  const modos = [
    {
      estudo: "investimento", capitulo: "investimentos", regra: "Investimento e inovação",
      situacao: "Os trilhos e o secador de grãos disputam o mesmo aço. A base da linha está pronta. Em um ano, a assembleia saberá a carga real.",
      dica: "Troque a previsão. Quando vale esperar?",
      ajuda: "Na ferrovia, os caminhões transportam os grãos enquanto a linha não fica pronta. A chave muda a previsão que orienta a decisão de hoje. A carga real só será conhecida no ano seguinte.",
      escala: 150,
      voto: "O que fazer com a linha?",
      opcoesVoto: ["Esperar um ano", "Concluir agora"],
      duvida: "E se a previsão falhar?",
      calcular(caso, i) {
        const d = dados.linha[i];
        const espera = d.esperar < d.concluir;
        const v = caso.valor;
        const agora = d.alta - d.esperaAlta;
        const depois = d.esperaBaixa - d.baixa;
        const avalia = (valor, melhor) => "Seu plano exige em média " + horas(valor) + ", ou " + horas(v) + (melhor ? " a menos" : " a mais") + " que a outra opção. ";
        return {
          foco: espera ? 0 : 1,
          resumo: (espera ? "Esperar" : "Concluir") + " poupa " + nBR(v) + " h em média.",
          texto: "Com " + porcento(d.chance*100) + " de chance de carga alta, " + (espera ? "compensa usar caminhões por mais um ano." : "a ferrovia poupa viagens de caminhão."),
          conta: "Os dois planos precisam transportar a carga e secar a safra por seis anos. A base da ferrovia já consumiu 90 horas em ambos. A conta compara só o trabalho que falta, incluindo o transporte por caminhão, o secador e a manutenção da linha.",
          criterio: "Antes da sondagem, a chance de carga alta era de 65%. A sondagem acerta em 80% dos casos de cada tipo. " +
            (i ? "Um sinal favorável eleva a estimativa para " : "Um sinal desfavorável reduz a estimativa para ") +
            porcento(d.chance * 100) + ". As horas são médias dos dois desfechos, ponderadas por essas probabilidades e expressas em horas do primeiro ano.",
          limite: "Se chegarem cem lotes por ano, concluir já poupa " + horas(agora) + " em relação a esperar. Com oito lotes, esperar poupa " + horas(depois) + ". Uma decisão que economiza trabalho em média pode custar mais no caso que se realiza.",
          parecer: [
            avalia(d.esperar,espera) + "Você ganha um ano de informação. Se a carga for alta, a espera custará " + horas(agora) + " extras.",
            avalia(d.concluir,!espera) + "Com muita carga, os trilhos entram em uso mais cedo. Se a carga for baixa, a obra antecipada custará " + horas(depois) + " extras."
          ],
          prob: d.chance
        };
      }
    },
    {
      estudo: "escassez", capitulo: "planejamento", regra: "Plano de produção",
      situacao: "Uma oficina pode fazer a mesma peça de duas maneiras. A técnica A poupa meia hora por peça, mas consome o dobro de minério. O estoque limita quantas peças podem usar A.",
      dica: "Aumente o estoque e observe a troca de uma técnica pela outra.",
      ajuda: "As duas técnicas já incluem a extração do minério. O visor mostra a quantidade de peças de cada tipo. A agulha mede as horas poupadas em relação a fazer todas as peças por B.",
      escala: 40,
      voto: "A oficina deve gastar todo o minério disponível para poupar trabalho ou guardar uma reserva?",
      opcoesVoto: ["Poupar o máximo de horas","Reservar 10 unidades"],
      duvida: "Que valor tem uma unidade extra de minério?",
      calcular(caso, i) {
        const {n, a, b, trabalho} = caso;
        return {
          foco: a>b ? 0 : 1,
          resumo: "O plano exige " + trabalho + " horas.",
          texto: "Fazer tudo por B levaria 760 horas. Trocar uma peça de B por A poupa meia hora.",
          conta: "Com a técnica B, 80 peças gastam 80 unidades de minério. Sobram " + a + " unidades para substituir B por A em " + a + " peças. A soma abaixo inclui a extração.",
          criterio: "A oficina usa " + 2*a + " unidades de minério em A e " + b + " em B. A agulha marca as " + caso.valor + " horas que essa combinação libera para outros trabalhos.",
          limite: "Aqui, uma unidade vale meia hora poupada. Esse ganho é o preço-sombra do minério. Ao chegar a 160 unidades, toda a produção já pode usar A e a unidade seguinte deixa de poupar tempo. Com menos de 80, a meta fica fora de alcance.",
          parecer: [
            "Você entrega as 80 peças em " + trabalho + " horas e usa as " + n + " unidades. Qualquer imprevisto que exija mais minério obriga a rever o plano.",
            "Você mantém 10 unidades de reserva. O plano passa a usar A em " + (a-10) + " peças e B em " + (b+10) + ". Proteger a reserva custa mais 5 horas."
          ],
          n,a,b
        };
      }
    },
    {
      estudo: "consumo", capitulo: "sacci", regra: "Procura e reposição",
      situacao: "A padaria entregou 70 pães e ficou sem estoque. Quem chegou depois não entrou na contagem. Quantos pães a assembleia deve encomendar para amanhã?",
      dica: "Altere o tempo com pão na loja. A quantidade entregue continua igual.",
      ajuda: "A chave indica a fração do dia em que ainda havia pão. A estimativa prolonga o ritmo observado até o fechamento. O desenho separa o que foi entregue da procura estimada depois da falta.",
      escala: 300,
      voto: "Como deve ser feita a próxima encomenda?",
      opcoesVoto: ["Repetir os 70 pães","Usar a procura estimada"],
      duvida: "É possível saber quantas pessoas ficaram sem pão?",
      calcular(caso, i) {
        const {fracao, valor: total} = caso;
        return {
          foco: 1,
          resumo: "Podem ter faltado " + (total-70) + " pães.",
          texto: "A estimativa supõe que o ritmo das retiradas se manteria até a loja fechar.",
          conta: "Havia pão durante " + (i ? "um quarto" : "metade") + " do dia. Para estimar o total, dividimos os 70 pães pela fração do tempo com estoque.",
          criterio: "Os 70 pães são uma observação. Os outros " + (total-70) + " são uma estimativa. Se as famílias preferem buscar pão cedo, a conta pode exagerar a procura do resto do dia.",
          limite: "O registro não distingue uma família que levaria vários pães de várias famílias que levariam um cada. Se o dia inteiro começa e termina sem pão, a divisão fica indefinida. É preciso colher pedidos ou fazer uma reposição de teste.",
          parecer: [
            "Se o ritmo de retiradas se repetir, o pão acabará no mesmo horário. Uma nova fila pode ficar invisível nos registros da padaria.",
            "Você encomenda " + total + " pães. A entrega cobre a procura calculada, com risco de sobra se a maior parte das pessoas só procura pão cedo."
          ],
          fracao,total
        };
      }
    },
    {
      estudo: "estabilidade", capitulo: "sacci", regra: "Ajuste da produção",
      situacao: "Depois de um choque, a produção de 69 bens precisa se ajustar. Mesmo quando as quantidades param de oscilar, uma troca de recursos ainda pode melhorar a cesta.",
      dica: "Mude a tolerância. Os 135 casos são os mesmos nos dois testes.",
      ajuda: "Cada quadrado do visor corresponde a um caso simulado. O teste combina pouca variação das quantidades com a distância até a melhor troca viável. A chave altera apenas esse segundo limite.",
      escala: 135,
      voto: "Que prioridade adotar na próxima revisão do plano?",
      opcoesVoto: ["Investigar as oscilações","Procurar trocas melhores"],
      duvida: "Há garantia de equilíbrio?",
      calcular(caso, i) {
        const {valor: passam, oscilam, trocam} = caso;
        return {
          foco: 0,
          resumo: passam + " de 135 casos passaram.",
          texto: oscilam + " ainda oscilavam. " + (trocam ? "Em outros " + trocam + ", a produção variava pouco e ainda havia ganho acima de 1%." : "Com o limite de 2%, os 23 casos que estavam perto da melhor troca passaram."),
          conta: "O teste usa 90 dias de histórico e procura com variação aleatória de 5%. A tolerância permite deixar de aproveitar até " + (i+1) + "% de ganho em relação à melhor combinação dos mesmos recursos.",
          criterio: "Subtraímos os casos que ainda mudam demais e os que mudam pouco, mas admitem uma troca acima do limite. A comparação mantém fixos os vales por unidade observados nos últimos 30 dias.",
          limite: "Aumentar a tolerância muda o critério de aprovação. As trajetórias continuam iguais. Os testes não demonstram convergência universal nem comparam a frequência de equilíbrio em planos e mercados. Para isso, seria preciso expor os dois a choques equivalentes.",
          parecer: [
            "Sua prioridade cobre os mesmos " + oscilam + " casos nas duas tolerâncias. Vale examinar os atrasos e a velocidade de resposta da produção.",
            trocam ? "Há " + trocam + " casos que passam no teste de pouca oscilação, mas ainda admitem ganhos acima de 1%." : "Nenhum caso com pouca oscilação apresenta ganho superior a 2%. Com o limite de 1%, 23 mereceriam revisão."
          ],
          passam,oscilam,trocam
        };
      }
    },
    {
      estudo: "distribuicao", capitulo: "distribuicao", regra: "Consumo e vales",
      situacao: "Parte do trabalho financia serviços coletivos, investimentos e uma renda básica para todos. A proposta reserva até metade do total. Quanto seria preciso reservar de fato?",
      dica: "Escolha a renda básica como fração da renda mediana após a dedução.",
      ajuda: "A mediana divide os trabalhadores ao meio por renda. Aqui, a base de comparação é o que sobra depois da dedução. A agulha mostra quanto do trabalho total precisa ser reservado.",
      escala: 100,
      voto: "Mantidas as condições do cenário de 2015, qual compromisso rever?",
      opcoesVoto: ["Manter o teto de 50%","Manter a renda proposta"],
      duvida: "A dedução é o quanto cada trabalhador perde?",
      calcular(caso, i) {
        const {taxa, valor: deducao} = caso;
        const diferenca = deducao - 50;
        return {
          foco: 1,
          resumo: "Faltam " + nBR(diferenca,1) + " pontos percentuais.",
          texto: "O benefício de " + taxa + "% da mediana líquida e os usos coletivos exigem reservar " + porcento(deducao,1) + " do total.",
          conta: "Na referência de 2015, os usos coletivos antes da renda básica já consomem 40,6% do trabalho. Com a renda de " + taxa + "% da mediana líquida, a parcela total supera a metade prevista.",
          criterio: "A dedução também reduz a renda usada como base. Por isso, somar diretamente " + taxa + "% aos 40,6% de usos comuns daria uma resposta errada. A conta leva em consideração o número de residentes e de pessoas ocupadas.",
          limite: "A renda básica volta a todos, inclusive a quem trabalha. Assim, a dedução bruta e a perda líquida são diferentes. O resultado depende da estrutura produtiva, da reposição de máquinas e do nível de ocupação adotados no ensaio.",
          parecer: [
            "Restam 9,4 pontos percentuais depois dos demais usos coletivos. É preciso rever o benefício, o gasto comum ou as condições de produção.",
            "Seria preciso autorizar uma dedução de " + porcento(deducao,1) + ". A votação teria de esclarecer quais efeitos essa mudança teria para cada grupo."
          ],
          taxa,deducao
        };
      }
    },
    {
      estudo: "iniciativa", capitulo: "investimentos", regra: "Previsões e responsabilidade",
      situacao: "Imagine que o autor da ferrovia tenha interesse na aprovação da obra e exagere a previsão de carga. A assembleia pode consultar duas outras equipes. E se elas repetirem o erro?",
      dica: "Troque a origem das previsões e compare o trabalho adicional.",
      ajuda: "As leituras mostram o trabalho extra por caso, em relação a quem conhece a probabilidade de carga alta e também precisa aguardar a sondagem. O ponteiro mede a redução desse custo.",
      escala: 25,
      voto: "Que previsão a assembleia deve usar para decidir sobre a obra?",
      opcoesVoto: ["Aceitar a do proponente","Consultar duas equipes"],
      duvida: "Duas avaliações bastam para conferir uma previsão?",
      calcular(caso, i) {
        const autor = dados.previsoes.sponsor;
        const {extra, valor: ganho} = caso;
        return {
          foco: 1,
          resumo: "A diferença é de " + nBR(ganho) + " horas por caso.",
          texto: i ? "O erro se repete nas duas equipes. Boa parte do trabalho adicional permanece." : "Com fontes independentes, a previsão exagerada do proponente pesa menos na decisão.",
          conta: "Medimos o trabalho a mais em relação a uma referência que conhece a probabilidade verdadeira de carga alta, mas também precisa aguardar a sondagem. As regras enfrentam as mesmas cargas.",
          criterio: "O ganho é a diferença entre aceitar só a estimativa do autor e usar as duas avaliações. Se a revisão exigir mais de " + horas(ganho) + " por caso, ela consome toda a economia calculada.",
          limite: "Duas assinaturas podem repetir o erro da mesma fonte. O experimento supõe os comportamentos e não mede a frequência real de exageros nem o custo de fiscalizar. Publicar a origem dos dados permite que outros participantes questionem a estimativa.",
          parecer: [
            "No ensaio, o plano gasta " + horas(autor) + " adicionais por caso. Vale registrar o que o proponente sabia no momento da decisão.",
            "O trabalho adicional cai para " + horas(extra) + " por caso antes de contar o custo da revisão. " + (i ? "As duas equipes mantêm o mesmo viés." : "Aqui as duas equipes avaliam de forma independente.")
          ],
          autor,extra
        };
      }
    },
    {
      estudo: "escala", capitulo: "planejamento", regra: "Cálculo dos insumos",
      situacao: "Para produzir pão, a padaria usa farinha. O moinho usa trigo e energia. A mesa soma o trabalho de toda a cadeia e calcula quanto cada setor precisa entregar aos demais.",
      dica: "Multiplique por dez o número de setores e compare os dois tempos.",
      ajuda: "Os dois tempos foram medidos separadamente em uma matriz sintética. A agulha acompanha o segundo cálculo, que determina a produção bruta necessária para atender à demanda final.",
      escala: 6,
      voto: "Depois desse teste de velocidade, qual verificação priorizar?",
      opcoesVoto: ["Ampliar a rede simulada","Conferir dados das oficinas"],
      duvida: "Isso mede o tempo de planejar uma economia?",
      calcular(caso, i) {
        const {setores} = caso;
        return {
          foco: 1,
          resumo: "A produção bruta levou " + caso.visor + " s.",
          texto: "O primeiro cálculo soma o trabalho direto e indireto. O segundo estima a produção necessária.",
          conta: "A placa de vídeo recebeu uma rede sintética de " + nBR(setores,0) + " setores. A medição inclui a preparação dos dados e a transferência para a placa. A escala da agulha está em segundos.",
          criterio: "Cada operação foi medida separadamente. Para calcular o trabalho incorporado, o ensaio usou salários como aproximação das horas e uma taxa fixa para importações.",
          limite: "As medições cobrem duas operações numéricas. É preciso ainda reunir e conferir informações, decidir prioridades, comparar técnicas e lidar com restrições de recursos. A velocidade dessas etapas em escala nacional está em aberto.",
          parecer: [
            "Um teste maior ajuda a medir os limites de memória e tempo. Ele ainda deixa em aberto a qualidade dos dados informados pelas oficinas.",
            "Conferir receitas, capacidade e prazos testa se o resultado pode ser usado na produção. O próximo passo é medir o tempo necessário para essa coleta."
          ],
          setores
        };
      }
    }
  ];

  // Cada desenho lateral explica uma grandeza diferente da leitura do ponteiro.
  // Só se usam dados internos da simulação e texto fixo nas figuras.
  function faixa(fracao, legenda) {
    return `<div class="faixa" role="img" aria-label="${legenda}"><i style="width:${100*fracao}%"></i></div>`;
  }
  function linhas(titulo, lista, maximo) {
    return `<figcaption>${titulo}</figcaption><div class="barras">${
      lista.map(([chave,valor,rotulo,ativo]) =>
        `<div class="barra${ativo ? ' atual':''}"><span>${chave}</span><i aria-hidden="true"><b style="width:${100*valor/maximo}%"></b></i><strong>${rotulo}</strong></div>`
      ).join("")
    }</div>`;
  }
  const esquemas = [
    (r) => {
      const p = porcento(100*r.prob), q = porcento(100*(1-r.prob));
      return `<div class="tempo">
          <div><b>1º ano</b><span>Base · 90 h</span></div>
          <div><b>2º ano</b><span>Decisão</span></div>
          <div><b>3º ao 6º ano</b><span>Carga real</span></div>
        </div>
        <div class="chances">
          <div class="legenda"><span>8 lotes/ano</span><span>100 lotes/ano</span></div>
          ${faixa(1-r.prob, q+' de chance de oito lotes e '+p+' de cem lotes por ano')}
          <div class="legenda valores"><b>${q}</b><b>${p}</b></div>
        </div>`;
    },
    (r) => `<figcaption>Para fazer uma peça</figcaption>
      <div class="receitas">
        <div><b>Técnica A</b><span><i></i><i></i>2 un.</span><strong>9 h</strong></div>
        <div><b>Técnica B</b><span><i></i>1 un.</span><strong>9,5 h</strong></div>
      </div>
      ${faixa(2*r.a/r.n,'Uso das '+r.n+' unidades de minério')}
      <div class="legenda"><span>A usa ${r.a*2} un.</span><span>B usa ${r.b} un.</span></div>`,
    (r) => `<figcaption>Da abertura ao fechamento</figcaption>
      <div class="fatias">${Array.from({length:4},(_,i)=>
        `<div class="${i < r.fracao*4 ? 'cheio':''}">${i < r.fracao*4 ? 'Com pão':'Sem pão'}</div>`
      ).join('')}</div>
      <div class="legenda"><span>Início do dia</span><span>Fim do dia</span></div>
      <p class="extra">${porcento(r.fracao*100,0)} do dia observado. Restam ${r.total-70} pães de procura estimada.</p>`,
    (r) => `<figcaption>Como se dividem os 135 testes</figcaption>
      <div class="amostra" aria-hidden="true"><i style="width:${100*r.passam/135}%"></i><i style="width:${100*r.oscilam/135}%"></i><i style="width:${100*r.trocam/135}%"></i></div>
      <div class="serie"><span>Passaram nos dois critérios</span><b>${r.passam}</b></div>
      <div class="serie"><span>Ainda oscilavam</span><b>${r.oscilam}</b></div>
      <div class="serie"><span>Havia troca melhor que ${r.indice+1}%</span><b>${r.trocam}</b></div>`,
    (r) => `<figcaption>Para cada 100 horas de trabalho</figcaption>
      <div class="reserva"><div class="teto">Teto de 50 h</div>
      <div class="amostra"><i style="width:40.6%"></i><i style="width:${r.deducao-40.6}%"></i><i style="width:${100-r.deducao}%"></i></div></div>
      <div class="serie"><span>Demais usos coletivos</span><b>40,6 h</b></div>
      <div class="serie"><span>Renda básica</span><b>${nBR(r.deducao-40.6,1)} h</b></div>
      <div class="serie"><span>Sobra após a dedução</span><b>${nBR(100-r.deducao,1)} h</b></div>`,
    (r) => linhas("Trabalho adicional por caso",[
      ["Só o autor",r.autor,horas(r.autor),false],
      ["Mesmo viés",dados.previsoes.joint_bias,horas(dados.previsoes.joint_bias),r.indice===1],
      ["Independentes",dados.previsoes.independent,horas(dados.previsoes.independent),r.indice===0],
      ["Três equipes¹",dados.previsoes.honest,horas(dados.previsoes.honest),false]
    ],r.autor) + '<p class="nota-eixo">¹ Sem exagero imposto pelo experimento.</p>',
    (r) => linhas("Tempo para calcular a produção bruta",dados.gpu.map(([n,,x],k) =>
      [["10 mil","100 mil","1 milhão","10 milhões"][k],x,nBR(x/1000,k===3?2:3)+" s",n===r.setores]
    ),dados.gpu.at(-1)[2])
  ];

  // Segunda leitura no visor. As sequências de peças e casos preservam a contagem.
  const repetir = (n,desenhar) => Array.from({length:n},(_,i)=>desenhar(i)).join("");
  const luz = "var(--luz)", planta = "var(--planta)";
  function malha(colunas,linhas,desenhar) {
    const passo = Math.min(333/colunas,207/linhas);
    const x = 186 - (colunas-1)*passo/2, y = 119-(linhas-1)*passo/2;
    return repetir(linhas*colunas,k=>`<g transform="translate(${x+passo*(k%colunas)} ${y+passo*Math.floor(k/colunas)})">${desenhar(k)}</g>`);
  }
  const desenhos = [
    null,
    r => malha(16,5,k =>
      k<r.a ? `<path fill="${luz}" stroke="none" fill-rule="evenodd" d="M-8 0-4-7H4L8 0 4 7H-4ZM-3 0a3 3 0 1 0 6 0 3 3 0 1 0-6 0"/>` :
      `<path stroke-width="1.85" d="M-8 0-4-7H4L8 0 4 7H-4Z"/><circle r="2.4" fill="currentColor" stroke="none"/>`),
    r => {
      const cesta = `<path d="M3 51H148L129 96H22ZM18 57h115m-93 8 5 24m17-24 3 24m20-24-3 24m22-24-5 24m-96-38-2-9h146v9"/>
        <path d="M14 41C-9 18 57-4 66 11M31 40C11 17 99-20 100 17M65 40C51 6 151-2 126 40M92 26l6 7m7-12 7 7M56 23l6 7m5-12 6 6M25 24l4 4"/>`;
      return repetir(4,k => `<g transform="translate(${16+180*(k%2)} ${(r.total===140?71:18)+108*Math.floor(k/2)})" ${k===0?'stroke="'+luz+'" stroke-width="3"':k<r.total/70?'stroke-dasharray="6 5"':'visibility="hidden"'}>${cesta}</g>`);
    },
    r => malha(15,9,k =>
      k<r.passam ? `<rect x="-7.3" y="-7.3" width="14.6" height="14.6" fill="${luz}" stroke="none"/>` :
      k<r.passam+r.oscilam ? '<path stroke-width="3" d="M-6-6 6 6m0-12L-6 6"/>' : '<rect x="-7" y="-7" width="14" height="14"/>'),
    r => `<g transform="translate(182 120)">
       <circle r="104" stroke="${planta}" stroke-dasharray="2 9" stroke-width="4"/>
       <circle r="80" stroke="${planta}" stroke-width="25"/>
       <circle r="80" transform="rotate(-90)" stroke="${luz}" pathLength="100" stroke-dasharray="${r.deducao} 100" stroke-width="25" stroke-linecap="butt"/>
       <path d="M0 55v58M-8 104l8-11 8 11" stroke-width="4"/>
       <g transform="translate(-37 -32)">
         <path d="M37 0v68m-21 0h42M-1 12h76M3 13-12 46h30Zm68 0L56 46h30ZM-12 46q16 23 30 0M56 46q16 23 30 0" stroke-width="3"/>
         <circle cx="37" cy="12" r="6" fill="var(--tela)"/>
       </g>
     </g>`,
    r => {
      const grupo = `<circle r="16" cy="-10"/><path d="M-35 35v-6Q0-8 35 29v6zM-35-7a12 12 0 0 0 0 23m70-23a12 12 0 0 1 0 23M-32 15q-23 4-23 19h13m74-19q23 4 23 19h-13"/>`;
      const fonte = `<path d="M-19-27h28l11 11v43h-39zM8-26v12h11M-10-4h20m-20 10h20m-20 10h13"/>`;
      return `<g transform="translate(208 49)">${grupo}</g><g transform="translate(208 186)">${grupo}</g>
        <g stroke="${luz}">${r.indice ?
         `<g transform="translate(54 119)">${fonte}</g><path d="M81 119h24V49h40M105 119v67h40"/>` :
         `<g transform="translate(54 49)">${fonte}</g><g transform="translate(54 186)">${fonte}</g><path d="M81 49h64M81 186h64"/>`}
         <path d="m136 41 9 8-9 8m0 121 9 8-9 8M275 51h33v135h-33m33-67h46"/><circle cx="355" cy="119" r="7" fill="${luz}"/></g>`;
    },
    () => `<g stroke-width="2.7">
        <path d="M47 175v-70l-9-24 9-18 9 18-9 24M46 152q-22-4-26-30 25 6 26 30m2 0q22-4 26-30-25 6-26 30m-2-27q-22-4-26-30 25 6 26 30m2 0q22-4 26-30-25 6-26 30"/>
        <path d="M137 175v-65l22 15v-15l22 15v-15l22 15v-59h16l4 109zm13-36h17v16h-17zm30 0h17v16h-17zm20-64h21m-20 10h21"/>
        <path d="M291 157q-29-21-1-50c23-21 65-20 79 10q8 24-9 40zm-6-8h80m-63-44q12 5 16 21m0-26q13 5 16 21m2-20q10 5 15 19"/>
        <path d="M12 185h359m-356 8h356" stroke="${planta}" stroke-dasharray="5 8"/>
        <path d="M82 133h42m-11-10 11 10-11 10m119-10h36m-11-10 11 10-11 10" stroke="${luz}" stroke-width="4"/>
      </g>`
  ];

  const legendas = [
    "A agulha mostra a diferença de trabalho entre os dois planos de seis anos.",
    "Cada símbolo é uma peça. As formas cheias usam A e as vazadas usam B.",
    "Cada cesta representa 70 pães. O traço pontilhado indica uma estimativa.",
    "Cada sinal é um teste. A cruz indica oscilação e o quadrado vazio indica uma troca melhor.",
    "A marca na base do círculo indica o teto de 50%. A faixa clara mostra a dedução.",
    "As linhas ligam as equipes às suas fontes de informação.",
    "O trigo passa pelo moinho antes de chegar à padaria na forma de farinha."
  ];
  const todos = s => [...document.querySelectorAll(s)];
  const um = s => document.querySelector(s);
  const teclas = todos(".teclas button"), chaves = todos(".chaves button"), votos = todos(".voto");
  const estado = modos.map(() => ({chave:0, votos:[null,null]}));
  const resultados = modos.map((modo, k) => dados.mesa[k].casos.map((caso, indice) => ({
    ...caso, ...modo.calcular(caso, indice), indice
  })));
  let pauta = 0;
  function escolher(botoes,indice) {
    botoes.forEach((b,k) => b.setAttribute("aria-pressed",String(k===indice)));
  }
  function texto(id,t) {porId(id).textContent = t;}
  function conferirVoto() {
    const dadosPauta = estado[pauta];
    const voto = dadosPauta.votos[dadosPauta.chave];
    escolher(votos,voto);
    texto("retorno",voto===null ? "" : resultados[pauta][dadosPauta.chave].parecer[voto]);
    porId("limpar").hidden = voto===null;
  }
  function exibir() {
    const chave = estado[pauta].chave;
    const modo = modos[pauta], pautaAtual = dados.mesa[pauta], r = resultados[pauta][chave];
    texto("ordem", "Pauta " + String(pauta+1).padStart(2,"0") + " / 07");
    texto("tema",pautaAtual.tema);
    const ensaio = porId("ver-ensaio");
    ensaio.setAttribute("href", "experimentos.html" + ensaio.search + "#" + modo.estudo);
    const regra = porId("ver-regra");
    regra.setAttribute("href", modo.capitulo + ".html" + regra.search);
    texto("ler-regra", "No guia · " + modo.regra);
    texto("situacao",modo.situacao);
    texto("experimente",modo.dica);
    texto("ajuda-atual",modo.ajuda);
    texto("legenda-medidor",legendas[pauta]);
    texto("questao",pautaAtual.titulo);
    texto("comando",pautaAtual.comando);
    texto("que-mede",pautaAtual.unidade);
    texto("leitura",r.visor);
    texto("resposta",r.resumo);
    texto("comentario",r.texto);
    const outro = resultados[pauta][1-chave];
    // A reserva mantém as chaves no mesmo lugar durante a comparação.
    um(".saida").dataset.comentario = outro.texto;
    um(".saida").dataset.resposta = outro.resumo;
    texto("pergunta-voto",pauta===0 ? "Com a previsão de " + r.opcao.toLowerCase() + ", o que fazer com a linha?" : modo.voto);
    texto("conta",r.conta);
    texto("formula",r.formula);
    texto("criterio",r.criterio);
    texto("duvida",modo.duvida);
    texto("limite",r.limite);
    texto("fonte-atual",pautaAtual.origem);
    chaves.forEach((b,i)=>b.textContent=pautaAtual.casos[i].opcao);
    votos.forEach((b,i)=>b.querySelector("span").textContent=modo.opcoesVoto[i]);
    porId("esquema").innerHTML = esquemas[pauta](r);
    um(".locomotiva").toggleAttribute("hidden",pauta!==0);
    const desenho = um(".esquema-tela");
    desenho.toggleAttribute("hidden",pauta===0);
    desenho.innerHTML = pauta ? desenhos[pauta](r) : "";
    porId("ponteiro").style.transform="rotate("+(-70+140*r.valor/modo.escala)+"deg)";
    todos("#marcas text").forEach((el,k)=>{
      const v = modo.escala*k/5;
      el.textContent = nBR(v,Number.isInteger(v)?0:1);
    });
    todos(".dado").forEach((d,k)=>{
      d.classList.toggle("ativo",k===r.foco);
      d.querySelector("span").textContent = r.pares[k][0];
      d.querySelector("b").textContent = r.pares[k][1];
    });
    todos(".via").forEach((p,k)=>p.classList.toggle("ativo",k===r.foco));
    todos(".trilho circle").forEach((p,k)=>p.classList.toggle("ativo",!k||k===r.foco+1));
    escolher(chaves,chave);
    escolher(teclas,pauta);
    conferirVoto();
  }
  teclas.forEach((b,k)=>b.addEventListener("click",()=>{
    if (pauta!==k) porId("ressalva").open=false;
    pauta=k;
    try { history.replaceState(null, "", "#" + b.id); } catch { /* navegação local */ }
    exibir();
    if (matchMedia("(max-width: 1000px)").matches) {
      porId("pauta").scrollIntoView({block:"start"});
    } else if (porId("mesa").getBoundingClientRect().top < 0) {
      porId("mesa").scrollIntoView({block:"start"});
    }
  }));
  chaves.forEach((b,k)=>b.addEventListener("click",()=>{
    estado[pauta].chave=k;
    exibir();
  }));
  votos.forEach((b,k)=>b.addEventListener("click",()=>{
    const atual=estado[pauta];
    atual.votos[atual.chave]=k;
    conferirVoto();
  }));
  porId("limpar").addEventListener("click",()=>{
    const atual=estado[pauta];
    atual.votos[atual.chave]=null;
    conferirVoto();
    votos[0].focus({preventScroll:true});
  });
  porId("ajuda").addEventListener("click",()=>porId("guia").showModal());
  function abrirPauta() {
    const ancora = location.hash.slice(1);
    const indice = teclas.findIndex(t => t.id === ancora);
    if (indice >= 0) {
      if (pauta !== indice) porId("ressalva").open = false;
      pauta = indice;
      exibir();
      requestAnimationFrame(() => porId(matchMedia("(max-width: 1000px)").matches ?
        "pauta" : "mesa").scrollIntoView({block: "start"}));
    } else if (["achados", "aberto"].includes(ancora) || modos.some(m => m.estudo === ancora)) {
      // Os endereços anteriores do caderno continuam funcionando.
      location.replace("experimentos.html" + location.search + location.hash);
    } else {
      exibir();
    }
  }
  window.addEventListener("hashchange", abrirPauta);
  abrirPauta();
})();
