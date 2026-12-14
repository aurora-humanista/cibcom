"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { webcrypto } = require("node:crypto");
if (!globalThis.crypto) globalThis.crypto = webcrypto;
const { distribuir, avaliar, listas, novasListas, sortear, setores, candidato } = require("../docs/assets/selecao.js");
const pessoas = setores.map(s => s.pessoas);
const { proporcionais, iguais } = distribuir(pessoas);
const partes = ["a", "b", "c"].map(c => c.repeat(32));
const prova = avaliar(0, 20, 50);
const habilitados = listas(0, prova);

test("um edital, doze titulares e dois critérios de distribuição", () => {
  assert.deepEqual(iguais, [3, 3, 3, 3]);
  assert.deepEqual(proporcionais, [5, 3, 2, 2]);
  assert.deepEqual(distribuir([40, 40, 40, 40]).proporcionais, iguais);
  assert.deepEqual(distribuir([40, 40, 40, 80]).proporcionais, [3, 2, 2, 5]);
  assert.throws(() => distribuir([40, 40, 0, 40]));
});

test("todas as combinações do controle mantêm quatro conselhos e doze vagas", () => {
  for (let a = 40; a <= 180; a += 10) for (let b = 40; b <= 180; b += 10) {
    for (let c = 40; c <= 180; c += 10) for (let d = 40; d <= 180; d += 10) {
      const v = distribuir([a, b, c, d]).proporcionais;
      assert.equal(v.reduce((x, y) => x + y), 12);
      assert.ok(v.every(x => Number.isInteger(x) && x >= 1 && x <= 8));
    }
  }
});

test("a prova do moinho aceita todo o intervalo de 50 a 60 kg", () => {
  for (let i = 0; i <= 100; i++) {
    const p = avaliar(0, 20, i);
    assert.equal(p.apto, i >= 50 && i <= 60);
    assert.equal(p.faltas[0] + p.faltas[1], 20);
  }
  assert.deepEqual(avaliar(0, 20, 70).faltas, [0, 20]);
  assert.equal(avaliar(0, 10, 60).apto, false);
});

test("há soluções diferentes e uma prova independente por setor", () => {
  setores.forEach(({ saldo, pedidos, pisos }, i) => {
    const falta = pedidos[0] + pedidos[1] - saldo;
    for (const norte of [saldo - pedidos[1], pedidos[0] - falta / 2]) {
      const aprovada = avaliar(i, falta, norte);
      assert.equal(aprovada.apto, true);
      assert.deepEqual(listas(i, aprovada).map(l => l.includes(candidato)), setores.map((_, j) => j === i));
    }
    const reprovada = avaliar(i, falta, saldo - pisos[1] + 1);
    assert.ok(!listas(i, reprovada).flat().includes(candidato));
  });
});

test("divergência chama um terceiro corretor apenas para o requisito em disputa", () => {
  const p = avaliar(0, 20, 50, "divergencia");
  assert.deepEqual(p.pareceres, [[true, true], [true, false, true]]);
  assert.equal(p.apto, true);
  assert.equal(avaliar(0, 20, 70, "divergencia").apto, false);
});

test("uma exigência indevida suspende o sorteio e a reparação abrange quem não recorreu", () => {
  const antes = avaliar(0, 20, 50, "comum");
  assert.equal(antes.apto, false);
  assert.throws(() => listas(0, antes), /recurso/);
  for (const [falta, norte, apto, reparados] of [[20, 50, true, 3], [20, 60, true, 2], [20, 70, false, 2], [10, 50, false, 2]]) {
    const depois = avaliar(0, falta, norte, "comum", true);
    assert.equal(depois.apto, apto);
    assert.equal(depois.reparados, reparados);
    assert.deepEqual(listas(0, depois), listas(0, avaliar(0, falta, norte)));
  }
});

test("as permutações são reproduzíveis e independem da ordem de entrega ou da solução correta", async () => {
  const a = await sortear(proporcionais, habilitados, partes);
  const b = await sortear(proporcionais, listas(0, avaliar(0, 20, 60)).map(l => l.reverse()), partes);
  assert.deepEqual(a, b);
  const c = await sortear(proporcionais, habilitados, partes.slice().reverse());
  assert.notDeepEqual(a.resultados, c.resultados);
  await assert.rejects(sortear(iguais, habilitados.map(l => l.concat(l[0])), partes));
});

test("titulares de todas as funções têm precedência sobre suplentes, com exclusão cruzada", async () => {
  const fila = [["A", "B", "C", "D"], ["A", "B", "C", "D", "E", "F"], ["G", "H", "I"], ["J", "K", "L"]];
  const s = await sortear(iguais, fila, partes);
  assert.equal(s.resultados[0].suplentes.length, 0);
  assert.equal(s.resultados[1].titulares.length, 3);
  assert.equal(s.faltam, 8);
  assert.deepEqual(s.rotacao, []);
});

test("ninguém ocupa duas posições, cada setor tem dois suplentes e seis mandatos vencem no primeiro ano", async () => {
  for (const vagas of [iguais, proporcionais]) {
    const s = await sortear(vagas, habilitados, partes);
    const mandatos = s.resultados.flatMap(r => r.titulares);
    const todos = mandatos.concat(s.resultados.flatMap(r => r.suplentes));
    assert.equal(s.faltam, 0);
    assert.equal(new Set(todos).size, 20);
    assert.deepEqual(s.resultados.map(r => r.titulares.length), vagas);
    assert.ok(s.resultados.every((r, i) => r.suplentes.length === 2 &&
      r.titulares.concat(r.suplentes).every(c => habilitados[i].includes(c))));
    assert.equal(new Set(s.rotacao).size, 6);
    assert.ok(s.rotacao.every(c => mandatos.includes(c)));
  }
});

test("nova habilitação completa as vagas em aberto e mantém todos os postos já preenchidos", async () => {
  for (const [i, setor] of setores.entries()) {
    const p = avaliar(i, setor.pedidos[0] + setor.pedidos[1] - setor.saldo, setor.saldo - setor.pedidos[1]);
    const a = await sortear(proporcionais, listas(i, p, true), partes);
    assert.equal(a.faltam, proporcionais[(i + 1) % 4] + 1);
    const b = await sortear(proporcionais, novasListas(a), partes.slice().reverse(), a);
    assert.equal(b.faltam, 0);
    assert.equal(b.rotacao.length, 6);
    for (const [j, r] of a.resultados.entries()) {
      for (const fase of ["titulares", "suplentes"]) {
        assert.deepEqual(b.resultados[j][fase].slice(0, r[fase].length), r[fase]);
      }
    }
  }
});

test("CDT v1 reproduz o exemplo de referência inclusive em outra implementação", async () => {
  const ata = await sortear(proporcionais, habilitados, partes);
  assert.equal(ata.semente, "a0072c38c4ca385fcfada6fbb8d31e72ffb8cd037662b0c6ac7e05b44f8738d1");
  assert.deepEqual(ata.resultados.map(r => r.titulares), [
    ["A14", "A15", "A17", "A10", "A18"], ["D01", "E14", "E19"], ["T14", "T16"], ["L19", "L11"],
  ]);
  assert.deepEqual(ata.resultados.map(r => r.suplentes), [
    ["A19", "A12"], ["E13", "E18"], ["T17", "T13"], ["L15", "L16"],
  ]);
  assert.deepEqual(ata.rotacao, ["A10", "E19", "A17", "A18", "D01", "L11"]);
});
