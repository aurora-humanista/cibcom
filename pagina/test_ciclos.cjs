"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const c = require("../docs/assets/ciclos.js");
const h = require("../docs/assets/horizonte.js");
const p = require("../docs/assets/percurso.js");

const entrar = (s = p.inicial(), plano = c.iniciar()) => c.receber(plano, s, "revisao");
function decidir(s, plano, obra = "moinho", aumento = 100) {
  const recebido = entrar(s, plano);
  const metas = plano.fechados ? recebido : c.escolher(recebido, "aumento", aumento);
  return c.escolher(metas, "obra", obra);
}

test("a consulta não abre outro ciclo e só a revisão concluída libera decisões", () => {
  const s = p.inicial();
  const plano = c.iniciar();
  assert.throws(() => c.escolher(plano, "obra", "rede"), /consulta/);
  assert.throws(() => c.encerrar(plano, s), /percurso/);
  for (const etapa of p.etapas.slice(0, -1)) {
    assert.throws(() => c.receber(plano, s, etapa), /percurso/);
  }
  for (const trava of ["recurso", "sorteio"]) {
    assert.throws(() => c.receber(plano, s, "revisao", trava), /percurso/);
  }
  for (const caso of [{ lavagem: "consulta" }, { participacao: 240 }, { desvio: 3 }, { recebimento: "pendente" }]) {
    assert.throws(() => entrar({ ...s, ...caso }), /execução/);
  }
  const atual = entrar(s);
  assert.throws(() => entrar(s, atual), /percurso/);
  assert.throws(() => c.encerrar(atual, s), /meta/);
  assert.throws(() => c.encerrar(c.escolher(atual, "obra", "rede"), s), /meta/);
  assert.throws(() => c.encerrar(c.escolher(atual, "aumento", 100), s), /investimento/);
  assert.throws(() => c.encerrar(decidir(s, plano), { ...s, moinho: 108 }), /diverge/);
  assert.throws(() => c.escolher(atual, "obra", "outra"), /inválida/);
  assert.throws(() => c.escolher(atual, "aumento", 999), /inválida/);
});

test("a consulta e as horas do percurso chegam à Central e a meta volta à nova minuta", () => {
  const s = { ...p.inicial(), extras: 120, janela: 90, desvio: 3, aceite: "nao", jornada: 1 };
  const plano = decidir(s, c.iniciar(), "pausa", 200);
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

test("a autorização de trabalho muda a fila, a energia e o pão do ano seguinte", () => {
  const s = p.inicial();
  const inicial = decidir(s, c.iniciar());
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
  const s = { ...p.inicial(), moinho: 108, lavagem: "integral" };
  let plano = decidir(s, c.iniciar(), "rede");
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
  let plano = c.iniciar();
  let s = p.inicial();
  const anteriores = [];
  for (const [i, obra] of ["moinho", "moinho", "rede", "rede", "pausa", "pausa"].entries()) {
    assert.equal(s.ciclo, i + 1);
    assert.equal(s.moinho, i < 2 ? 96 : 108);
    assert.equal(s.rede, i < 4 ? 80 : 88);
    s = { ...s, familias: [8, 12, 4][i % 3], voto: i % 2 ? "AB" : "BA", jornada: i % 2 };
    const aberto = entrar(s, plano);
    if (i) assert.throws(() => c.encerrar(aberto, s), /investimento/);
    if (i >= 2) assert.throws(() => c.escolher(aberto, "obra", "moinho"), /concluída/);
    if (i >= 4) assert.throws(() => c.escolher(aberto, "obra", "rede"), /concluída/);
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
  const s = { ...p.inicial(), moinho: 108, lavagem: "integral" };
  const plano = decidir(s, c.iniciar(), "rede");
  const { estado, sequencia } = c.encerrar(plano, s);
  const efeitos = estado.anterior.efeitos;
  assert.equal(efeitos.projecao, 1700);
  assert.equal(efeitos.paes, 1600);
  assert.equal(estado.lavagem, "separada");
  assert.equal(p.calcular(estado).eleito.total, 1600);
  assert.equal(p.calcular({ ...estado, lavagem: "integral" }).eleito.total, efeitos.projecao);
  const consulta = { ...estado, lavagem: "consulta" };
  assert.throws(() => entrar(consulta, sequencia), /execução/);
});

test("a restauração da sessão mantém a decisão e rejeita divergências de ano ou capacidade", () => {
  const s = p.inicial();
  const plano = decidir(s, c.iniciar());
  const formacao = { pessoas: [120, 80, 60, 40], atas: [{}] };
  const dados = { sequencia: plano, estado: s, atual: 17, formacao };
  assert.ok(c.valido(JSON.parse(JSON.stringify(dados))));
  assert.ok(!c.valido({ ...dados, atual: 4 }));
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
