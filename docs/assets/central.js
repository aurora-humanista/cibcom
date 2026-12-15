/* A Central consulta o percurso e entrega as decisões ao mesmo calendário anual. */
"use strict";
// A mesma comparação acompanha a decisão e a chegada da nova minuta.
function mostrarEfeitos(painel, dados, confirmado, meta = true, obra = true) {
  const n = x => x.toLocaleString("pt-BR");
  const { ano, fila, moinho, rede, norte, sul } = dados;
  const titulo = document.createElement("p");
  titulo.textContent = `Ano ${ano} → ${ano + 1} · ${confirmado ? "Decisões da Central" : "Prévia da próxima minuta"}`;
  const lista = document.createElement("dl");
  function comparar(titulo, valores, certo = true) {
    const item = document.createElement("div");
    const nome = document.createElement("dt");
    const valor = document.createElement("dd");
    const destino = document.createElement("b");
    nome.textContent = titulo;
    destino.textContent = certo ? n(valores[1]) : "—";
    destino.classList.toggle("mudou", certo && valores[0] !== valores[1]);
    valor.append(n(valores[0]) + " → ", destino);
    item.append(nome, valor);
    lista.append(item);
  }
  comparar("Pedido Norte", norte);
  comparar("Pedido Sul", sul, meta);
  comparar("Fila inicial", fila);
  comparar("Moinho · kg", moinho, obra);
  comparar("Rede · kWh", rede, obra);
  const nota = document.createElement("p");
  const etapas = dados.obra === "moinho" ? "Moinho" : "Rede";
  const progresso = !obra ? "Escolha o destino da equipe." : !dados.obra ?
    (rede[0] === 88 && moinho[0] === 108 ? "Obras concluídas." : "Obras em pausa.") :
    dados.etapa === 2 ? (dados.obra === "moinho" ? "Moinho ampliado." : "Rede ampliada.") :
      etapas + " na primeira de duas etapas.";
  const plano = meta && obra ?
    ` A minuta B começa com até ${dados.limite} kWh para os fornos e prevê ${n(dados.paes)} pães por dia.` :
    " Os traços aguardam uma escolha.";
  const diferenca = meta && obra && dados.paes !== dados.projecao ?
    ` Mantido o plano anterior, seriam ${n(dados.projecao)}. ` +
    (dados.pares ? "A nova minuta usa cargas separadas até a equipe autorizar os pares." :
      "A mesa revê a divisão da energia a cada ano.") : "";
  const ajuste = dados.corte ? `No dia 2, ${n(dados.corte * 0.04)} kWh passaram do pão para a lavanderia. ` :
    dados.equipe === "nao" ? "Com a recusa, a divisão de energia foi mantida. " : "";
  nota.textContent = ajuste + progresso + plano + diferenca;
  painel.replaceChildren(titulo, lista, nota);
}

