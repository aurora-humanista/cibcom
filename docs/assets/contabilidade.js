// Os valores das rotas e a planilha vêm da mesma conta no gerador.
(() => {
  const rota = document.querySelector(".rota");
  const controles = rota.querySelector("fieldset");
  const resposta = rota.querySelector('[role="status"]');
  const atraso = rota.querySelector('input[type="checkbox"]');

  function comparar() {
    const frete = rota.querySelector('input[name="frete"]:checked');
    const { insumos, total, efeito, descricao } = frete.dataset;
    rota.querySelector('[data-conta="insumos"]').textContent = insumos + " h";
    rota.querySelector('[data-conta="total"]').textContent = total + " h";
    resposta.querySelector("strong").textContent = efeito;
    resposta.querySelector("span").textContent = descricao;
    resposta.querySelector("p").hidden = !atraso.checked;
  }

  controles.addEventListener("change", comparar);
  window.addEventListener("pageshow", comparar);
  comparar();
  controles.hidden = false;
})();
