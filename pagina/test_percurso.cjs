"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { inicial, preparar, calcular, proxima, quorum, forno } = require("../docs/assets/percurso.js");
const caso = mudancas => calcular({ ...inicial(), ...mudancas });

test("dois bairros, 1.700 pedidos e 1.600 pães possíveis", () => {
  const d = caso({});
  assert.deepEqual([d.piso, d.pisoSul, d.avulsos, d.demanda, d.demandaSul], [800, 500, 200, 1000, 700]);
  assert.deepEqual(d.necessario, { farinha: 102, energia: 68 });
  assert.deepEqual([d.pedido, d.capacidade, d.A.norte, d.A.sul], [1700, 1600, 900, 700]);
  assert.deepEqual([d.B.norte, d.B.sul, d.B.lavanderia], [1000, 600, 16]);
  assert.deepEqual([d.A.horas, d.B.horas, d.previsto], [64, 62, 33]);
});

test("as obras só ampliam o atendimento quando sobra energia", () => {
  const d = caso({ moinho: 108 });
  assert.deepEqual([d.capacidade, d.A.total, d.B.total, d.A.lavanderia, d.B.lavanderia], [1800, 1600, 1700, 16, 12]);
  assert.equal(d.transferida, 0);
  const teto = caso({ moinho: 108, teto: 64 });
  assert.equal(teto.capacidade, 1600);
  assert.deepEqual(teto.B, caso({}).B);
});

test("as cestas, a exposição e a consulta têm origens diferentes", () => {
  assert.equal(caso({ norte: 350 }).piso, 700);
  assert.equal(caso({ sul: 300 }).pisoSul, 600);
  assert.equal(caso({ periodo: 1 }).demanda, 900);
  assert.equal(caso({ periodo: 0, observadas: 0 }).demanda, 1000);
  assert.equal(caso({ periodo: 0, observadas: 50 }).avulsos, 200);
});

test("a emenda pode ser integral, adaptada ou recusada, sem mudar A", () => {
  const original = caso({ emenda: 0 });
  for (const emenda of [0, 50, 100, 200]) {
    const d = caso({ emenda });
    assert.deepEqual(d.A, original.A);
    assert.deepEqual(d.original, original.B);
    assert.equal(d.transferida, Math.min(emenda, 100));
    assert.equal(d.B.total, d.original.total);
  }
  assert.equal(caso({ emenda: 200, norte: 350, sul: 200 }).transferida, 0);
});

test("a votação é municipal e a cédula individual só desempata quando há empate", () => {
  for (const voto of ["AB", "BA"]) {
    const d = caso({ voto });
    assert.equal(d.plano, voto[0]);
    assert.equal(d.ata.linhas[voto[0]].contra[voto[1]], 250);
    assert.equal(d.ata.linhas[voto[1]].contra[voto[0]], 249);
    assert.equal(d.ata.n, 500);
    assert.equal(caso({ voto, maioria: "A" }).plano, "A");
    assert.equal(caso({ voto, maioria: "B" }).plano, "B");
  }
  const a = caso({ voto: "AB" });
  assert.deepEqual([a.lote, a.farinha, a.energia, a.previsto, a.eleito.horario], [900, 54, 36, 33.5, "10h"]);
  assert.equal(caso({}).eleito.horario, "8h");
});

test("sem quórum não há ordem. Uma segunda rodada pode conceder mandato", () => {
  const d = caso({ participacao: 240 });
  assert.equal(quorum, 300);
  assert.equal(d.ata.tipo, "revisao");
  assert.equal(d.bloqueio, "votacao");
  assert.equal(d.lote, undefined);
  assert.equal(caso({ rodada: 2 }).plano, "B");
});

