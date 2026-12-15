/* Da formação do CDT à execução de uma ordem aprovada. */
"use strict";
(() => {
  const raiz = document.querySelector(".percurso");
  const um = seletor => raiz.querySelector(seletor);
  const todos = seletor => [...raiz.querySelectorAll(seletor)];
  const secoes = todos(".etapa");
  const locais = todos(".paradas a");
  const atalhos = todos(".atalhos-plano a");
  const lista = todos(".lista a");
  const campos = todos("[data-campo]");
  const conselhos = todos(".atalhos-cdt a");
  const trajetos = [...conselhos, ...atalhos, ...locais];
  const { inicial, calcular, moradores, cota, pedidos, quorum, lei, etapas } = Percurso;
  const formato = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
  const n = x => formato.format(x);
  const h = x => n(x) + " h";
  const paes = x => n(x) + " pães";
  const kg = x => n(x) + " kg";
  const kwh = x => n(x) + " kWh";
  const pct = (parte, total) => 100 * parte / total + "%";
  const id = nome => etapas.indexOf(nome);
  const indice = hash => id(hash.slice(1));
  const inicioPlano = id("diretrizes");
  const primeiraLocal = id("bairro");
  const parte = i => i < inicioPlano ? 0 : i < primeiraLocal ? 1 : 2;
  const saidas = new Map();
  for (const el of todos("[data-dado]")) {
    const k = el.dataset.dado;
    if (!saidas.has(k)) saidas.set(k, []);
    saidas.get(k).push(el);
  }
  function dar(chave, texto) {
    for (const el of saidas.get(chave)) el.textContent = texto;
  }
  function anunciar(texto) {
    um("#anuncio").textContent = texto;
  }
  function regua(nome, valor, descricao) {
    um("#" + nome).value = valor;
    um("#" + nome).setAttribute("aria-valuetext", descricao);
  }

  const chave = "cibcom-percurso-anual-v2";
  let podeSalvar = true;
  let salvo = null;
  try {
    const dados = JSON.parse(sessionStorage.getItem(chave));
    if (dados && Ciclos.valido(dados)) salvo = dados;
  } catch { podeSalvar = false; }
  let estado = salvo?.estado || inicial();
  let sequencia = salvo?.sequencia || Ciclos.iniciar();
  let atual = salvo?.atual || 0;
  let modo = "formacao municipio mapa";
  let vila = "norte";
  let ocupado = false;
  const travado = () => sequencia.fase !== "percurso" || ocupado;
  const fixo = campo => estado.ciclo > 1 && ["teto", "moinho"].includes(campo);
  const dialogo = um("#reinicio-anual");
  const reiniciar = () => {
    if (ocupado) return;
    dialogo.returnValue = "";
    dialogo.showModal();
  };
  const central = montarCentral(um("#central"), {
    alterar(campo, valor) {
      if (ocupado || sequencia.fase !== "decisao") return;
      sequencia = Ciclos.escolher(sequencia, campo, valor);
      mostrar();
    },
    encerrar, reiniciar,
  });
  const formacao = montarFormacao(raiz, mostrar, anunciar, apresentar, salvo?.formacao);

  function guardar() {
    if (ocupado || formacao.ocupado() || !podeSalvar) return;
    try {
      sessionStorage.setItem(chave, JSON.stringify({ estado, sequencia, atual, formacao: formacao.dados() }));
    } catch { podeSalvar = false; }
  }

  const mesaSetorial = criarMesaSetorial({ um, todos, dar, regua, n, paes, h, kwh, kg });

  function preparar(d) {
    const s = estado;
    dar("ciclo", String(s.ciclo).padStart(2, "0"));
    dar("avulsosSul", n(d.demandaSul - d.pisoSul));
    dar("origemDiretrizes", s.ciclo === 1 ?
      "O CDT recebe as decisões de ciclos anteriores. Experimente mudar os limites e as obras que a população aprovou naquela época." :
      `Ano ${s.ciclo} · O teto aprovado e as obras concluídas definem os limites deste ano. A próxima decisão sobre obras ocorre na Central, depois da etapa 18.`);
    dar("proximoAno", s.ciclo === Horizonte.anos ?
      "Este é o último ano. Confirme o plano na Central para concluir o balanço dos seis anos." :
      `O ano ${s.ciclo + 1} fica bloqueado até você confirmar o plano na Central. Ao seguir, as etapas deste ano ficam encerradas.`);
    dar("energiaComum", `Dos ${kwh(s.rede)} compartilhados, pelo menos ${kwh(s.rede - s.teto)} ficam para a lavanderia.`);
    dar("capacidade", `Hoje a farinha rende ${paes(d.porFarinha)} e a energia permite ${n(d.porEnergia)}. ` +
      (d.porEnergia === d.porFarinha ? "Ambas impõem o mesmo limite." :
        d.porEnergia < d.porFarinha ? "O teto de energia limita a produção." : "O moinho limita a produção."));

    for (const nome of ["norte", "sul"]) {
      const v = `${s[nome]} de ${moradores[nome]}`;
      regua(nome, s[nome], v);
      dar(nome === "norte" ? "moradoresNorte" : "moradoresSul", v);
    }
    um("#cestas h2").textContent = `De onde vêm os ${paes(d.piso)}?`;
    dar("contaPiso", `Norte · ${s.norte} × ${cota} = ${paes(d.piso)}`);
    const milho = moradores.norte + moradores.sul - s.norte - s.sul;
    dar("contaSul", `No Sul, ${s.sul} × ${cota} = ${d.pisoSul}. São ${paes(d.piso + d.pisoSul)} garantidos e ${milho} cestas com milho.`);

    dar("observacao", !s.periodo ? "Na Vila Norte, faltou pão avulso o dia inteiro." :
      `Na Vila Norte, saíram ${paes(s.observadas)} avulsos. ${s.periodo === 1 ? "Havia pão até o fechamento." : "Acabaram no meio do dia."}`);
    um(".turno").style.setProperty("--duracao", pct(s.periodo, 1));
    dar("previsao", !s.periodo ? `Sem estoque, as retiradas não revelam a procura. Uma consulta reuniu ${pedidos} pedidos avulsos.` :
      s.periodo === 1 ? `A observação cobre o dia inteiro. A estimativa é de ${paes(d.avulsos)} avulsos.` :
      `Se o ritmo se mantiver, ${n(s.observadas)} retiradas em meio dia indicam ${n(d.avulsos)} avulsos no dia inteiro.`);
    dar("demanda", `${d.piso} + ${d.avulsos} = ${paes(d.demanda)}`);
    const ant = s.anterior;
    const heranca = um("#heranca-anual");
    if (ant?.efeitos) mostrarEfeitos(heranca, ant.efeitos, true);
    um(".anterior-ciclo").hidden = !ant;
    if (ant) dar("anterior", `Ano ${s.ciclo - 1} · Plano ${ant.plano}. No dia observado, saíram ${paes(ant.retirados)} dos ${n(ant.lote)} do Norte. ` +
      `${ant.confirmado ? "A consulta confirmou" : "O bairro manteve"} o pedido de ${paes(ant.revisao)}. ` +
      `O acréscimo de ${n(sequencia.aumento / (Horizonte.anos - 1))} pedidos por ano no Sul vem da meta de longo prazo.`);

    mesaSetorial(s, d);

    dar("antesNorte", n(d.original.norte));
    dar("antesSul", n(d.original.sul));
    dar("depoisNorte", n(d.B.norte));
    dar("depoisSul", n(d.B.sul));
    let parecer;
    if (!s.emenda) parecer = "A versão original segue para votação.";
    else if (s.emenda === d.transferida) parecer = `O CDT acolhe o pedido de ${paes(s.emenda)}.`;
    else {
      const causa = d.B.norte === d.demanda ? "o pedido do Norte já está coberto" :
        d.B.norte === Percurso.forno.norte ? "o forno do Norte chegou ao limite" : "o piso do Sul precisa ser preservado";
      parecer = (d.transferida ? `O CDT adapta a emenda para ${paes(d.transferida)}` : "O CDT recusa a mudança") + ", pois " + causa + ".";
    }
    dar("parecer", parecer + ` O Sul mantém ${n(d.pisoSul)} garantidos e ${n(d.B.sul - d.pisoSul)} avulsos.`);
  }

  function voto(d) {
    dar("an", n(d.A.norte));
    dar("as", n(d.A.sul));
    dar("la", kwh(d.A.roupa.ciclos));
    dar("lb", kwh(d.B.roupa.ciclos));
    dar("ha", h(d.A.horas));
    dar("hb", h(d.B.horas));
    const { A, B } = d.ata.linhas;
    const votos = [A.contra.B, B.contra.A].sort((a, b) => b - a);
    um("#baixa").checked = estado.participacao < quorum;
    um("#baixa").parentElement.hidden = estado.rodada > 1;
    dar("cedulas", `Antes da última cédula, há ${A.contra.B - Number(estado.voto === "AB")} votos por A, ${B.contra.A - Number(estado.voto === "BA")} por B e uma abstenção registrada. O quórum é de ${quorum} pessoas.`);
    todos(".eleicao tr").forEach(linha => {
      linha.children[1].classList.toggle("destaque", d.plano === "A");
      linha.children[2].classList.toggle("destaque", d.plano === "B");
    });
    const inicio = estado.rodada > 1 ? "Segunda rodada. " : "";
    dar("apuracao", inicio + (d.plano ?
      `Com ${d.ata.n} participantes entre ${lei.eleitores} eleitores, ${d.plano} vence por ${votos.join(" a ")}. Uma pessoa registrou abstenção.` :
      `Só ${d.ata.n} pessoas participaram. São necessárias ${quorum}. Sem mandato, o CDT devolve as opções à revisão antes de outra votação.`));
  }

  function atender(d) {
    const s = estado;
    const { horario, sul, roupa } = d.eleito;
    const base = d.plano === "A" ? 4 : 5;
    const pedidosN = d.demanda - d.lote;
    const pedidosS = d.demandaSul - sul;
    dar("plano", d.plano);
    dar("piso", n(d.piso));
    dar("oferta", n(d.lote - d.piso));
    dar("lote", paes(d.lote));
    dar("naoAtendidos", pedidosN || pedidosS ?
      `Pedidos avulsos ainda sem cobertura · Norte ${n(pedidosN)} · Sul ${n(pedidosS)}.` :
      "O plano cobre os dois pedidos por inteiro.");
    dar("instrucao", {
      padaria: `A Padaria Norte deve entregar ${paes(d.lote)} por dia, com retirada a partir das ${horario}. A cesta garantida tem prioridade.`,
      moinho: `O moinho separa ${kg(d.farinha)} para o Norte e ${kg(Percurso.insumos(sul).farinha)} para o Sul antes das fornadas. Total de ${kg(d.eleito.farinha)}.`,
      energia: `A rede destina ${kwh(d.energia)} ao Norte e ${kwh(Percurso.insumos(sul).energia)} ao Sul. Ficam ${kwh(d.eleito.lavanderia)} para a lavanderia, que usa ${kwh(roupa.ciclos)}.`,
      lavanderia: `A lavanderia prevê ${roupa.pecas} peças em ${roupa.ciclos} ciclos. Atende os 8 lotes do abrigo e ${roupa.familias} ${roupa.familias === 1 ? "pedido familiar" : "pedidos familiares"}. ` +
        (roupa.fila ? `Pedidos na fila · ${roupa.fila}. ` : "Todos os pedidos cabem. ") +
        (roupa.pares ? `A triagem de ${roupa.pares} ${roupa.pares === 1 ? "par" : "pares"} exige ${roupa.pares * 15} min.` : "As cargas seguem separadas."),
    }[s.ordem]);
    dar("horario", horario);
    dar("freteBase", h(base));
    dar("localBase", h(d.plano === "A" ? 14 : 11));
    dar("escala", s.folga ?
      `A equipe pode absorver ${h(s.folga)} de trabalho sem mudar a jornada. O atendimento das outras unidades fica preservado.` :
      "A escala já está completa. Trabalho extra exige consultar a equipe ou recorrer a outra unidade.");
    dar("freteNovo", h(base + s.desvio));
    dar("extra", h(d.extra));
    dar("rota", d.extra ? `Mesmo com a folga de ${h(s.folga)}, faltam ${h(d.extra)} de trabalho. O SACCI encaminha um pedido à equipe.` :
      s.desvio ? "A equipe consegue absorver o desvio no horário já aprovado." : "A rota está livre. Segue a ordem original.");
    um("#aceite").hidden = !d.extra;
    um("[data-pedido]").hidden = !!d.extra;
    dar("solicitacao", d.extra ? `A equipe recebeu um pedido de ${h(d.extra)} além da escala.` :
      "A rota cabe na escala aprovada. A equipe pode executá-la dentro do mandato.");
    if (d.bloqueio === "assembleia") {
      dar("acordo", "A nova jornada depende de aprovação. Escolha uma resposta para prosseguir.");
      return;
    }
    let acordo;
    if (d.apoio) acordo = "A equipe recusou. O SACCI encontrou outra equipe com folga. Partir da segunda garagem acrescenta 1 h de deslocamento.";
    else if (d.acrescimo) acordo = `A equipe aceitou ${h(d.acrescimo)} com a compensação prevista no plano. O SACCI atualiza a capacidade.`;
    else acordo = "A meta e o horário aprovados ficam mantidos.";
    dar("acordo", acordo + ` O frete do Norte soma ${h(base + d.transporte)}.`);

    dar("farinha", kg(d.farinha));
    dar("recebido", kg(d.recebido));
    dar("carga", {
      confere: "Os dois registros conferem. A equipe pode iniciar a fornada.",
      pendente: "Faltam 2 kg. A entrega fica em aberto até que as equipes confiram o caminhão e a balança.",
      corrigido: "A equipe localizou 2 kg no caminhão. A padaria registrou o complemento e confirmou o peso total.",
    }[s.recebimento]);
  }

  function entrega(d) {
    const s = estado;
    dar("insumos", h(d.insumos));
    dar("direto", h(d.direto));
    const ajuste = (s.jornada > 0 ? "+" : "") + h(s.jornada);
    dar("jornada", ajuste);
    regua("jornada", s.jornada, ajuste);
    const desvio = d.transporte + s.jornada;
    dar("formula", `(${n(d.desgaste)} + ${n(d.insumos)}) + ${n(d.direto)} = ${h(d.total)}`);
    dar("realizado", desvio ?
      `O lote ficou ${h(Math.abs(desvio))} ${desvio < 0 ? "abaixo" : "acima"} das ${h(d.previsto)} previstas. O frete consumiu ${h(d.frete)}.` :
      `A equipe apurou ${h(d.total)} para o lote, como previsto no plano ${d.plano}.`);
    const retirada = um("#extras");
    retirada.max = d.oferta;
    retirada.disabled = d.oferta === 0;
    dar("extras", `${d.extras} de ${d.oferta}`);
    regua("extras", d.extras, `${d.extras} de ${paes(d.oferta)} avulsos`);
    todos(".partilha i").forEach((barra, i) => {
      barra.style.width = pct([d.piso, d.extras, d.sobra][i], d.lote);
    });
    const sobra = !d.oferta ? "Todo o lote foi para o piso coletivo." :
      d.sobra ? `A cozinha comunitária recebe os ${n(d.sobra)} que sobraram.` : "O estoque acabou.";
    dar("distribuicao", `Saíram ${paes(d.piso + d.extras)} e foram cancelados ${n(d.vales)} VT. ${sobra}`);

    dar("pedidoNorte", paes(d.demanda));
    dar("troca", paes(d.transferida));
    dar("decisao", `${d.plano} · ${d.eleito.horario}`);
    dar("eleitoSul", paes(d.eleito.sul));
    dar("decisaoRoupa", `${n(d.eleito.roupa.pecas)} peças`);
    dar("filaEleita", n(d.eleito.roupa.fila));
    dar("peso", kg(d.recebido) + (s.recebimento === "corrigido" ? " após conferência" : ""));
    dar("previsto", h(d.previsto));
    dar("total", h(d.total));
    dar("retirados", `${d.piso} + ${paes(d.extras)}`);
    dar("sobra", paes(d.sobra));
    dar("vales", n(d.vales) + " VT");
    dar("revisao", paes(d.revisao));
    um("#estoque-final").hidden = d.sobra > 0 || !d.oferta;
    um('[data-campo="janela"]').parentElement.hidden = d.sinal === null;
    if (d.sinal === null) {
      dar("balanco", (d.oferta ? "Não houve retiradas avulsas." : "Não havia oferta avulsa.") +
        ` O bairro investiga a causa e mantém o pedido de ${paes(d.demanda)} por dia para a próxima minuta.`);
    } else {
      const sinal = d.fim === 1 ? `A loja registrou ${n(d.extras)} avulsos durante o dia.` :
        `Pelo ritmo observado, ${d.extras} retiradas em meio dia sugerem ${n(d.sinal)} avulsos por dia.`;
      dar("balanco", sinal + " " + (d.confirmado ?
        `Após 90 dias com esse padrão, a consulta confirma o pedido de ${paes(d.revisao)} por dia, incluindo o piso. O CDT precisa testar a nova minuta.` :
        `Um dia isolado não muda o pedido de ${paes(d.demanda)} por dia.`));
    }
  }

  function painel(d) {
    const s = estado;
    const alvo = etapas[atual];
    const comPlano = alvo === "votacao" && d.plano;
    const consulta = d.bloqueio === "minuta";
    const minuta = s.mesa === 2 && s.minuta === "A" ? d.A : d.original;
    const comparado = comPlano ? d.eleito : alvo === "emenda" ? d.B : alvo === "minuta" ? minuta : null;
    dar("redeEnergia", comparado ? kwh(comparado.energia) : "até " + kwh(s.teto));
    dar("redeMoinho", kg(comparado ? comparado.farinha : s.moinho));
    dar("redeLavagem", comparado ? kwh(comparado.roupa.ciclos) : "mín. " + kwh(s.rede - s.teto));
    const dados = {
      diretrizes: [d.capacidade, "Limite conjunto", moradores.norte, moradores.sul, "moradores"],
      cestas: [d.piso + d.pisoSul, "Piso conjunto", d.piso, d.pisoSul, "garantidos"],
      procura: [d.pedido, "Procura total", d.demanda, d.demandaSul, "pedidos"],
      minuta: [minuta.total, "Minuta " + (minuta === d.A ? "A" : "B"), minuta.norte, minuta.sul, "pães"],
      emenda: [d.B.total, "B após revisão", d.B.norte, d.B.sul, "pães"],
      votacao: comPlano ? [d.eleito.total, "Plano " + d.plano, d.eleito.norte, d.eleito.sul, "pães"] :
        [null, "Sem quórum", d.demanda, d.demandaSul, "pedidos"],
    };
    if (dados[alvo]) {
      const [total, titulo, norte, sul, unidade] = dados[alvo];
      dar("redeTotal", total === null ? "Em revisão" : paes(total));
      dar("redeLegenda", titulo);
      dar("redeNorte", n(norte) + " " + unidade);
      dar("redeSul", n(sul) + " " + unidade);
    }

    const valores = [
      ...formacao.exibir(alvo),
      [paes(d.capacidade)], [paes(d.piso + d.pisoSul)], [paes(d.pedido)],
      [paes(minuta.total)], [paes(d.transferida)], [d.plano ? "Plano " + d.plano : consulta ? "Em consulta" : "Sem quórum"],
    ];
    if (d.plano) valores.push(
      [paes(d.lote), "Meta do Norte"], [h(s.folga), "Folga da equipe"],
      [h(s.desvio), "Desvio da rota"],
      d.bloqueio === "assembleia" ? [h(d.extra), "Em votação"] :
        [h((d.plano === "A" ? 4 : 5) + d.transporte), "Frete final"]);
    if (d.recebido != null) valores.push([kg(d.recebido), "Farinha recebida"]);
    if (d.total != null) valores.push(
      [h(d.total), "Horas do lote"], [paes(d.piso + d.extras), "Retiradas"],
      [paes(d.revisao), "Próximo pedido"]);
    if (atual >= primeiraLocal) {
      dar("selo", valores[atual][0]);
      dar("legenda", valores[atual][1]);
    }
    lista.forEach((el, i) => {
      el.querySelector("em").textContent = valores[i]?.[0] ?? (d.plano ? "A conferir" : "Sem ordem");
    });
  }

  function marcar(el, estado, atributo, valor) {
    if (estado) el.setAttribute(atributo, valor);
    else el.removeAttribute(atributo);
  }

  function memoria(d) {
    const v = vila;
    const norte = v === "norte";
    const piso = norte ? d.piso : d.pisoSul;
    const pedido = norte ? d.demanda : d.demandaSul;
    const avulsos = norte ? d.avulsos : d.demandaSul - d.pisoSul;
    const consulta = `${n(avulsos)} pedidos`;
    dar("rPiso", `${estado[v]} × ${cota} = ${piso}`);
    dar("rAvulsos", norte && estado.periodo ?
      `${estado.observadas} ÷ ${n(estado.periodo)} = ${n(avulsos)}` : consulta);
    dar("rPedido", `${piso} + ${avulsos} = ${n(pedido)}`);
    dar("rA", paes(d.A[v]));
    dar("rB", `${n(d.original[v])} ${norte ? "+" : "−"} ${d.transferida} = ${n(d.B[v])}`);
    um(".faixa-conta").hidden = !d.plano;
    if (d.plano) {
      const meta = d.eleito[v];
      const falta = pedido - meta;
      dar("rMandato", "Com o resultado " + d.plano);
      dar("rMeta", paes(meta));
      dar("rSaldo", `${piso} garantidos e ${meta - piso} avulsos. ` +
        (falta ? `Ficam ${n(falta)} pedidos sem atendimento.` : "Todos os pedidos foram cobertos."));
      todos(".faixa-conta i").forEach((el, i) => {
        el.style.width = pct([piso, meta - piso, falta][i], pedido);
      });
    } else {
      dar("rMandato", d.bloqueio === "minuta" ? "Consulta pendente" : "Voto sem quórum");
      dar("rMeta", "Em aberto");
      dar("rSaldo", d.bloqueio === "minuta" ? "A equipe da lavanderia ainda precisa se manifestar." :
        "O município precisa voltar à minuta. Nenhuma ordem foi emitida.");
    }
    for (const botao of todos("[data-vila]")) {
      botao.setAttribute("aria-pressed", String(botao.dataset.vila === vila));
    }
  }

  function visualizar() {
    const selecao = atual < inicioPlano;
    const local = atual >= primeiraLocal;
    const naMesa = atual === id("minuta");
    raiz.classList.toggle("na-mesa", naMesa);
    um("#balanco-setorial").hidden = !naMesa;
    um(".prancha").hidden = naMesa;
    raiz.classList.toggle("em-selecao", selecao);
    if (selecao && modo === "memoria") modo = "formacao municipio mapa";
    const mapa = modo === "formacao municipio mapa";
    um("#heranca-anual").hidden = !estado.anterior || !["procura", "diretrizes"].includes(etapas[atual]) || !mapa;
    um("#formacao").hidden = !selecao || !mapa;
    um('.modos [aria-controls="memoria"]').hidden = selecao;
    um(".modos button span").textContent = selecao ? "Quadro" : naMesa ? "Mesa" : "Mapa";
    um("#municipio").hidden = selecao || local || !mapa;
    um("#mapa").hidden = !local || !mapa;
    um("#lista").hidden = modo !== "lista";
    um("#memoria").hidden = modo !== "memoria";
    todos(".modos button").forEach(b => b.setAttribute("aria-pressed", String(b.getAttribute("aria-controls") === modo)));
    todos(".escalas a").forEach((a, i) => marcar(a, i === parte(atual), "aria-current", "location"));
    um(".dica-mapa").textContent = modo === "lista" ? "Valores do cenário atual." :
      modo === "memoria" ? "Selecione uma linha para refazer a conta." :
        selecao ? "Seleção por setor." : local ? "Escolha uma parada." : "Um dia do plano anual.";
    lista.forEach((item, i) => { item.parentElement.hidden = parte(i) !== parte(atual); });
  }

  function mostrar() {
    const d = calcular(estado);
    for (const grupo of todos(".escalas, .dupla")) {
      grupo.hidden = travado();
      grupo.inert = travado();
    }
    um("[data-reiniciar]").disabled = ocupado;
    const trava = formacao.limite() || d.bloqueio;
    const limite = trava ? id(trava) : etapas.length - 1;
    const bloqueado = atual > limite;
    atual = Math.min(atual, limite);
    const naMesa = atual === id("minuta");
    const consulta = d.bloqueio === "minuta";
    if (naMesa && bloqueado && consulta) estado.mesa = 1;
    raiz.classList.toggle("sem-acordo", consulta);
    raiz.classList.toggle("pendente", d.bloqueio === "moinho");
    raiz.classList.toggle("sem-quorum", d.bloqueio === "votacao");
    raiz.classList.toggle("sem-aceite", d.bloqueio === "assembleia");
    campos.forEach(campo => {
      const nome = campo.dataset.campo;
      const valor = nome === "recebimento" && estado.recebimento === "corrigido" ? "pendente" : estado[nome];
      for (const opcao of campo.children) {
        opcao.setAttribute("aria-pressed", String(opcao.dataset.valor === String(valor)));
      }
    });
    secoes.forEach((secao, i) => {
      secao.hidden = i !== atual;
      for (const alvo of [trajetos[i], lista[i]]) {
        marcar(alvo, i === atual, "aria-current", "step");
        marcar(alvo, i > limite, "aria-disabled", "true");
      }
    });
    for (const a of todos(".escalas a")) marcar(a, indice(a.hash) > limite, "aria-disabled", "true");
    for (const grupo of todos(".locais, .linha-viva, .sentidos")) {
      [...grupo.children].forEach((g, i) => g.classList.toggle("ativa", i === atual - primeiraLocal));
    }
    const voltar = um(".anterior");
    const proximo = um("a.seguinte");
    const acao = um("[data-acao]");
    voltar.hidden = atual === 0;
    if (atual) voltar.href = "#" + etapas[atual - 1];
    const selecao = formacao.botao(etapas[atual]);
    const passoMesa = naMesa && estado.mesa < 2;
    proximo.hidden = Boolean(selecao) || atual === limite || passoMesa;
    const revisao = etapas[atual] === "revisao";
    acao.hidden = revisao || !proximo.hidden || (!selecao && d.bloqueio === "assembleia");
    acao.disabled = Boolean(selecao) && formacao.ocupado();
    const decisao = um("#abrir-central");
    decisao.hidden = !revisao || travado();
    decisao.disabled = travado() || Boolean(trava) || formacao.ocupado() || !formacao.dados().atas.length;
    decisao.textContent = `Decidir o ano ${estado.ciclo} na Central ↓`;
    if (passoMesa) {
      acao.hidden = estado.mesa === 1 && consulta;
      acao.textContent = estado.mesa === 0 ? "Conciliar pedidos →" : "Comparar propostas →";
    } else if (selecao) {
      acao.textContent = selecao;
    } else if (proximo.hidden) {
      acao.textContent = d.bloqueio === "votacao" ? "Reabrir a minuta →" :
        "Conferir a carga →";
    } else {
      proximo.textContent = secoes[atual].dataset.segue + " →";
      proximo.href = "#" + etapas[atual + 1];
    }
    preparar(d);
    if (!consulta) voto(d);
    if (d.plano) atender(d);
    if (!d.bloqueio) entrega(d);
    painel(d);
    memoria(d);
    visualizar();
    if (!travado() && atual >= inicioPlano) formacao.atalho();
    if (estado.ciclo === Horizonte.anos) um("#proxima-rotacao").hidden = true;
    for (const grupo of todos('[data-campo="teto"], [data-campo="moinho"]')) {
      for (const b of grupo.children) b.disabled = fixo(grupo.dataset.campo);
    }
    // A composição atual continua revogável. Refazer a primeira seleção
    // apagaria as atas que sustentam os anos encerrados.
    if (estado.ciclo > 1) um("#novo-sorteio").hidden = true;
    um("#registro-formacao").hidden = estado.ciclo === 1 || atual > id("sorteio");
    const nome = secoes[atual].querySelector(".posicao").lastChild.textContent.split("·")[0].trim();
    for (const link of todos("[data-retomar-etapa]")) {
      link.hidden = travado();
      link.href = "#" + etapas[atual];
      link.textContent = `↑ Voltar à etapa ${String(atual + 1).padStart(2, "0")} · ${nome}`;
    }
    guardar();
    central.acompanhar(estado, d, trava, atual < id("votacao"), sequencia, ocupado, podeSalvar);
    return bloqueado;
  }

  function apresentar(nome) {
    modo = "formacao municipio mapa";
    visualizar();
    const titulo = um(`[data-quadro="${nome}"] .ficha-prova`);
    titulo.focus({ preventScroll: true });
    posicionar();
  }

  function posicionar() {
    if ((atual < inicioPlano || atual === id("minuta")) && innerWidth <= 800) {
      um(".atlas").scrollIntoView({ block: "start" });
      return;
    }
    const area = um(".dupla").getBoundingClientRect();
    const texto = um(".leitor").getBoundingClientRect();
    const margem = 14;
    if (area.top < 0 || area.bottom > innerHeight) {
      const topo = area.height <= innerHeight - margem * 2 ? area.top :
        Math.max(area.top, Math.min(texto.top, texto.bottom - innerHeight + margem * 2));
      window.scrollBy(0, topo - margem);
    }
  }

  function ir(i, registrar = true, conciliar = false) {
    if (travado()) return central.focar();
    if (i < 0) return;
    if (modo === "lista" && (i < inicioPlano || atual < inicioPlano)) modo = "formacao municipio mapa";
    if (i === id("minuta")) {
      modo = "formacao municipio mapa";
      if (conciliar || estado.lavagem === "consulta") estado.mesa = 1;
      else if (i !== atual) estado.mesa = atual > i ? 2 : 0;
    }
    atual = i;
    const bloqueado = mostrar();
    const hash = "#" + etapas[atual];
    if (hash !== location.hash && (registrar || bloqueado)) {
      history[registrar ? "pushState" : "replaceState"](null, "", hash);
    }
    const secao = secoes[atual];
    secao.querySelector("h2").focus({ preventScroll: true });
    anunciar(bloqueado ? secao.querySelector(".resposta").textContent :
      `Etapa ${atual + 1} de ${etapas.length}. ${secao.querySelector(".posicao").lastChild.textContent.trim()}`);
    posicionar();
  }

  function alterar(campo, valor) {
    if (travado() || fixo(campo) || estado[campo] === valor) return;
    estado[campo] = valor;
    if (campo === "teto") estado.cotaPao = null;
    if (campo === "familias") estado.lavagem = "separada";
    if (campo === "mesa" || campo === "lavagem" || campo === "cotaPao") estado.minuta = "B";
    if (atual === id("minuta")) modo = "formacao municipio mapa";
    if (atual < primeiraLocal && !["minuta", "mesa"].includes(campo)) {
      estado.extras = null;
      estado.fim = 1;
      estado.janela = 1;
      estado.recebimento = "confere";
    }
    if (["folga", "desvio"].includes(campo)) estado.aceite = "";
    if (campo === "extras") estado.fim = 1;
    mostrar();
    anunciar(secoes[atual].querySelector(".resposta").innerText);
    if (campo === "mesa") {
      um("#minuta h2").focus({ preventScroll: true });
      posicionar();
    }
  }

  for (const campo of campos) {
    for (const opcao of campo.children) {
      opcao.addEventListener("click", () => {
        const nome = campo.dataset.campo;
        const valor = opcao.dataset.valor;
        alterar(nome, typeof estado[nome] === "string" ? valor : Number(valor));
      });
    }
  }
  for (const entrada of todos("input[type=range]:not(#oferta-norte):not([data-mandato])")) {
    entrada.addEventListener("input", () => alterar(entrada.id, entrada.valueAsNumber));
  }
  um("#baixa").addEventListener("change", e => alterar("participacao", e.target.checked ? 240 : 500));
  um("[data-pedido]").addEventListener("click", () => {
    alterar("desvio", 3);
    um("#aceite button").focus();
  });
  for (const alvo of todos('a[href^="#"]')) {
    if (indice(alvo.hash) < 0 && !alvo.matches("[data-retomar-etapa], #resolver-plano")) continue;
    alvo.addEventListener("click", e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      if (alvo.matches(".anterior") && atual === id("minuta") && estado.mesa > 0) {
        alterar("mesa", estado.mesa - 1);
      } else ir(indice(alvo.hash), true, alvo.hasAttribute("data-conciliar"));
    });
  }
  for (const botao of todos(".modos button")) {
    botao.addEventListener("click", () => {
      modo = botao.getAttribute("aria-controls");
      visualizar();
    });
  }
  for (const botao of todos("[data-vila]")) {
    botao.addEventListener("click", () => {
      vila = botao.dataset.vila;
      memoria(calcular(estado));
      anunciar(botao.textContent + ". " + um("#memoria .apurado").innerText);
    });
  }
  function fecharNotas() {
    modo = "formacao municipio mapa";
    vila = "norte";
    for (const nota of todos(".etapa details")) nota.open = false;
  }
  um("[data-reiniciar]").addEventListener("click", reiniciar);
  dialogo.addEventListener("close", () => {
    if (dialogo.returnValue !== "reiniciar" || ocupado) return;
    sequencia = Ciclos.iniciar();
    estado = inicial();
    formacao.reiniciar();
    fecharNotas();
    ir(0);
    anunciar("Simulação reiniciada.");
  });
  um("#abrir-central").addEventListener("click", () => {
    if (travado() || formacao.ocupado() || !formacao.dados().atas.length || etapas[atual] !== "revisao") return;
    sequencia = Ciclos.receber(sequencia, estado, etapas[atual], formacao.limite());
    mostrar();
    central.focar();
  });

  async function encerrar() {
    if (ocupado || sequencia.fase !== "decisao") return;
    const proximo = Ciclos.encerrar(sequencia, estado);
    if (proximo.sequencia.fase === "final") {
      sequencia = proximo.sequencia;
      mostrar();
      central.focar();
      return;
    }
    // O novo ano e a nova composição do CDT entram em vigor juntos.
    ocupado = true;
    central.erro("");
    let renovou;
    try {
      renovou = await formacao.renovar();
    } finally {
      ocupado = false;
    }
    if (!renovou) {
      mostrar();
      central.erro("A renovação do CDT falhou. Suas decisões foram mantidas. Tente confirmar o ano novamente.");
      return;
    }
    sequencia = proximo.sequencia;
    estado = proximo.estado;
    fecharNotas();
    ir(id("procura"));
    anunciar(`Ano ${estado.ciclo}. O CDT renovado recebe as decisões do ano anterior e os pedidos dos bairros.`);
  }

  um("[data-acao]").addEventListener("click", () => {
    if (travado()) return;
    if (atual < inicioPlano) {
      formacao.acao(etapas[atual]);
    } else if (etapas[atual] === "minuta") {
      alterar("mesa", estado.mesa + 1);
    } else if (etapas[atual] === "votacao") {
      estado.participacao = 500;
      estado.rodada = 2;
      ir(id("emenda"));
      anunciar("Segunda rodada. Reveja a emenda antes da votação.");
    } else if (etapas[atual] === "moinho") {
      alterar("recebimento", "corrigido");
      um("a.seguinte").focus({ preventScroll: true });
    }
  });
  window.addEventListener("hashchange", () => {
    if (travado()) return central.focar();
    if (!location.hash) ir(0, false);
    else if (indice(location.hash) >= 0) ir(indice(location.hash), false);
  });
  if (!travado() && indice(location.hash) >= 0) atual = indice(location.hash);
  mostrar();
  raiz.classList.add("pronto");
  if (travado()) {
    window.addEventListener("load", () => requestAnimationFrame(central.focar), { once: true });
  } else if (indice(location.hash) >= 0) {
    window.addEventListener("load", () => requestAnimationFrame(posicionar), { once: true });
  }
})();
