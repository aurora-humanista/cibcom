/* O plano de seis anos acompanha quantidades físicas e horas em dias de operação.
   Planos fechados são reproduzidos pelas decisões de cada ano, sem sorteios. */
"use strict";
const Horizonte = ((p, urna) => {
  const anos = 6;
  const dias = 300;
  const prazo = 15;
  const votacao = 20;
  const limiar = 5;
  const minimo = Math.ceil(p.lei.eleitores * p.lei.assinaturas / 100);
  const obras = ["moinho", "rede"];
  const etapasObra = 2;
  const horasObra = 600;
  const mil = x => Math.round(x * 1000);

  // Totais do ano observado. Os cálculos das demais etapas mantêm seus próprios dados.
  function retrato(s, d) {
    if (d.bloqueio || !d.eleito) throw new Error("Conclua a execução do plano.");
    return {
      ciclo: s.ciclo, plano: d.plano, moinho: s.moinho, rede: s.rede, teto: s.teto,
      limite: d.plano === "B" ? s.cotaPao ?? s.teto : s.teto,
      piso: d.piso, pisoSul: d.pisoSul, demanda: d.demanda, demandaSul: d.demandaSul,
      norte: d.eleito.norte, sul: d.eleito.sul, familias: s.familias, fila: s.fila,
      pares: d.plano === "B" ? p.autorizacao[s.lavagem] : 0, ajuste: mil(d.total - d.previsto) / 1000,
      revisao: d.revisao, confirmado: d.confirmado, retirados: d.piso + d.extras,
    };
  }

  // Leitura dos endereços com quantidades agregadas da versão anterior.
  function codigo(s, d) {
    if (d.bloqueio || !d.eleito) throw new Error("Conclua a execução do plano.");
    return [1, s.ciclo, d.plano, s.moinho, s.teto, d.plano === "B" ? d.limiteB : s.teto,
      d.piso, d.pisoSul, d.demanda, d.demandaSul, d.eleito.norte, d.eleito.sul,
      s.familias, d.plano === "B" ? p.autorizacao[s.lavagem] : 0,
      mil(d.total - d.previsto) / 1000, d.revisao].join(".");
  }

  function ler(texto) {
    if (typeof texto !== "string" || texto.length > 110) return null;
    const dados = texto.split(".");
    if (dados.length !== 16 || dados[0] !== "1" || !["A", "B"].includes(dados[2]) ||
        dados.some((v, i) => i !== 2 && !/^-?\d{1,6}$/.test(v))) return null;
    const [, ciclo, plano, moinho, teto, limite, piso, pisoSul, demanda, demandaSul,
      norte, sul, familias, pares, ajuste, revisao] = dados.map((v, i) => i === 2 ? v : Number(v));
    if (ciclo < 1 || ![96, 108].includes(moinho) || ![64, 72].includes(teto) ||
        limite > teto || limite < 60 || limite % 2 ||
        ![700, 800, 900].includes(piso) || ![400, 500, 600].includes(pisoSul) ||
        demanda < piso || demanda > piso + 600 || demandaSul !== pisoSul + p.sulAvulsos ||
        norte < piso || norte > Math.min(demanda, p.forno.norte) ||
        sul < pisoSul || sul > Math.min(demandaSul, p.forno.sul) ||
        ![4, 8, 12].includes(familias) || ![0, 2, 4].includes(pares) ||
        (plano === "A" && (pares || limite !== teto)) ||
        ajuste < -2 || ajuste > 6 || revisao < piso || revisao > piso + 600) return null;
    const base = { ciclo, plano, moinho, teto, limite, piso, pisoSul, demanda, demandaSul,
      norte, sul, familias, pares, ajuste, revisao };
    if (norte + sul > capacidade(base, moinho, p.energiaComum)) return null;
    return base;
  }

  function exemplo(triagem = false) {
    const s = { ...p.inicial(), moinho: triagem ? 108 : 96, lavagem: "integral" };
    return ler(codigo(s, p.calcular(s)));
  }

  function decisao(obra = "moinho") {
    return { obra, incidente: "normal", corte: 0, equipe: "", repetir: false, recurso: "" };
  }

  function iniciar(base, triagem = false) {
    const primeira = decisao(base.moinho === 108 ? "rede" : "moinho");
    if (triagem) primeira.incidente = "dois";
    return { aumento: 100, fechados: 0, escolhas: [primeira] };
  }

  function valido(plano) {
    return plano && [0, 100, 200].includes(plano.aumento) &&
      Number.isInteger(plano.fechados) && plano.fechados >= 0 && plano.fechados <= anos &&
      Array.isArray(plano.escolhas) && plano.escolhas.length === Math.min(plano.fechados + 1, anos) &&
      plano.escolhas.every(e => e && [...obras, "pausa"].includes(e.obra) &&
        ["normal", "dois", "zero", "extras"].includes(e.incidente) &&
        [0, 50, 100].includes(e.corte) && ["", "sim", "nao"].includes(e.equipe) &&
        typeof e.repetir === "boolean" && ["", "prazo", "consulta", "sim", "nao"].includes(e.recurso));
  }

  function capacidade(b, moinho, energia) {
    const teto = Math.min(b.limite, energia - (b.plano === "A" ? 16 : p.abrigo));
    return Math.min(Math.floor(moinho * 1000 / 60), teto * 25, p.forno.norte + p.forno.sul);
  }

  // A produção confirmada de pão é o piso mais os avulsos. Os pedidos
  // de roupa do dia anterior entram antes das novas inscrições.
  function programa(b, ano, aumento, rede, moinho, fila, distancia) {
    const demanda = distancia === 0 ? b.demanda : b.revisao;
    const demandaSul = b.demandaSul + distancia * aumento / (anos - 1);
    const maximo = capacidade(b, moinho, rede);
    let { norte, sul } = b;
    if (distancia > 0 || norte + sul > maximo) {
      const reservado = p.reserva(rede, b.familias, fila, b.pares);
      const teto = distancia > 0 ? Math.min(maximo, reservado * 25) : maximo;
      sul = Math.min(demandaSul, p.forno.sul, teto - b.piso);
      norte = Math.min(demanda, p.forno.norte, teto - sul);
    }
    return { ano, base: b, projetado: distancia > 0, rede, moinho, maximo, norte, sul, total: norte + sul, pedido: demanda + demandaSul,
      demanda, demandaSul, livre: norte + sul - b.piso - b.pisoSul, fila };
  }

  function pao(b, a, corte) {
    // Os pisos são intocáveis. A redução incide nos avulsos do Norte e depois nos do Sul.
    const norte = Math.max(b.piso, a.norte - corte);
    const sul = a.total - corte - norte;
    const total = norte + sul;
    const horas = p.conta(norte, b.plano === "B").total + p.conta(sul, false).total;
    return { norte, sul, total, wh: total * 40, tempo: mil(horas) };
  }

  function lavagem(wh, pedidos, pares, turno = Infinity) {
    const disponivel = Math.min(wh, 20000);
    let atendiveis = Math.min(pedidos, 20 - p.abrigo + pares);
    let r = p.lavar(disponivel, atendiveis, pares);
    while (mil(r.direto) > turno && atendiveis > 0) {
      r = p.lavar(disponivel, --atendiveis, pares);
    }
    return { ...r, fila: pedidos - r.familias, livre: (wh - 1000 * r.ciclos) / 1000 };
  }

  function dia(b, a, pedidos, pares, corte = 0, turno = Infinity, ajuste = 0) {
    const padarias = pao(b, a, corte);
    const roupa = lavagem(a.rede * 1000 - padarias.wh, pedidos, pares, turno);
    const tempoPao = padarias.tempo + mil(ajuste);
    return { ...padarias, tempoPao, roupa, corte, pedidos, horas: (tempoPao + mil(roupa.horas)) / 1000 };
  }

  function voto(aceitar) {
    // Mesma cédula do município. A muda a divisão, B mantém a anterior.
    const cedulas = [...Array(249).fill("AB"), ...Array(249).fill("BA"), "", aceitar ? "AB" : "BA"];
    return urna.apurar(["A", "B"], cedulas, 1, p.lei).plano === "A";
  }

  function despacho(a, e, alternativa, previsto) {
    const corte = alternativa.corte;
    const equipe = corte > 0 && (mil(alternativa.roupa.direto) > mil(previsto.roupa.direto) ||
      alternativa.roupa.pares > previsto.roupa.pares);
    const aprovado = !equipe || e.equipe === "sim";
    const relativo = corte * 100 / a.total;
    // A autorização diária é parte do plano. O limiar vale para uma alteração prolongada.
    const repetir = aprovado && corte > 0 && e.repetir;
    const excecao = repetir && corte * 100 > a.total * limiar;
    const votado = excecao && ["sim", "nao"].includes(e.recurso);
    const pendente = (equipe && !e.equipe) || (excecao && !votado && e.recurso !== "prazo");
    const continua = repetir && (!excecao || e.recurso === "prazo" || (votado && voto(e.recurso === "sim")));
    const inicio = continua ? 3 + (excecao ? prazo + (votado ? votacao : 0) : 0) : null;
    return { equipe, aprovado, relativo, repetir, excecao, votado, pendente, inicio };
  }

  function executar(b, a, escolha) {
    const primeiro = a.fila + b.familias;
    const previsto = dia(b, a, primeiro, b.pares);
    const pares = escolha.incidente === "zero" ? 0 :
      escolha.incidente === "dois" ? Math.min(2, b.pares) : b.pares;
    const extras = escolha.incidente === "extras" ? 2 : 0;
    const hoje = dia(b, a, primeiro, pares, 0, Infinity, a.projetado ? 0 : b.ajuste);
    const pendencias = hoje.roupa.fila + extras;
    const entrada = pendencias + b.familias;
    const turno = mil(previsto.roupa.direto);
    const opcoes = [0, 50, 100].filter(c => c <= a.livre)
      .map(c => dia(b, a, entrada, pares, c, c ? Infinity : turno));
    const alternativa = opcoes.find(op => op.corte === escolha.corte) || opcoes[0];
    const regra = despacho(a, escolha, alternativa, previsto);
    const corte = regra.aprovado ? alternativa.corte : 0;
    const combinado = corte ? Math.max(turno, mil(alternativa.roupa.direto)) : turno;
    const amanha = dia(b, a, entrada, pares, corte, combinado);
    let fila = amanha.roupa.fila;
    let soma = hoje.total + amanha.total;
    let pecas = hoje.roupa.pecas + amanha.roupa.pecas;
    let horas = mil(hoje.horas) + mil(amanha.horas);
    let pico = Math.max(pendencias, fila);
    let filaDias = pendencias + fila;
    // Só os dias 1 e 2 têm uma medição ou decisão especial. Nos demais, a
    // mesma técnica e a mesma escala se repetem até uma revisão autorizada.
    for (let i = 3; i <= dias; i++) {
      const usa = regra.inicio !== null && i >= regra.inicio;
      const lote = dia(b, a, fila + b.familias, pares, usa ? corte : 0, usa ? combinado : turno);
      fila = lote.roupa.fila;
      pico = Math.max(pico, fila);
      filaDias += fila;
      soma += lote.total;
      pecas += lote.roupa.pecas;
      horas += mil(lote.horas);
    }
    const recebidos = a.fila + dias * b.familias + extras;
    return { previsto, hoje, pendencias, entrada, extras, opcoes, alternativa, amanha, regra, pares,
      fila, pico, filaDias, recebidos, soma, pecas, horas: horas / 1000,
      media: soma / dias, mediaRoupa: pecas / dias, semPao: a.pedido * dias - soma };
  }

  function projetar(b, plano, semObras = false) {
    const bases = plano.bases || [];
    const inicio = bases[0] || b;
    const andamento = { moinho: inicio.moinho === 108 ? etapasObra : 0, rede: 0 };
    let fila = 0;
    const resultados = [];
    for (let i = 0; i < anos; i++) {
      const e = plano.escolhas[i] || decisao(plano.escolhas.at(-1).obra);
      const moinho = andamento.moinho === etapasObra ? 108 : 96;
      const rede = p.energiaComum + (andamento.rede === etapasObra ? 8 : 0);
      // Anos encerrados usam a própria votação. Só a projeção dos anos
      // futuros repete o plano atual, com o acréscimo de procura do Sul.
      const dados = bases[i] || b;
      const distancia = Math.max(0, i - bases.length);
      const a = programa(dados, i + 1, plano.aumento, rede, moinho, fila, distancia);
      const ordem = e.obra === "rede" ? ["rede", "moinho"] : obras;
      const obra = !semObras && e.obra !== "pausa" && ordem.find(nome => andamento[nome] < etapasObra);
      const balanco = executar(dados, a, e);
      if (obra) andamento[obra]++;
      resultados.push({ ...a, obra: obra || null, etapa: obra ? andamento[obra] : 0,
        andamento: { ...andamento }, obraHoras: obra ? horasObra : 0, escolha: { ...e }, balanco });
      fila = balanco.fila;
    }
    return resultados;
  }

  function avancar(b, plano) {
    if (!valido(plano) || plano.fechados >= anos) throw new Error("Os seis anos já foram fechados.");
    const atual = projetar(b, plano)[plano.fechados];
    if (atual.balanco.regra.pendente) throw new Error("Conclua a decisão sobre o ajuste.");
    const fechados = plano.fechados + 1;
    const escolhas = plano.escolhas.slice();
    if (fechados < anos) escolhas.push(decisao(atual.escolha.obra));
    return { ...plano, fechados, escolhas };
  }

  return { anos, dias, prazo, votacao, limiar, minimo, horasObra, etapasObra,
    codigo, ler, retrato, exemplo, decisao, iniciar, valido, projetar, avancar };
})(typeof module === "undefined" ? Percurso : require("./percurso.js"),
   typeof module === "undefined" ? Votacao : require("./votacao.js"));
if (typeof module !== "undefined") module.exports = Horizonte;
