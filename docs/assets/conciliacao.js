/* A mesa mostra os pedidos brutos, o ajuste de B e a comparação anterior à emenda. */
"use strict";
function criarMesaSetorial({ um, todos, dar, regua, n, paes, h, kwh, kg }) {
  const { abrigo, pecasPorLote, forno } = Percurso;
  const varal = um(".varal");
  const camisa = um("#lote-roupa").content.firstElementChild;
  const etiquetas = Array.from({ length: 12 }, () => {
    const pedido = document.createElement("i");
    pedido.append(camisa.cloneNode(true));
    varal.append(pedido);
    return pedido;
  });
  const pecas = x => `${n(x)} peças`;
  const familias = x => `${n(x)} ${x === 1 ? "pedido" : "pedidos"}`;
  const duplas = x => `${n(x)} ${x === 1 ? "par" : "pares"}`;
  const titulos = ["Os pedidos cabem juntos?", "Como repartir a energia?", "O que muda de A para B?"];
  const espera = x => x ? `${familias(x)} de roupa na fila` : "todos os pedidos de roupa atendidos";

  function quadro(s, d, oferta) {
    const bruto = s.mesa === 0;
    const l = oferta.roupa;
    const energiaPao = bruto ? d.necessario.energia : oferta.energia;
    const energiaRoupa = bruto ? abrigo + d.pedidosLavagem : l.ciclos;
    const soma = Math.round((energiaPao + energiaRoupa) * 1000) / 1000;
    const escala = Math.max(s.rede, soma);
    const diferenca = Math.round((soma - s.rede) * 1000) / 1000;
    dar("faseQuadro", bruto ? "Pedidos dos setores" : s.mesa === 1 ?
      (s.lavagem === "consulta" ? "Sem aprovação" : "Ajuste de B") : `Proposta ${s.minuta}`);
    dar("referenciaQuadro", bruto ? "Sem ajustes" : `Norte às ${oferta.horario}`);
    dar("paesMesa", paes(bruto ? d.pedido : oferta.total));
    dar("pecasMesa", pecas(bruto ? d.pedidoRoupa : l.pecas));
    dar("redeMesa", kwh(s.rede));
    dar("energiaForno", kwh(energiaPao));
    dar("energiaRoupa", kwh(energiaRoupa));
    const valores = [energiaPao, energiaRoupa, escala - soma];
    todos(".regua-setorial i").forEach((el, i) => el.style.width = 100 * valores[i] / escala + "%");
    const excesso = um(".regua-setorial em");
    excesso.hidden = diferenca <= 0;
    excesso.style.width = 100 * Math.max(0, diferenca) / escala + "%";
    dar("saldoRede", `${kwh(soma)} ${bruto ? "pedidos" : "em uso"} · ` +
      (diferenca > 0 ? `${kwh(diferenca)} acima do limite` :
        diferenca < 0 ? `${kwh(-diferenca)} livres` : "rede no limite"));

    dar("tituloPaes", bruto ? "Pães pedidos" : "Pães em falta");
    dar("bairrosMesa", `Norte ${n(bruto ? d.demanda : d.demanda - oferta.norte)} · Sul ${n(bruto ? d.demandaSul : d.demandaSul - oferta.sul)}`);
    dar("tituloRoupas", "Abrigo");
    dar("familiasMesa", bruto ? `${n(d.pedidosLavagem)} pedidos · ${pecas(d.pedidosLavagem * pecasPorLote)}` :
      `${l.familias} de ${n(d.pedidosLavagem)} atendidos`);
    const fila = bruto ? 0 : l.fila;
    const pares = bruto ? 0 : l.pares;
    etiquetas.forEach((pedido, i) => {
      pedido.hidden = i >= d.pedidosLavagem;
      pedido.classList.toggle("aguarda", i >= d.pedidosLavagem - fila);
      pedido.classList.toggle("primeiro-par", i < 2 * pares && i % 2 === 0);
      pedido.classList.toggle("segundo-par", i < 2 * pares && i % 2 === 1);
    });
    const amostra = d.pedidosLavagem > etiquetas.length ? "O desenho mostra os 12 primeiros pedidos. " : "";
    dar("legendaFila", amostra + (bruto ? "Cada camisa representa um pedido familiar de dez peças." :
      (fila ? `Em espera · ${familias(fila)}, ${pecas(fila * pecasPorLote)}.` : "Todos os pedidos serão atendidos.") +
      (pares ? ` Os traços indicam ${duplas(pares)}.` : "")));
  }

  function limitesDosFornos(d, entrega = forno) {
    const avisos = [];
    if (d.demanda > forno.norte && entrega.norte === forno.norte) {
      avisos.push(`O forno do Norte atende até ${n(forno.norte)} dos ${n(d.demanda)} pedidos diários.`);
    }
    if (d.demandaSul > forno.sul && entrega.sul === forno.sul) {
      avisos.push(`O forno do Sul atende até ${n(forno.sul)} dos ${n(d.demandaSul)} pedidos diários.`);
    }
    return avisos;
  }

  function pedidos(s, d) {
    dar("pedidoPadaria", `Para ${paes(d.pedido)}, as padarias pedem ${kg(d.necessario.farinha)} de farinha e ${kwh(d.necessario.energia)}.` +
      ` O moinho fornece ${kg(s.moinho)} por dia. A meta votada é de ${paes(s.meta ?? d.capacidade)}.`);
    dar("pedidoLavagem", (s.fila ? `${n(s.fila)} da fila + ${s.familias} novos. ` : "") + `Os ${abrigo} lotes do abrigo e os ${n(d.pedidosLavagem)} pedidos familiares somam ${pecas(d.pedidoRoupa)}. Lavá-los separadamente exige ${kwh(abrigo + d.pedidosLavagem)}.`);
    dar("pedidosEnergia", `Energia · ${kwh(d.necessario.energia)} + ${kwh(abrigo + d.pedidosLavagem)} = ${kwh(d.energiaPedida)}. A rede fornece ${kwh(s.rede)}.`);
    // Desconte o que excede cada forno antes de aplicar o limite comum.
    const nosFornos = Math.min(d.demanda, forno.norte) + Math.min(d.demandaSul, forno.sul);
    const faltam = d.pedido - Math.min(nosFornos, d.capacidade);
    if (faltam > 0) {
      const avisos = limitesDosFornos(d);
      if (d.capacidade < nosFornos) {
        const farinha = d.capacidade === d.porFarinha;
        avisos.push(farinha ? "A farinha limita o lote." :
          d.capacidade < d.porEnergia ? "A meta votada limita o lote." : "O teto de energia limita o lote.");
        if (farinha && s.moinho === 96 && d.porEnergia > d.porFarinha) {
          avisos.push("O moinho só fornece 108 kg depois das duas etapas da obra.");
        }
      }
      avisos.push(`Faltam pelo menos ${paes(faltam)} por dia.`);
      return avisos.join(" ");
    }
    if (d.energiaPedida > s.rede) {
      return `Há farinha suficiente. Faltam ${kwh(d.energiaPedida - s.rede)} para atender a todos com cargas separadas. O que pode mudar?`;
    }
    return "Os dois pedidos cabem nos recursos disponíveis. Experimente aumentar a procura da lavanderia.";
  }

  function conciliar(s, d) {
    const b = d.original;
    const l = b.roupa;
    const consulta = s.lavagem === "consulta";
    const limite = um("#cotaPao");
    limite.max = s.teto;
    regua("cotaPao", d.limiteB, `${kwh(d.limiteB)} para o pão, até ${kwh(s.teto)}`);
    dar("limitePao", kwh(d.limiteB));
    um('[data-dado="reservaAnual"]').hidden = s.ciclo === 1;
    if (s.anterior) {
      const incluir = Math.min(2, s.fila);
      const inicial = s.anterior.efeitos.limite;
      dar("reservaAnual", (s.fila ? `A lavanderia recebeu ${familias(s.fila)} do ano anterior. ` : "A lavanderia começou o ano sem fila. ") +
        "A minuta inicial considerou os pedidos do dia" +
        (incluir ? ` e até ${familias(incluir)} em atraso` : "") +
        `. O limite inicial dos fornos é de ${kwh(inicial)}.` +
        (inicial === d.limiteB ? "" : ` Nova proposta · ${kwh(d.limiteB)}.`));
    }
    dar("resumoPao", n(b.total));
    dar("resumoRoupa", n(l.pecas));
    dar("resumoFila", familias(l.fila));
    const limites = limitesDosFornos(d, b);
    if (b.total < d.pedido && b.total === d.porFarinha) limites.push("O moinho limita o pão.");
    dar("efeitoLimite", [`Os fornos usam ${kwh(b.energia)}. Ficam ${kwh(b.lavanderia)} para a lavanderia.`, ...limites].join(" "));
    const consultada = s.lavagem !== "separada";
    um("#consentir-lavagem").hidden = !consultada;
    const teste = um('[data-valor="consulta"]');
    teste.setAttribute("aria-pressed", String(consultada));
    teste.textContent = consultada && !consulta ? "Reabrir consulta" : "Testar em pares";
    const respostas = {
      consulta: "Estimativa com até quatro pares. O conselho de trabalhadores da lavanderia ainda precisa conferir as roupas e a escala.",
      recusa: "A equipe recusou a triagem adicional. Cada pedido volta a ocupar um ciclo.",
      parcial: "Só dois pares são compatíveis. A equipe aceita até 30 minutos extras de triagem.",
      integral: "A equipe confirmou até quatro pares compatíveis e aceitou até uma hora a mais de triagem.",
    };
    dar("parecerLavagem", respostas[s.lavagem] || "");
    const faltam = d.pedido - b.total;
    const situacao = (faltam ? `Faltam ${paes(faltam)}` : "Todos os pães cabem") + ` · ${espera(l.fila)}.`;
    const triagem = l.pares ? ` A triagem de ${duplas(l.pares)} leva ${l.pares * 15} min.` : "";
    if (consulta) return `Projeção · ${situacao}${triagem} A votação só abre após a resposta da lavanderia.`;
    return situacao + triagem + (consultada && !l.pares && s.lavagem !== "recusa" ?
      " Não há ganho com a triagem nesta divisão." : "");
  }

  function comparar(d) {
    const { A, original: B } = d;
    function variacao(dif, formato) {
      return `${formato(Math.abs(dif))} a ${dif > 0 ? "mais" : "menos"}`;
    }
    const deltaPao = B.total - A.total;
    const deltaRoupa = B.roupa.pecas - A.roupa.pecas;
    const deltaHoras = Math.round((B.horasConjuntas - A.horasConjuntas) * 1000) / 1000;
    const entregas = [];
    if (deltaPao) entregas.push("entrega " + variacao(deltaPao, paes));
    if (deltaRoupa) entregas.push("lava " + variacao(deltaRoupa, pecas));
    const servico = entregas.length ? `Em relação a A, B ${entregas.join(" e ")}.` :
      "As quantidades coincidem. B abre duas horas antes no Norte.";
    const duracao = x => x < 1 ? `${n(x * 60)} min` : h(x);
    const tempo = deltaHoras ? `B exige ${variacao(deltaHoras, duracao)} de trabalho no total.` : "O trabalho total é igual.";
    return `${servico} ${tempo}`;
  }
  return function exibir(s, d) {
    const oferta = s.mesa === 2 && s.minuta === "A" ? d.A : d.original;
    todos("[data-mesa]").forEach(el => el.hidden = Number(el.dataset.mesa) !== s.mesa);
    dar("perguntaMesa", titulos[s.mesa]);
    const bloqueada = s.lavagem === "consulta";
    um('[data-campo="mesa"] [data-valor="2"]').disabled = bloqueada;
    quadro(s, d, oferta);
    const etapa = [pedidos(s, d), conciliar(s, d), comparar(d)];
    dar("notaAbastecimento", `Há ${kg(s.moinho)} disponíveis. A usa ${kg(d.A.farinha)} e B usa ${kg(d.original.farinha)} para atender primeiro as cestas e depois a fila de avulsos do Sul.`);
    dar("notaEnergia", `O teto para o pão é ${kwh(s.teto)}. Após os dois serviços, ficam livres ${kwh(d.A.roupa.livre)} em A e ${kwh(d.original.roupa.livre)} em B.`);
    dar("notaLavanderia", bloqueada ? "Falta a confirmação da equipe antes de levar B à consulta pública." :
      `Com ${d.original.roupa.ciclos} ciclos e ${duplas(d.original.roupa.pares)} em B, o abrigo recebe as 80 peças. Dos ${n(d.pedidosLavagem)} pedidos, ${d.original.roupa.familias} serão atendidos.`);
    dar("minuta", etapa[s.mesa]);
    for (const [codigo, plano] of [["A", d.A], ["B", d.original]]) {
      dar("conjunto" + codigo, n(plano.total));
      dar("roupa" + codigo, n(plano.roupa.pecas));
      dar("fila" + codigo, n(plano.roupa.fila));
      dar("trabalhoRoupa" + codigo, h(plano.roupa.horas));
      dar("trabalho" + codigo, h(plano.horasConjuntas));
    }
    for (const linha of todos(".duas-minutas tr")) {
      linha.cells[1].classList.toggle("destaque", s.minuta === "A");
      linha.cells[2].classList.toggle("destaque", s.minuta === "B");
    }
    const l = oferta.roupa;
    dar("contaLavagem", `Na lavanderia, cada ciclo incorpora 0,02 h de desgaste e 0,08 h de insumos. Cada lote exige 0,15 h de trabalho direto e cada par acrescenta 0,25 h de triagem. ${oferta === d.A ? "A" : "B"} usa ${l.ciclos} ciclos. A conta é (${n(l.desgaste)} + ${n(l.insumos)}) + ${n(l.direto)} = ${h(l.horas)}.`);
    dar("emendaLavagem", `A emenda só redistribui os ${paes(d.B.total)}. A lavanderia mantém ${pecas(d.B.roupa.pecas)}, com ${espera(d.B.roupa.fila)}.`);
    dar("acordoVoto", d.B.roupa.pares ? `Em B, a equipe agrupa ${duplas(d.B.roupa.pares)}. A triagem soma ${d.B.roupa.pares * 15} minutos de trabalho.` : "Os dois planos usam cargas separadas.");
  };
}
