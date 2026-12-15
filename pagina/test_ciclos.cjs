"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const c = require("../docs/assets/ciclos.js");
const h = require("../docs/assets/horizonte.js");
const p = require("../docs/assets/percurso.js");

function consulta(id = "M", ritmo = 20, ajustes = {}) {
  const s = { ...p.inicial(), ...ajustes };
  return c.votar(c.iniciar(), s, id, "igual", 500, ritmo);
}
const entrar = (s, plano) => c.receber(plano, s, "revisao");
function decidir(s, plano, obra = "moinho") {
  const recebido = entrar(s, plano);
  return s.ciclo === h.anos ? recebido : c.escolher(recebido, "obra", obra);
}

test("o voto de seis anos exige quórum e a maioria pode contrariar o visitante", () => {
  const s = p.inicial();
  const c0 = c.iniciar();
  assert.throws(() => entrar(s, c0), /diretrizes/);
  const pendente = c.votar(c0, s, "M", "igual", 240, 20);
  assert.equal(pendente.sequencia.diretriz, null);
  assert.equal(pendente.estado.meta, null);
  assert.throws(() => entrar(s, pendente.sequencia), /diretrizes/);
  assert.throws(() => c.votar(pendente.sequencia, s, "R", "igual", 500, 40), /consulta/);
  assert.throws(() => c.votar(pendente.sequencia, s, "R", "igual", 240, 20), /consulta/);
  const voto = c.votar(pendente.sequencia, s, "M", "R", 500, 20);
  const ata = voto.sequencia.ata;
  assert.deepEqual([ata.rodada, ata.M, ata.R, ata.plano], [2, 200, 299, "R"]);
  assert.equal(voto.estado.teto, 68);
  assert.equal(voto.sequencia.escolhas[0].obra, "rede");
  assert.throws(() => c.votar(voto.sequencia, voto.estado, "M", "igual", 500, 20));
  assert.throws(() => c.votar(c0, s, "M", "igual", 500, 30));
  assert.deepEqual(["M", "R"].map(v => consulta(v).sequencia.diretriz), ["M", "R"]);
});

test("a prioridade define etapas, horas e teto de energia para a mesma procura", () => {
  const m = h.proposta("M", 96);
  const r = h.proposta("R", 96);
  assert.deepEqual(m.calendario, ["moinho", "moinho", "rede", "rede"]);
  assert.deepEqual(r.calendario, ["rede", "rede", "moinho", "moinho"]);
  assert.deepEqual(m.metas, [1600, 1600, 1700, 1700, 1800, 1800]);
  assert.deepEqual(r.metas, [1600, 1600, 1600, 1600, 1700, 1700]);
  assert.deepEqual([m.horas, r.horas, m.reservaFinal, r.reservaFinal], [2400, 2400, 16, 20]);
  for (const id of ["M", "R"]) {
    const pronto = h.proposta(id, 108);
    assert.deepEqual(pronto.calendario, ["rede", "rede"]);
    assert.equal(pronto.horas, 1200);
    assert.equal(pronto.metas[0], 1700);
    assert.equal(pronto.metas[2], pronto.teto * 25);
  }
});

test("adiar a ampliação só altera o futuro e preserva a meta como referência", () => {
  const { estado: s, sequencia: seq } = consulta();
  const agora = entrar(s, seq);
  const original = h.projetar(agora.atual, agora);
  const pausa = c.escolher(agora, "obra", "pausa");
  const anos = h.projetar(pausa.atual, pausa);
  assert.deepEqual(anos[0], original[0]);
  assert.equal(anos[0].obraHoras, 600);
  assert.equal(anos[1].obraHoras, 0);
  assert.deepEqual(anos.map(a => a.meta), original.map(a => a.meta));
  assert.equal(anos[2].moinho, 96);
  assert.equal(anos[2].balanco.saldoMeta, -100 * h.dias);
  assert.equal(anos[2].balanco.semPao, (anos[2].pedido - 1600) * h.dias);
  const novo = c.encerrar(pausa, s);
  assert.equal(novo.estado.anterior.efeitos.obraSeguinte, "pausa");
  assert.equal(novo.sequencia.escolhas[1].obra, "pausa");
});

