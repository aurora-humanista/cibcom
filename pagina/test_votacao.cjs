const { test } = require("node:test");
const assert = require("node:assert/strict");
const { exigidas, opcoes, comparar, cedulas, apurar } = require("../docs/assets/votacao.js");
const abc = ["A", "B", "C"];
const urna = (perfil, voto = "BCA", rodada = 1, planos = abc) =>
  apurar(planos, cedulas(perfil, planos, voto), rodada);

test("Mínimos, assinaturas, revisão e preservação da iniciativa popular", () => {
  assert.equal(exigidas, 3);
  for (let n = 45; n <= 65; n++) {
    const revisao = opcoes(n, 2);
    assert.equal(revisao.viavel, n >= 50 && n <= 60);
    assert.equal(revisao.incorporada, n > 50 && n < 60);
    assert.equal(revisao.planos.C, undefined);
    const { planos } = opcoes(n, 3);
    for (let m = 45; m <= 65; m++) {
      const nova = opcoes(m, 0, planos).planos;
      assert.equal(nova.C, planos.C);
      assert.equal(new Set(Object.values(nova)).size, 3);
      assert(Object.values(nova).every(x => x >= 50 && 100 - x >= 40));
    }
  }
});

test("O voto BCA recompõe os 100 votos do guia e vence por 58 a 42 e 77 a 23", () => {
  const { n, linhas: l, plano, tipo } = urna("guia");
  assert.deepEqual([n, plano, tipo], [100, "B", "aprovado"]);
  assert.deepEqual(abc.map(id => l[id].primeira), [42, 35, 23]);
  assert.deepEqual([l.B.contra.A, l.A.contra.B, l.B.contra.C, l.C.contra.B], [58, 42, 77, 23]);
  assert.equal(l.B.duas, 100);
  assert.equal(l.B.contra[0], 100);
});

test("Ordem parcial, branco, abstenção e ausência têm efeitos distintos", () => {
  assert.equal(comparar("A", "B", "C"), 0);
  assert.equal(comparar("A", "A", "B"), 1);
  const v = apurar(abc, ["B", "0", "", "CA"], 1);
  assert.deepEqual([v.n, v.linhas.B.contra.A, v.linhas.A.contra.B, v.linhas[0].contra.B], [4, 1, 1, 1]);
  assert.equal(v.linhas.A.duas, 1);
  assert.equal(urna("guia", null).n, 99);
  assert.equal(urna("guia", "").n, 100);
  assert.equal(urna("guia", "0").linhas[0].primeira, 1);
  assert.throws(() => apurar(abc, ["AA"], 1));
  assert.throws(() => apurar(abc, ["D"], 1));
  assert.throws(() => apurar(abc, Array(121).fill("B"), 1));
});

test("Com apenas dois planos não há voto residual na iniciativa excluída", () => {
  const dois = ["A", "B"];
  const ap = urna("guia", "B", 1, dois);
  assert.equal(ap.plano, "B");
  assert.equal(ap.linhas.B.contra.A, 58);
  assert(!Object.hasOwn(ap.linhas, "C"));
});

test("O voto do visitante pode mudar o plano e a entrega", () => {
  assert.equal(urna("desempate", "A").plano, "A");
  assert.equal(urna("desempate", "B").plano, "B");
  assert.equal(urna("desempate", "C").tipo, "revisao");
});

test("Quórum e adesão usam >= e as duas formas de adesão são alternativas", () => {
  const votos = (a, b, c) => [...Array(a).fill("ABC"), ...Array(b).fill("BAC"), ...Array(c).fill("")];
  assert.equal(apurar(abc, votos(18, 0, 42), 1).plano, "A"); // 30% em primeiro
  assert.equal(apurar(abc, votos(16, 14, 30), 1).plano, "A"); // 50% entre as duas
  assert.equal(apurar(abc, votos(16, 13, 31), 1).plano, undefined);
  assert.equal(apurar(abc, votos(59, 0, 0), 1).quorum, false);
  assert.equal(urna("quorum").quorum, false);
  assert.equal(urna("adesao").linhas.B.adesao, false);
});

test("O ciclo troca o CDT na terceira rodada e aplica as margens na sexta", () => {
  const tipos = [1, 2, 3, 4, 5, 6].map(i => urna("ciclo", "BCA", i).tipo);
  assert.deepEqual(tipos, ["revisao", "revisao", "sorteio", "revisao", "revisao", "provisorio"]);
  const fim = urna("ciclo", "BCA", 6);
  assert.equal(fim.plano, "B");
  assert.deepEqual(abc.map(id => fim.linhas[id].pontos), [98, 102, 100]);
  assert.equal(urna("guia", "BCA", 6).tipo, "aprovado");
  assert.equal(urna("ciclo", null, 6).tipo, "empate");
});

test("Nenhuma participa das margens, mas nunca é plano provisório", () => {
  const votos = [...Array(80).fill("0"), ...Array(20).fill("BAC")];
  assert.equal(apurar(abc, votos, 1).plano, undefined);
  assert.equal(apurar(abc, votos, 6).plano, "B");
  assert.equal(apurar(abc, [], 6).tipo, "empate");
});

test("O desempate provisório respeita as primeiras escolhas e independe da ordem da lista", () => {
  // Uma pessoa escolhe só A. Duas preferem B a A, sem listar C.
  // As três comparações de cada plano somam 5 pontos tanto para A quanto para B.
  const votos = ["A", "BA", "BA"];
  for (const planos of [abc, ["C", "B", "A"]]) {
    const r = apurar(planos, votos, 6);
    assert.equal(r.tipo, "provisorio");
    assert.equal(r.linhas.A.pontos, r.linhas.B.pontos);
    assert.equal(r.plano, "B");
  }
});

test("Todas as cédulas completas e parciais preservam as margens e o quórum dos cenários", () => {
  const ordens = ["ABC", "ACB", "BAC", "BCA", "CAB", "CBA", "AB", "AC",
                  "BA", "BC", "CA", "CB", "A", "B", "C", "", "0", null];
  for (const perfil of ["guia", "ciclo", "quorum", "adesao", "desempate"]) {
    for (const voto of ordens) {
      const resultado = urna(perfil, voto);
      const n = (perfil === "quorum" ? 48 : 99) + (voto === null ? 0 : 1);
      assert.equal(resultado.n, n);
      assert.equal(resultado.quorum, n >= 60);
      const { linhas } = resultado;
      assert.equal(Object.values(linhas).reduce((s, l) => s + l.pontos, 0), 0);
      for (const x of abc) {
        assert(linhas[x].primeira <= linhas[x].duas && linhas[x].duas <= n);
        for (const y of [...abc, "0"]) {
          assert(linhas[x].contra[y] + linhas[y].contra[x] <= n);
          if (x !== y && resultado.plano === x) assert(linhas[x].contra[y] > linhas[y].contra[x]);
        }
      }
    }
  }
});
