"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const h = require("../docs/assets/horizonte.js");
const p = require("../docs/assets/percurso.js");
const normal = h.exemplo();
const caso = h.exemplo(true);

function projeto(base, e = {}, crescimentoSul = 20) {
  const plano = h.iniciar(base);
  plano.crescimentoSul = crescimentoSul;
  Object.assign(plano.escolhas[0], e);
  return plano;
}
const rodar = (e, b = caso) => h.projetar(b, projeto(b, e))[0].balanco;

test("a projeção do percurso depende da decisão da lavanderia sobre a triagem", () => {
  for (const [lavagem, pares] of [["separada", 0], ["parcial", 2], ["integral", 4]]) {
    const s = { ...p.inicial(), lavagem };
    const d = p.calcular(s);
    const b = h.ler(h.codigo(s, d));
    assert.equal(b.pares, pares);
    const moinho = h.projetar(b, projeto(b));
    const rede = h.projetar(b, projeto(b, { obra: "rede" }));
    const intermediaria = 1600 + pares * 25;
    assert.deepEqual(moinho.map(a => a.balanco.media), [1600, 1600, intermediaria, intermediaria, 1780, 1800]);
    assert.deepEqual(rede.map(a => a.balanco.media), [1600, 1600, 1600, 1600, 1780, 1800]);
    for (const a of [...moinho, ...rede]) {
      assert.equal(a.balanco.mediaRoupa, 160);
      assert.equal(a.balanco.fila, 0);
    }
  }
});

test("as duas obras ocupam uma equipe e só ampliam a oferta no ano seguinte à conclusão", () => {
  const plano = projeto(normal);
  const anos = h.projetar(normal, plano);
  assert.deepEqual(anos.map(a => a.obra), ["moinho", "moinho", "rede", "rede", null, null]);
  assert.deepEqual(anos.map(a => a.moinho), [96, 96, 108, 108, 108, 108]);
  assert.deepEqual(anos.map(a => a.rede), [80, 80, 80, 80, 88, 88]);
  assert.deepEqual(anos.map(a => a.balanco.media), [1600, 1600, 1700, 1700, 1780, 1800]);
  assert.deepEqual(anos.map(a => a.pedido), [1700, 1720, 1740, 1760, 1780, 1800]);
  assert.equal(anos.reduce((s, a) => s + a.obraHoras, 0), 2400);
  assert.ok(anos.every(a => a.balanco.fila === 0));
  assert.deepEqual(h.projetar(normal, plano, true).map(a => a.balanco.media), Array(6).fill(1600));
  assert.deepEqual(h.projetar(normal, projeto(normal, { obra: "rede" })).map(a => a.balanco.media),
    [1600, 1600, 1600, 1600, 1780, 1800]);
});

test("duas ordens de investimento chegam ao mesmo último ano com entregas acumuladas distintas", () => {
  const comparar = obra => {
    const anos = h.projetar(normal, projeto(normal, { obra }));
    return [anos.at(-1).balanco.media, anos.reduce((s, a) => s + a.balanco.soma, 0),
      anos.reduce((s, a) => s + a.balanco.pecas, 0)];
  };
  assert.deepEqual(comparar("moinho"), [1800, 3054000, 288000]);
  assert.deepEqual(comparar("rede"), [1800, 2994000, 288000]);
});

test("capacidade adicional não cria demanda e uma meta pode ficar descoberta", () => {
  const estavel = h.projetar(normal, projeto(normal, {}, 0)).at(-1);
  assert.equal(estavel.maximo, 1800);
  assert.equal(estavel.balanco.media, 1700);
  const alta = h.projetar(normal, projeto(normal, {}, 40)).at(-1);
  assert.equal(alta.pedido, 1900);
  assert.equal(alta.balanco.semPao, 100 * h.dias);
  assert.equal(h.projetar(caso, projeto(caso))[0].obra, "rede");
});

