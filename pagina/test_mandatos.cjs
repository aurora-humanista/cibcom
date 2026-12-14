"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
if (!globalThis.crypto) globalThis.crypto = require("node:crypto").webcrypto;
const { lei } = require("../docs/assets/percurso.js");
const { avaliar, listas, novasListas, sortear } = require("../docs/assets/selecao.js");
const { apurar, efetivar } = require("../docs/assets/mandatos.js");

const partes = ["0", "1", "2"].map(x => x.repeat(32));
const inicial = (vagas = [5, 3, 2, 2]) => sortear(vagas, listas(0, avaliar(0, 20, 50)), partes);
const pedido = { assinaturas: 12, presentes: 300, sim: 151 };
const titulares = ata => ata.resultados.flatMap(r => r.titulares);
function conferir(ata) {
  const lista = titulares(ata);
  const codigos = ata.resultados.flatMap(r => r.titulares.concat(r.suplentes));
  assert.equal(lista.length, 12);
  assert.equal(ata.faltam, 0);
  assert.equal(codigos.length, 20);
  assert.equal(new Set(codigos).size, 20);
  assert.equal(new Set(ata.rotacao).size, 6);
  assert.ok(ata.rotacao.every(c => lista.includes(c)));
  assert.deepEqual(ata.resultados.map(r => r.titulares.length), ata.vagas);
}

test("a petição não é uma votação e o empate conserva o mandato", async () => {
  assert.equal(apurar({ ...pedido, assinaturas: 11 }, lei).decisao, "peticao");
  assert.equal(apurar({ ...pedido, presentes: 299 }, lei).decisao, "quorum");
  assert.equal(apurar({ ...pedido, sim: 150 }, lei).decisao, "empate");
  assert.equal(apurar({ ...pedido, sim: 149 }, lei).decisao, "manter");
  assert.equal(apurar(pedido, lei).decisao, "destituir");
  assert.throws(() => apurar({ ...pedido, sim: 301 }, lei));
  const a = await inicial();
  const m = { ...pedido, tipo: "individual", setor: 0, alvo: a.resultados[0].titulares[0] };
  await assert.rejects(efetivar([a], { ...m, sim: 150 }, lei));
  await assert.rejects(efetivar([a], { ...m, alvo: "inexistente" }, lei));
  await assert.rejects(efetivar([a], { ...m, tipo: "coletiva" }, lei));
});

test("o primeiro suplente herda o prazo da vaga individual e a fila avança", async () => {
  const a = await inicial();
  for (const [setor, r] of a.resultados.entries()) {
    for (const alvo of r.titulares) {
      const m = { ...pedido, tipo: "individual", setor, alvo };
      const b = await efetivar([a], m, lei);
      conferir(b);
      assert.deepEqual(b.entradasCDT, [r.suplentes[0]]);
      assert.equal(b.resultados[setor].suplentes[0], r.suplentes[1]);
      assert.equal(b.rotacao.includes(r.suplentes[0]), a.rotacao.includes(alvo));
      assert.ok(!b.resultados[setor].suplentes.includes(alvo));
      assert.deepEqual(await efetivar([a], m, lei, b), b);
    }
  }
});

test("a revogação coletiva afeta só o setor e usa uma prova complementar se necessário", async () => {
  const a = await inicial([7, 2, 2, 1]);
  for (const [setor, r] of a.resultados.entries()) {
    const m = { ...pedido, tipo: "coletiva", setor, alvo: r.titulares.join(",") };
    const b = await efetivar([a], m, lei);
    conferir(b);
    assert.equal(b.entradasCDT.length, a.vagas[setor]);
    if (setor === 0) assert.ok(b.incompleta.faltam > 0);
    assert.ok(!b.resultados.flatMap(x => x.titulares.concat(x.suplentes)).some(c => r.titulares.includes(c)));
    assert.equal(b.resultados[setor].titulares.filter(c => b.rotacao.includes(c)).length,
      r.titulares.filter(c => a.rotacao.includes(c)).length);
    for (const [i, anterior] of a.resultados.entries()) if (i !== setor) {
      assert.deepEqual(b.resultados[i].titulares, anterior.titulares);
      assert.deepEqual(b.resultados[i].suplentes, anterior.suplentes);
    }
    assert.deepEqual(await efetivar([a], m, lei, b), b);
  }
});

test("a cada ciclo saem os seis mandatos previstos, inclusive depois de substituições", async () => {
  const atas = [await inicial([3, 3, 3, 3])];
  for (let ciclo = 0; ciclo < 5; ciclo++) {
    const setor = ciclo % 4;
    const origem = atas.at(-1);
    const m = { ...pedido, tipo: "individual", setor, alvo: origem.resultados[setor].titulares[0] };
    const a = await efetivar(atas, m, lei);
    atas.push(a);
    const b = await efetivar(atas, { tipo: "anual" }, lei);
    conferir(b);
    assert.deepEqual(b.saidas, a.rotacao);
    assert.equal(b.entradasCDT.length, 6);
    assert.ok(titulares(b).every(c => !a.rotacao.includes(c)));
    assert.ok(b.rotacao.every(c => titulares(a).includes(c)));
    assert.deepEqual(await efetivar(atas, { tipo: "anual" }, lei, b), b);
    atas.push(b);
  }
});

test("a petição só alcança o conselho completo e respeita a habilitação complementar", async () => {
  const curta = listas(0, avaliar(0, 20, 50), true);
  const a = await sortear([5, 3, 2, 2], curta, partes);
  assert.ok(a.faltam);
  await assert.rejects(efetivar([a], { tipo: "anual" }, lei), /Complete/);
  const b = await sortear(a.vagas, novasListas(a), partes, a);
  conferir(b);
  const m = { ...pedido, tipo: "coletiva", setor: 1, alvo: b.resultados[1].titulares.join(",") };
  const c = await efetivar([a, b], m, lei);
  conferir(c);
  assert.ok(c.resultados[1].titulares.every(codigo => codigo.startsWith("R")));
  assert.deepEqual(await efetivar([a, b], m, lei, c), c);
  await assert.rejects(efetivar([a, b, c], m, lei), /composição/);
});
