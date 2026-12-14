/* O edital, a prova e a ata pertencem à mesma seleção fictícia. */
"use strict";
function montarFormacao(raiz, atualizar, anunciar, apresentar) {
  const { setores, candidato, distribuir, avaliar, listas, novasListas, contribuir, sortear } = Selecao;
  const um = seletor => raiz.querySelector(seletor);
  const todos = seletor => [...raiz.querySelectorAll(seletor)];
  const n = valor => valor.toLocaleString("pt-BR", { maximumFractionDigits: 3 });
  const escrever = (nome, texto) => {
    for (const el of todos(`[data-selecao="${nome}"]`)) el.textContent = texto;
  };
  const ativar = (nome, valor) => {
    for (const el of todos(`[data-${nome}]`)) {
      el.setAttribute("aria-pressed", String(el.dataset[nome] === String(valor)));
    }
  };
  const siglas = codigos => codigos.join(" · ") || "—";
  const linhas = todos(".quadro-vagas tbody tr");
  const figuras = linhas.map(el => el.querySelector("svg"));
  const urnas = todos(".conselhos-cdt li");
  const icones = todos(".ocupantes");
  for (const [k, grupo] of icones.entries()) {
    for (let j = 0; j < Selecao.cadeiras; j++) {
      const cadeira = document.createElementNS(grupo.namespaceURI, "use");
      cadeira.setAttribute("href", "#assento-" + k);
      cadeira.setAttribute("transform", `rotate(${15 + j * 30})`);
      grupo.append(cadeira);
    }
  }

  function inicial() {
    return {
      pessoas: setores.map(x => x.pessoas), regra: "proporcionais", destaque: 0,
      setor: 0, falta: 20, norte: 50, caso: "regular", revisado: false,
      poucos: false, atas: [], exemplo: false, alterado: false,
    };
  }
  let s = inicial();
  let ocupado = false;
  let geracao = 0;
  let sujo = true;
  let falha = "";
  const prova = () => avaliar(s.setor, s.falta, s.norte, s.caso, s.revisado);
  const resultado = () => s.atas.at(-1);
  const vagas = () => distribuir(s.pessoas)[s.regra];

  function edital(d) {
    ativar("regra", s.regra);
    const contas = todos("#quotas tbody tr");
    for (const [i, linha] of linhas.entries()) {
      linha.querySelector("b").textContent = s.pessoas[i];
      linha.querySelectorAll("button").forEach(b => {
        const v = s.pessoas[i] + Number(b.dataset.delta);
        b.disabled = v < 40 || v > 180;
      });
      linha.cells[3].textContent = d.proporcionais[i];
      contas[i].cells[1].textContent = n(Selecao.cadeiras * s.pessoas[i] / d.total);
      contas[i].cells[2].textContent = d.inteiras[i];
      contas[i].cells[3].textContent = d.extras.includes(i) ? "+1" : "—";
    }
    um(".quadro-setores").dataset.distribuicao = s.regra;
    for (const [k, regra] of ["iguais", "proporcionais"].entries()) {
      const grupo = icones[k];
      let j = 0;
      for (const [i, quantas] of d[regra].entries()) {
        for (let x = 0; x < quantas; x++) grupo.children[j++].setAttribute("class", "setor-" + i);
      }
      um(`#${regra}-desc`).textContent = setores.map((setor, i) => `${setor.nome} com ${d[regra][i]}`).join(", ") + ".";
    }
    const i = s.destaque;
    const qtd = d.proporcionais[i];
    const parcela = `${setores[i].nome} reúne ${s.pessoas[i]} das ${d.total} pessoas. `;
    escrever("criterio", parcela + (s.regra === "iguais" ?
      "Cada conselho recebe 3 vagas, mesmo quando muda o tamanho do setor." :
      `A cota de ${n(Selecao.cadeiras * s.pessoas[i] / d.total)} rende ${qtd} ${qtd === 1 ? "vaga" : "vagas"}${d.extras.includes(i) ? " porque a fração está entre as maiores" : ""}.`));
  }

  function tarefa(p) {
    const { nome, unidade, fonte, saldo, pedidos, pisos } = setores[s.setor];
    const medida = valor => `${valor} ${unidade}`;
    const [norte, sul] = p.entregas.map(medida);
    escrever("nome", nome);
    escrever("fonte", fonte);
    escrever("saldo", medida(saldo));
    um("[data-icone]").replaceChildren(figuras[s.setor].cloneNode(true));
    um("#setor-prova").value = s.setor;
    escrever("questao", `${fonte} · ${medida(saldo)} disponíveis. Norte pede ${pedidos[0]} e precisa de pelo menos ${pisos[0]}. Sul pede ${pedidos[1]} e precisa de pelo menos ${pisos[1]}.`);
    for (const b of todos("[data-falta]")) b.textContent = medida(b.dataset.falta);
    ativar("falta", s.falta);
    const regua = um("#oferta-norte");
    regua.min = saldo - pedidos[1];
    regua.max = pedidos[0];
    regua.value = s.norte;
    regua.setAttribute("aria-valuetext", `${norte} ao Norte e ${sul} ao Sul`);
    escrever("aoNorte", norte);
    const abertos = p.faltas.map((x, i) => x ? `${medida(x)} ${i ? "no Sul" : "no Norte"}` : "").filter(Boolean);
    escrever("aoSul", `O Sul recebe ${sul}. Ainda faltam ${abertos.join(" e ")}.`);
    todos(".destino").forEach((el, i) => {
      el.querySelector(".pedido").textContent = medida(pedidos[i]);
      el.querySelector(".recebe").textContent = "Entrega " + medida(p.entregas[i]);
      el.querySelector(".minimo").textContent = "Mínimo " + medida(pisos[i]);
      el.style.setProperty("--entregue", 100 * p.entregas[i] / pedidos[i] + "%");
      el.style.setProperty("--piso", 100 * pisos[i] / pedidos[i] + "%");
      el.classList.toggle("insuficiente", p.entregas[i] < pisos[i]);
    });

    ativar("caso", s.caso);
    escrever("entrega", `P07 indicou falta de ${medida(s.falta)} e destinou ${norte} ao Norte e ${sul} ao Sul.`);
    todos(".laudo tbody tr").forEach((linha, i) => {
      const analises = p.pareceres[i];
      for (let j = 0; j < 4; j++) {
        const passou = j === 3 ? p.maioria[i] : analises[j];
        const celula = linha.cells[j + 1];
        celula.textContent = passou === undefined ? "—" : passou ? "Sim" : "Não";
        celula.classList.toggle("negativo", passou === false);
      }
    });
    const total = pedidos[0] + pedidos[1];
    const motivo = [`${total} − ${saldo} = ${medida(total - saldo)}.`];
    if (!p.calculo) motivo.push("A falta indicada difere desse total.");
    if (p.limites) motivo.push("Os mínimos das duas vilas foram atendidos.");
    else {
      const i = p.entregas[0] < pisos[0] ? 0 : 1;
      motivo.push(`Faltam ${medida(pisos[i] - p.entregas[i])} para o mínimo ${i ? "do Sul" : "do Norte"}.`);
    }
    escrever("motivo", motivo.join(" "));
    um('[data-selecao="novaCorrecao"]').hidden = !s.revisado;
    escrever("novaCorrecao", "Após o recurso · " + (p.limites ? "Distribuição aceita." : "Distribuição ainda abaixo do mínimo.") +
      (p.calculo ? " Cálculo correto." : " O cálculo da falta continua incorreto."));
    escrever("parecer", p.pendente ? "Recurso em aberto" : p.apto ? "P07 habilitado" : "P07 fora da lista");
    um(".carimbo").classList.toggle("negativo", p.pendente || !p.apto);
    const situacao = p.apto ? "P07 entra no sorteio." : "P07 fica fora do sorteio. Os demais habilitados continuam.";
    let texto;
    if (p.pendente) {
      texto = "Os corretores exigiram que a falta fosse dividida igualmente entre as vilas. Essa regra não estava no edital. Uma pessoa recorreu e o painel suspendeu o sorteio.";
    } else if (s.revisado) {
      texto = `Outra banca retirou a exigência e reviu a turma inteira. ${p.reparados} pessoas recuperaram a habilitação, inclusive quem não recorreu. ${situacao}`;
    } else if (s.caso === "divergencia") {
      texto = `O segundo corretor leu a divisão de outra forma. O terceiro conferiu os mínimos e desempatou. ${situacao}`;
    } else {
      texto = situacao + (p.apto ? " Qualquer divisão que respeite o edital vale. Experimente o erro comum para ver um recurso." : " Confira os dois critérios ou tente outra divisão.");
    }
    escrever("decisao", texto);
    um('[data-selecao="efeito"]').hidden = s.caso !== "comum";
    escrever("efeito", p.pendente ? "A banca de recurso precisa revisar todas as respostas afetadas." :
      "A tabela mostra a correção original. O painel conferiu as reparações e o novo prazo de recurso terminou.");
  }

  function urna(p, v) {
    if (p.pendente) return;
    const r = resultado();
    const setorCurto = setores[(s.setor + 1) % setores.length].nome;
    const inscritos = r ? s.atas[0].entradas : listas(s.setor, p, s.poucos);
    const nome = setores[s.setor].nome;
    escrever("cabecalho", r ? (s.exemplo ? "CDT de exemplo" : "Conselhos sorteados") : "Listas de habilitados");
    const quantos = r ? r.resultados.reduce((a, b) => a + b.titulares.length, 0) : 0;
    escrever("ocupacao", r ? `${quantos} de 12 titulares` : "12 vagas");
    um("#poucos").disabled = ocupado;
    um("#poucos").checked = s.poucos;
    escrever("poucos", `Simular só uma pessoa apta em ${setorCurto}`);
    um("#turma-reduzida").hidden = Boolean(r);
    um("#novo-sorteio").hidden = !r;
    um("#ata").hidden = !r;
    um("#novo-sorteio").disabled = ocupado;
    um("#reproduzir").disabled = ocupado;
    const titular = x => x.titulares.includes(candidato);
    const suplente = x => x.suplentes.includes(candidato);
    const falta = `P07 ficou fora da lista de ${nome} porque não cumpriu todos os critérios da prova.`;
    const saida = um('[data-selecao="reposicao"]');
    saida.hidden = !s.poucos && !s.exemplo;
    if (!r) {
      const tamanho = inscritos[s.setor].length;
      const texto = p.apto ? `P07 concorre em ${nome}. São ${tamanho} pessoas para ${v[s.setor]} ${v[s.setor] === 1 ? "vaga" : "vagas"} de titular.` : falta;
      escrever("sorteados", texto + " Primeiro saem os titulares dos quatro setores, depois dois suplentes por setor.");
      saida.textContent = `Em ${setorCurto}, a lista é curta demais para preencher todos os postos.`;
    } else {
      const meu = r.resultados[s.setor];
      const status = !p.apto ? falta : titular(meu) ? `P07 entrou como titular em ${nome}.` :
        suplente(meu) ? `P07 é ${meu.suplentes.indexOf(candidato) + 1}º suplente em ${nome}.` :
          `P07 se habilitou em ${nome} e ficou fora das vagas de titular e de suplente.`;
      escrever("sorteados", status + (r.faltam ? "" : " Os quatro conselhos já podem elaborar as propostas de plano."));
      saida.textContent = s.exemplo ? "Você entrou diretamente no plano. Esta composição usa os dados iniciais e um sorteio de exemplo." :
        r.faltam ? `Em ${setorCurto}, faltam preencher ${r.faltam} postos, contando as suplências. Reabra a formação e a prova com os mesmos requisitos.` :
          "A nova prova habilitou mais dez pessoas. O segundo sorteio preencheu só as vagas em aberto.";
    }
    if (falha) escrever("sorteados", falha);
    for (const [i, el] of urnas.entries()) {
      const escolha = r?.resultados[i];
      const codigos = escolha ? escolha.titulares : inscritos[i];
      const titulo = el.querySelector("div span");
      titulo.textContent = escolha ? `${codigos.length}/${v[i]} ${v[i] === 1 ? "titular" : "titulares"}` : `${v[i]} ${v[i] === 1 ? "vaga" : "vagas"}`;
      const fila = el.querySelector("p");
      fila.replaceChildren();
      for (const codigo of codigos) {
        const elemento = document.createElement(codigo === candidato ? "mark" : "span");
        elemento.textContent = codigo;
        if (fila.childElementCount) fila.append(" ");
        fila.append(elemento);
      }
      const rodape = el.querySelector("small");
      rodape.hidden = !r;
      if (r) {
        rodape.textContent = "Suplentes · " + siglas(escolha.suplentes) + (escolha.faltam ? ` · ${escolha.faltam} em aberto` : "");
        rodape.classList.toggle("meu-codigo", suplente(escolha));
      }
    }
    um('[data-selecao="rotacao"]').hidden = !r?.rotacao.length;
    if (r) escrever("rotacao", "Primeira renovação · " + siglas(r.rotacao));
    escrever("origem", `${s.exemplo ? "Exemplo" : "Primeira composição"} · 12 titulares em vagas ${s.regra === "iguais" ? "iguais por setor" : "proporcionais ao número de trabalhadores"}.`);
    escrever("composicao", r ? r.resultados.map((item, i) => `${setores[i].nome} · ${siglas(item.titulares)}`).join("\n") : "");
  }

  function registrar() {
    const extracoes = um("#extracoes");
    extracoes.replaceChildren();
    function linha(rotulo, valor) {
      const p = document.createElement("p");
      const b = document.createElement("b");
      b.textContent = rotulo;
      p.append(b, document.createTextNode(valor));
      extracoes.append(p);
    }
    linha("CDT v1 · SHA-256", "A semente é o hash das três contribuições concatenadas em ordem. O sorteio parte das listas ordenadas por código. Os já escolhidos saem antes da próxima função.");
    for (const item of s.atas) {
      linha(item.edicao === "inicial" ? "Primeira seleção" : "Reposição", "Contribuições simuladas\n" + item.partes.join("\n"));
      linha("Semente", item.semente);
      for (const [i, setor] of setores.entries()) {
        if (!item.entradas[i].length) continue;
        const ordem = item.resultados[i].ordem;
        linha(`${setor.nome} · ${item.vagas[i]} ${item.vagas[i] === 1 ? "titular" : "titulares"} e 2 suplentes`,
          `Lista · ${siglas(item.entradas[i])}\nOrdem para titulares · ${siglas(ordem.titulares)}\nOrdem para suplentes · ${siglas(ordem.suplentes)}`);
      }
    }
  }

  function limpar() {
    geracao++;
    ocupado = false;
    falha = "";
    s.atas = [];
    s.exemplo = false;
    sujo = true;
    um("#ata").open = false;
    um("#extracoes").replaceChildren();
    um("#conferencia").textContent = "";
  }

  async function executar(acao) {
    if (ocupado || prova().pendente) return;
    const verificar = acao === "conferir";
    const complementar = acao === "completar";
    const token = ++geracao;
    const antiga = resultado();
    falha = "";
    ocupado = true;
    sujo = true;
    um("#conferencia").textContent = "";
    atualizar();
    let aviso;
    try {
      if (verificar) {
        let repetida = null;
        for (const ata of s.atas) {
          repetida = await sortear(ata.vagas, ata.entradas, ata.partes, repetida);
          if (token !== geracao) return;
          if (JSON.stringify(repetida) !== JSON.stringify(ata)) throw new Error("A ata diverge das entradas.");
        }
        aviso = "Conferido. A mesma semente reproduziu as listas, os titulares, os suplentes e os prazos.";
        um("#conferencia").textContent = aviso;
      } else {
        const v = vagas();
        const entradas = complementar ? novasListas(antiga) : listas(s.setor, prova(), s.poucos);
        const partes = acao === "exemplo" ? ["a", "b", "c"].map(c => c.repeat(32)) : contribuir();
        const nova = await sortear(v, entradas, partes, complementar ? antiga : null);
        if (token !== geracao) return;
        s.atas = complementar ? [antiga, nova] : [nova];
        s.exemplo = acao === "exemplo";
        registrar();
      }
    } catch (erro) {
      if (token !== geracao) return;
      aviso = verificar ? "Não foi possível reproduzir a ata. Confira os dados e tente novamente." :
        "Não foi possível sortear. Abra o site em HTTPS ou a versão portátil em um navegador com Web Crypto.";
      if (verificar) um("#conferencia").textContent = aviso;
      else {
        falha = aviso;
        console.error(erro);
      }
    } finally {
      if (token === geracao) {
        ocupado = false;
        sujo = true;
        atualizar();
        if (acao !== "exemplo") {
          anunciar(aviso || um('[data-selecao="sorteados"]').textContent);
          if (!verificar && !um("#sorteio").hidden) apresentar("sorteio");
          if (verificar && !um("#sorteio").hidden) um("#reproduzir").focus({ preventScroll: true });
        }
      }
    }
  }

  function mudar(dados) {
    limpar();
    Object.assign(s, dados, { alterado: true });
    atualizar();
    anunciar(um(".etapa:not([hidden]) .resposta").innerText);
  }

  for (const b of todos("[data-regra]")) b.addEventListener("click", () => {
    if (s.regra !== b.dataset.regra) mudar({ regra: b.dataset.regra });
  });
  for (const b of todos("[data-pessoas]")) b.addEventListener("click", () => {
    const i = Number(b.dataset.pessoas);
    s.pessoas[i] += Number(b.dataset.delta);
    mudar({ destaque: i });
    if (b.disabled) linhas[i].querySelector("button:enabled").focus({ preventScroll: true });
  });
  um("#setor-prova").addEventListener("change", e => {
    const setor = Number(e.target.value);
    const dados = setores[setor];
    mudar({ setor, norte: dados.saldo - dados.pedidos[1], falta: 20, revisado: false });
  });
  for (const b of todos("[data-falta]")) b.addEventListener("click", () => {
    if (s.falta !== Number(b.dataset.falta)) mudar({ falta: Number(b.dataset.falta), revisado: false });
  });
  um("#oferta-norte").addEventListener("input", e => mudar({ norte: e.target.valueAsNumber, revisado: false }));
  for (const b of todos("[data-caso]")) b.addEventListener("click", () => {
    if (s.caso !== b.dataset.caso || s.revisado) mudar({ caso: b.dataset.caso, revisado: false });
  });
  um("#poucos").addEventListener("change", e => mudar({ poucos: e.target.checked }));
  um("#novo-sorteio").addEventListener("click", () => {
    mudar({ poucos: false });
    um("#poucos").focus({ preventScroll: true });
  });
  um("#reproduzir").addEventListener("click", () => executar("conferir"));

  function exibir(nome) {
    for (const quadro of todos("[data-quadro]")) quadro.hidden = quadro.dataset.quadro !== nome;
    if (sujo) {
      const d = distribuir(s.pessoas);
      const p = prova();
      edital(d);
      tarefa(p);
      urna(p, d[s.regra]);
      sujo = false;
    }
    const p = prova();
    return [
      [s.regra === "iguais" ? "Iguais" : "Proporc."],
      [setores[s.setor].id + " · P07"],
      [p.pendente ? "Pendente" : p.apto ? "Apto" : "Inapto"],
      [resultado() ? (resultado().faltam ? "Incompleto" : "12 titulares") : "A sortear"],
    ];
  }

  function limite() {
    if (prova().pendente) return "recurso";
    if (resultado()?.faltam || (!resultado() && s.alterado)) return "sorteio";
    return null;
  }

  function botao(nome) {
    if (nome === "recurso" && prova().pendente) return "Pedir revisão à banca →";
    if (nome !== "sorteio" || (resultado() && !resultado().faltam)) return "";
    if (ocupado) return "Sorteando…";
    return resultado() ? "Nova prova e reposição →" : "Sortear os conselhos →";
  }

  function acao(nome) {
    if (nome === "recurso") {
      mudar({ revisado: true });
      apresentar("recurso");
    } else executar(resultado()?.faltam ? "completar" : "sortear");
  }

  return {
    exibir, limite, botao, acao,
    ocupado: () => ocupado,
    atalho() {
      if (!resultado() && !s.alterado && !ocupado && !falha) executar("exemplo");
    },
    reiniciar() {
      limpar();
      s = inicial();
    },
  };
}