test("trocar de plano nunca muda a procura e uma meta alta não inventa pedidos", () => {
  for (const ritmo of [0, 20, 40]) for (const id of ["M", "R"]) {
    let { estado, sequencia } = consulta(id, ritmo);
    const proposta = h.proposta(id, 96);
    for (let i = 0; i < h.anos; i++) {
      assert.equal(estado.meta, proposta.metas[i]);
      const d = p.calcular(estado);
      assert.equal(d.demandaSul, 700 + i * ritmo);
      assert.equal(d.pedido, 1700 + i * ritmo);
      const plano = decidir(estado, sequencia, proposta.calendario[i + 1] || "pausa");
      for (const a of h.projetar(plano.atual, plano)) {
        assert.equal(a.pedido, 1700 + (a.ano - 1) * ritmo);
        assert.equal(a.meta, proposta.metas[a.ano - 1]);
        assert.ok(a.balanco.media <= Math.min(a.pedido, a.meta));
      }
      ({ estado, sequencia } = c.encerrar(plano, estado));
    }
    const final = h.projetar(sequencia.bases.at(-1), sequencia).at(-1);
    assert.equal(final.balanco.media, Math.min(final.pedido, final.meta));
    assert.equal(final.balanco.semPao, Math.max(0, final.pedido - final.meta) * h.dias);
    assert.equal(final.balanco.saldoMeta, Math.min(0, final.pedido - final.meta) * h.dias);
  }
});

test("a consulta não abre outro ciclo e só a revisão concluída libera decisões", () => {
  const { estado: s, sequencia: plano } = consulta();
  assert.throws(() => c.escolher(plano, "obra", "rede"), /consulta/);
  assert.throws(() => c.encerrar(plano, s), /percurso/);
  for (const etapa of p.etapas.slice(0, -1)) {
    assert.throws(() => c.receber(plano, s, etapa), /percurso/);
  }
  for (const trava of ["recurso", "sorteio"]) {
    assert.throws(() => c.receber(plano, s, "revisao", trava), /percurso/);
  }
  for (const caso of [{ lavagem: "consulta" }, { participacao: 240 }, { desvio: 3 }, { recebimento: "pendente" }]) {
    assert.throws(() => entrar({ ...s, ...caso }, plano), /execução/);
  }
  const atual = entrar(s, plano);
  assert.throws(() => entrar(s, atual), /percurso/);
  assert.throws(() => c.encerrar(atual, s), /investimento/);
  assert.throws(() => c.escolher(atual, "aumento", 100), /disponível/);
  assert.throws(() => c.encerrar(decidir(s, plano), { ...s, moinho: 108 }), /diverge/);
  assert.throws(() => c.escolher(atual, "obra", "outra"), /inválida/);
});

test("a consulta e as horas do percurso chegam à Central e a meta volta à nova minuta", () => {
  const { estado: s, sequencia: seq } = consulta("M", 40, { extras: 120, janela: 90, desvio: 3, aceite: "nao", jornada: 1 });
  const plano = decidir(s, seq, "pausa");
  const serie = h.projetar(plano.atual, plano);
  assert.equal(serie[0].balanco.hoje.tempoPao - serie[0].balanco.previsto.tempoPao, 5000);
  const { estado, sequencia } = c.encerrar(plano, s);
  assert.deepEqual(c.minuta(plano, s, serie), estado);
  assert.equal(estado.ciclo, 2);
  assert.equal(sequencia.fase, "percurso");
  assert.deepEqual(estado.anterior.efeitos.norte, [1000, 920]);
  assert.deepEqual(estado.anterior.efeitos.sul, [700, 740]);
  assert.equal(p.calcular(estado).pedido, 1660);
  assert.equal(estado.anterior.efeitos.paes, p.calcular(estado).original.total);
  assert.throws(() => c.encerrar(sequencia, estado), /percurso/);
  assert.throws(() => c.escolher(entrar(estado, sequencia), "aumento", 0), /disponível/);
});