test("o redespacho distingue folga, pedido de consentimento, aceite e recusa", () => {
  assert.equal(caso({ desvio: 1, folga: 1 }).total, 34);
  const pedido = caso({ desvio: 3 });
  assert.equal(pedido.extra, 2);
  assert.equal(pedido.bloqueio, "assembleia");
  assert.equal(pedido.recebido, undefined);
  const sim = caso({ desvio: 3, aceite: "sim" });
  const nao = caso({ desvio: 3, aceite: "nao" });
  assert.deepEqual([sim.acrescimo, sim.transporte, sim.frete, sim.total], [2, 3, 8, 36]);
  assert.deepEqual([nao.acrescimo, nao.transporte, nao.frete, nao.total], [0, 4, 9, 37]);
  assert.equal(sim.lote, nao.lote);
});

test("divergência de peso suspende produção e prestação de contas", () => {
  for (const s of [{ participacao: 240 }, { desvio: 3 }, { recebimento: "pendente" }]) {
    const d = caso(s);
    for (const k of ["total", "vales", "revisao"]) assert.equal(d[k], undefined);
    assert.throws(() => proxima({ ...inicial(), ...s }), /Conclua/);
  }
  assert.equal(caso({ recebimento: "pendente" }).recebido, 58);
  assert.equal(caso({ recebimento: "corrigido" }).recebido, 60);
});

test("desgaste, insumos e trabalho direto se somam, sem duplicar o frete", () => {
  const d = caso({ jornada: 2, extras: 150, fim: 0.5 });
  assert.deepEqual([d.desgaste, d.insumos, d.direto, d.total, d.previsto], [2, 20, 13, 35, 33]);
  assert.deepEqual([d.extras, d.sobra, d.vales, d.fim], [150, 50, 6, 1]);
  assert.equal(caso({ extras: 0 }).vales, 0);
});

test("uma falta isolada não troca a minuta. Sem retiradas, o bairro investiga", () => {
  const dia = caso({ fim: 0.5 });
  const janela = caso({ fim: 0.5, janela: 90 });
  assert.deepEqual([dia.sinal, dia.revisao, janela.revisao], [400, 1000, 1200]);
  assert.equal(caso({ janela: 90, extras: 0 }).revisao, 1000);
  const vazio = caso({ norte: 450, sul: 300, voto: "AB", janela: 90 });
  assert.deepEqual([vazio.oferta, vazio.sinal, vazio.fim, vazio.revisao], [0, null, 0, 1100]);
});

test("o pedido confirmado volta à minuta com nova avaliação de limites e emendas", () => {
  const s = { ...inicial(), janela: 90, fim: 0.5 };
  const prox = proxima(s);
  const d = calcular(prox);
  assert.deepEqual([prox.ciclo, d.demanda, d.capacidade, prox.emenda], [2, 1200, 1600, 0]);
  assert.equal(prox.anterior.lote, 1000);
  assert.equal(d.B.norte, 900);
  assert.equal(calcular({ ...prox, emenda: 200 }).B.norte, 1000);
});

test("todas as combinações dos controles preservam os pisos e os balanços físicos", () => {
  for (const teto of [64, 72]) for (const moinho of [96, 108])
    for (const norte of [350, 400, 450]) for (const sul of [200, 250, 300])
      for (const emenda of [0, 50, 100, 200]) for (const periodo of [0, 0.5, 1])
        for (let observadas = 10; observadas <= 300; observadas += 10) {
          const d = preparar({ ...inicial(), teto, moinho, norte, sul, emenda, periodo, observadas });
          for (const op of [d.A, d.B, d.original]) {
            assert.ok(op.norte >= d.piso && op.norte <= Math.min(forno.norte, d.demanda));
            assert.ok(op.sul >= d.pisoSul && op.sul <= Math.min(forno.sul, d.demandaSul));
            assert.ok(op.farinha <= moinho && op.energia <= teto);
            assert.equal(op.energia + op.lavanderia, 80);
            assert.equal(op.total, op.norte + op.sul);
          }
          assert.ok(d.A.lavanderia >= 16);
          assert.equal(d.B.total, d.original.total);
          assert.equal(d.B.norte - d.original.norte, d.original.sul - d.B.sul);
        }
});