function montarCentral(raiz, acoes) {
  const h = Horizonte;
  const estreito = matchMedia("(max-width: 885px)");
  const um = seletor => raiz.querySelector(seletor);
  const todos = seletor => [...raiz.querySelectorAll(seletor)];
  const escrever = (id, texto) => { um("#" + id).textContent = texto; };
  const numero = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
  const n = x => numero.format(x);
  const horas = x => {
    const t = Math.round(x * 60);
    const min = t % 60;
    return `${n(Math.floor(t / 60))} h` + (min ? ` ${String(min).padStart(2, "0")} min` : "");
  };
  const pedidos = x => `${n(x)} ${x === 1 ? "pedido" : "pedidos"}`;
  const nomes = { moinho: "moinho", rede: "rede elétrica" };
  const eventos = {
    normal: "A lavanderia seguiu a previsão.",
    dois: "A equipe só encontrou dois pares compatíveis por dia.",
    zero: "Nenhum pedido pôde compartilhar a lavagem neste ano.",
    extras: "Dois pedidos chegaram depois do turno no primeiro dia.",
  };
  const abas = ["plano", "execucao", "historico"];
  const titulos = ["questao-ano", "titulo-dia", "titulo-historia"];
  const fontes = { municipio: h.exemplo(), triagem: h.exemplo(true) };
  const pendencias = {
    recurso: "A banca precisa concluir a revisão da prova.",
    sorteio: "O sorteio precisa preencher as vagas dos conselhos.",
    minuta: "A lavanderia precisa responder à consulta sobre a triagem.",
    votacao: "A votação não atingiu o quórum. Reabra a minuta para uma nova rodada.",
    assembleia: "A equipe precisa decidir se aceita a mudança de jornada.",
    moinho: "A entrega de farinha ainda não confere com a ordem.",
  };
  let fonte, sequencia, percurso, bloqueio, antesDoVoto, ocupado;
  let aba = "plano";
  let serie = "pao";
  let ano = 1;
  let plano, base, anos, referencia;
  const aberto = () => Math.min(h.anos, plano.fechados + 1);
  const editavel = () => fonte === "percurso" && plano.fase === "decisao" &&
    !ocupado && !previa && ano === aberto();
  const pendente = () => plano.fechados < h.anos && anos[plano.fechados].balanco.regra.pendente;
  const situacao = i => i <= plano.fechados ? "Encerrado" :
    i !== aberto() || fonte !== "percurso" ? "Projeção" : plano.fase === "decisao" ? "Em decisão" : "Em curso";

  let previa = false;
  let timer = null;

  function deter() {
    clearTimeout(timer);
    timer = null;
  }

  function parar() {
    deter();
    if (previa) ano = aberto();
    previa = false;
  }

  function controles() {
    const rotulo = timer ? "Pausar" : previa && ano < h.anos ? "Continuar" : "Ver evolução";
    escrever("reproduzir-anos", rotulo);
    um("#reproduzir-anos").classList.toggle("pausa", Boolean(timer));
    um("#sair-previa").hidden = !previa;
    um("#aviso-previa").hidden = !previa;
    um("#retomar").hidden = previa || ano === aberto() || plano.fechados === h.anos;
    um("#plano .acoes-centrais").hidden = previa;
  }

  function quadro() {
    timer = ano < h.anos ? setTimeout(() => {
      ano++;
      quadro();
    }, 2600) : null;
    mostrar();
    escrever("anuncio-central", um("#comparativo").textContent);
  }

  function reproduzir() {
    if (timer) {
      deter();
      controles();
      return;
    }
    if (!previa || ano === h.anos) ano = 1;
    previa = true;
    quadro();
    const area = um(".serie");
    if (area.getBoundingClientRect().top < 0) area.scrollIntoView({ block: "start" });
  }

  um("#reproduzir-anos").addEventListener("click", reproduzir);
  um("#sair-previa").addEventListener("click", () => {
    parar();
    mostrar();
    um("#reproduzir-anos").focus({ preventScroll: true });
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && timer) {
      deter();
      controles();
    }
  });
  window.addEventListener("pagehide", deter);
  window.addEventListener("pageshow", () => { if (previa) controles(); });

  function descrever() {
    const exemplo = fonte !== "percurso";
    const espera = !exemplo && Boolean(bloqueio);
    const decidir = sequencia.fase === "decisao";
    const fim = sequencia.fase === "final";
    const ciclo = Math.min(h.anos, sequencia.fechados + 1);
    raiz.classList.toggle("em-decisao", decidir);
    um("#meu-plano").hidden = !exemplo;
    um(".exemplos-consulta").hidden = decidir || fim;
    um("#novo-plano").hidden = !fim;
    um(".balanco-percurso").hidden = !decidir && !fim;
    um("#simulador-central").hidden = espera;
    um("#aguardando-plano").hidden = !espera;
    escrever("situacao-central", exemplo ? "Exemplo · somente leitura" : fim ? "Plano concluído" :
      decidir ? (ciclo < h.anos ? `Ano ${ciclo + 1} bloqueado` : "Última decisão") : "Somente leitura");
    escrever("orientacao-central", exemplo ? "Este exemplo não altera o seu percurso." :
      fim ? "Os seis balanços estão no histórico." :
      decidir ? (ciclo < h.anos ? `Confirme o plano do ano ${ciclo} para avançar.` : "Confirme o ano 6 para ver o balanço.") :
      `Conclua a etapa 18 do ano ${ciclo} para decidir sobre o plano.`);
    if (espera) {
      escrever("origem-plano", "A projeção aguarda uma decisão do percurso.");
      escrever("motivo-espera", pendencias[bloqueio]);
      const link = um("#resolver-plano");
      link.href = "#" + bloqueio;
      link.textContent = `Resolver na etapa ${Percurso.etapas.indexOf(bloqueio) + 1} ↑`;
      return;
    }
    const origem = !exemplo ?
      `Ano ${ciclo} · ${antesDoVoto ? "Projeção com o plano" : "Plano"} ${base.plano}` :
      fonte === "municipio" ? "Exemplo · Triagem autorizada" :
      fonte === "triagem" ? "Exemplo · Falha na triagem" : `Plano recebido · ${base.plano}`;
    const triagem = base.pares ? `até ${base.pares} pares de pedidos por dia` : "cargas separadas";
    escrever("origem-plano", `${origem} · Norte ${n(base.norte)} + Sul ${n(base.sul)} = ${n(base.norte + base.sul)} pães no dia 1 · ${triagem}.`);
    if (decidir || fim) {
      const ajuste = base.ajuste === 0 ? "O trabalho da padaria coincidiu com a previsão." :
        `O frete e o turno da padaria somaram ${horas(Math.abs(base.ajuste))} a ${base.ajuste > 0 ? "mais" : "menos"} no dia 1.`;
      escrever("resumo-percurso", `No dia observado, a Vila Norte retirou ${n(base.retirados)} dos ${n(base.norte)} pães. ` +
        `A Vila Sul recebeu ${n(base.sul)}. ${base.confirmado ? "A consulta confirmou" : "O bairro manteve"} ` +
        `o pedido de ${n(base.revisao)} pães por dia no Norte. ${ajuste} ` +
        (base.fila ? `A lavanderia começou o ano com ${pedidos(base.fila)} na fila.` : "A lavanderia começou o ano sem fila."));
    }
  }

  // As referências externas permitem conferir outros resultados sem
  // abrir, fechar ou editar um ano do percurso desta aba.
  function carregar(valor, novaFase = false) {
    const mudou = fonte !== valor || novaFase;
    if (mudou) {
      parar();
      um(".balanco-percurso").open = false;
      um("#erro-anual").hidden = true;
    }
    fonte = valor;
    base = fonte.startsWith("plano=") ? h.ler(fonte.slice(6)) : fontes[fonte];
    plano = fonte === "percurso" ? sequencia : h.iniciar(base, fonte === "triagem");
    if (mudou) {
      ano = aberto();
      aba = plano.fase === "final" ? "historico" : fonte === "triagem" ? "execucao" : "plano";
      serie = "pao";
    }
    descrever();
    if (!base) {
      anos = referencia = null;
      parar();
      return;
    }
    anos = h.projetar(base, plano);
    referencia = h.projetar(base, plano, true);
    mostrar();
  }

  function lerAtalho() {
    const hash = location.hash;
    const aviso = um("#aviso-origem");
    aviso.hidden = true;
    if (sequencia.fase !== "percurso") return;
    if (hash.startsWith("#plano=")) {
      const nome = hash.slice(1);
      if (!h.ler(nome.slice(6))) {
        aviso.hidden = false;
        aviso.textContent = "Os valores recebidos não formam um plano válido. Abrimos o exemplo com triagem.";
        carregar("municipio");
      } else carregar(nome);
      const alinhar = () => {
        if (location.hash === hash) raiz.scrollIntoView({ block: "start" });
      };
      if (document.readyState === "complete") alinhar();
      else window.addEventListener("load", () => requestAnimationFrame(alinhar), { once: true });
      return;
    }
    if (hash === "#triagem") carregar("triagem");
    else if (hash === "#central-exemplo") carregar("municipio");
    else if (hash === "#central" || !fonte) carregar("percurso");
  }

  function acompanhar(estado, calculo, trava, antecipado, ciclo, processando, memoria) {
    const mudou = sequencia && (sequencia.fase !== ciclo.fase || sequencia.fechados !== ciclo.fechados);
    sequencia = ciclo;
    percurso = estado;
    ocupado = processando;
    bloqueio = trava;
    antesDoVoto = antecipado;
    fontes.percurso = ciclo.atual || (ciclo.fase === "final" ? ciclo.bases.at(-1) :
      trava ? null : h.retrato(estado, calculo));
    escrever("sessao", memoria ? "O progresso fica nesta aba até ela ser fechada." :
      "Armazenamento indisponível. O progresso só fica nesta página até você sair.");
    if (mudou || ciclo.fase !== "percurso") {
      um("#aviso-origem").hidden = true;
      carregar("percurso", mudou);
    } else if (!fonte) lerAtalho();
    else carregar("percurso");
  }

  function focar() {
    if (location.hash !== "#central") history.replaceState(null, "", "#central");
    raiz.focus({ preventScroll: true });
    raiz.scrollIntoView({ block: "start" });
  }

  function erro(mensagem) {
    escrever("erro-anual", mensagem);
    um("#erro-anual").hidden = !mensagem;
    if (mensagem) focar();
  }

  function ficha(id, pares) {
    const lista = um("#" + id);
    lista.replaceChildren();
    for (const [rotulo, valor] of pares) {
      const linha = document.createElement("div");
      const dt = document.createElement("dt");
      const dd = document.createElement("dd");
      dt.textContent = rotulo;
      dd.textContent = valor;
      linha.append(dt, dd);
      lista.append(linha);
    }
  }

  function marcar(grupo, atributo, selecao) {
    for (const b of todos(grupo + " [" + atributo + "]")) {
      b.setAttribute("aria-pressed", String(b.getAttribute(atributo) === String(selecao)));
    }
  }

  function botaoAtual(chave, valor) {
    marcar(`[data-escolha="${chave}"]`, "data-valor", valor);
  }

  function indicador(a) {
    const r = a.balanco;
    if (serie === "fila") return r.fila;
    if (serie === "roupa") return r.mediaRoupa;
    return r.media;
  }

  function meta(a) {
    if (serie === "fila") return 0;
    if (serie === "roupa") return (a.base.familias + Percurso.abrigo) * Percurso.pecasPorLote;
    return a.pedido;
  }

  function grafico() {
    if (!anos || aba !== "plano") return;
    const w = um("#moldura").clientWidth;
    if (w < 100) return;
    const svg = um("#curvas");
    const camada = um("#desenho-curvas");
    const compacto = innerHeight <= 890 && innerWidth >= 886;
    const altura = Math.round(Math.max(192, Math.min(w * .36, compacto ? innerHeight * .265 : 328)));
    const esquerda = um("#linha-moinho b").offsetWidth;
    const coluna = (w - esquerda) / h.anos;
    const x = i => esquerda + (i + .5) * coluna;
    const baixo = altura - 21;
    const serieMeta = anos.map(meta);
    const entrega = anos.map(indicador);
    const sem = referencia.map(indicador);
    const valores = serieMeta.concat(entrega, sem);
    const menor = Math.min(...valores);
    const maior = Math.max(...valores);
    const degrau = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000, 10000]
      .find(v => v >= (maior - menor) / 4 && (serie !== "pao" || v >= 25));
    const inicio = Math.max(0, Math.floor(menor / degrau) * degrau - (maior === menor ? degrau : 0));
    const fim = Math.max(inicio + 2 * degrau, Math.ceil(maior / degrau) * degrau);
    const y = valor => baixo - (baixo - 34) * (valor - inicio) / (fim - inicio);
    const unidade = { pao: "pães por dia", roupa: "peças por dia", fila: "pedidos no fim do ano" }[serie];
    escrever("curvas-titulo", `Seis anos em ${unidade}`);
    escrever("curvas-desc", anos.map((a, i) =>
      `Ano ${i + 1}. ${situacao(a.ano)}. Meta de ${n(serieMeta[i])}, valor de ${n(entrega[i])}, sem obras ${n(sem[i])}.`).join(" "));
    escrever("medida", serie === "fila" ? "Fim do ano" : "Média diária");
    escrever("chave-meta", serie === "fila" ? "Meta zero" : "Pedidos");
    escrever("chave-entrega", serie === "fila" ? "Pendentes" : serie === "roupa" ? "Atendimento" : "Produção");
    svg.setAttribute("viewBox", `0 0 ${w} ${altura}`);
    camada.replaceChildren();
    function item(tag, classe, attr, texto) {
      const el = document.createElementNS(svg.namespaceURI, tag);
      el.setAttribute("class", classe);
      for (const [k, v] of Object.entries(attr)) el.setAttribute(k, v);
      if (texto !== undefined) el.textContent = texto;
      camada.append(el);
    }
    item("rect", "ano-em-foco", { x: x(ano - 1) - coluna / 2, y: 0, width: coluna, height: altura });
    for (let i = inicio; i <= fim; i += degrau) {
      item("line", "guia-y", { x1: esquerda, x2: w, y1: y(i), y2: y(i) });
      item("text", "unidade-y", { x: esquerda - 10, y: y(i) + 4, "text-anchor": "end" }, n(i));
    }
    anos.forEach((a, i) => item("line", "guia-x", { x1: x(i), x2: x(i), y1: 16, y2: altura }));
    function linha(valores, classe, de = 0, ate = h.anos) {
      const pontos = valores.slice(de, ate).map((v, i) => `${x(de + i)},${y(v)}`);
      if (pontos.length >= 2) item("polyline", classe, { points: pontos.join(" ") });
    }
    linha(serieMeta, "traco-meta");
    linha(sem, "traco-base");
    const ate = previa ? ano : h.anos;
    linha(entrega, "traco-producao passado", 0, Math.min(ate, plano.fechados));
    linha(entrega, "traco-producao futuro", Math.max(0, plano.fechados - 1), ate);
    entrega.forEach((v, i) => {
      item("rect", "ponto-meta", { x: x(i) - 3.4, y: y(serieMeta[i]) - 3.4, width: 6.8, height: 6.8 });
      if (i >= ate) return;
      if (i + 1 === ano) item("circle", "anel", { cx: x(i), cy: y(v), r: 9 });
      item("circle", "ponto " + (i < plano.fechados ? "passado" : "futuro"), { cx: x(i), cy: y(v), r: 5 });
      if (coluna > 68 || i + 1 === ano) {
        const texto = n(Math.round(v));
        const abaixo = y(v) - y(serieMeta[i]) < 32 && y(v) - y(serieMeta[i]) > 3 && y(v) < baixo - 30;
        item("text", "rotulo-ponto", { x: x(i), y: y(v) + (abaixo ? 24 : -15), "text-anchor": "middle" }, texto);
      }
    });
  }

  function calendario(a) {
    marcar(".metricas", "data-serie", serie);
    marcar(".eixo-anos", "data-ano", ano);
    for (const [i, b] of todos("[data-ano]").entries()) {
      b.classList.toggle("encerrado", i < plano.fechados);
      b.setAttribute("aria-label", `Ano ${i + 1} · ${situacao(i + 1)} · ${n(indicador(anos[i]))}`);
    }
    for (const nome of ["moinho", "rede"]) {
      const unidade = nome === "moinho" ? "kg" : "kWh";
      for (const [i, el] of todos(`#linha-${nome} span`).entries()) {
        const anoObra = anos[i];
        const construindo = anoObra.obra === nome;
        el.classList.toggle("construindo", construindo);
        el.classList.toggle("destacado", i === ano - 1);
        const texto = `Ano ${i + 1} · ${anoObra[nome]} ${unidade} disponíveis` +
          (construindo ? ` · obra ${anoObra.etapa} de 2` : "");
        el.title = texto;
        el.setAttribute("aria-label", texto);
        el.textContent = construindo ? `${anoObra.etapa}/2` : anoObra[nome];
      }
    }
    grafico();
    const unidade = { pao: "pães/dia", roupa: "peças/dia", fila: "pedidos na fila" }[serie];
    escrever("comparativo", `Ano ${ano} · ${n(indicador(a))} ${unidade}. ${serie === "fila" ? "Meta" : "Pedido"} de ${n(meta(a))}. Sem obras, ${n(indicador(referencia[ano - 1]))}.`);
  }

  function obstaculo(a) {
    if (a.balanco.semPao === 0) return "O pedido de pão cabe nas instalações.";
    if (a.balanco.soma < a.total * h.dias) return "O remanejamento reduziu a oferta de pães avulsos.";
    if (a.total === Math.floor(a.moinho * 1000 / 60)) return "O moinho limita a produção de pão.";
    if (a.total === a.maximo) return "A parcela de energia para o pão limita a produção.";
    if (a.norte === Percurso.forno.norte && a.demanda > a.norte ||
        a.sul === Percurso.forno.sul && a.demandaSul > a.sul) return "Um dos fornos já atingiu sua capacidade.";
    return "Parte da energia fica reservada para lavar roupa.";
  }

  function obraTexto(a) {
    const nome = a.obra;
    if (!nome) return a.andamento.rede === 2 && a.andamento.moinho === 2 ?
      "As duas obras estão concluídas." : "Obras pausadas. O trabalho anterior fica preservado.";
    const proximo = a.ano + 3 - a.etapa;
    const custo = `Etapa ${a.etapa} de 2 · ${h.horasObra} horas de obra neste ano.`;
    const servico = nome === "moinho" ? "O moinho entrega 108 kg/dia" : "A rede fornece 88 kWh/dia";
    return custo + " " + (proximo > h.anos ?
      "O ganho só chega depois do ano 6." : `${servico} a partir do ano ${proximo} se a obra seguir sem pausa.`);
  }

  function saldoObras(periodo) {
    return periodo.reduce((saldo, a, i) => saldo + a.balanco.soma - referencia[i].balanco.soma, 0);
  }

  function planejar(a) {
    const b = a.balanco;
    const fim = anos.at(-1);
    const atual = editavel();
    const encerrado = plano.fechados === h.anos;
    const moinho = a.moinho < 108;
    const rede = a.rede < 88;
    const reservado = fonte === "percurso" ? "" :
      fonte === "triagem" ? "Cenário com falha de triagem. " : "";
    escrever("questao-ano", atual ?
      (moinho || rede ? ano === 1 ? "O que construir primeiro?" : "Qual obra avança?" : "As metas estão cobertas?") :
      encerrado && ano === h.anos ? "Balanço dos seis anos" : `O município no ano ${ano}`);
    escrever("explicacao-ano", reservado + `Com ${a.moinho} kg de farinha e ${a.rede} kWh por dia, o plano prevê ${n(a.total)} dos ${n(a.pedido)} pães pedidos. ${obstaculo(a)}`);
    um("#editor-anual").hidden = !atual;
    um("#inspecao").hidden = atual;
    um("#objetivo").hidden = ano !== 1;
    const pausa = um('[data-valor="pausa"]');
    pausa.textContent = moinho || rede ? "Pausar" : "Manter as instalações";
    for (const nome of ["moinho", "rede"]) um(`[data-valor="${nome}"]`).hidden = !moinho && !rede;
    um("#investimento legend").textContent = moinho || rede ? "Para onde vai a equipe de obras?" : "As duas obras estão prontas. Como seguir?";
    for (const el of todos('[data-escolha="aumento"] button')) {
      el.textContent = n(base.revisao + base.demandaSul + Number(el.dataset.valor));
    }
    botaoAtual("aumento", plano.metaEscolhida ? plano.aumento : "");
    escrever("ritmo", !plano.metaEscolhida ? "Os valores incluem a última consulta do Norte. Escolha um deles para o ano 6." : plano.aumento ?
      `A projeção acrescenta ${plano.aumento / 5} pedidos diários por ano no Sul. A meta fica fixada ao fechar o ano 1.` :
      "A projeção mantém os pedidos da consulta. A meta fica fixada ao fechar o ano 1.");
    const obra = a.obra || "pausa";
    botaoAtual("obra", plano.obraEscolhida ? obra : "");
    um('[data-valor="moinho"]').disabled = !moinho;
    um('[data-valor="rede"]').disabled = !rede;
    escrever("previsao-obra", plano.obraEscolhida ? obraTexto(a) :
      moinho || rede ? "Cada obra exige dois anos de trabalho. Pausar preserva o que já foi feito." :
        "Manter a capacidade atual dispensa novas horas de obra.");
    escrever("pendencia-ano", Ciclos.pendencia(plano));
    um("#pendencia-ano").hidden = !Ciclos.pendencia(plano);
    const inicial = anos[0].base;
    const metaInicial = inicial.revisao + inicial.demandaSul + plano.aumento;
    const referenciaMeta = plano.metaEscolhida && metaInicial !== fim.pedido ?
      ` A meta inicial era ${n(metaInicial)}. A procura mudou.` : "";
    const pendencia = fim.balanco.fila ? `Lavanderia com ${pedidos(fim.balanco.fila)} na fila.` : "Lavanderia sem fila.";
    const ganho = saldoObras(anos);
    const comparacao = ganho === 0 ? "Em seis anos, a produção equivale à projeção sem obras." :
      `Em seis anos, ${n(Math.abs(ganho))} pães a ${ganho > 0 ? "mais" : "menos"} que na projeção sem obras.`;
    escrever("parecer-obra", pendente() ? "Falta resolver o ajuste na execução." :
      !plano.obraEscolhida || !plano.metaEscolhida ?
        `O gráfico simula ${n(metaInicial)} pedidos por dia no ano 6, ` +
        (a.obra ? `com prioridade para ${a.obra === "rede" ? "a rede" : "o moinho"}.` : "sem novas obras.") :
        `Ano 6 · ${n(fim.balanco.media)} de ${n(fim.pedido)} pães por dia.${referenciaMeta} ${comparacao} ${pendencia}`);
    if (!atual) {
      ficha("dados-ano", [["Pães por dia", n(b.media)], ["Peças por dia", n(b.mediaRoupa)],
        ["Fila inicial", pedidos(a.fila)], ["Fila final", pedidos(b.fila)],
        ["Horas anuais de produção", n(b.horas)], ["Obra", a.obra ? nomes[a.obra] : "—"]]);
      escrever("parecer-ano", encerrado && ano === h.anos ?
        `Do primeiro ao último ano, a média passou de ${n(anos[0].balanco.media)} para ${n(b.media)} pães por dia. ${comparacao} ${pendencia}` :
        (ano > plano.fechados ? "Projeção se as decisões atuais continuarem. " : "Ano encerrado. ") + obraTexto(a) + referenciaMeta);
    }
    controles();
    escrever("retomar", `Voltar ao ano ${aberto()} →`);
    calendario(a);
  }

  function autorizacao(a) {
    const r = a.balanco;
    const g = r.regra;
    const e = a.escolha;
    const t = r.alternativa;
    const sem = !t.corte;
    um("#turno").hidden = !g.equipe;
    um("#permanencia").hidden = sem || !g.aprovado;
    um("#contestacao").hidden = !g.excecao;
    um("#voto-publico").hidden = !g.excecao || !["consulta", "sim", "nao"].includes(e.recurso);
    botaoAtual("equipe", e.equipe);
    botaoAtual("repetir", e.repetir ? "ano" : "dia");
    botaoAtual("peticao", g.votado ? "consulta" : e.recurso);
    botaoAtual("recurso", e.recurso);
    let texto = sem ? "Manter a distribuição cabe na escala atual. O SACCI despacha as ordens dentro do plano." :
      `O plano permite remanejar por um dia a energia de ${t.corte} pães avulsos. As cestas ficam garantidas.`;
    if (g.equipe) texto += ` A lavanderia passa de ${horas(r.previsto.roupa.direto)} para ${horas(t.roupa.direto)} de trabalho direto, com ${t.roupa.pares} pares. A equipe precisa autorizar a escala.`;
    else if (!sem) texto += " O acordo da equipe cobre a mudança.";
    escrever("despacho", texto);
    escrever("criterio", e.repetir ?
      `A parcela de energia do pão varia ${n(g.relativo)}%. ` + (g.excecao ?
        "Acima de 5%, o CDT publica a proposta e abre prazo para contestação." :
        "Dentro da margem de 5%, o SACCI pode manter o ajuste.") :
      "No dia 3, volta a divisão anterior.");
    const inicio = g.inicio ? `A proposta vale a partir do dia ${g.inicio}. ` : "";
    const voto = g.votado ? (e.recurso === "sim" ? "Aprovada por 250 a 249. " : "Rejeitada por 250 a 249. ") : "";
    const fila = r.amanha.roupa.fila;
    const alerta = g.pendente ? (g.equipe && !e.equipe ? "Aguardando resposta da equipe. " :
      "Falta decidir se a correção continua. ") : "";
    const recusa = g.equipe && e.equipe === "nao" ? "A equipe recusou. A distribuição original foi mantida. " : "";
    const falta = r.pendencias - a.fila;
    const acumula = falta > 0 && r.fila === a.fila + h.dias * falta && !g.inicio && !r.amanha.corte;
    escrever("acumulo", acumula ?
      `${a.fila ? n(a.fila) + " anteriores + " : ""}${pedidos(falta)} por dia × ${h.dias} dias de operação = ${pedidos(r.fila)} em espera. A fila conta pedidos acumulados. Uma família pode aparecer mais de uma vez.` :
      `Em ${h.dias} dias de operação, a lavanderia recebe ${n(r.recebidos - a.fila)} pedidos familiares` +
        (a.fila ? ` além de ${n(a.fila)} anteriores.` : ".") +
        (r.fila && a.ano < h.anos ? " A fila passa ao ano seguinte." : ""));
    escrever("resultado-dia", alerta + recusa + voto + inicio +
      `Fila após o dia 2 · ${pedidos(fila)}. ${g.pendente ? "Sem nova autorização" : "No fim do ano"} · ${pedidos(r.fila)}.`);
  }

  function executar(a) {
    const r = a.balanco;
    const d = r.hoje;
    const p = r.previsto;
    const e = a.escolha;
    const tabela = [[n(p.total), n(d.total)], [n(p.roupa.pecas), n(d.roupa.pecas)],
      [n(p.roupa.fila), n(r.pendencias)], [horas(p.horas), horas(d.horas)]];
    todos(".balanco-dia tbody tr").forEach((tr, i) => {
      tr.cells[1].textContent = tabela[i][0];
      tr.cells[2].textContent = tabela[i][1];
      tr.cells[2].classList.toggle("diferente", tabela[i][0] !== tabela[i][1]);
    });
    const minutos = Math.round((d.horas - p.horas) * 60);
    const faltam = p.roupa.pecas - d.roupa.pecas;
    const tempo = minutos ? `${Math.abs(minutos)} min a ${minutos < 0 ? "menos" : "mais"} que o previsto.` : "O trabalho ficou dentro da previsão.";
    escrever("equilibrio", tempo + (faltam ? ` Faltaram ${faltam} peças. A entrega mudou, por isso a diferença de horas não mede ganho de eficiência.` :
      r.extras ? " Os pedidos tardios entram na fila." : " As entregas conferem com o plano."));
    ficha("horas-dia", [["Padarias · previsto → realizado", horas(p.tempoPao / 1000) + " → " + horas(d.tempoPao / 1000)],
      ["Lavanderia · previsto → realizado", horas(p.roupa.horas) + " → " + horas(d.roupa.horas)],
      ["Triagem incluída no trabalho direto", horas(d.roupa.triagem)]]);
    escrever("formula-dia", `Lavanderia · desgaste (${n(d.roupa.desgaste)} h) + insumos (${n(d.roupa.insumos)} h) + trabalho direto (${n(d.roupa.direto)} h) = ${n(d.roupa.horas)} h.`);
    escrever("hipotese-dia", `O plano ${a.base.plano} garante oito lotes ao abrigo. A lavanderia recebe ${pedidos(a.base.familias)} por dia, além dos que já esperam. Juntar dois pedidos compatíveis poupa um ciclo e exige 15 minutos de triagem.`);
    botaoAtual("incidente", e.incidente);
    um('[data-valor="dois"]').hidden = p.roupa.pares <= 2;
    um('[data-valor="zero"]').hidden = !p.roupa.pares;
    escrever("efeito-dia", eventos[e.incidente] + (p.roupa.pares ?
      ` Pares previstos · ${p.roupa.pares}. Formados · ${d.roupa.pares}.` : ""));
    escrever("pedidos-dia", `${n(r.pendencias)} na fila + ${a.base.familias} novos = ${pedidos(r.entrada)}. ` +
      (editavel() ? "Escolha quanto destinar a cada serviço." : "Divisão em destaque."));
    const t = r.alternativa;
    for (const botao of todos(".opcoes-dia button")) {
      const op = r.opcoes.find(x => x.corte === Number(botao.dataset.valor));
      botao.hidden = !op;
      if (!op) continue;
      botao.setAttribute("aria-label", `${n(op.total)} pães, ${op.roupa.pecas} peças, ${pedidos(op.roupa.fila)} na fila`);
      botao.children[0].textContent = n(op.total);
      botao.children[1].textContent = op.roupa.pecas;
      botao.children[2].textContent = op.roupa.fila;
    }
    botaoAtual("corte", t.corte);
    escrever("energia-dia", `Proposta · ${n(t.wh / 1000)} kWh para o pão e ${t.roupa.ciclos} kWh para lavar. Ficam livres ${n(t.roupa.livre)} kWh.`);
    autorizacao(a);
  }

  function resumo(a) {
    const r = a.balanco;
    const g = r.regra;
    const e = a.escolha;
    const obra = a.obra ? `${nomes[a.obra]}, etapa ${a.etapa} de 2` : "";
    const decisao = !r.alternativa.corte ? "Distribuição mantida." : g.equipe && e.equipe === "nao" ?
      "A equipe recusou o ajuste." : g.pendente ? "Decisão pendente." :
      `Dia 2 com ${r.amanha.corte} pães avulsos a menos. ` +
      (g.equipe ? "A equipe aceitou a mudança. " : "") +
      (g.excecao ? g.votado ? (g.inicio ? "Aprovada por 250 a 249. " : "Rejeitada por 250 a 249. ") :
        "Prazo encerrado sem contestação. " : "") + (g.inicio ? `Ajuste continuado a partir do dia ${g.inicio}.` : "");
    const andamento = a.obra ? `Obra · ${obra}.` : a.obra === null && a.moinho === 108 && a.rede === 88 ?
      "As obras já estavam concluídas." : "As obras ficaram pausadas.";
    const saldo = a.fila !== r.fila ? `A fila passou de ${n(a.fila)} para ${pedidos(r.fila)}.` :
      r.fila ? `O ano começou e terminou com ${pedidos(r.fila)} na fila.` :
      r.pico ? "O ano terminou sem fila." : "Todos os pedidos de lavagem foram atendidos no dia.";
    return `${andamento} ${eventos[e.incidente]} ${decisao} ${saldo}`;
  }

  function compararOrdem() {
    const base = plano.bases?.[0] || anos[0].base;
    const comparar = um("#comparar-ordem");
    comparar.hidden = base.moinho === 108;
    if (comparar.hidden) return;
    const estimar = obra => {
      const alternativa = h.iniciar(base);
      alternativa.aumento = plano.aumento;
      alternativa.escolhas[0].obra = obra;
      const serie = h.projetar(base, alternativa);
      return {
        terceiro: serie[2],
        total: serie.reduce((s, a) => s + a.balanco.soma, 0),
        final: serie.at(-1).balanco.media,
        pecas: serie.reduce((s, a) => s + a.balanco.pecas, 0),
      };
    };
    const m = estimar("moinho");
    const r = estimar("rede");
    const saldo = m.total - r.total;
    const a = m.terceiro;
    const dia = a.balanco.previsto;
    const energia = a.rede - dia.roupa.ciclos;
    const explicar = plano.fase === "percurso" && !plano.fechados && base.plano === "B" && dia.wh === energia * 1000 &&
      energia < base.limite && dia.total < a.pedido && a.total < a.maximo;
    um("#energia-comparada").hidden = !explicar;
    if (explicar) {
      const pares = dia.roupa.pares;
      const lavagem = pares === 0 ? "com cargas separadas" : `com ${pares} ${pares === 1 ? "par" : "pares"} de pedidos`;
      escrever("energia-terceiro-ano", `Com o moinho primeiro, a rede ainda fornece ${a.rede} kWh por dia no ano 3. A lavanderia usa ${dia.roupa.ciclos} kWh ${lavagem}. Sobram ${energia} kWh para assar ${n(dia.total)} pães.`);
    }
    const roupa = m.pecas === r.pecas ? `A lavanderia entrega ${n(m.pecas)} peças nos dois casos.` :
      `A lavanderia entrega ${n(m.pecas)} peças com o moinho primeiro e ${n(r.pecas)} com a rede primeiro.`;
    escrever("totais-ordem", `Em seis anos, começar pelo moinho rende ${n(m.total)} pães. Começar pela rede rende ${n(r.total)}. ${roupa}`);
    const fim = m.final === r.final ? `No ano 6, as duas ordens chegam a ${n(m.final)} pães por dia.` :
      `No ano 6, as médias diárias são ${n(m.final)} e ${n(r.final)} pães, respectivamente.`;
    const efeito = saldo === 0 ? "As duas ordens produzem a mesma quantidade de pão no período." :
      `Começar pela ${saldo > 0 ? "ampliação do moinho" : "rede elétrica"} permite produzir ${n(Math.abs(saldo))} pães a mais ao longo dos seis anos.`;
    escrever("diferenca-ordem", fim + " " + efeito);
  }

  function historico() {
    const concluido = plano.fechados === h.anos;
    escrever("status-historia", concluido ? "Plano encerrado" :
      plano.fechados === 0 ? "Projeção dos seis anos" :
      `${plano.fechados === 1 ? "Ano 1 encerrado" : n(plano.fechados) + " anos encerrados"} · projeção a partir do ano ${aberto()}`);
    const fechados = anos.slice(0, plano.fechados);
    const soma = (dados, chave) => dados.reduce((v, ano) => v + ano.balanco[chave], 0);
    const agregados = fechados.length ? fechados : anos;
    const obras = agregados.reduce((v, ano) => v + ano.obraHoras, 0);
    const periodo = fechados.length === 1 ? "No primeiro ano" : "Nos anos encerrados";
    escrever("sintese", (fechados.length ? periodo : "Projeção para os seis anos") +
      ` · ${n(soma(agregados, "soma"))} pães produzidos, ${n(soma(agregados, "semPao"))} pedidos de pão sem cobertura, ${n(soma(agregados, "pecas"))} peças lavadas e ${n(obras)} horas dedicadas a obras.`);
    const diferenca = saldoObras(agregados);
    const projecao = fechados.length ? "No mesmo período" : "Nos seis anos";
    escrever("saldo-obras", diferenca === 0 ?
      `${projecao}, a quantidade de pão coincide com a estimativa sem obras.` :
      `${projecao}, são ${n(Math.abs(diferenca))} pães a ${diferenca > 0 ? "mais" : "menos"} em relação à estimativa sem obras.`);
    compararOrdem();
    const corpo = um("#linhas-anuais");
    const registro = um("#registro");
    corpo.replaceChildren();
    registro.replaceChildren();
    const rotulos = todos(".quadro-anual thead th").map(el => el.textContent);
    for (const a of anos) {
      const r = a.balanco;
      const tr = document.createElement("tr");
      tr.className = a.ano <= plano.fechados ? "passado" : "futuro";
      const th = document.createElement("th");
      th.scope = "row";
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.consultar = a.ano;
      b.textContent = `${a.ano} · ${situacao(a.ano)}`;
      th.append(b);
      tr.append(th);
      for (const [i, valor] of [a.pedido, r.media, r.mediaRoupa, r.fila, r.horas, a.obraHoras].entries()) {
        const td = document.createElement("td");
        td.textContent = n(valor);
        td.dataset.rotulo = rotulos[i + 1];
        tr.append(td);
      }
      corpo.append(tr);
      if (a.ano <= aberto()) {
        const item = document.createElement("details");
        const titulo = document.createElement("summary");
        titulo.textContent = `Ano ${a.ano} · ${situacao(a.ano)} · Plano ${a.base.plano} · ${a.moinho} kg de farinha e ${a.rede} kWh por dia`;
        const texto = document.createElement("p");
        texto.textContent = resumo(a);
        const saldo = document.createElement("p");
        const rotulo = a.ano <= plano.fechados ? "Total do ano" : "Projeção para o ano";
        saldo.textContent = `Dia 1 · ${horas(r.previsto.horas)} no plano e ${horas(r.hoje.horas)} na execução. ${rotulo} · ${n(r.soma)} pães e ${n(r.pecas)} peças.` +
          (r.pico ? ` A fila chegou a ${pedidos(r.pico)}.` : "");
        item.open = a.ano === (plano.fechados || 1);
        item.append(titulo, texto, saldo);
        if (a.ano <= plano.fechados && a.ano < h.anos) {
          const proximo = anos[a.ano];
          const passagem = document.createElement("p");
          passagem.textContent = `Ao abrir o ano ${a.ano + 1} · pedido do Norte de ${n(a.base.revisao)} pães por dia, ` +
            `${pedidos(r.fila)} na fila, ${proximo.moinho} kg de farinha e ${proximo.rede} kWh por dia.`;
          item.append(passagem);
        }
        registro.append(item);
      }
    }
  }

  function baixar() {
    const linhas = [["Ano", "Estado", "Meta de pão por dia", "Pães por dia", "Pães sem obras por dia",
      "Pães no ano", "Pães em falta no ano", "Peças no ano", "Fila inicial", "Pedidos familiares recebidos no ano",
      "Fila final", "Horas de produção", "Horas de obras", "Farinha kg/dia", "Energia kWh/dia",
      "Horas previstas dia 1", "Horas apuradas dia 1", "Decisões", "Plano", "Pães no Norte dia 1",
      "Pães no Sul dia 1", "Pedido revisto do Norte", "Procura de pão no Sul"]];
    for (const [i, a] of anos.entries()) {
      const r = a.balanco;
      linhas.push([a.ano, situacao(a.ano), a.pedido, r.media, referencia[i].balanco.media,
        r.soma, r.semPao, r.pecas, a.fila, r.recebidos - a.fila, r.fila, r.horas, a.obraHoras, a.moinho, a.rede,
        r.previsto.horas, r.hoje.horas, resumo(a), a.base.plano, a.norte, a.sul, a.base.revisao, a.demandaSul]);
    }
    const formatar = campo => typeof campo === "number" ?
      String(Math.round(campo * 1000) / 1000).replace(".", ",") : '"' + campo.replaceAll('"', '""') + '"';
    const csv = linhas.map(l => l.map(formatar).join(";")).join("\r\n") + "\r\n";
    const destino = URL.createObjectURL(new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = destino;
    link.download = `cibcom-${fonte.startsWith("plano=") ? "plano" : fonte}-seis-anos.csv`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(destino), 1000);
  }

  function posicionarPrevia() {
    const painel = um("#previa-anual");
    if (painel.hidden) return;
    const destino = um("#" + aba + (estreito.matches ? " .decisoes" : " .visual"));
    if (painel.parentElement !== destino) destino.insertBefore(painel, destino.querySelector(".acoes-centrais"));
  }
  estreito.addEventListener("change", posicionarPrevia);

  function mostrar() {
    const a = anos[ano - 1];
    const fim = plano.fechados === h.anos;
    for (const nome of abas) um("#" + nome).hidden = aba !== nome;
    marcar(".faixas-central", "data-aba", aba);
    escrever("relogio", fim ? "6 anos encerrados" : `Ano ${aberto()} de 6`);
    for (const el of todos('[data-central="epoca"]')) {
      el.textContent = `Ano ${ano} · ${situacao(ano)} · Plano ${a.base.plano}`;
    }
    for (const el of todos('[data-central="etiqueta"]')) el.textContent = `Ano ${ano} / 6`;
    const edita = editavel();
    const painel = um("#previa-anual");
    painel.hidden = !edita || ano === h.anos || aba === "historico";
    if (!painel.hidden) {
      const minuta = Ciclos.minuta(plano, percurso, anos);
      mostrarEfeitos(painel, minuta.anterior.efeitos, false, plano.metaEscolhida, plano.obraEscolhida);
      posicionarPrevia();
    }
    for (const el of todos("fieldset, .opcoes-dia button")) el.disabled = !edita;
    for (const b of todos("[data-fechar]")) {
      const execucao = b.closest("#execucao") !== null;
      b.hidden = !edita && !ocupado;
      b.textContent = ocupado ? "Renovando o conselho…" : pendente() && !execucao ? "Resolver ajuste →" :
        ano === h.anos ? "Concluir os seis anos →" : `Fechar ano ${ano} e iniciar o ${ano + 1} →`;
      b.disabled = !edita || (pendente() ? execucao : Boolean(Ciclos.pendencia(plano)));
    }
    um('#execucao [data-ver="plano"]').textContent = edita && Ciclos.pendencia(plano) ?
      "← Decidir sobre o plano" : "← Ver o plano";
    if (aba === "plano") planejar(a);
    if (aba === "execucao") executar(a);
    if (aba === "historico") historico();
  }

  function orientar() {
    const titulo = um("#" + titulos[abas.indexOf(aba)]);
    titulo.focus({ preventScroll: true });
    const topo = um(".faixas-central");
    if (topo.getBoundingClientRect().top < 0) topo.scrollIntoView({ block: "start" });
  }

  function ir(destino, qual = ano) {
    if (previa) {
      parar();
      qual = ano;
    }
    ano = destino === "historico" ? aberto() : qual;
    aba = destino;
    mostrar();
    orientar();
  }

  function alterar(campo, valor) {
    if (!editavel()) return;
    acoes.alterar(campo, valor);
    escrever("anuncio-central", aba === "plano" ?
      um("#previsao-obra").textContent + " " + um("#parecer-obra").textContent :
      um("#equilibrio").textContent + " " + um("#despacho").textContent);
  }

  function fechar() {
    if (!editavel()) return;
    if (pendente()) return ir("execucao");
    if (Ciclos.pendencia(plano)) return ir("plano");
    acoes.encerrar();
  }

  raiz.addEventListener("click", ev => {
    const b = ev.target.closest("button");
    if (!b || b.disabled) return;
    const d = b.dataset;
    if (d.aba || d.ver) ir(d.aba || d.ver);
    else if (d.ano || d.consultar) {
      parar();
      ano = Number(d.ano || d.consultar);
      if (d.consultar) ir("plano");
      else mostrar();
      escrever("anuncio-central", um("#comparativo").textContent);
    } else if (d.serie) {
      serie = d.serie;
      calendario(anos[ano - 1]);
      escrever("anuncio-central", um("#comparativo").textContent);
    } else if (d.valor !== undefined) alterar(b.closest("[data-escolha]").dataset.escolha, d.valor);
    else if (d.fechar !== undefined) fechar();
  });

  um("#novo-plano").addEventListener("click", acoes.reiniciar);
  um("#retomar").addEventListener("click", () => ir("plano", aberto()));
  um("#baixar").addEventListener("click", baixar);
  window.addEventListener("beforeprint", () => {
    if (base && aba !== "historico") historico();
  });
  window.addEventListener("hashchange", lerAtalho);
  if ("ResizeObserver" in window) new ResizeObserver(grafico).observe(um("#moldura"));
  else window.addEventListener("resize", grafico);
  document.fonts?.ready.then(grafico);
  raiz.classList.add("pronta");
  return { acompanhar, focar, erro };
}