test("uma inversão de prioridade mantém a mesma régua para comparar as obras", () => {
  for (const id of ["M", "R"]) {
    const { estado, sequencia } = consulta(id, 20, { lavagem: "integral" });
    const plano = entrar(estado, sequencia);
    const outra = id === "M" ? "rede" : "moinho";
    const alternativo = { ...plano, escolhas: [h.decisao(outra)] };
    const original = h.projetar(plano.atual, plano);
    const serie = h.projetar(plano.atual, alternativo, false, outra);
    assert.deepEqual(serie.map(a => a.meta), original.map(a => a.meta));
    assert.deepEqual(serie.map(a => a.pedido), original.map(a => a.pedido));
    assert.equal(serie[0].obra, outra);
    assert.equal(serie[1].obra, outra);
    assert.equal(serie.at(-1).balanco.media, original.at(-1).balanco.media);
  }
});

test("a autorização de trabalho muda a fila, a energia e o pão do ano seguinte", () => {
  const { estado: s, sequencia: seq } = consulta();
  const inicial = decidir(s, seq);
  const incidente = c.escolher(inicial, "incidente", "extras");
  const ajuste = c.escolher(incidente, "corte", 50);
  assert.throws(() => c.encerrar(ajuste, s), /ajuste/);
  for (const [voto, fila, energia, paes] of [["nao", 2, 62, 1550], ["sim", 0, 64, 1600]]) {
    const plano = c.escolher(ajuste, "equipe", voto);
    const { estado, sequencia } = c.encerrar(plano, s);
    assert.equal(estado.fila, fila);
    const d = p.calcular(estado);
    assert.equal(d.pedidosLavagem, 8 + fila);
    assert.equal(d.limiteB, energia);
    assert.equal(d.eleito.total, paes);
    const dois = entrar(estado, sequencia);
    const ano = h.projetar(dois.atual, dois)[1];
    assert.equal(ano.fila, fila);
    assert.equal(ano.balanco.previsto.roupa.pecas, d.eleito.roupa.pecas);
    assert.equal(ano.balanco.previsto.total, paes);
  }
  assert.equal(ajuste.escolhas[0].equipe, "");
});

test("uma votação pendente bloqueia o encerramento e uma mudança reabre as autorizações", () => {
  const { estado: s, sequencia: seq } = consulta("M", 20, { moinho: 108, lavagem: "integral" });
  let plano = decidir(s, seq, "rede");
  for (const [campo, valor] of [["incidente", "dois"], ["corte", 100], ["repetir", "ano"], ["peticao", "consulta"]]) {
    plano = c.escolher(plano, campo, valor);
  }
  assert.throws(() => c.encerrar(plano, s), /ajuste/);
  const votado = c.escolher(plano, "recurso", "sim");
  assert.equal(c.encerrar(votado, s).estado.ciclo, 2);
  const alterado = c.escolher(votado, "incidente", "normal").escolhas[0];
  assert.deepEqual(alterado, h.decisao("rede"));
});

