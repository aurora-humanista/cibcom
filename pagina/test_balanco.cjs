"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const c = require("../docs/assets/ciclos.js");
const h = require("../docs/assets/horizonte.js");
const p = require("../docs/assets/percurso.js");
const b = require("../docs/assets/balanco.js");
const casos = [["farinha", "agir"], ["procura", "agir"], ["energia", "agir"],
  ["farinha", "agir"], ["procura", "manter"], ["energia", "agir"]];
const obras = ["moinho", "rede", "rede", "pausa", "pausa"];
function finalizar({ obrasAnuais = obras, eventos = casos, inicial = {}, anual = () => ({}), ajustar = s => s, voto = "M", maioria = "igual" } = {}) {
  let { estado, sequencia } = c.votar(c.iniciar(), { ...p.inicial(), ...inicial }, voto, maioria, 500, 20);
  for (let i = 0; i < h.anos; i++) {
    Object.assign(estado, anual(i));
    sequencia = c.receber(sequencia, estado, "revisao");
    if (i < h.anos - 1) sequencia = c.escolher(sequencia, "obra", obrasAnuais[i]);
    sequencia = ajustar(sequencia, i);
    if (eventos[i]) {
      sequencia = c.escolher(sequencia, "evento", eventos[i][0]);
      sequencia = c.escolher(sequencia, "resposta", eventos[i][1]);
    }
    ({ estado, sequencia } = c.encerrar(sequencia, estado));
  }
  const anos = h.projetar(sequencia.bases.at(-1), sequencia);
  return { plano: sequencia, anos };
}

test("o balanço recusa projeções e anos ainda abertos", () => {
  const { plano, anos } = finalizar();
  assert.throws(() => b.apurar({ ...plano, fase: "decisao" }, anos), /encerrados/);
  assert.throws(() => b.apurar({ ...plano, fechados: 5 }, anos), /encerrados/);
  assert.throws(() => b.apurar(plano, anos.slice(1)), /encerrados/);
});

test("o pão que faltou não volta como pedido e a fila do ano anterior não entra duas vezes", () => {
  const { plano, anos } = finalizar();
  const t = b.apurar(plano, anos);
  assert.equal(t.pedidos, 3330000);
  assert.equal(t.paes, 2985000);
  assert.equal(t.falta, 345000);
  assert.equal(t.falta, t.norte + t.sul);
  assert.equal(t.pecas, 287600);
  assert.equal(t.recebidos, 14400);
  assert.equal(t.atendidos, 14360);
  assert.equal(t.fila, 40);
  assert.equal(t.producao, 120365);
  assert.equal(t.obras, 2400);
  assert.equal(t.plantao, 80);
  assert.equal(t.horas, 122845);
  assert.deepEqual(anos.map(b.horas).map((x, i) => x - anos[i].balanco.horas), [600, 600, 640, 600, 0, 40]);
});

test("uma fila que atravessa os seis anos se conta uma vez e os lotes do abrigo ficam separados", () => {
  const { plano, anos } = finalizar({ eventos: [], inicial: { familias: 12 } });
  assert.deepEqual(anos.map(a => a.balanco.fila), Array(6).fill(1200));
  const t = b.apurar(plano, anos);
  assert.equal(t.recebidos, 21600);
  assert.equal(t.atendidos, 20400);
  assert.equal(t.fila, 1200);
  assert.equal(t.pecas, (t.atendidos + p.abrigo * h.dias * h.anos) * p.pecasPorLote);
});

