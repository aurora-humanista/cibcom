/* A Central compara três versões do mesmo ano, sem alterar o ano de origem. */
"use strict";
const Imprevistos = (h => {
  const n = x => x.toLocaleString("pt-BR", { maximumFractionDigits: 2 });
  const kg = gramas => n(gramas / 1000) + " kg";
  const casos = {
    farinha: { titulo: "Falha no moinho", metrica: "Pães por dia", ler: d => d.total,
      ator: "Conselho de abastecimento", conservar: "Poupar a reserva", agir: "Usar a reserva",
      marco: h.inicioEvento + h.duracaoFalha },
    energia: { titulo: "Queda na oferta de energia", metrica: "Fila da lavanderia", ler: d => d.fila,
      ator: "Equipe da rede elétrica", conservar: "Manter o prazo", agir: "Aceitar plantão",
      marco: h.inicioEvento + h.diasPlantao },
    procura: { titulo: "Mais pedidos na Vila Sul", metrica: "Pães em falta no Sul por dia", ler: d => d.pedidosSul - d.sul,
      ator: "Votação municipal", conservar: "Manter a divisão", agir: "Transferir avulsos",
      marco: h.inicioEvento + h.votacao },
  };

  const nome = e => casos[e]?.titulo || "Sem imprevisto";
  function decisao(e) {
    const caso = casos[e.evento];
    if (!caso) return "";
    return !e.resposta ? "Em decisão" : e.resposta === "agir" ? caso.agir : caso.conservar;
  }

  function historico(a) {
    const { evento, resposta, sorteado } = a.escolha;
    if (!casos[evento]) return "";
    const r = a.balanco;
    const prefixo = `Dia ${h.inicioEvento} · ${nome(evento)}${sorteado ? " (sorteio)" : ""}. ${decisao(a.escolha)}. `;
    const texto = evento === "farinha" ?
      `Reserva de farinha de ${kg(a.estoque)} para ${kg(r.estoqueFinal)}.` :
      evento === "energia" ? `${n(r.horasReparo)} h de plantão. A restrição durou ${r.horasReparo ? h.diasPlantao : h.duracaoFalha} dias.` :
        `Mais ${h.novosPedidos} pedidos diários no Sul. ${n(r.realocado)} pães transferidos do Norte.`;
    return prefixo + (resposta ? texto : "A projeção considera a situação sem resposta.");
  }

  function passagem(d) {
    if (d.evento === "farinha") return ` Restam ${kg(d.estoque)} de farinha na reserva.`;
    if (d.evento === "energia") return d.horasReparo ?
      ` A rede voltou após ${h.diasPlantao} dias, com ${d.horasReparo} h de plantão.` :
      ` A restrição de energia terminou após ${h.duracaoFalha} dias.`;
    if (d.evento === "procura") return ` O Sul confirmou ${d.novosSul} pedidos diários a mais.` +
      (d.realocado ? ` A redistribuição de avulsos valeu só no ano ${d.ano}.` : " A divisão anterior foi mantida.");
    return "";
  }

  function efeitoNaLavanderia(sem, com, usarReserva) {
    const pecas = usarReserva ? com.pecas - sem.pecas : sem.pecas - com.pecas;
    if (!pecas) return "";
    const fila = Math.abs(sem.fila - com.fila);
    const outra = usarReserva ? "poupar" : "usar";
    return ` Em relação à opção de ${outra} a reserva, a lavanderia entrega ${n(Math.abs(pecas))} peças a ${pecas > 0 ? "mais" : "menos"}` +
      ` e termina o ano com ${n(fila)} ${fila === 1 ? "pedido" : "pedidos"} a ${pecas > 0 ? "menos" : "mais"} na fila.`;
  }

  function explicar(a, sim) {
    const { evento } = a.escolha;
    const [base, sem, com] = sim.map(x => x.balanco);
    const viavel = h.podeAgir(a, sim);
    const ate = h.inicioEvento + h.duracaoFalha - 1;
    const falta = sem.semPao - com.semPao;
    const impacto = sem.semPao - base.semPao;
    const fila = sem.fila - com.fila;
    const pecas = com.pecas - sem.pecas;
    if (evento === "farinha") {
      return {
        relato: `Do dia ${h.inicioEvento} ao ${ate}, o moinho só entrega 90 kg por dia, suficientes para 1.500 pães. As cestas vêm primeiro.`,
        mandato: viavel ?
          `O plano autoriza usar até ${kg(a.estoque)} da reserva. O SACCI retira só o que falta para a ordem do dia. Cada pão exige 60 g.` :
          a.estoque ? "A ordem já cabe na oferta reduzida. A reserva permanece disponível." :
            "O município esgotou a reserva nos anos anteriores. A produção fica limitada à oferta do moinho.",
        efeito: `Sem a reserva, a falha custa ${n(impacto)} pães. ` + (viavel ?
          `Usar ${kg(a.estoque - com.estoqueFinal)} recupera ${n(falta)}. O saldo cai para ${kg(com.estoqueFinal)}.` :
          "As duas colunas coincidem."),
        nota: (pecas ? "Com menos fornadas, sobra energia para lavar mais roupa no mesmo turno. " : "") +
          "O saldo da reserva passa ao próximo ano. O exemplo não prevê reposição durante os seis anos.",
        linhas: [["Pães feitos", r => n(r.soma)], ["Pães em falta", r => n(r.semPao)],
          ["Peças lavadas", r => n(r.pecas)], ["Fila final", r => n(r.fila)],
          ["Farinha usada da reserva", r => kg(a.estoque - r.estoqueFinal)], ["Reserva final", r => kg(r.estoqueFinal)]],
      };
    }
    if (evento === "energia") {
      const ganho = [falta && `${n(falta)} pães`, pecas && `${n(pecas)} peças de roupa`].filter(Boolean).join(" e ");
      const espera = fila ? ` A fila final passa de ${n(sem.fila)} para ${n(com.fila)} pedidos.` :
        sem.filaDias > com.filaDias ? " O plantão diminui a espera, embora a fila final seja a mesma." : "";
      return {
        relato: `No dia ${h.inicioEvento}, a oferta de energia cai de ${a.rede} para ${a.rede - 8} kWh por dia. O conserto normal leva ${h.duracaoFalha} dias. As cestas e os oito lotes do abrigo estão protegidos.`,
        mandato: `O CDT propõe ${h.diasPlantao} dias de plantão com ${h.horasPlantao} horas adicionais de trabalho da equipe por dia. Com o aceite, a rede volta ao normal no dia ${casos.energia.marco}, em vez do dia ${ate + 1}.`,
        efeito: (ganho ? `As ${com.horasReparo} h de plantão permitem entregar mais ${ganho}.` :
          `Com estas instalações, o plantão de ${com.horasReparo} h não aumenta as entregas do ano.`) + espera,
        nota: "A fila passa à minuta seguinte. As horas de plantão são adicionais às de produção e às de obra.",
        linhas: [["Pães feitos", r => n(r.soma)], ["Peças lavadas", r => n(r.pecas)],
          ["Fila final", r => n(r.fila)], ["Plantão da rede", r => n(r.horasReparo) + " h"]],
      };
    }
    return {
      relato: `No dia ${h.inicioEvento}, a Vila Sul confirma mais ${h.novosPedidos} pedidos de pão por dia. O pedido diário do município passa de ${n(a.pedido)} a ${n(a.pedido + h.novosPedidos)}. A meta votada continua em ${n(a.meta)}.`,
      mandato: viavel ?
        `O CDT propõe transferir até ${h.novosPedidos} avulsos do Norte para o Sul por dia, a partir do dia ${casos.procura.marco}. Há 249 votos de cada lado e uma abstenção. Seu voto decide.` :
        "Faltam avulsos disponíveis no Norte ou espaço no forno do Sul. A divisão atual protege as cestas dos dois bairros.",
      efeito: viavel ? `O Sul receberia mais ${n(com.realocado)} pães e o Norte perderia a mesma quantidade. Continuariam faltando ${n(sem.semPao)} pães no município.` :
        `A mudança na demanda acrescenta ${n(sem.pedidosPao - base.pedidosPao)} pedidos no ano. A redistribuição é inviável.`,
      nota: viavel ? `A consulta dura ${h.votacao} dias. Os novos pedidos permanecem na próxima minuta, qualquer que seja o voto. A transferência vale só neste ano.` :
        "Sem margem para transferir avulsos, a divisão se mantém. A próxima minuta inclui os novos pedidos.",
      linhas: [["Pães pedidos", r => n(r.pedidosPao)], ["Pães feitos", r => n(r.soma)],
        ["Faltam no Norte", r => n(r.faltaNorte)], ["Faltam no Sul", r => n(r.faltaSul)]],
    };
  }

  function resultado(a, sim, efeito, viavel) {
    const { evento, resposta } = a.escolha;
    const [base, sem, com] = sim.map(x => x.balanco);
    if (!resposta) return `Resposta pendente. ${efeito}` +
      (evento === "farinha" ? efeitoNaLavanderia(sem, com, true) : "");
    const aceitou = resposta === "agir";
    if (!viavel) return "Limite confirmado. " + efeito;
    if (evento === "farinha") {
      const saldo = aceitou ?
        `O conselho liberou ${kg(a.estoque - com.estoqueFinal)} e recuperou ${n(com.soma - sem.soma)} pães. Restam ${kg(com.estoqueFinal)} na reserva.` :
        `O conselho preservou os ${kg(a.estoque)} da reserva. A produção caiu ${n(base.soma - sem.soma)} pães em relação ao ano sem falha.`;
      return saldo + efeitoNaLavanderia(sem, com, aceitou);
    }
    if (evento === "energia") return aceitou ? "Plantão aceito. " + efeito :
      `A equipe manteve o prazo de ${h.duracaoFalha} dias. ` + (sem.fila === com.fila ? efeito :
        `A fila termina com ${n(sem.fila)} pedidos. Com o plantão, seriam ${n(com.fila)}.${sem.semPao > com.semPao ? " O plantão também recuperaria " + n(sem.semPao - com.semPao) + " pães." : ""}`);
    return aceitou ?
      `Transferência aprovada por 250 a 249. O Sul recebe mais ${n(com.realocado)} pães e o Norte perde a mesma quantidade. Continuam faltando ${n(com.semPao)} no município.` :
      `Transferência rejeitada por 250 a 249. Faltam ${n(sem.faltaSul)} pães no Sul. A proposta atenderia ${n(com.realocado)} desses pedidos com avulsos do Norte.`;
  }

  // O voto anual pode deslocar a perda da lavanderia para as padarias.
  // Se a capacidade ociosa absorve a queda, mostre a própria oferta de energia.
  function indicador(tipo, sim) {
    if (tipo !== casos.energia) return tipo;
    const mudou = campo => sim[0].serie.some((d, i) => d[campo] !== sim[1].serie[i][campo]);
    if (mudou("fila")) return tipo;
    if (mudou("total")) return casos.farinha;
    return { metrica: "Energia disponível em kWh por dia", ler: d => d.rede };
  }

  function montar(raiz) {
    const um = s => raiz.querySelector(s);
    const todos = s => [...raiz.querySelectorAll(s)];
    const escrever = (id, texto) => { um("#" + id).textContent = texto; };
    const regua = um("#dia-evento");
    const svg = um("#linhas-evento");
    const grupo = svg.querySelector("g");
    let simulacoes, tipo, escala, chave, foco;
    function desenhar() {
      if (!simulacoes || !svg.clientWidth) return;
      const largura = svg.clientWidth;
      const alto = largura < 430 ? 154 : 182;
      const esq = largura < 430 ? 46 : 59;
      const dir = largura - 18;
      const baixo = alto - 27;
      const valores = simulacoes.map(x => x.serie.map(escala.ler));
      const max = Math.max(...valores.flat());
      const min = Math.min(...valores.flat());
      const inicio = Math.max(0, min - (min === max ? 1 : 0));
      const fim = Math.max(max, inicio + 2);
      const x = dia => esq + (dir - esq) * (dia - 1) / (h.dias - 1);
      const y = v => baixo - (baixo - 18) * (v - inicio) / (fim - inicio);
      grupo.replaceChildren();
      svg.setAttribute("viewBox", `0 0 ${largura} ${alto}`);
      function item(tag, classe, attrs, texto) {
        const el = document.createElementNS(svg.namespaceURI, tag);
        el.setAttribute("class", classe);
        for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
        if (texto !== undefined) el.textContent = texto;
        grupo.append(el);
        return el;
      }
      const ate = tipo === casos.procura ? h.dias : h.inicioEvento + h.duracaoFalha;
      item("rect", "janela-evento", { x: x(h.inicioEvento), y: 6, width: x(ate) - x(h.inicioEvento), height: baixo - 1 });
      for (const v of [inicio, Math.round((fim + inicio) / 2), fim]) {
        item("line", "guia-y", { x1: esq, x2: dir, y1: y(v), y2: y(v) });
        item("text", "unidade-y", { x: esq - 7, y: y(v) + 4, "text-anchor": "end" }, n(v));
      }
      for (const d of [1, 75, h.inicioEvento, 225, h.dias]) {
        item("text", "unidade-y", { x: x(d), y: alto - 5, "text-anchor": "middle" }, String(d));
      }
      for (const [j, s] of valores.entries()) {
        let linha = `M ${esq} ${y(s[0])}`;
        s.forEach((v, i) => {
          if (i && v !== s[i - 1]) linha += ` H ${x(i + 1)} V ${y(v)}`;
        });
        item("path", "caminho-" + j, { d: linha + " H " + dir });
      }
      foco = item("line", "marcador-dia", { y1: 5, y2: baixo + 5 });
      regua.style.paddingInline = `${esq - 8}px ${largura - dir - 8}px`;
      lerDia();
    }
    function lerDia() {
      if (!simulacoes || !foco) return;
      const dia = regua.valueAsNumber;
      const largura = svg.viewBox.baseVal.width;
      const margem = largura < 430 ? 46 : 59;
      const x = margem + (largura - 18 - margem) * (dia - 1) / (h.dias - 1);
      foco.setAttribute("x1", x);
      foco.setAttribute("x2", x);
      escrever("data-evento", `Dia ${dia}`);
      for (const b of todos("[data-dia]")) b.setAttribute("aria-pressed", String(Number(b.dataset.dia) === dia));
      const falas = todos(".leitura-evento dd").map((el, i) => {
        const valor = n(escala.ler(simulacoes[i].serie[dia - 1]));
        el.textContent = valor;
        return el.previousElementSibling.textContent + " " + valor;
      });
      const resumo = `Dia ${dia}. ${escala.metrica}. ${falas.join(". ")}.`;
      escrever("descricao-evento", resumo);
      regua.setAttribute("aria-valuetext", resumo);
    }
    for (const b of todos("[data-dia]")) b.addEventListener("click", () => {
      regua.value = b.dataset.dia;
      lerDia();
    });
    regua.addEventListener("input", lerDia);
    if ("ResizeObserver" in window) new ResizeObserver(desenhar).observe(svg);
    else window.addEventListener("resize", desenhar);

    function tabela(linhas, resposta) {
      const tbody = um(".contas-evento tbody");
      tbody.replaceChildren();
      for (const [titulo, valor] of linhas) {
        const tr = document.createElement("tr");
        const th = document.createElement("th");
        th.textContent = titulo;
        th.scope = "row";
        tr.append(th);
        for (const { caso, balanco } of simulacoes) {
          const td = document.createElement("td");
          td.textContent = valor(balanco);
          td.classList.toggle("eleita", caso === resposta);
          tr.append(td);
        }
        tbody.append(tr);
      }
    }

    return function mostrar(a, edita, encerrado, ajustePendente) {
      const { evento, resposta, sorteado } = a.escolha;
      tipo = casos[evento];
      const pode = edita && !ajustePendente;
      um("#escolher-evento").hidden = !edita;
      um("#limpar-evento").hidden = !tipo || !edita;
      um("#limpar-evento button").disabled = !edita;
      um("#resolver-dia").hidden = !edita || !ajustePendente;
      um("#mapa-ocorrencias").hidden = Boolean(tipo);
      um("#comparar-imprevisto").hidden = !tipo;
      um("#resposta-evento").hidden = !tipo;
      um('#resposta-evento [data-escolha="resposta"]').hidden = !edita;
      um("#resposta-evento").disabled = !pode;
      escrever("bloqueio-evento", edita ? (ajustePendente ? "A resposta depende da decisão do dia 2." :
        tipo ? "Mudar o ajuste do dia 2 reabre a decisão sobre o imprevisto." :
          "O sorteio dá a mesma chance aos três casos. Os valores são fictícios.") :
        encerrado ? "Ano encerrado. O registro está preservado." : "Disponível para edição ao concluir a etapa 18 deste ano.");
      for (const b of todos(".seletor-evento button:not(#sortear-evento)")) {
        b.setAttribute("aria-pressed", String(b.dataset.valor === evento));
      }
      if (!tipo) {
        simulacoes = chave = null;
        escrever("titulo-imprevisto", encerrado ? "Ano sem imprevisto" : "E se o ano mudar?");
        escrever("reserva-atual", `Reserva no início do ano · ${kg(a.estoque)} de farinha`);
        escrever("relato-evento", edita ?
          "Sorteie um caso ou escolha o que testar. Os primeiros 150 dias ficam iguais. Para seguir sem imprevisto, volte ao plano." :
          "O plano prevê 300 dias de operação. Este ano não tem imprevisto registrado no dia 151.");
        escrever("resultado-evento", "O SACCI calcula as alternativas. A equipe ou a população decide como responder. A meta votada permanece no balanço.");
        return;
      }
      const colunas = tipo === casos.farinha ? ["Sem falha", "Poupar", "Usar reserva"] :
        tipo === casos.energia ? ["Sem queda", "Sem plantão", "Com plantão"] :
          ["Sem alta", "Manter", "Transferir"];
      for (const [i, el] of todos(".leitura-evento dt").entries()) el.textContent = colunas[i];
      for (const [i, el] of todos(".contas-evento thead th:not(:first-child)").entries()) el.textContent = colunas[i];
      const nova = a.ano + evento;
      if (chave !== nova) regua.value = tipo === casos.farinha ? h.inicioEvento : tipo.marco;
      chave = nova;
      simulacoes = h.compararEvento(a);
      const notas = explicar(a, simulacoes);
      const viavel = h.podeAgir(a, simulacoes);
      const marco = um("#marco-evento");
      marco.dataset.dia = tipo.marco;
      marco.textContent = "Dia " + tipo.marco;
      escala = indicador(tipo, simulacoes);
      escrever("indicador-evento", escala.metrica);
      escrever("titulo-imprevisto", tipo.titulo);
      escrever("relato-evento", (sorteado ? "Caso sorteado. " : "") + notas.relato);
      um("#resposta-evento legend").textContent = tipo.ator;
      escrever("mandato-evento", !edita && tipo === casos.procura && viavel ?
        `A proposta destinava até ${h.novosPedidos} avulsos diários do Norte ao Sul a partir do dia ${tipo.marco}. A votação durou ${h.votacao} dias.` : notas.mandato);
      for (const b of todos('[data-escolha="resposta"] button')) {
        const agir = b.dataset.valor === "agir";
        b.disabled = !pode || (agir && !viavel);
        b.setAttribute("aria-pressed", String(b.dataset.valor === resposta));
        b.textContent = agir ? tipo.agir : viavel ? tipo.conservar : "Confirmar limite";
      }
      escrever("resultado-evento", resultado(a, simulacoes, notas.efeito, viavel));
      escrever("nota-evento", a.ano !== h.anos ? notas.nota :
        "No ano 6, os saldos e as horas entram no balanço final. A simulação termina nesse ano.");
      tabela(notas.linhas, resposta);
      desenhar();
      return viavel;
    };
  }

  return { montar, nome, decisao, passagem, historico };
})(Horizonte);