test("seis decisões, duas obras e seis votos distintos preservam os balanços e impedem o ano 7", () => {
  let { estado: s, sequencia: plano } = consulta();
  const anteriores = [];
  for (const [i, obra] of ["moinho", "rede", "rede", "pausa", "pausa", null].entries()) {
    assert.equal(s.ciclo, i + 1);
    assert.equal(s.moinho, i < 2 ? 96 : 108);
    assert.equal(s.rede, i < 4 ? 80 : 88);
    s = { ...s, familias: [8, 12, 4][i % 3], voto: i % 2 ? "AB" : "BA", jornada: i % 2 };
    const aberto = entrar(s, plano);
    if (i < 5) {
      assert.throws(() => c.encerrar(aberto, s), /investimento/);
      if (i >= 1) assert.throws(() => c.escolher(aberto, "obra", "moinho"), /concluída/);
      if (i >= 3) assert.throws(() => c.escolher(aberto, "obra", "rede"), /concluída/);
    } else assert.throws(() => c.escolher(aberto, "obra", "rede"), /último ano/);
    const decidido = decidir(s, plano, obra);
    const serie = h.projetar(decidido.atual, decidido);
    assert.deepEqual(serie.slice(0, i), anteriores);
    assert.equal(serie[i].base.plano, i % 2 ? "A" : "B");
    assert.equal(serie[i].balanco.hoje.total, p.calcular(s).eleito.total);
    anteriores.push(serie[i]);
    const previa = c.minuta(decidido, s, serie);
    const novo = c.encerrar(decidido, s);
    plano = novo.sequencia;
    s = novo.estado;
    assert.equal(plano.fechados, i + 1);
    assert.equal(plano.bases.length, i + 1);
    assert.throws(() => c.escolher(plano, "obra", "pausa"), /consulta/);
    if (i < 5) assert.deepEqual(s, previa);
    else assert.equal(previa, null);
  }
  assert.equal(plano.fase, "final");
  assert.equal(s.ciclo, 6);
  assert.deepEqual(h.projetar(plano.bases.at(-1), plano), anteriores);
  assert.throws(() => entrar(s, plano), /percurso/);
  assert.throws(() => c.encerrar(plano, s), /percurso/);
});

test("a projeção preserva a autorização e a minuta seguinte consulta a equipe novamente", () => {
  const { estado: s, sequencia: seq } = consulta("M", 20, { moinho: 108, lavagem: "integral" });
  const plano = decidir(s, seq, "rede");
  const { estado, sequencia } = c.encerrar(plano, s);
  const efeitos = estado.anterior.efeitos;
  assert.equal(efeitos.projecao, 1700);
  assert.equal(efeitos.paes, 1600);
  assert.equal(estado.lavagem, "separada");
  assert.equal(p.calcular(estado).eleito.total, 1600);
  assert.equal(p.calcular({ ...estado, lavagem: "integral" }).eleito.total, efeitos.projecao);
  const pendente = { ...estado, lavagem: "consulta" };
  assert.throws(() => entrar(pendente, sequencia), /execução/);
});

test("a restauração da sessão mantém a decisão e rejeita divergências de ano ou capacidade", () => {
  const { estado: s, sequencia: seq } = consulta();
  const plano = decidir(s, seq);
  const formacao = { pessoas: [120, 80, 60, 40], atas: [{}] };
  const dados = { sequencia: plano, estado: s, atual: 17, formacao };
  assert.ok(c.valido(JSON.parse(JSON.stringify(dados))));
  assert.ok(!c.valido({ ...dados, atual: 4 }));
  assert.ok(!c.valido({ ...dados, formacao: { ...formacao, atas: [] } }));
  assert.ok(!c.valido({ ...dados, estado: { ...s, meta: 1700 } }));
  assert.ok(!c.valido({ ...dados, sequencia: { ...plano, diretriz: "R" } }));
  const novo = { ...c.encerrar(plano, s), atual: 6, formacao };
  assert.ok(c.valido(novo));
  assert.ok(!c.valido({ ...novo, estado: { ...novo.estado, moinho: 108 } }));
  assert.ok(!c.valido({ ...novo, estado: { ...novo.estado, ciclo: 3 } }));
  assert.ok(!c.valido({ ...novo, sequencia: { ...novo.sequencia, bases: [] } }));
});

test("a rede ampliada respeita os vinte ciclos da lavanderia mesmo com fila grande", () => {
  const s = { ...p.inicial(), ciclo: 4, moinho: 108, rede: 88, familias: 12, fila: 600 };
  const d = p.calcular(s);
  assert.equal(d.limiteB, 68);
  assert.equal(d.B.total, 1700);
  assert.equal(d.B.roupa.ciclos, 20);
  assert.equal(d.B.roupa.fila, 600);
  assert.equal(d.B.roupa.livre, 0);
});

function ocorrencia(evento, resposta, opcoes = consulta(), obra = "pausa") {
  const { estado, sequencia } = opcoes;
  let plano = decidir(estado, sequencia, obra);
  plano = c.escolher(plano, "evento", evento);
  if (resposta) plano = c.escolher(plano, "resposta", resposta);
  const anos = h.projetar(plano.atual, plano);
  return { estado, plano, anos, ano: anos[plano.fechados] };
}