test("os cenários repetem os pedidos e preservam a ata, inclusive quando a maioria diverge do visitante", () => {
  const { plano, anos } = finalizar({ voto: "R", maioria: "M",
    anual: i => ({ voto: i % 2 ? "AB" : "BA" }), eventos: [casos[0], casos[1], casos[2]] });
  assert.equal(plano.ata.voto, "R");
  assert.equal(plano.diretriz, "M");
  const antes = JSON.stringify({ plano, anos });
  const opcoes = b.cenarios(plano);
  assert.deepEqual(opcoes.map(op => op.id), ["sem", "moinho", "rede", "manter"]);
  for (const { id } of opcoes) {
    const serie = b.simular(plano, id);
    assert.deepEqual(serie.map(a => a.balanco.pedidosPao), anos.map(a => a.balanco.pedidosPao));
    assert.deepEqual(serie.map(a => a.base.plano), ["B", "A", "B", "A", "B", "A"]);
    assert.deepEqual(serie.map(a => a.escolha.evento), anos.map(a => a.escolha.evento));
    assert.equal(b.apurar(plano, serie).recebidos, b.apurar(plano, anos).recebidos);
    if (id === "sem") {
      assert.equal(b.apurar(plano, serie).obras, 0);
      assert.deepEqual(serie, h.projetar(plano.bases[0], plano, true));
    }
    if (id === "moinho") assert.deepEqual(serie.map(a => a.moinho), [96, 96, 108, 108, 108, 108]);
    if (id === "rede") assert.deepEqual(serie.map(a => a.rede), [80, 80, 88, 88, 88, 88]);
    if (id === "manter") {
      assert.equal(b.apurar(plano, serie).plantao, 0);
      assert.equal(serie.at(-1).balanco.estoqueFinal, h.reservaInicial);
      assert.deepEqual(serie.map(a => a.obra), anos.map(a => a.obra));
    }
  }
  assert.equal(JSON.stringify({ plano, anos }), antes);
});

test("não oferece ampliar o moinho já pronto nem retirar respostas inexistentes", () => {
  const { plano, anos } = finalizar({ inicial: { moinho: 108 }, eventos: [],
    obrasAnuais: ["pausa", "pausa", "pausa", "pausa", "pausa"] });
  assert.deepEqual(b.cenarios(plano).map(op => op.id), ["sem", "rede"]);
  assert.equal(b.apurar(plano, anos).obras, 600);
  const sem = b.simular(plano, "sem");
  assert.ok(sem.every(a => a.moinho === 108 && a.rede === 80));
  assert.throws(() => b.simular(plano, "manter"), /disponível/);
});

test("a obra de um ano só amplia a oferta depois da segunda etapa e o saldo pode ser zero", () => {
  const { plano, anos } = finalizar({ eventos: [], obrasAnuais: Array(5).fill("pausa") });
  const sem = b.simular(plano, "sem");
  assert.deepEqual(anos.map(a => a.balanco.soma), sem.map(a => a.balanco.soma));
  assert.equal(b.apurar(plano, anos).horas - b.apurar(plano, sem).horas, 600);
  assert.equal(anos.at(-1).moinho, 96);
});

test("uma obra não pode converter uma recusa em aceite nem inventar autorização de jornada", () => {
  const { plano, anos } = finalizar({
    voto: "R", eventos: [], obrasAnuais: ["moinho", "rede", "moinho", "pausa", "pausa"],
    anual: () => ({ familias: 12, cotaPao: 68 }),
    ajustar: (s, i) => {
      if (i === 2) return c.escolher(c.escolher(s, "corte", 100), "equipe", "nao");
      if (i === 4) return c.escolher(s, "corte", 100);
      return s;
    },
  });
  assert.equal(anos[2].balanco.regra.equipe, true);
  assert.equal(anos[2].balanco.amanha.corte, 0);
  assert.equal(anos[4].balanco.regra.equipe, false);
  assert.equal(anos[4].balanco.amanha.corte, 100);
  const rede = b.simular(plano, "rede");
  const sem = b.simular(plano, "sem");
  assert.equal(rede[2].balanco.amanha.corte, 0);
  assert.equal(sem[4].balanco.amanha.corte, 0);
  assert.ok(sem.every(a => !a.balanco.regra.pendente));
  assert.equal(plano.escolhas[2].equipe, "nao");
  assert.equal(plano.escolhas[4].equipe, "");
});

test("o CSV de comparação traz a hipótese, os totais e as duas séries dos seis anos", () => {
  const { plano, anos } = finalizar();
  const opcao = b.cenarios(plano).find(op => op.id === "manter");
  const linhas = b.tabela(plano, anos, b.simular(plano, opcao.id), opcao);
  assert.equal(linhas.length, 1 + 13 + 6 * 5);
  assert.ok(linhas.every(linha => linha.length === 5));
  assert.match(linhas[0][3], /Sem intervir nos imprevistos/);
  assert.deepEqual(linhas.find(l => l[1] === "Total de horas").slice(2), [122845, 122647.5, 197.5]);
  assert.deepEqual(linhas.find(l => l[0] === "Ano 3" && l[1].startsWith("Pedidos na fila")).slice(2),
    [40, 240, -200]);
  assert.deepEqual(linhas.find(l => l[0] === "Ano 6" && l[1].startsWith("Farinha")).slice(2),
    [108, 108, 0]);
});
