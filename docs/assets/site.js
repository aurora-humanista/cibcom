(() => {
  "use strict";
  // Links anteriores à integração do painel, inclusive no pacote offline.
  if (document.body.classList.contains("pagina-atalho-central")) {
    const entrada = location.hash;
    const destino = entrada === "#triagem" || entrada.startsWith("#plano=") ? entrada : "#central-exemplo";
    location.replace("passo-a-passo.html" + location.search + destino);
    return;
  }
  const raiz = document.documentElement;
  const amostras = [...document.querySelectorAll("[data-cor]")];
  const local = location.protocol === "file:";
  const chave = "cibcom-tinta";
  function pintar(cor) {
    if (!amostras.some(b => b.dataset.cor === cor)) cor = "azul";
    raiz.dataset.tinta = cor;
    amostras.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.cor === cor)));
    // Alguns navegadores separam o armazenamento de cada arquivo local.
    if (local) {
      document.querySelectorAll("a[href]").forEach(a => {
        const alvo = /^([a-z-]+\.html)(?:\?cor=[a-z]+)?(#[a-z0-9-]+)?$/.exec(a.getAttribute("href"));
        if (alvo) a.setAttribute("href", alvo[1] + "?cor=" + cor + (alvo[2] || ""));
      });
    }
  }
  let cor;
  try { cor = localStorage.getItem(chave); } catch { /* armazenamento bloqueado */ }
  pintar(new URLSearchParams(location.search).get("cor") || cor);
  for (const botao of amostras) {
    botao.addEventListener("click", () => {
      pintar(botao.dataset.cor);
      try { localStorage.setItem(chave, botao.dataset.cor); } catch { /* opcional */ }
    });
  }
  raiz.classList.remove("sem-js");

  const indice = document.querySelector(".indice-guia details");
  if (indice) {
    const compacto = matchMedia("(max-width: 835px)");
    const ajustar = () => { indice.open = !compacto.matches; };
    ajustar();
    compacto.addEventListener("change", ajustar);
  }

  const busca = document.getElementById("buscar");
  if (!busca) return;
  const apagar = document.getElementById("apagar");
  const encontrados = document.getElementById("encontrados");
  const normal = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const blocos = [...document.querySelectorAll(".grupo")].map(grupo => ({
    grupo,
    letra: document.querySelector('.letras a[href="#' + grupo.querySelector("h2").id + '"]'),
    itens: [...grupo.querySelectorAll(".verbete")].map(el => ({
      el, valor: normal(el.querySelector("dt").textContent + " " + el.querySelector("dd").textContent)
    }))
  }));
  function filtrar() {
    const termos = normal(busca.value).trim().split(/\s+/);
    let n = 0;
    for (const {grupo, letra, itens} of blocos) {
      const antes = n;
      for (const {el, valor} of itens) {
        el.hidden = !termos.every(t => valor.includes(t));
        if (!el.hidden) n++;
      }
      grupo.hidden = letra.hidden = n === antes;
    }
    apagar.hidden = busca.value.length === 0;
    encontrados.textContent = n ? n + (n === 1 ? " verbete" : " verbetes") : "Nenhum verbete encontrado.";
  }
  busca.addEventListener("input", filtrar);
  apagar.addEventListener("click", () => {
    busca.value = "";
    filtrar();
    busca.focus();
  });
  window.addEventListener("hashchange", () => {
    const alvo = document.getElementById(location.hash.slice(1));
    if (alvo && alvo.closest("[hidden]")) {
      busca.value = "";
      filtrar();
      alvo.scrollIntoView();
    }
  });
  window.addEventListener("pageshow", filtrar);
  filtrar();
})();