test("não há sorteio durante a projeção e uma resposta pendente sobrevive à recarga", () => {
  assert.deepEqual([0, 0.38, 0.999999].map(h.sortear), ["farinha", "energia", "procura"]);
  assert.throws(() => h.sortear(1));
  const { estado, sequencia } = consulta();
  assert.throws(() => c.escolher(sequencia, "evento", "sortear"), /consulta/);
  const aberto = entrar(estado, sequencia);
  assert.equal(aberto.escolhas[0].evento, "nenhum");
  assert.throws(() => c.escolher(aberto, "resposta", "agir"), /inválida/);
  assert.throws(() => c.escolher(aberto, "evento", "outro"), /inválido/);
  const sorteio = c.receber(sequencia, estado, "revisao", null, true);
  const plano = c.escolher(sorteio, "obra", "rede");
  const dados = JSON.parse(JSON.stringify({ sequencia: plano, estado, atual: 17, formacao: { pessoas: [], atas: [{}] } }));
  assert.ok(c.valido(dados));
  assert.ok(h.eventos.includes(plano.escolhas[0].evento));
  assert.ok(plano.escolhas[0].sorteado);
  assert.deepEqual(h.projetar(plano.atual, plano), h.projetar(dados.sequencia.atual, dados.sequencia));
  assert.throws(() => c.encerrar(plano, estado), /imprevisto/);
  assert.throws(() => h.avancar(plano.atual, plano), /imprevisto/);
  assert.equal(c.faltaResposta(c.escolher(plano, "evento", "nenhum")), false);
  assert.equal(c.faltaResposta(c.escolher(plano, "resposta", "manter")), false);
});

test("farinha sai da reserva uma única vez, sem reescrever os anos fechados", () => {
  const um = ocorrencia("farinha", "agir");
  const [base, sem, com] = h.compararEvento(um.ano);
  assert.equal(base.balanco.soma, 480000);
  assert.equal(sem.balanco.soma, 477000);
  assert.equal(com.balanco.soma, 480000);
  assert.equal(com.balanco.estoqueFinal, 180000);
  assert.deepEqual([sem.serie[149].total, sem.serie[150].total, sem.serie[179].total, sem.serie[180].total], [1600, 1500, 1500, 1600]);
  assert.deepEqual(com.balanco, um.ano.balanco);
  assert.equal(um.anos[1].estoque, 180000);
  const dois = ocorrencia("farinha", "agir", c.encerrar(um.plano, um.estado));
  assert.equal(dois.ano.estoque, 180000);
  assert.equal(dois.ano.balanco.estoqueFinal, 0);
  assert.deepEqual(dois.anos[0], um.ano);
  const tres = ocorrencia("farinha", "", c.encerrar(dois.plano, dois.estado));
  assert.equal(tres.ano.estoque, 0);
  assert.ok(!h.podeAgir(tres.ano));
  assert.throws(() => c.escolher(tres.plano, "resposta", "agir"), /viável/);
  const encerrado = c.encerrar(c.escolher(tres.plano, "resposta", "manter"), tres.estado);
  assert.equal(encerrado.estado.anterior.efeitos.estoque, 0);
  assert.deepEqual(h.projetar(tres.plano.atual, tres.plano)[0], um.ano);
});

test("o plantão antecipa a volta da rede e só a fila real chega à minuta", () => {
  for (const [resposta, fila, horas] of [["manter", 240, 0], ["agir", 40, 40]]) {
    const { ano, estado, plano, anos } = ocorrencia("energia", resposta, consulta(), "moinho");
    const [base, sem, com] = h.compararEvento(ano);
    assert.equal(ano.balanco.horasReparo, horas);
    assert.equal(ano.obraHoras, 600);
    assert.equal(ano.balanco.fila, fila);
    assert.equal(ano.balanco.pecas, base.balanco.pecas - 10 * fila);
    assert.equal(sem.serie[155].rede, 72);
    assert.equal(com.serie[154].rede, 72);
    assert.equal(com.serie[155].rede, 80);
    assert.equal(anos[1].balanco.horasReparo, 0);
    assert.equal(anos[1].fila, fila);
    const novo = c.encerrar(plano, estado);
    assert.equal(novo.estado.fila, fila);
    assert.equal(novo.estado.anterior.efeitos.horasReparo, horas);
    assert.equal(novo.sequencia.escolhas[1].evento, "nenhum");
    assert.equal(novo.estado.rede, 80);
    assert.equal(novo.estado.meta, 1600);
  }
});

