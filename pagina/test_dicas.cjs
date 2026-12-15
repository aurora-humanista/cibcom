"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const p = require("../docs/assets/percurso.js");
const c = require("../docs/assets/ciclos.js");
const h = require("../docs/assets/horizonte.js");
const sel = require("../docs/assets/selecao.js");
const dicas = require("../docs/assets/dicas.js");

const sugerir = (nome, s, contexto) => dicas.etapa(nome, s, p.calcular(s), contexto);

test("a comparação de vagas responde à distribuição atual, inclusive quando há empate", () => {
  const pessoas = sel.setores.map(x => x.pessoas);
  const s = p.inicial();
  const formacao = { pessoas, regra: "iguais", destaque: 0, atas: [] };
  const comparar = () => sugerir("edital", s, { formacao, sequencia: c.iniciar(), regraAnterior: "proporcionais" });
  assert.match(comparar().texto, /2 para 3 vagas/);
  pessoas[3] = 180;
  const quantidade = sel.distribuir(pessoas).proporcionais[3];
  assert.match(comparar().texto, new RegExp(quantidade + " para 3 vagas"));
  pessoas.fill(80);
  assert.match(comparar().texto, /3 vagas.*duas regras/);
});

test("a dica distingue a escolha individual, as diretrizes aprovadas e o plano anual", () => {
  const s = p.inicial();
  const sem = c.votar(c.iniciar(), s, "M", "R", 240, 20);
  assert.match(sugerir("diretrizes", s, sem).texto, /quórum/);
  const votado = c.votar(sem.sequencia, s, "M", "R", 500, 20);
  assert.equal(votado.sequencia.diretriz, "R");
  assert.match(sugerir("diretrizes", votado.estado, votado).texto, /R.*1\.600/);
  const anual = { ...votado.estado, maioria: "A", voto: "BA" };
  assert.match(sugerir("votacao", anual, votado).texto, /A.*10h/);
});

test("o guia respeita a falta de avulsos e a confirmação do bairro", () => {
  const s = { ...p.inicial(), norte: 450, sul: 300, cotaPao: 60, emenda: 0 };
  assert.equal(p.calcular(s).oferta, 0);
  assert.match(sugerir("retirada", s).texto, /cestas/);
  assert.doesNotMatch(sugerir("revisao", s).texto, /90 dias/);
  const confirmado = { ...p.inicial(), extras: 120, janela: 90 };
  assert.match(sugerir("revisao", confirmado).texto, /920/);
  assert.match(sugerir("revisao", { ...confirmado, surpresa: true }).texto, /sorteio|sortear/i);
});

test("a orientação das obras depende das opções disponíveis e do ano em decisão", () => {
  let { estado, sequencia } = c.votar(c.iniciar(), { ...p.inicial(), moinho: 108 }, "M", "igual", 500, 20);
  const textos = [];
  for (let i = 0; i < h.anos; i++) {
    sequencia = c.receber(sequencia, estado, "revisao");
    const anos = h.projetar(sequencia.atual, sequencia);
    textos.push(dicas.central({ aba: "plano", plano: sequencia, a: anos[i], anos, edita: true }).texto);
    if (i < h.anos - 1) sequencia = c.escolher(sequencia, "obra", i === 0 ? "rede" : "pausa");
    ({ estado, sequencia } = c.encerrar(sequencia, estado));
  }
  assert.doesNotMatch(textos[0], /moinho/i);
  assert.match(textos[1], /instalações/);
  assert.doesNotMatch(textos.at(-1), /ano 7|próximo ano|paus/i);
  assert.match(textos.at(-1), /seis anos/);
});

test("o guia lê o ano de entrada da obra e a produção projetada, mesmo sem ganho imediato", () => {
  const { estado, sequencia } = c.votar(c.iniciar(), p.inicial(), "M", "igual", 500, 20);
  const receber = c.receber(sequencia, estado, "revisao");
  const projetar = obra => {
    const plano = c.escolher(receber, "obra", obra);
    const anos = h.projetar(plano.atual, plano);
    return dicas.central({ aba: "plano", plano, a: anos[0], anos, edita: true });
  };
  assert.match(projetar("moinho").texto, /ano 3.*108 kg.*1\.600 pães.*1\.740 pedidos/);
  assert.match(projetar("rede").texto, /ano 5.*88 kWh/);
  assert.match(projetar("pausa").texto, /ano 2.*sem nova obra/);
});
