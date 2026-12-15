/* Verificação opcional da Central no site gerado. Cada caso usa uma aba nova, sem rede. */
"use strict";
const { test, before, after } = require("node:test");
const assert = require("node:assert/strict");
const { resolve } = require("node:path");
const { readFile } = require("node:fs/promises");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const pagina = nome => pathToFileURL(resolve(__dirname, "../docs", nome + ".html")).href;
let navegador;
before(async () => {
  navegador = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
});
after(async () => { await navegador?.close(); });

async function percurso(t, largura = 1280) {
  const aba = await navegador.newPage({ offline: true, locale: "pt-BR", reducedMotion: "reduce",
    viewport: { width: largura, height: 844 } });
  const erros = [];
  aba.on("pageerror", erro => erros.push(erro.message));
  t.after(async () => {
    await aba.close();
    assert.deepEqual(erros, []);
  });
  const ir = async etapa => {
    await aba.goto(pagina("passo-a-passo") + "#" + etapa);
    await aba.locator("#" + etapa).waitFor();
  };
  const clicar = seletor => aba.locator(seletor).click();
  const texto = seletor => aba.locator(seletor).innerText();
  const escolher = (campo, valor) => clicar(`:is([data-campo="${campo}"], [data-escolha="${campo}"]) [data-valor="${valor}"]:visible`);
  const painel = nome => clicar(`[data-aba="${nome}"]`);
  const decidir = async () => {
    await ir("revisao");
    await clicar("#abrir-central");
    await aba.locator("#plano").waitFor();
  };
  return { aba, clicar, texto, escolher, painel, ir, decidir };
}

async function abrir(t, ampliado = false) {
  const tela = await percurso(t);
  const { aba, clicar, escolher, ir } = tela;
  await ir("diretrizes");
  if (ampliado) {
    await clicar("#cenario-longo summary");
    await escolher("moinho", 108);
  }
  await clicar('[data-cedula="M"]');
  await clicar("#votar-diretrizes");
  await aba.locator("#ata-longa").waitFor();
  return tela;
}

test("a mesa identifica o limite do forno do Sul após dois aumentos da procura", async t => {
  const { aba, clicar, texto, escolher, painel, ir, decidir } = await abrir(t, true);
  await ir("minuta");
  await escolher("familias", 4);
  for (const obra of ["rede", "pausa"]) {
    await decidir();
    await escolher("obra", obra);
    await painel("imprevistos");
    await escolher("evento", "procura");
    await escolher("resposta", "manter");
    await clicar("[data-fechar]:visible");
    await aba.locator("#procura").waitFor();
  }
  await ir("cestas");
  await aba.locator("#norte").press("Home");
  await ir("procura");
  await escolher("periodo", 1);
  await ir("minuta");
  await escolher("mesa", 0);
  const diagnostico = await texto("#minuta .resposta:visible");
  assert.match(diagnostico, /Sul/);
  assert.match(diagnostico, /900/);
  assert.match(diagnostico, /40 pães/);
  await escolher("mesa", 1);
  assert.match(await texto("#minuta .resposta:visible"), /40 pães/);
  await painel("plano");
  assert.match(await texto("#comparativo"), /12\.000 pedidos/);

  // Os 100 e 40 pedidos além dos fornos já integram o déficit de 2.040 − 1.800.
  await ir("cestas");
  await aba.locator("#norte").press("End");
  await ir("procura");
  await escolher("periodo", 0.5);
  await ir("minuta");
  await escolher("mesa", 0);
  const ambos = await texto("#minuta .resposta:visible");
  assert.match(ambos, /Norte.*1\.000.*1\.100/);
  assert.match(ambos, /Sul.*900.*940/);
  assert.match(ambos, /240 pães/);
});