test("novos pedidos mudam a demanda desde o dia 151 e a votação só muda a partilha no dia 171", () => {
  for (const id of ["M", "R"]) for (const ritmo of [0, 20, 40]) {
    const um = ocorrencia("procura", "agir", consulta(id, ritmo));
    const [base, sem, com] = h.compararEvento(um.ano);
    const r = um.ano.balanco;
    assert.equal(r.demandaMedia, 1750);
    assert.equal(sem.balanco.demandaMedia, 1750);
    assert.equal(r.pedidosPao, base.balanco.pedidosPao + 15000);
    assert.equal(r.soma, sem.balanco.soma);
    assert.equal(r.realocado, 13000);
    assert.equal(r.faltaNorte, sem.balanco.faltaNorte + r.realocado);
    assert.equal(r.faltaSul, sem.balanco.faltaSul - r.realocado);
    assert.equal(r.semPao, 45000);
    assert.equal(r.saldoMeta, 0);
    assert.equal(com.serie[149].pedidosSul, 700);
    assert.equal(com.serie[150].pedidosSul, 800);
    assert.equal(com.serie[169].sul, 600);
    assert.equal(com.serie[170].sul, 700);
    assert.equal(um.anos[1].demandaSul, 800 + ritmo);
    assert.equal(um.anos[5].demandaSul, 800 + 5 * ritmo);
    const dois = c.encerrar(um.plano, um.estado);
    assert.equal(p.calcular(dois.estado).demandaSul, 800 + ritmo);
    assert.equal(dois.estado.anterior.efeitos.novosSul, 100);
    const proximo = ocorrencia("procura", "manter", dois);
    assert.equal(proximo.anos[2].demandaSul, 900 + 2 * ritmo);
    assert.deepEqual(proximo.anos[0], um.ano);
    assert.equal(proximo.ano.balanco.realocado, 0);
    const tres = c.encerrar(proximo.plano, proximo.estado);
    assert.equal(p.calcular(tres.estado).demandaSul, 900 + 2 * ritmo);
    assert.ok(c.valido({ ...tres, formacao: { pessoas: [], atas: [{}] }, atual: 6 }));
  }
});

test("a correção do início do ano reabre a resposta, o investimento seguinte a preserva", () => {
  const { plano } = ocorrencia("energia", "agir");
  const obra = c.escolher(plano, "obra", "moinho");
  assert.equal(obra.escolhas[0].resposta, "agir");
  const extra = c.escolher(obra, "incidente", "extras");
  assert.equal(extra.escolhas[0].evento, "energia");
  assert.ok(c.faltaResposta(extra));
  const ajuste = c.escolher(extra, "corte", 50);
  assert.throws(() => c.escolher(ajuste, "resposta", "manter"), /ajuste/);
  const aprovado = c.escolher(ajuste, "equipe", "sim");
  const pronto = c.escolher(aprovado, "resposta", "agir");
  assert.ok(!c.faltaResposta(pronto));
  assert.equal(pronto.escolhas[0].equipe, "sim");
  assert.ok(c.faltaResposta(c.escolher(pronto, "evento", "farinha")));
});