test("um turno 48 minutos mais curto pode deixar 20 peças por lavar", () => {
  const d = rodar({ incidente: "dois" });
  assert.deepEqual([d.previsto.horas, d.previsto.roupa.pecas], [68.1, 160]);
  assert.deepEqual([d.hoje.horas, d.hoje.roupa.pecas], [67.3, 140]);
  assert.equal(Math.round(60 * (d.previsto.horas - d.hoje.horas)), 48);
  assert.equal(d.entrada, 10);
  assert.deepEqual(d.opcoes.map(x => [x.total, x.roupa.pecas, x.roupa.fila]),
    [[1700, 140, 4], [1650, 160, 2], [1600, 180, 0]]);
  assert.equal(d.fila, 2 * h.dias);
  const unico = rodar({ incidente: "dois", corte: 100 });
  assert.equal(unico.amanha.roupa.fila, 0);
  assert.equal(unico.fila, (h.dias - 2) * 2);
  assert.equal(unico.soma, 1700 * h.dias - 100);
});

test("mudar o turno exige consentimento e a recusa conserva a distribuição anterior", () => {
  const dados = { incidente: "extras", corte: 50, repetir: true };
  const b = { ...normal, pares: 0 };
  const pendente = rodar(dados, b);
  assert.ok(pendente.regra.pendente);
  assert.equal(pendente.amanha.corte, 0);
  assert.throws(() => h.avancar(b, projeto(b, dados)), /decisão/);
  const recusada = rodar({ ...dados, equipe: "nao" }, b);
  assert.equal(recusada.amanha.corte, 0);
  assert.equal(recusada.fila, 2);
  const aceita = rodar({ ...dados, equipe: "sim" }, b);
  assert.equal(aceita.amanha.corte, 50);
  assert.equal(aceita.fila, 0);
  assert.equal(aceita.regra.inicio, 3);
  assert.equal(aceita.regra.excecao, false);
});

test("um ajuste continuado acima do limiar respeita o prazo público, a contestação e o voto", () => {
  const dados = { incidente: "dois", corte: 100, repetir: true };
  const d = rodar(dados);
  assert.ok(d.regra.excecao && d.regra.pendente);
  assert.equal(d.regra.inicio, null);
  assert.equal(h.minimo, 12);
  const prazo = rodar({ ...dados, recurso: "prazo" });
  assert.equal(prazo.regra.inicio, 18);
  assert.equal(prazo.soma, 1700 * 16 + 1600 * (h.dias - 16));
  const voto = rodar({ ...dados, recurso: "sim" });
  assert.equal(voto.regra.inicio, 38);
  assert.equal(voto.soma, 1700 * 36 + 1600 * (h.dias - 36));
  assert.ok(rodar({ ...dados, recurso: "consulta" }).regra.pendente);
  assert.equal(rodar({ ...dados, recurso: "nao" }).soma, 1700 * h.dias - 100);
});

test("as decisões posteriores respeitam o passado e a fila passa pela virada de ano", () => {
  let plano = h.iniciar(caso, true);
  const inicial = h.projetar(caso, plano);
  assert.equal(inicial[1].fila, inicial[0].balanco.fila);
  assert.equal(inicial[1].balanco.fila, 0);
  assert.equal(inicial[2].fila, 0);
  plano = h.avancar(caso, plano);
  plano.escolhas[1].obra = "pausa";
  const alterado = h.projetar(caso, plano);
  assert.deepEqual(alterado[0], inicial[0]);
  assert.equal(alterado[2].rede, 80);
  assert.equal(alterado[1].andamento.rede, 1);
  for (let i = 1; i < h.anos; i++) plano = h.avancar(caso, plano);
  assert.equal(plano.fechados, 6);
  assert.throws(() => h.avancar(caso, plano));
});

test("só um plano executado e entradas agregadas válidas podem abrir a Central", () => {
  const s = { ...p.inicial(), lavagem: "consulta" };
  assert.throws(() => h.codigo(s, p.calcular(s)));
  for (const codigo of [null, "", "2.B", "1." + "1".repeat(300), "1.1.B.96.72.72.800.500.1000.700.1000.700.8.4.0.1000"]) {
    assert.equal(h.ler(codigo), null);
  }
  assert.equal(h.valido({ fechados: 8, crescimentoSul: 20, escolhas: [] }), false);
  assert.equal(h.valido(projeto(normal, { corte: -50 })), false);
});