test("a decisão sobre a farinha compara as entregas e a fila da lavanderia", async t => {
  const { aba, texto, escolher, painel, ir, decidir } = await abrir(t);
  await ir("minuta");
  await escolher("familias", 12);
  await escolher("mesa", 1);
  await escolher("lavagem", "consulta");
  await escolher("lavagem", "parcial");
  await decidir();
  await painel("imprevistos");
  await escolher("evento", "farinha");
  const linha = nome => aba.locator(".contas-evento tbody tr").filter({ hasText: nome }).locator("td").allTextContents();
  assert.deepEqual(await linha(/peças lavadas/i), ["54.000", "54.600", "54.000"]);
  assert.deepEqual(await linha(/fila final/i), ["600", "540", "600"]);
  for (const [valor, sinal] of [["manter", "mais"], ["agir", "menos"]]) {
    await escolher("resposta", valor);
    const efeito = await texto("#resultado-evento");
    assert.match(efeito, new RegExp("600 peças a " + sinal));
    assert.match(efeito, valor === "agir" ? /60 pedidos a mais/ : /60 pedidos a menos/);
  }
});

test("o exemplo do SACCI deixa a decisão pendente intacta e permite retomá-la", async t => {
  const { aba, clicar, texto, escolher, painel, decidir } = await abrir(t);
  await decidir();
  await escolher("obra", "moinho");
  await painel("imprevistos");
  await escolher("evento", "farinha");
  const sessao = () => aba.evaluate(() => sessionStorage.getItem("cibcom-percurso-anual-v3"));
  const antes = await sessao();
  assert.ok(antes);
  await aba.goto(pagina("sacci"));
  await clicar('a[href*="#central-imprevistos"]');
  await aba.locator("#central.pronta").waitFor();
  assert.match(await texto("#situacao-central"), /somente leitura/i);
  assert.match(await texto("#titulo-imprevisto"), /energia/);
  assert.equal(await aba.locator("#central [data-valor]:enabled").count(), 0);
  assert.equal(await aba.locator("[data-fechar]:visible").count(), 0);
  await clicar('[data-dia="300"]');
  assert.deepEqual(await aba.locator(".leitura-evento dd").allTextContents(), ["0", "240", "40"]);
  assert.equal(await sessao(), antes);
  const verExemplo = aba.locator('#imprevistos [data-ver="plano"]');
  assert.match(await verExemplo.innerText(), /exemplo/i);
  await verExemplo.click();
  await aba.locator("#plano").waitFor();
  assert.match(await texto("#situacao-central"), /somente leitura/i);
  await clicar("#meu-plano");
  await aba.locator("#resposta-evento button:enabled").first().waitFor();
  assert.match(await texto("#titulo-imprevisto"), /moinho/);
  assert.equal(await sessao(), antes);
  await escolher("resposta", "agir");
  await clicar("[data-fechar]:visible");
  await aba.locator("#procura").waitFor();
  assert.match(await texto("#heranca-anual"), /180 kg/);
});

test("consultar um exemplo não troca a resposta votada nem reabre o plano concluído", async t => {
  const { aba, clicar, texto, escolher, painel, decidir } = await abrir(t);
  await decidir();
  await escolher("obra", "pausa");
  await painel("imprevistos");
  await escolher("evento", "procura");
  await escolher("resposta", "agir");
  const consultar = async () => {
    await aba.goto(pagina("passo-a-passo") + "#central-imprevistos");
    await aba.locator("#central.pronta").waitFor();
    assert.match(await texto("#situacao-central"), /somente leitura/i);
    assert.equal(await aba.locator("#novo-plano").isVisible(), false);
    assert.equal(await aba.locator("#experimentar-evento").isVisible(), false);
    await clicar("#meu-plano");
    await aba.locator("#meu-plano").waitFor({ state: "hidden" });
  };
  await consultar();
  await painel("imprevistos");
  assert.match(await texto("#resultado-evento"), /13\.000/);
  await clicar("[data-fechar]:visible");
  for (let ano = 2; ano <= 6; ano++) {
    await aba.locator("#procura").waitFor();
    await decidir();
    if (ano < 6) await escolher("obra", "pausa");
    await clicar("[data-fechar]:visible");
  }
  await aba.locator("#historico").waitFor();
  const historico = await texto("#linhas-anuais");
  await consultar();
  await aba.locator("#historico").waitFor();
  assert.equal(await aba.locator("#linhas-anuais tr.passado").count(), 6);
  assert.equal(await texto("#linhas-anuais"), historico);
  assert.equal(await aba.locator("#central [data-valor]:enabled").count(), 0);
});