test("seis imprevistos preservam o passado, a fila, a reserva e a procura a cada recarga", () => {
  const roteiro = [
    ["farinha", "agir", "moinho"], ["procura", "agir", "rede"],
    ["energia", "agir", "rede"], ["farinha", "agir", "pausa"],
    ["procura", "manter", "pausa"], ["energia", "agir", null],
  ];
  let ciclo = consulta();
  const anteriores = [];
  const formacao = { pessoas: [], atas: [{}] };
  for (const [i, [evento, resposta, obra]] of roteiro.entries()) {
    const { estado, plano } = ocorrencia(evento, "", ciclo, obra);
    assert.ok(c.faltaResposta(plano));
    assert.throws(() => c.encerrar(plano, estado), /imprevisto/);
    const decisao = c.escolher(plano, "resposta", resposta);
    const serie = h.projetar(decisao.atual, decisao);
    assert.deepEqual(serie.slice(0, i), anteriores);
    const ano = serie[i];
    assert.equal(ano.estoque, i ? anteriores[i - 1].balanco.estoqueFinal : 360000);
    assert.equal(ano.fila, i ? anteriores[i - 1].balanco.fila : 0);
    assert.equal(ano.demandaSul, 700 + 20 * i + (i > 1 ? 100 : 0) + (i > 4 ? 100 : 0));
    anteriores.push(ano);
    ciclo = JSON.parse(JSON.stringify(c.encerrar(decisao, estado)));
    assert.ok(c.valido({ ...ciclo, formacao, atual: i === 5 ? 17 : 6 }));
  }
  assert.equal(ciclo.sequencia.fase, "final");
  // A fila do ano 3 exige mais energia para lavar no ano 4. Com 1.550
  // pães por dia, cobrir 50 × 30 pães consome só 90 kg da reserva.
  assert.equal(anteriores[2].balanco.fila, 40);
  assert.equal(anteriores[3].total, 1550);
  assert.deepEqual(anteriores.map(a => a.balanco.estoqueFinal), [180000, 180000, 180000, 90000, 90000, 90000]);
  assert.deepEqual(h.projetar(ciclo.sequencia.bases.at(-1), ciclo.sequencia), anteriores);
});

test("cada trajetória respeita as cestas, os fornos, a farinha, a rede e as contas anuais", () => {
  for (const id of ["M", "R"]) for (const voto of ["AB", "BA"]) {
    for (const moinho of [96, 108]) for (const familias of [4, 8, 12]) {
      for (const [norte, sul, lavagem] of [[350, 200, "integral"], [450, 300, "separada"]]) {
        const opcoes = consulta(id, 20, { voto, moinho, familias, norte, sul, lavagem, emenda: 0 });
        for (const evento of h.eventos) {
          const { ano } = ocorrencia(evento, "", opcoes);
          const trajetorias = h.compararEvento(ano);
          const inicio = trajetorias[0].serie.slice(0, 150);
          for (const { serie, balanco: r } of trajetorias) {
            assert.equal(serie.length, 300);
            assert.deepEqual(serie.slice(0, 150), inicio);
            let estoque = ano.estoque;
            for (const d of serie) {
              assert.ok(d.norte >= ano.base.piso && d.norte <= p.forno.norte);
              assert.ok(d.sul >= ano.base.pisoSul && d.sul <= p.forno.sul);
              assert.equal(d.norte + d.sul, d.total);
              assert.ok(d.total * 60 <= Math.round(d.farinha * 1000));
              assert.ok(d.wh + 1000 * d.ciclos <= d.rede * 1000);
              assert.ok(d.ciclos >= p.abrigo && d.ciclos <= 20);
              assert.ok(d.estoque >= 0 && d.estoque <= estoque);
              estoque = d.estoque;
            }
            assert.equal(estoque, r.estoqueFinal);
            assert.equal(r.faltaNorte + r.faltaSul, r.semPao);
            assert.equal(r.pedidosPao - r.soma, r.semPao);
            assert.equal(r.pecas / p.pecasPorLote - 300 * p.abrigo + r.fila, r.recebidos);
          }
        }
      }
    }
  }
});