test("um plano recebido com limite de 68 kWh mantém a meta e a primeira obra de R", () => {
  const s = { ...p.inicial(), teto: 68 };
  const b = h.ler(h.codigo(s, p.calcular(s)));
  const anos = h.projetar(b, h.iniciar(b));
  assert.equal(anos[0].obra, "rede");
  assert.deepEqual(anos.map(a => a.meta), h.proposta("R", 96).metas);
});

test("o primeiro dia reproduz os pisos, o resultado da votação e as horas do percurso", () => {
  for (const voto of ["AB", "BA"]) for (const moinho of [96, 108]) for (const familias of [4, 8, 12]) {
    for (const lavagem of ["separada", "integral"]) {
      const s = { ...p.inicial(), voto, moinho, familias, lavagem, jornada: 2, desvio: 3,
        aceite: "nao", fim: 0.5, janela: 90 };
      const d = p.calcular(s);
      const b = h.ler(h.codigo(s, d));
      const [a, segundo] = h.projetar(b, projeto(b));
      assert.equal(a.balanco.hoje.total, d.eleito.total);
      assert.equal(a.balanco.hoje.roupa.pecas, d.eleito.roupa.pecas);
      assert.equal(a.balanco.hoje.horas, d.eleito.horasConjuntas + 6);
      assert.equal(segundo.demanda, d.revisao);
      assert.equal(a.balanco.hoje.norte, d.lote);
    }
  }
});

test("os saldos de pão, energia e roupa fecham em programas de seis anos", () => {
  let programas = 0;
  for (const voto of ["AB", "BA"]) for (const moinho of [96, 108]) for (const teto of [64, 68, 72]) {
    for (const familias of [4, 8, 12]) for (const lavagem of ["separada", "parcial", "integral"]) {
      for (const incidente of ["normal", "dois", "zero", "extras"]) {
        const s = { ...p.inicial(), voto, moinho, teto, familias, lavagem,
          norte: moinho === 96 ? 450 : 350, sul: teto === 64 ? 300 : 200 };
        const b = h.ler(h.codigo(s, p.calcular(s)));
        const escolhas = Array.from({ length: h.anos }, (_, i) => ({
          ...h.iniciar(b).escolhas[0], obra: ["moinho", "pausa", "rede"][i % 3],
          corte: [0, 50, 100][i % 3], incidente, repetir: i % 2 === 0, equipe: "sim", recurso: "prazo",
        }));
        const plano = { crescimentoSul: 40, escolhas, fechados: 6 };
        assert.ok(h.valido(plano));
        let pendentes = 0;
        const caminho = h.projetar(b, plano);
        for (const a of caminho) {
          const r = a.balanco;
          assert.equal(a.fila, pendentes);
          assert.equal(r.recebidos, pendentes + h.dias * familias + r.extras);
          assert.equal(r.pecas / 10 - h.dias * p.abrigo + r.fila, r.recebidos);
          assert.equal(r.soma + r.semPao, a.pedido * h.dias);
          assert.equal(r.soma - r.saldoMeta, a.meta * h.dias);
          assert.ok(r.soma >= (b.piso + b.pisoSul) * h.dias);
          assert.ok(r.soma <= a.maximo * h.dias && r.semPao >= 0);
          assert.ok(r.fila >= 0 && r.pico >= r.fila);
          for (const d of [r.previsto, r.hoje, r.amanha, ...r.opcoes]) {
            assert.ok(d.norte >= b.piso && d.sul >= b.pisoSul);
            assert.ok(d.norte <= p.forno.norte && d.sul <= p.forno.sul);
            assert.ok(d.wh <= teto * 1000 && d.total * 60 <= a.moinho * 1000);
            assert.equal(d.wh + 1000 * d.roupa.ciclos + Math.round(1000 * d.roupa.livre), a.rede * 1000);
            assert.ok(d.roupa.ciclos >= p.abrigo && d.roupa.ciclos <= 20);
            assert.ok(d.roupa.pares <= b.pares && d.roupa.fila >= 0);
          }
          pendentes = r.fila;
        }
        programas++;
      }
    }
  }
  assert.equal(programas, 432);
});
