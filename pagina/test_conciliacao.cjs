"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { inicial, calcular, preparar, proxima, lavar, energiaComum, forno } = require("../docs/assets/percurso.js");
const caso = dados => calcular({ ...inicial(), ...dados });

test("com 96 kg o moinho limita o pão antes de a energia se esgotar", () => {
  const d = caso({});
  assert.deepEqual([d.pedido, d.pedidoRoupa, d.energiaPedida], [1700, 160, 84]);
  for (const p of [d.A, d.B]) {
    assert.deepEqual([p.total, p.energia, p.roupa.pecas, p.roupa.ciclos, p.roupa.fila], [1600, 64, 160, 16, 0]);
    assert.equal(p.roupa.horas, 4);
    assert.equal(p.roupa.livre, 0);
  }
});

test("com 108 kg, cem pães adicionais deslocam quatro pedidos de dez peças", () => {
  const { A, B } = caso({ moinho: 108 });
  assert.deepEqual([A.total, A.roupa.pecas, A.roupa.fila, A.horasConjuntas], [1600, 160, 0, 68]);
  assert.deepEqual([B.total, B.roupa.pecas, B.roupa.fila, B.horasConjuntas], [1700, 120, 4, 66.5]);
  assert.equal(B.energia - A.energia, A.roupa.ciclos - B.roupa.ciclos);
  assert.equal(B.roupa.abrigo, 8);
  assert.equal(B.roupa.familias, 4);
});

test("o CDT pode mudar B em passos de 50 pães, dentro das diretrizes e sem modificar A", () => {
  const normal = caso({ moinho: 108 });
  const meio = caso({ moinho: 108, cotaPao: 66 });
  assert.deepEqual([meio.B.total, meio.B.roupa.pecas, meio.B.roupa.fila], [1650, 140, 2]);
  assert.deepEqual(meio.A, normal.A);
  assert.equal(caso({ moinho: 108, teto: 64, cotaPao: 72 }).B.energia, 64);
  assert.throws(() => preparar({ ...inicial(), cotaPao: 58 }));
  assert.throws(() => preparar({ ...inicial(), cotaPao: 63 }));
});

test("só pedidos de famílias podem ser combinados e a projeção aguarda a equipe", () => {
  const dados = { ...inicial(), moinho: 108, lavagem: "consulta" };
  const d = calcular(dados);
  assert.equal(d.bloqueio, "minuta");
  assert.equal(d.plano, null);
  assert.equal(d.lote, undefined);
  assert.throws(() => proxima(dados), /Conclua/);
  assert.equal(d.original.roupa.pares, 4);
  assert.equal(d.original.roupa.pecas, 160);
  for (const [lavagem, pares, fila, horas] of [["recusa", 0, 4, 3], ["parcial", 2, 2, 3.8], ["integral", 4, 0, 4.6]]) {
    const p = caso({ ...dados, lavagem });
    assert.equal(p.plano, "B");
    assert.deepEqual([p.B.roupa.pares, p.B.roupa.fila, p.B.roupa.ciclos, p.B.roupa.horas], [pares, fila, 12, horas]);
    assert.equal(p.B.roupa.abrigo, 8);
    assert.equal(p.B.roupa.triagem, pares / 4);
    assert.deepEqual(p.A, d.A);
    assert.equal(p.total, p.previsto);
  }
});

test("a autorização é um teto e o SACCI evita triagem sem ganho de atendimento", () => {
  assert.equal(lavar(16000, 8, 4).pares, 0);
  assert.equal(lavar(14000, 8, 4).pares, 2);
  assert.equal(lavar(12000, 4, 4).pares, 0);
  assert.equal(lavar(8000, 12, 4).familias, 0);
  assert.equal(lavar(9999, 8, 4).familias, 2);
  assert.equal(lavar(9999, 8, 4).livre, 0.999);
  assert.throws(() => lavar(7999, 8, 0));
});

test("o voto escolhe também a lavanderia e a emenda só redistribui o pão", () => {
  const cenario = { moinho: 108, cotaPao: 66, lavagem: "separada" };
  const a = caso({ ...cenario, voto: "AB" });
  const b = caso({ ...cenario, voto: "BA" });
  assert.equal(a.eleito.roupa.pecas, 160);
  assert.equal(b.eleito.roupa.pecas, 140);
  assert.equal(b.transferida, 50);
  assert.deepEqual(b.original.roupa, b.B.roupa);
  assert.equal(b.B.horasConjuntas, b.original.horasConjuntas);
  const semMandato = caso({ ...cenario, participacao: 240 });
  assert.equal(semMandato.bloqueio, "votacao");
  assert.equal(semMandato.eleito, undefined);
});

test("uma nova minuta mantém os pedidos e reabre a decisão sobre o trabalho em pares", () => {
  const s = proxima({ ...inicial(), moinho: 108, familias: 12, cotaPao: 66, lavagem: "integral" });
  assert.equal(s.familias, 12);
  assert.equal(s.lavagem, "separada");
  assert.equal(s.cotaPao, null);
  assert.equal(s.anterior.roupa, 180);
  assert.equal(s.anterior.fila, 2);
});

test("os limites físicos, os pisos, as horas e os pedidos fecham para todas as escolhas da mesa", () => {
  let casos = 0;
  for (const teto of [64, 72]) for (const moinho of [96, 108]) {
    for (const norte of [350, 400, 450]) for (const sul of [200, 250, 300]) {
      for (const periodo of [0, 0.5, 1]) for (const familias of [4, 8, 12]) {
        for (const lavagem of ["separada", "consulta", "recusa", "parcial", "integral"]) {
          for (let cotaPao = 60; cotaPao <= teto; cotaPao += 2) for (const emenda of [0, 50, 100, 200]) {
            const d = preparar({ ...inicial(), teto, moinho, norte, sul, periodo, familias, lavagem, cotaPao, emenda });
            assert.equal(d.original.total, d.B.total);
            for (const p of [d.A, d.original, d.B]) {
              const l = p.roupa;
              assert.ok(p.farinha <= moinho && p.energia <= teto);
              assert.ok(p.norte >= d.piso && p.norte <= Math.min(d.demanda, forno.norte));
              assert.ok(p.sul >= d.pisoSul && p.sul <= Math.min(d.demandaSul, forno.sul));
              assert.equal(Math.round((p.energia + l.ciclos + l.livre) * 1000), energiaComum * 1000);
              assert.equal(l.abrigo, 8);
              assert.equal(l.familias + l.fila, familias);
              assert.ok(l.pares >= 0 && l.pares <= 4 && 2 * l.pares <= l.familias);
              assert.ok(l.livre >= 0 && l.fila >= 0);
              assert.equal(l.ciclos + l.pares, l.pecas / 10);
              assert.equal(Math.round((p.horas + l.horas) * 1000), Math.round(p.horasConjuntas * 1000));
            }
            casos++;
          }
        }
      }
    }
  }
  assert.equal(casos, 32400);
});