test("a queda de energia pode afetar o pão, a roupa ou apenas a folga da rede", () => {
  const [normal, sem, com] = h.compararEvento(ocorrencia("energia", "agir", consulta("M", 20, { voto: "AB" })).ano);
  assert.equal(sem.balanco.filaDias, 0);
  assert.equal(com.balanco.pecas, normal.balanco.pecas);
  assert.equal(sem.balanco.soma, 474000);
  assert.equal(com.balanco.soma, 479000);
  assert.equal(com.balanco.horasReparo, 40);
  const folga = consulta("M", 20, { voto: "BA", familias: 4 });
  folga.estado.cotaPao = 60; // Pacto entre setores após o voto das diretrizes.
  const casos = h.compararEvento(ocorrencia("energia", "manter", folga).ano);
  assert.deepEqual(casos.map(x => x.serie[155].rede), [80, 72, 80]);
  for (const { balanco: r } of casos) {
    assert.equal(r.filaDias, 0);
    assert.equal(r.soma, 450000);
    assert.equal(r.pecas, 36000);
  }
  const semUso = ocorrencia("farinha", "", folga);
  assert.ok(!h.podeAgir(semUso.ano));
  assert.throws(() => c.escolher(semUso.plano, "resposta", "agir"), /viável/);
  assert.equal(semUso.ano.balanco.estoqueFinal, 360000);
});

test("um ano salvo antes dos imprevistos continua sem sorteio e com os mesmos resultados", () => {
  const { estado, sequencia } = consulta();
  const plano = decidir(estado, sequencia);
  const [anterior] = h.projetar(plano.atual, plano);
  const escolha = plano.escolhas[0];
  delete escolha.evento;
  delete escolha.resposta;
  delete escolha.sorteado;
  assert.ok(c.valido({ estado, sequencia: plano, formacao: { pessoas: [], atas: [{}] }, atual: 17 }));
  assert.equal(c.faltaResposta(plano), false);
  const ciclo = c.encerrar(plano, estado);
  assert.equal(ciclo.estado.anterior.efeitos.evento, "nenhum");
  assert.equal(ciclo.estado.adicionalSul, 20);
  assert.deepEqual(h.projetar(plano.atual, plano)[0].balanco, anterior.balanco);
});

function ajusteVotado() {
  const { estado, sequencia } = consulta();
  let plano = decidir(estado, sequencia);
  for (const [campo, valor] of [
    ["incidente", "extras"], ["corte", 100], ["equipe", "sim"], ["repetir", "ano"],
    ["peticao", "consulta"], ["recurso", "sim"], ["evento", "energia"], ["resposta", "agir"],
  ]) plano = c.escolher(plano, campo, valor);
  return { estado, plano };
}

test("repetir a opção marcada preserva a votação, o plantão e o balanço anual", () => {
  const { estado, plano } = ajusteVotado();
  for (const [campo, valor] of [
    ["incidente", "extras"], ["corte", "100"], ["equipe", "sim"], ["repetir", "ano"],
    ["peticao", "consulta"], ["recurso", "sim"],
  ]) {
    const clicado = c.escolher(plano, campo, valor);
    const r = h.projetar(clicado.atual, clicado)[0].balanco;
    assert.equal(r.regra.inicio, 38, campo);
    assert.equal(r.soma, 453600, campo);
    assert.equal(r.horasReparo, 40, campo);
    assert.equal(c.encerrar(clicado, estado).estado.fila, 0, campo);
  }
});

test("repetir a opção de um dia mantém o imprevisto resolvido", () => {
  const { plano } = ajusteVotado();
  const dia = c.escolher(plano, "repetir", "dia");
  const resolvido = c.escolher(dia, "resposta", "agir");
  assert.equal(c.faltaResposta(c.escolher(resolvido, "repetir", "dia")), false);
});

test("mudar de fato o ajuste exige rever o imprevisto e só invalida decisões dependentes", () => {
  const { estado, plano } = ajusteVotado();
  for (const [campo, valor] of [["equipe", "nao"], ["repetir", "dia"], ["peticao", "prazo"], ["recurso", "nao"]]) {
    const alterado = c.escolher(plano, campo, valor);
    assert.ok(c.faltaResposta(alterado), campo);
    assert.equal(alterado.escolhas[0].evento, "energia");
    assert.equal(alterado.obraSeguinte, "moinho");
    assert.throws(() => c.encerrar(alterado, estado), /imprevisto/);
  }
});
