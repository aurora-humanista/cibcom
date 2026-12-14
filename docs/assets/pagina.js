(() => {
  "use strict";

  const porId = (id) => document.getElementById(id);
  const dados = JSON.parse(porId("evidencia").textContent);
  const escolha = (nome) => document.querySelector('input[name="' + nome + '"]:checked').value;
  const numero = (valor, casas) => valor.toLocaleString("pt-BR", {
    minimumFractionDigits: casas, maximumFractionDigits: casas
  });

  function mostrarBarra(barra, fracao, rotulo, melhor = false) {
    barra.querySelector("b").textContent = rotulo;
    barra.querySelector("i").style.width = fracao * 100 + "%";
    barra.classList.toggle("melhor", melhor);
  }

  function ferrovia() {
    const { esperar, concluir, chance } = dados.linha[escolha("sinal")];
    const diferenca = concluir - esperar;
    mostrarBarra(porId("esperar"), esperar / 1000, numero(esperar, 2) + " h", diferenca > 0);
    mostrarBarra(porId("concluir"), concluir / 1000, numero(concluir, 2) + " h", diferenca < 0);
    porId("chance").textContent = "A chance estimada de carga alta é de " + numero(chance * 100, 2) + "%.";
    const decisao = diferenca > 0 ? "Esperar" : "Terminar a linha";
    porId("vantagem").textContent = decisao + " poupa " + numero(Math.abs(diferenca), 2) + " h em média.";
  }

  // Primeiro atendemos a meta até onde o minério permite. Cada unidade
  // restante substitui uma peça da técnica B por uma da técnica A.
  function ensaiarTecnicas(disponivel) {
    const alvo = 80;
    const produzidas = Math.min(disponivel, alvo);
    const rapida = Math.min(produzidas, disponivel - produzidas);
    const lenta = produzidas - rapida;
    return { rapida, lenta, horas: 9 * rapida + 9.5 * lenta, faltam: alvo - produzidas };
  }

  function tecnicas() {
    const estoque = porId("estoque");
    const disponivel = estoque.valueAsNumber;
    const { rapida, lenta, horas, faltam } = ensaiarTecnicas(disponivel);
    porId("quantidade").value = disponivel + " unidades";
    estoque.setAttribute("aria-valuetext", disponivel + " unidades de minério");
    porId("rapida").textContent = rapida;
    porId("lenta").textContent = lenta;
    const [a, b] = document.querySelectorAll(".mistura i");
    a.style.width = rapida / 80 * 100 + "%";
    b.style.width = lenta / 80 * 100 + "%";
    const folga = disponivel - 2 * rapida - lenta;
    const aviso = faltam ? (faltam === 1 ? "Falta uma peça para a meta." : "Faltam " + faltam + " peças para a meta.")
      : folga < 1 ? "" : folga === 1 ? "Sobra uma unidade de minério." : "Sobram " + folga + " unidades de minério.";
    porId("custo-tecnicas").textContent = ((rapida + lenta) + " peças em " +
      horas.toLocaleString("pt-BR") + " horas. " + aviso).trim();
    let texto = "Mais uma unidade de minério permite trocar uma peça de B por A e poupar meia hora.";
    if (faltam) texto = "Mais uma unidade de minério permite fazer mais uma peça pela técnica B.";
    if (lenta === 0) texto = "Mais minério já não poupa trabalho. Todas as peças usam a técnica mais rápida.";
    porId("margem").textContent = texto;
  }

  function padaria() {
    const tempo = porId("tempo");
    const estimativa = 70 / (tempo.valueAsNumber / 100);
    porId("fracao").value = tempo.value + "%";
    tempo.setAttribute("aria-valuetext", tempo.value + "% do dia");
    const texto = estimativa.toLocaleString("pt-BR", { maximumFractionDigits: 1 }) + " pães";
    mostrarBarra(porId("estimativa"), estimativa / 280, texto, true);
  }

  function estabilidade() {
    const contagem = dados.ajuste[porId("janela").value][porId("limite").value];
    const legenda = porId("balanco").querySelectorAll("b");
    const novos = document.createDocumentFragment();
    contagem.forEach((n, grupo) => {
      legenda[grupo].textContent = n;
      for (let i = 0; i < n; i++) {
        const ponto = document.createElement("i");
        ponto.className = "grupo-" + grupo;
        novos.append(ponto);
      }
    });
    porId("pontos").replaceChildren(novos);
  }

  function distribuicao() {
    const serie = dados.distribuicao[escolha("renda")];
    porId("fundos").querySelectorAll(".barra").forEach((barra, i) => {
      mostrarBarra(barra, serie[i], numero(serie[i] * 100, 1) + "%", serie[i] <= .5);
    });
  }

  function escala() {
    const [, trabalho, producao] = dados.gpu[porId("setores").value];
    const segundos = (ms) => numero(ms / 1000, ms < 1000 ? 3 : 2) + " s";
    mostrarBarra(porId("incorporado"), trabalho / 6000, segundos(trabalho));
    mostrarBarra(porId("bruta"), producao / 6000, segundos(producao));
  }

  const graficos = [
    ['input[name="sinal"]', ferrovia],
    ["#estoque", tecnicas],
    ["#tempo", padaria],
    ["#janela, #limite", estabilidade],
    ['input[name="renda"]', distribuicao],
    ["#setores", escala]
  ];
  for (const [seletor, atualizar] of graficos) {
    document.querySelectorAll(seletor).forEach((el) => {
      el.addEventListener(el.type === "range" ? "input" : "change", atualizar);
    });
    atualizar();
  }
  // Os navegadores podem restaurar controles ao voltar dos painéis.
  window.addEventListener("pageshow", () => graficos.forEach(([, atualizar]) => atualizar()));

  function prepararMenu(botao) {
    const nav = porId(botao.getAttribute("aria-controls"));
    function abrir(ativo) {
      nav.classList.toggle("aberto", ativo);
      botao.setAttribute("aria-expanded", String(ativo));
    }
    botao.hidden = false;
    botao.addEventListener("click", () => abrir(!nav.classList.contains("aberto")));
    document.addEventListener("click", (e) => {
      if (!botao.contains(e.target)) abrir(false);
    });
    document.addEventListener("focusin", (e) => {
      if (!nav.contains(e.target) && !botao.contains(e.target)) abrir(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && nav.classList.contains("aberto")) {
        abrir(false);
        botao.focus();
      }
    });
  }
  document.querySelectorAll(".util").forEach(prepararMenu);
  document.documentElement.classList.remove("sem-js");

  // O primeiro link corresponde ao assunto de abertura, mesmo acima do sumário.
  const links = [...document.querySelectorAll("#temario a")];
  const secoes = links.map((a) => porId(a.hash.slice(1)));
  const rotulo = document.querySelector(".temas span");
  let atual = -1;
  let ocupado = false;
  function marcarTema() {
    ocupado = false;
    const altura = Math.max(96, Math.min(220, window.innerHeight * .3));
    let visivel = 0;
    secoes.forEach((secao, i) => {
      if (secao.getBoundingClientRect().top <= altura) visivel = i;
    });
    if (visivel === atual) return;
    if (atual >= 0) links[atual].removeAttribute("aria-current");
    links[visivel].setAttribute("aria-current", "location");
    rotulo.textContent = links[visivel].textContent.trim();
    atual = visivel;
  }
  function agendar() {
    if (ocupado) return;
    ocupado = true;
    requestAnimationFrame(marcarTema);
  }
  window.addEventListener("scroll", agendar, { passive: true });
  window.addEventListener("resize", agendar);
  document.addEventListener("toggle", agendar, true);
  marcarTema();
})();