test("o guia no celular antecede as vagas e guarda a preferência sem alterar o plano", async t => {
  const { aba, clicar, texto, ir } = await percurso(t, 390);
  await aba.goto(pagina("passo-a-passo"));
  const guia = aba.locator("#guia-percurso button");
  const dado = () => aba.evaluate(() => sessionStorage.getItem("cibcom-percurso-anual-v3"));
  assert.equal(await guia.isVisible(), true);
  const dica = aba.locator("#dica-percurso");
  assert.match(await dica.innerText(), /Iguais por setor.*Lavanderia/);
  assert.ok((await dica.boundingBox()).y < (await aba.locator(".plenarias").boundingBox()).y);
  await clicar('.plenarias [data-regra="iguais"]');
  assert.match(await dica.innerText(), /Lavanderia.*2 para 3 vagas/);
  await clicar('.plenarias [data-regra="proporcionais"]');
  assert.match(await dica.innerText(), /Lavanderia.*3 para 2 vagas/);
  await clicar('[data-pessoas="1"][data-delta="10"]');
  assert.match(await dica.innerText(), /Energia.*90 pessoas/);
  assert.equal(await aba.locator(".quadro-vagas tr.em-foco th").innerText(), "Energia");
  const antes = await dado();
  await guia.press("Enter");
  assert.equal(await guia.getAttribute("aria-expanded"), "false");
  assert.equal(await dica.isVisible(), false);
  assert.equal(await dado(), antes);
  await aba.reload();
  assert.equal(await texto("#guia-percurso button"), "Mostrar guia");
  await ir("prova");
  assert.equal(await dica.isVisible(), false);
  await guia.press("Space");
  assert.equal(await guia.getAttribute("aria-expanded"), "true");
  assert.match(await dica.innerText(), /mínimos/);
  assert.equal(await aba.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
});

test("o guia acompanha as 18 etapas, as pendências e a passagem para a Central", async t => {
  const { aba, clicar, texto, escolher, painel } = await percurso(t);
  await aba.goto(pagina("passo-a-passo"));
  assert.equal(await aba.locator("#dica-percurso").isVisible(), true);
  const dicas = new Set();
  const dica = async () => texto("#dica-percurso");
  const central = async () => texto("#dica-central");
  const avancar = async id => {
    await clicar(".passagem .seguinte:visible");
    await aba.locator("#" + id).waitFor();
  };
  for (const id of await aba.locator(".etapa").evaluateAll(itens => itens.map(el => el.id))) {
    if (id !== "edital") await avancar(id);
    const atual = await dica();
    assert.ok(atual.length > 20 && !/undefined|NaN/.test(atual), id);
    dicas.add(atual);
    if (id === "recurso") {
      await clicar('[data-caso="comum"]');
      assert.match(await dica(), /revisão/i);
      await clicar("[data-acao]");
    }
    if (id === "sorteio") {
      await clicar("[data-acao]");
      await aba.locator("a.seguinte").waitFor();
    }
    if (id === "diretrizes") {
      assert.match(atual, /seis anos/);
      await clicar('[data-cedula="M"]');
      await clicar("#votar-diretrizes");
      assert.match(await dica(), /M.*1\.600/);
    }
    if (id === "minuta") {
      await clicar("[data-acao]");
      await escolher("lavagem", "consulta");
      assert.match(await dica(), /equipe/);
      await escolher("lavagem", "parcial");
      await clicar("[data-acao]");
      assert.match(await dica(), /A.*B/);
    }
    if (id === "votacao") {
      await clicar("#baixa");
      assert.match(await dica(), /quórum/);
      await clicar("#baixa");
    }
    if (id === "assembleia") {
      await clicar("[data-pedido]");
      assert.match(await dica(), /2 h/);
      await escolher("aceite", "nao");
    }
    if (id === "moinho") {
      await escolher("recebimento", "pendente");
      assert.match(await dica(), /2 kg/);
      await clicar("[data-acao]");
    }
  }
  assert.equal(dicas.size, 18);
  await clicar("#abrir-central");
  assert.match(await central(), /ano 1.*ano 2/);
  await painel("imprevistos");
  await escolher("evento", "farinha");
  assert.match(await central(), /reserva/);
  await escolher("resposta", "agir");
  assert.match(await central(), /180 kg/);
  await painel("plano");
  await escolher("obra", "moinho");
  await clicar("[data-fechar]:visible");
  await aba.locator("#procura").waitFor();
  assert.match(await dica(), /ano 1/i);
  await avancar("minuta");
  assert.equal(await aba.locator("#dica-percurso").isVisible(), false);
  await clicar("#guia-percurso button");
  assert.ok((await dica()).length > 20);
});

test("o exemplo tem orientação própria e o guia funciona mesmo sem armazenamento", async t => {
  const { aba, clicar, texto, ir } = await percurso(t, 320);
  await aba.addInitScript(() => Object.defineProperty(window, "sessionStorage", {
    get() { throw new Error("Armazenamento desativado"); },
  }));
  await ir("diretrizes");
  assert.equal(await aba.locator("#guia-percurso button").isVisible(), true);
  await clicar("#guia-percurso button");
  await aba.goto(pagina("passo-a-passo") + "#central-imprevistos");
  await aba.locator("#meu-plano").waitFor();
  assert.equal(await aba.locator("#dica-central").isVisible(), false);
  await clicar("#guia-central button");
  assert.match(await texto("#dica-central"), /exemplo/i);
  assert.equal(await aba.locator("#central [data-valor]:enabled").count(), 0);
  await clicar("#meu-plano");
  await aba.locator("#meu-plano").waitFor({ state: "hidden" });
  assert.match(await texto("#dica-percurso"), /seis anos/);
});

test("a Central só abre dicas novas nos anos seguintes e respeita a opção de ocultar", async t => {
  const { aba, clicar, decidir, ir, escolher, painel, texto } = await abrir(t);
  const guia = aba.locator("#dica-central");
  await ir("minuta");
  await decidir();
  await escolher("obra", "pausa");
  await painel("imprevistos");
  await escolher("evento", "energia");
  await escolher("resposta", "manter");
  await clicar("[data-fechar]:visible");
  await aba.locator("#procura").waitFor();
  await ir("minuta");
  assert.equal(await aba.locator("#dica-percurso").isVisible(), false);
  await decidir();
  await painel("imprevistos");
  await escolher("evento", "energia");
  assert.equal(await guia.isVisible(), false);
  await escolher("evento", "procura");
  assert.equal(await guia.isVisible(), true);
  assert.match(await guia.innerText(), /vilas/);
  await aba.reload();
  await aba.locator("#imprevistos").waitFor();
  assert.equal(await guia.isVisible(), true);
  await clicar("#guia-central button");
  await escolher("evento", "farinha");
  assert.equal(await guia.isVisible(), false);
  await escolher("resposta", "manter");
  await painel("plano");
  await escolher("obra", "moinho");
  await clicar("[data-fechar]:visible");
  await aba.locator("#procura").waitFor();
  assert.equal(await texto("#guia-percurso button"), "Mostrar guia");
  await clicar("#guia-percurso button");
  assert.match(await texto("#dica-percurso"), /ano 2/);
  await clicar("[data-reiniciar]");
  await clicar('#reinicio-anual [value="reiniciar"]');
  await aba.locator("#edital").waitFor();
  assert.match(await texto("#dica-percurso"), /Iguais por setor/);
});

test("o balanço final compara trajetórias sem reabrir decisões e só aparece após o sexto ano", async t => {
  const { aba, clicar, decidir, escolher, painel, texto } = await abrir(t);
  const dados = () => aba.evaluate(() => sessionStorage.getItem("cibcom-percurso-anual-v3"));
  const fim = aba.locator("#balanco-final");
  const eventos = ["farinha", "procura", "energia", "farinha", "procura", "energia"];
  const obras = ["moinho", "rede", "rede", "pausa", "pausa"];
  for (const [i, evento] of eventos.entries()) {
    await decidir();
    if (i < 5) await escolher("obra", obras[i]);
    await painel("historico");
    assert.equal(await fim.isVisible(), false);
    await painel("imprevistos");
    await escolher("evento", evento);
    await escolher("resposta", i === 4 ? "manter" : "agir");
    await clicar("[data-fechar]:visible");
    await aba.locator(i === 5 ? "#historico" : "#procura").waitFor();
  }
  assert.equal(await fim.isVisible(), true);
  assert.equal(await texto("#titulo-historia"), "Balanço dos seis anos");
  assert.equal(await aba.locator("#comparar-ordem").isVisible(), false);
  const original = await dados();
  const tabela = await texto("#linhas-anuais");
  const total = campo => texto(`[data-total-final="${campo}"] td:first-of-type`);
  assert.equal(await total("paes"), "2.985.000");
  assert.equal(await total("falta"), "345.000");
  assert.equal(await total("horas"), "122.845");
  assert.equal(await total("fila"), "40");
  assert.match(await texto("#diferenca-final"), /200 pães a mais por dia/);
  assert.match(await texto("#decisoes-final"), /atingiu a meta e ainda faltaram 60\.000/);
  assert.equal(await aba.locator("#serie-final polyline").count(), 2);
  assert.deepEqual(await aba.locator("#serie-final polyline").evaluateAll(linhas =>
    linhas.map(linha => getComputedStyle(linha).fill)), ["none", "none"]);
  await clicar('[data-ano-final="2"]');
  assert.match(await texto("#decisoes-final"), /10\.400/);
  await aba.selectOption("#cenario-final", "manter");
  await aba.locator('[data-medida-final="fila"]').press("Enter");
  await clicar('[data-ano-final="3"]');
  assert.match(await texto("#decisoes-final"), /40 h/);
  assert.match(await texto("#valor-plano-final"), /40/);
  assert.match(await texto("#valor-cenario-final"), /240/);
  assert.match(await aba.locator("#serie-final-desc").textContent(), /Ano 3.*40.*240/);
  assert.match(await texto("#diferenca-final"), /200 pedidos a menos na fila/);
  const [arquivo] = await Promise.all([aba.waitForEvent("download"), clicar("#baixar-comparacao-final")]);
  assert.equal(arquivo.suggestedFilename(), "cibcom-balanco-manter.csv");
  const csv = await readFile(await arquivo.path(), "utf8");
  assert.match(csv, /"Total de horas";122845;122647,5;197,5/);
  assert.match(csv, /"Ano 3";"Pedidos na fila[^"]*";40;240;-200/);
  await aba.selectOption("#cenario-final", "moinho");
  assert.match(await texto("#diferenca-final"), /coincidem nos seis anos/);
  assert.match(await texto("#saldo-final"), /mesmos totais/);
  await clicar("#ver-registro-final");
  assert.equal(await aba.locator("#registro details:nth-child(3)").getAttribute("open"), "");
  assert.equal(await dados(), original);
  assert.equal(await texto("#linhas-anuais"), tabela);
  await aba.reload();
  await fim.waitFor();
  assert.equal(await total("horas"), "122.845");
  await aba.goto(pagina("passo-a-passo") + "#central-imprevistos");
  await aba.locator("#meu-plano").waitFor();
  await painel("historico");
  assert.equal(await fim.isVisible(), false);
  assert.equal(await texto("#titulo-historia"), "Seis anos em números");
  await clicar("#meu-plano");
  await fim.waitFor();
  await clicar("#novo-plano");
  await clicar('#reinicio-anual [value="reiniciar"]');
  await aba.locator("#edital").waitFor();
  assert.equal(await fim.isVisible(), false);
});
