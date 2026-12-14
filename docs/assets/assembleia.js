/* A sessão inteira vive nesta página. Uma cédula por participante e rodada. */
(() => {
  "use strict";
  const { regras, exigidas, perfis, opcoes, cedulas, comparar, apurar } = Votacao;
  const raiz = document.querySelector(".assembleia");
  const sessao = raiz.querySelector("#sessao");
  const cena = raiz.querySelector("#cena");
  const inicio = cena.innerHTML;
  const diagrama = cena.querySelector(".moinho").outerHTML;
  const trilha = [...raiz.querySelectorAll(".trilha button")];
  const numero = n => n.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
  const pct = (v, n) => n ? numero(100 * v / n) + "%" : "—";
  const nome = id => id === "0" ? "Branco" : id;
  const letras = ids => ids.map(nome).join(" × ");
  const ordem = voto => voto === null ? "Sem participação" : voto === "" ? "Abstenção registrada" :
    voto === "0" ? "Em branco" : [...voto].join(" › ");
  const rotulo = id => id === "0" ? "o branco" : id;
  const botao = (acao, texto, classe = "texto") =>
    `<button class="${classe}" data-acao="${acao}">${texto}</button>`;
  const ir = (i, texto, classe = "principal") =>
    `<button class="${classe}" data-ir="${i}">${texto}</button>`;

  function nova() {
    return {
      passo: 0, norte: 55, assinaturas: exigidas, perfil: "guia", anteriores: null,
      voto: undefined, registrado: false, par: null, historico: [], diferenca: false,
    };
  }
  let s = nova();
  const plano = () => opcoes(s.norte, s.assinaturas, s.anteriores);
  const ids = () => Object.keys(plano().planos);
  const rodada = () => s.historico.length + 1;
  const serie = n => `Série ${Math.ceil(n / regras.rodadas)} · Rodada ${1 + (n - 1) % regras.rodadas} de ${regras.rodadas}`;
  const modelo = () => ids().includes("C") ? "BCA" : "BA";
  const votos = () => cedulas(s.perfil, ids(), s.voto);
  const totalizar = () => apurar(ids(), votos(), rodada());

  function limparVoto() {
    s.voto = undefined;
    s.registrado = false;
    s.par = null;
    s.diferenca = false;
  }

  function quadro(planos) {
    return `<table class="divisoes">
      <caption>Divisão dos 100 kg de farinha</caption>
      <thead><tr><th scope="col">Plano</th><th scope="col">Norte</th><th scope="col">Sul</th></tr></thead>
      <tbody>${Object.entries(planos).map(([id, n]) =>
        `<tr><th scope="row"><b>${id}</b> ${id === "C" ? "Popular" : "CDT"}</th><td>${n} kg</td><td>${100-n} kg</td></tr>`
      ).join("")}</tbody></table>`;
  }

  function distribuir(norte, sul, planoNorte = null) {
    for (const [bairro, kg, pedido] of [["norte", norte, 70], ["sul", sul, 50]]) {
      cena.querySelector(`[data-quilos="${bairro}"]`).textContent = kg + " kg";
      const barra = cena.querySelector(`[data-estoque="${bairro}"]`);
      barra.hidden = false;
      barra.style.setProperty("--recebido", (100*kg/70) + "%");
      barra.closest("figure").querySelector(".leitura-barra").hidden = false;
      const referencia = planoNorte === null ? pedido : bairro==="norte" ? planoNorte : 100-planoNorte;
      const saldo = referencia - kg;
      const registro = planoNorte === null ? "Pedido" : "Plano";
      const falta = saldo===0 ? "atendido" : saldo<0 ? `${-saldo} kg a mais` : `${saldo} kg a menos`;
      cena.querySelector(`[data-pedido="${bairro}"]`).textContent = `${registro} de ${referencia} kg · ${falta}`;
    }
  }

  function atualizarEmenda() {
    const n = s.norte;
    const { viavel, incorporada } = plano();
    const controle = cena.querySelector("#farinha");
    controle.setAttribute("aria-valuetext", `Norte ${n} kg, Sul ${100-n} kg`);
    cena.querySelector("#divisao").textContent = `Norte ${n} kg · Sul ${100-n} kg`;
    const aviso = cena.querySelector("#viabilidade");
    aviso.textContent = !viavel
      ? `O ${n < 50 ? "Norte" : "Sul"} ficaria ${n < 50 ? 50-n : n-60} kg abaixo do mínimo. O CDT precisa apontar essa restrição.`
      : incorporada ? "Os dois mínimos são respeitados. O CDT pode incorporar a emenda e precisa justificar sua resposta."
      : "Essa divisão já consta das opções. O CDT mantém a minuta.";
    distribuir(n, 100-n);
  }

  function emenda() {
    const base = s.anteriores || { A: 60, B: 50 };
    return `<div class="dupla">
      <div class="fala">
        <h2 tabindex="-1">O que você mudaria?</h2>
        <p>Na minuta do Corpo Deliberativo Técnico (CDT), o plano A reserva <strong>${base.A} kg</strong> ao Norte e B reserva <strong>${base.B} kg</strong>. O restante vai ao Sul.</p>
        <p>Na assembleia do bairro, proponha uma divisão. O SACCI confere os mínimos de 50 kg para o Norte e 40 kg para o Sul.</p>
        <div class="dosar">
          <label for="farinha">Farinha para o Norte</label>
          <output id="divisao" for="farinha"></output>
          <input id="farinha" type="range" min="45" max="65" step="1" value="${s.norte}" aria-describedby="viabilidade">
          <div class="marcas" aria-hidden="true"><span>45 kg</span><span>50</span><span>55</span><span>60</span><span>65 kg</span></div>
        </div>
        <p id="viabilidade" class="nota" aria-live="polite"></p>
        <div class="acoes">${ir(2, "Ver a resposta do CDT")}${ir(0, "Voltar", "texto")}</div>
      </div>
      ${diagrama}
    </div>`;
  }

  function publicacao() {
    const { planos, viavel, incorporada, popular } = plano();
    const resposta = incorporada
      ? `O CDT acolhe a emenda em B. A divisão de ${s.norte} kg para o Norte e ${100-s.norte} kg para o Sul garante os dois mínimos e atende melhor o Sul do que A.`
      : viavel ? "O CDT mantém a minuta. A divisão proposta já aparece entre as alternativas."
      : `O CDT recusa a emenda. O ${s.norte < 50 ? "Norte ficaria com "+s.norte+" kg, abaixo dos 50" : "Sul ficaria com "+(100-s.norte)+" kg, abaixo dos 40"} kg garantidos. A e B permanecem.`;
    return `<div class="dupla">
      <div class="fala">
        <h2 tabindex="-1">O que vai a voto?</h2>
        <p>${resposta} A resposta é pública. Se houver erro ou omissão, a assembleia pode recorrer a um painel cidadão sorteado.</p>
        ${s.anteriores?.C
          ? `<p>A iniciativa popular C já entrou na rodada anterior. Os moradores mantiveram sua proposta e dispensam novas assinaturas.</p>`
          : `<p>Os moradores também propõem um plano próprio, com <strong>${popular} kg ao Norte e ${100-popular} kg ao Sul</strong>. Uma emenda não exige assinaturas. Para pôr C na cédula, o bairro precisa de 2% dos 120 eleitores.</p>
            <fieldset class="assinaturas"><legend>Assinaturas reunidas</legend>
              ${[0,1,2,3].map(q => `<label><input type="radio" name="apoio" value="${q}" ${s.assinaturas===q?"checked":""}><span>${q}</span></label>`).join("")}
            </fieldset>`}
        <p class="nota" role="status" id="limiar"></p>
        <div class="acoes">${ir(3, "Preencher a cédula")}${ir(1, "Rever emenda", "texto")}</div>
      </div>
      <div class="folha">
        <div id="publicadas"></div>
        <h3>Parecer do minipúblico</h3>
        <p>O grupo de cidadãos sorteados recomenda A. Assim, faltariam 10 kg em cada bairro. É uma recomendação. A decisão cabe ao eleitorado.</p>
        <details><summary>Calendário desta rodada</summary>
          <ol class="datas">
            <li><b>Antes da publicação</b>As assembleias emendam a minuta e recebem as respostas do CDT.</li>
            <li><b>15 dias antes</b>O CDT publica as opções e as simulações. Iniciativas populares podem entrar até oito dias antes do voto.</li>
            <li><b>De 12 a 2 dias antes</b>O minipúblico ouve os proponentes e publica seu parecer.</li>
            <li><b>Durante 7 dias</b>A população vota. A apuração começa no encerramento.</li>
          </ol>
        </details>
      </div>
    </div>`;
  }

  function atualizarOpcoes() {
    const { planos } = plano();
    cena.querySelector("#publicadas").innerHTML = quadro(planos);
    cena.querySelector("#limiar").textContent = s.anteriores?.C
      ? "A, B e C seguem para a nova votação."
      : planos.C ? "Três assinaturas atingem o mínimo. C entra ao lado de A e B."
      : `São necessárias ${exigidas} assinaturas. Só A e B chegam à cédula.`;
  }

  function perfil() {
    const outros = cedulas(s.perfil, ids(), null).length;
    const lista = Object.entries(perfis).filter(([id]) => id !== "ciclo" || plano().planos.C);
    return `<div class="perfil">
      <label for="perfil">Cenário de votação</label>
      <select id="perfil">${lista.map(([id, caso]) =>
        `<option value="${id}" ${id===s.perfil?"selected":""}>${caso.nome}</option>`).join("")}</select>
      <p>${outros} pessoas já participaram. ${!plano().planos.C && s.perfil==="guia" ? "Sem C, todos os votos ordenados do exemplo comparam apenas A e B." : perfis[s.perfil].motivo}</p>
      ${!plano().planos.C?'<p>Com dois planos, as cédulas omitem C. O cenário de maiorias em círculo exige três planos.</p>':""}
    </div>`;
  }

  function cedula() {
    const { planos } = plano();
    const marcados = s.voto && s.voto !== "0" ? s.voto : "";
    const opcoes = Object.entries(planos).map(([id, kg]) => {
      const posto = marcados.indexOf(id) + 1;
      return `<button class="ordenar" data-plano="${id}" aria-pressed="${!!posto}">
        <b>${id}</b><span>Norte ${kg} kg · Sul ${100-kg} kg</span>
        <i>${posto ? posto + "ª" : '<span aria-hidden="true">+</span><span class="somente">Incluir</span>'}</i>
      </button>`;
    }).join("");
    const especiais = [["0","Em branco"], ["","Abster-se"], [null,"Não participar"]]
      .map(([v, texto]) => `<button data-tipo="${v===null?"fora":v}" aria-pressed="${s.voto===v}">${texto}</button>`).join("");
    const exemplo = ordem(modelo());
    const escolhido = s.voto !== undefined;
    return `<div class="dupla">
      <div class="fala">
        <h2 tabindex="-1">Como você votaria?</h2>
        <p>Escolha os planos em ordem de preferência. Comece pelo favorito. Para retirar uma opção, toque nela outra vez.</p>
        <p>Você pode indicar só uma parte. Os planos omitidos empatam abaixo dos que você marcou.</p>
        ${perfil()}
        <details><summary>Voto em branco, abstenção e revoto</summary>
          <p>O branco dá preferência a “nenhum plano”. A abstenção registrada conta como participação, sem preferência. Quem não participa fica fora da contagem.</p>
          <p>O voto do plano é pessoal. Até o encerramento vale a última cédula. A célula também oferece voto em papel, que prevalece sobre o digital.</p>
        </details>
        ${ir(2, "Voltar às opções", "texto")}
      </div>
      <div class="folha urna">
        <h3>${s.registrado ? "Confira o registro" : "Sua cédula"}</h3>
        ${s.registrado ? quadro(planos) : `<div class="classificar">${opcoes}</div>
        <div class="especiais">${especiais}</div>`}
        <p id="ordem-voto" role="status">${escolhido
          ? (marcados ? "Sua ordem" : "Sua escolha") + ` <strong>${ordem(s.voto)}</strong>`
          : "Selecione uma opção para começar."}</p>
        ${s.registrado
          ? `<p>${s.voto===null ? "Nesta rodada, sua presença não entra no quórum." : "Você pode trocar o voto até encerrar a rodada. Só a última escolha entra na contagem."}</p>
            <div class="acoes">${ir(4, "Encerrar e apurar")}${botao("editar","Trocar escolha")}</div>`
          : `<div class="acoes"><button class="principal" data-acao="registrar" ${escolhido?"":"disabled"}>${s.voto===null?"Confirmar ausência":"Registrar escolha"}</button>
             ${escolhido?botao("limpar", "Limpar"):botao("exemplo", "Usar exemplo " + exemplo)}</div>`}
      </div>
    </div>`;
  }

  function pares(ids) {
    return ids.flatMap((a, i) => ids.slice(i + 1).map(b => [a, b]));
  }

  // As cinco fileiras têm 100 lugares. Cada ponto representa um participante.
  function plenaria(votantes, a, b) {
    let indice = 0;
    const grupos = [12, 16, 20, 24, 28].map((n, fila) => {
      const r = 89 + 35 * fila;
      return Array.from({length:n}, (_, i) => {
        const angulo = Math.PI * (1 - (i + 0.5) / n);
        const x = (264 + r * Math.cos(angulo)).toFixed(2);
        const y = (249 - r * Math.sin(angulo)).toFixed(2);
        const posicao = indice++;
        const voce = posicao === votantes.length-1 && s.voto !== null;
        const v = votantes[posicao];
        const lado = v === undefined ? "vazio" : ["segundo", "igual", "primeiro"][comparar(v,a,b) + 1];
        return `<g transform="translate(${x} ${y})" class="${lado}">
          <circle r="9"/>${lado==="igual"?'<path d="M-5 0H5"/>':""}
          ${voce?'<circle r="14" class="voce"/>':""}</g>`;
      }).join("");
    });
    const na = votantes.filter(v => comparar(v,a,b)>0).length;
    const nb = votantes.filter(v => comparar(v,a,b)<0).length;
    const iguais = votantes.length - na - nb;
    const posicao = s.voto === null ? "Você não participou." :
      ["Sua escolha favorece " + rotulo(b) + ".", "Seu voto não distingue o par.", "Sua escolha favorece " + rotulo(a) + "."][comparar(s.voto,a,b)+1];
    return `<figure class="plenario">
      <svg viewBox="0 0 528 265" role="img" aria-labelledby="votos-title votos-desc">
        <title id="votos-title">${nome(a)} frente a ${nome(b)}</title>
        <desc id="votos-desc">${na} preferem ${rotulo(a)}, ${nb} preferem ${rotulo(b)} e ${iguais} não distinguem o par entre ${votantes.length} participantes.</desc>
        ${grupos.join("")}
        <text x="264" y="217" text-anchor="middle">${votantes.length}</text>
        <text x="264" y="242" text-anchor="middle" class="unidade">pessoas</text>
      </svg>
      <figcaption>
        <div class="legenda-votos">
          <span class="pref-a">${nome(a)} <b>${na}</b></span>
          <span class="pref-b">${nome(b)} <b>${nb}</b></span>
          <span class="pref-igual">Sem preferência <b>${iguais}</b></span>
        </div>
        <p class="por-que">${explicarPar(votantes,a,b)}</p>
        <p>${s.voto===null?"":"O círculo duplo marca seu lugar. "}${posicao}</p>
      </figcaption>
    </figure>`;
  }

  function explicarPar(votantes, a, b) {
    const lado = id => votantes.filter(v => comparar(v,id,id===a?b:a)>0);
    const va = lado(a), vb = lado(b);
    if (va.length===vb.length) return "O confronto empatou. Para vencer, um plano precisa de mais votos que o rival.";
    const [mais, menos, grupo] = va.length>vb.length ? [a,b,va] : [b,a,vb];
    if (menos==="0") return `Quem marcou ${mais} o prefere ao branco, mesmo que tenha indicado outro plano em primeiro lugar.`;
    if (mais==="0") return "Mais pessoas preferiram nenhum plano a esta opção.";
    const outros = grupo.filter(v=>v[0]!==mais).length;
    if (!outros) return `Todas as pessoas que preferem ${mais} a ${menos} colocaram ${mais} em primeiro lugar.`;
    return `${grupo.length} pessoas preferem ${mais} a ${menos}. Dessas, ${outros===1?"uma colocou":outros+" colocaram"} outro plano em primeiro lugar.`;
  }

  function contagem(votantes, a, b) {
    const grupos = new Map();
    for (const voto of votantes) grupos.set(voto, (grupos.get(voto)||0)+1);
    return `<details class="conferencia"><summary>De onde vieram esses votos?</summary>
      <table><caption>Preferências neste confronto</caption>
        <thead><tr><th scope="col">Ordem</th><th scope="col">Pessoas</th><th scope="col">Preferência no par</th></tr></thead>
        <tbody>${[...grupos].map(([v,n]) =>
          `<tr><th scope="row">${ordem(v)}</th><td>${n}</td><td>${[nome(b),"Empate",nome(a)][comparar(v,a,b)+1]}</td></tr>`
        ).join("")}</tbody>
      </table>
      <p>Cada pessoa conta uma vez em cada confronto. Se não indicar nenhum dos dois, eles empatam nessa cédula. “Branco” significa que nenhum plano foi escolhido.</p>
    </details>`;
  }

  function motivo(r) {
    if (!r.quorum) return "Faltou quórum";
    if (!r.maioria) return "Nenhum plano venceu todos os confrontos";
    if (!r.linhas[r.maioria].adesao) return "Faltou adesão ao plano " + r.maioria;
    return "O plano " + r.maioria + " foi aprovado";
  }

  function apuracao() {
    const r = totalizar();
    const votantes = votos();
    const foco = r.maioria || ids()[0];
    const opcoes = pares([foco, ...ids().filter(id => id !== foco), "0"]);
    const [a, b] = s.par || opcoes[0];
    const l = r.linhas[foco];
    const primeira = ids().map(id => id + " recebeu " + r.linhas[id].primeira).join(", ").replace(/, ([ABC] recebeu \d+)$/, " e $1");
    const vence = r.maioria
      ? `${foco} supera ${ids().filter(id=>id!==foco).map(id=>`${id} por ${l.contra[id]} a ${r.linhas[id].contra[foco]}`).join(" e ")}. Também vence o branco.`
      : "Empatar ou perder uma comparação impede a aprovação. Confira os pares no desenho.";
    const condicao = (ok, titulo, texto) => `<li><b class="${ok?"cumpriu":"faltou"}"><span aria-hidden="true">${ok?"✓":"×"}</span> ${titulo}</b> ${texto}</li>`;
    return `<div class="dupla contagem">
      <div class="fala">
        <h2 tabindex="-1">${motivo(r)}</h2>
        <p>Contando só as primeiras escolhas, ${primeira}. Para vencer, um plano precisa superar todos os outros, dois a dois.</p>
        <ul class="condicoes">
          ${condicao(!!r.maioria, "Maioria", vence)}
          ${condicao(r.quorum, "Quórum", `Participaram ${r.n} de ${regras.eleitores} eleitores (${pct(r.n,regras.eleitores)}). O mínimo é 50%.`)}
          ${r.maioria ? condicao(l.adesao, "Adesão", `${foco} ficou em primeiro em ${pct(l.primeira,r.n)} das cédulas (mínimo de 30%) e entre os dois primeiros em ${pct(l.duas,r.n)} (mínimo de 50%). Basta atingir um dos limites.`)
            : "<li><b>Adesão</b> Sem vencedor nos confrontos, nenhum plano chega a esta verificação.</li>"}
        </ul>
        <div class="acoes">${ir(5,r.tipo==="aprovado"?"Acompanhar a entrega":"Ver o próximo passo")}${botao("refazer","Testar outro voto")}</div>
      </div>
      <div class="apurador">
        <h3>Compare dois a dois</h3>
        <div class="duelos" role="group" aria-label="Confrontos">
          ${opcoes.map(par => `<button data-par="${par.join("")}" aria-pressed="${par[0]===a&&par[1]===b}">${letras(par)}</button>`).join("")}
        </div>
        ${plenaria(votantes,a,b)}
        ${contagem(votantes,a,b)}
      </div>
    </div>`;
  }

  function memoria(r) {
    return `<ol class="rodadas" aria-label="Resultados por rodada">${[...s.historico,r].map((t,i) =>
      `<li><span>${serie(i+1)}</span><strong>${t.tipo==="provisorio"?"Provisório · "+t.plano:motivo(t)}</strong></li>`
    ).join("")}</ol>`;
  }

  function classificacao(r) {
    return `<div class="margens">
      <h3>Como se calcula o desempate</h3>
      <p>Somam-se as diferenças de votos em cada confronto, inclusive contra o branco. Entre os planos com maior soma, prevalece o que teve mais primeiras escolhas.</p>
      <table><thead><tr><th scope="col">Plano</th><th scope="col">Margens</th><th scope="col">1ª escolha</th></tr></thead>
        <tbody>${ids().map(id=>`<tr><th scope="row">${id}</th><td>${r.linhas[id].pontos}</td><td>${r.linhas[id].primeira}</td></tr>`).join("")}</tbody>
      </table>
    </div>`;
  }

  function resultado() {
    const r = totalizar();
    const fim = r.tipo==="empate" || r.tipo==="provisorio";
    if (r.plano) {
      const n = plano().planos[r.plano];
      const provisorio = r.tipo==="provisorio";
      return `<div class="dupla">
        <div class="fala">
          <h2 tabindex="-1">${provisorio ? "Mandato provisório" : "A hora de conferir a entrega"}</h2>
          ${provisorio ? `<p>Após duas séries sem acordo, ${r.plano} vence pela soma das margens e, se necessário, pelas primeiras escolhas. Sorteia-se outro CDT. Este plano volta obrigatoriamente a voto na rodada de plano seguinte.</p>` : ""}
          <p>O plano ${r.plano} destina <strong>${n} kg ao Norte e ${100-n} kg ao Sul</strong>. O Executivo cumpre o mandato. Cada conselho de trabalhadores organiza as fornadas da sua padaria.</p>
          <p>O moinho registra a saída dos 100 kg. As duas padarias conferem o recebimento.</p>
          <label class="ocorrencia"><input type="checkbox" id="falta" ${s.diferenca?"checked":""}> Simular 2 kg a menos na entrega ao Sul</label>
          <p class="nota" id="saldo" role="status"></p>
          <div class="acoes">${botao("refazer","Testar outra votação","principal")}<a href="trabalho.html#contabilidade-social-geral">Conferir as horas</a></div>
        </div>
        ${diagrama}
      </div>
      ${provisorio ? classificacao(r):""}
      ${rodada()>1?memoria(r):""}`;
    }
    const sorteio = r.tipo==="sorteio";
    const titulo = fim ? "O desempate também terminou em empate" :
      sorteio ? "É hora de sortear outro CDT" : "As opções voltam para revisão";
    return `<div class="dupla">
      <div class="fala">
        <h2 tabindex="-1">${titulo}</h2>
        <p>${motivo(r)}. O plano vigente continua enquanto se delibera.</p>
        <p>${fim
          ? "As maiores somas de margens também empataram nas primeiras escolhas. A regra do projeto ainda não resolve esse caso. A simulação deixa o resultado em aberto."
          : sorteio ? "Três rodadas terminaram sem decisão. O CDT inteiro é dissolvido. Outro sorteio entre habilitados recompõe os conselhos técnicos, sem os integrantes que acabaram de sair."
          : "O CDT deve examinar as preferências e as contestações, rever as alternativas e abrir nova consulta sobre compromissos novos."}</p>
        ${fim ? "" : `<p>${plano().planos.C ? "C permanece sem coleta de novas assinaturas. " : ""}Você pode rever a minuta ou repetir o cenário com as mesmas preferências para explorar o impasse.</p>`}
        <div class="acoes">${fim?botao("reiniciar","Recomeçar","principal"):
          botao("rodada","Rever a minuta","principal")+botao("repetir","Repetir o cenário")}</div>
      </div>
      <div class="folha">
        <h3>Histórico da votação</h3>
        ${memoria(r)}
        ${fim ? classificacao(r) : "<p>Depois de três rodadas sem decisão, muda o CDT. Se a segunda série de três também terminar sem decisão, tenta-se escolher um plano provisório pela soma das margens.</p>"}
      </div>
    </div>`;
  }

  function entrega() {
    const r = totalizar();
    if (!r.plano) return;
    const n = plano().planos[r.plano];
    distribuir(n, 100-n-(s.diferenca?2:0), n);
    cena.querySelector("#saldo").textContent = s.diferenca
      ? `Há 2 kg a esclarecer. As padarias receberam 98 kg. ${n>58?"O Sul ficou abaixo do mínimo. ":""}A conta fica provisória até a conferência do estoque e do transporte.`
      : "As duas pontas confirmam os 100 kg. Os moradores ainda conferem a qualidade do pão e os horários. Essa informação orienta o próximo plano.";
  }

  function trilhaAtual() {
    for (const [i, btn] of trilha.entries()) {
      btn.disabled = i > 3 && (!s.registrado || i === 5 && s.passo < 4);
      if (i === s.passo) btn.setAttribute("aria-current","step");
      else btn.removeAttribute("aria-current");
      btn.closest("li").classList.toggle("feito", i < s.passo);
    }
    const linha = raiz.querySelector(".serie");
    linha.hidden = !s.historico.length;
    linha.textContent = serie(rodada());
  }

  const estreito = matchMedia("(max-width:775px)");
  function ordenarLeitura() {
    // O desenho precede a ação seguinte em telas de uma coluna, inclusive ao usar o teclado.
    const dupla = cena.querySelector(".dupla");
    const acoes = dupla.querySelector(".fala > .acoes, :scope > .acoes");
    if (!acoes || dupla.classList.contains("partida")) return;
    const destino = estreito.matches ? dupla : dupla.querySelector(".fala");
    if (acoes.parentNode !== destino) destino.append(acoes);
  }
  estreito.addEventListener("change", ordenarLeitura);

  function exibir(passo, foco) {
    s.passo = passo;
    trilhaAtual();
    cena.innerHTML = [() => inicio, emenda, publicacao, cedula, apuracao, resultado][passo]();
    ordenarLeitura();
    if (passo === 0) cena.querySelector(".acoes").hidden = false;
    if (passo === 1) atualizarEmenda();
    if (passo === 2) atualizarOpcoes();
    if (passo === 5) entrega();
    if (foco === false) return;
    const alvo = cena.querySelector(foco || "h2") || cena.querySelector("h2");
    alvo.focus({preventScroll:true});
    if (!foco) {
      const topo = sessao.getBoundingClientRect().top;
      if (topo < 0 || topo > window.innerHeight * 0.36)
        sessao.scrollIntoView({block:"start"});
    } else if (alvo.getBoundingClientRect().bottom > window.innerHeight ||
               alvo.getBoundingClientRect().top < 0) alvo.scrollIntoView({block:"nearest"});
  }

  function proxima(repetir) {
    const r = totalizar();
    if (r.tipo !== "revisao" && r.tipo !== "sorteio") return;
    s.historico.push(r);
    s.anteriores = plano().planos;
    if (repetir) {
      // As preferências e a publicação inteira são mantidas nesta experiência.
      exibir(4);
    } else {
      limparVoto();
      exibir(1);
    }
  }

  sessao.addEventListener("input", e => {
    if (e.target.id === "farinha") {
      s.norte = Number(e.target.value);
      limparVoto();
      atualizarEmenda();
      trilhaAtual();
    }
  });

  sessao.addEventListener("change", e => {
    const alvo = e.target;
    if (alvo.name === "apoio") {
      s.assinaturas = Number(alvo.value);
      if (!plano().planos.C && s.perfil === "ciclo") s.perfil = "guia";
      limparVoto();
      atualizarOpcoes();
      trilhaAtual();
    } else if (alvo.id === "perfil") {
      s.perfil = alvo.value;
      s.registrado = false;
      s.par = null;
      exibir(3, "#perfil");
    } else if (alvo.id === "falta") {
      s.diferenca = alvo.checked;
      entrega();
    }
  });

  function marcar(voto, seletor) {
    s.voto = voto;
    s.par = null;
    exibir(3, seletor);
  }

  raiz.addEventListener("click", e => {
    const bot = e.target.closest("button");
    if (!bot) return;
    const { ir, acao, tipo, plano: id, par } = bot.dataset;
    if (ir !== undefined) {
      if (Number(ir)<3) s.registrado=false;
      exibir(Number(ir));
    }
    if (id) {
      const lista = s.voto && s.voto !== "0" ? s.voto : "";
      const selecao = lista.includes(id) ? lista.replace(id,"") : lista + id;
      marcar(selecao || undefined, `[data-plano="${id}"]`);
    }
    if (tipo !== undefined)
      marcar(tipo === "fora" ? null : tipo, `[data-tipo="${tipo}"]`);
    if (par) {
      s.par = [...par];
      const aberto = cena.querySelector(".conferencia").open;
      exibir(4, `[data-par="${par}"]`);
      cena.querySelector(".conferencia").open = aberto;
    }
    switch (acao) {
      case "reiniciar": s=nova(); exibir(0); break;
      case "atalho": exibir(3); break;
      case "limpar": marcar(undefined, ".ordenar"); break;
      case "exemplo": marcar(modelo(), '[data-acao="registrar"]'); break;
      case "registrar":
        if (s.voto === undefined) break;
        s.registrado=true;
        exibir(3, ".urna .principal");
        break;
      case "editar":
      case "refazer":
        if (acao==="refazer") limparVoto();
        s.registrado=false;
        s.diferenca=false;
        exibir(3, acao==="editar"?".ordenar":undefined);
        break;
      case "rodada": proxima(false); break;
      case "repetir": proxima(true); break;
    }
  });

  // Sem scripts, os dois mapas têm links diretos para todas as explicações.
  const chaves = raiz.querySelector(".chaves-mapa");
  const mapas = [...raiz.querySelectorAll(".organograma")];
  function ativar(mapa, link) {
    for (const a of mapa.querySelectorAll("figure a")) {
      if (a===link) a.setAttribute("aria-current","true");
      else a.removeAttribute("aria-current");
    }
    for (const trecho of mapa.querySelectorAll(".explica-no section"))
      trecho.hidden = "#" + trecho.id !== link.hash;
  }
  function mostrarMapa(id) {
    for (const btn of chaves.querySelectorAll("button"))
      btn.setAttribute("aria-pressed", String(btn.getAttribute("aria-controls")===id));
    for (const mapa of mapas) mapa.hidden = mapa.id !== id;
  }
  for (const mapa of mapas) {
    const links = [...mapa.querySelectorAll("figure a")];
    ativar(mapa, links[mapa.id==="mapa-plano"?4:2]);
    for (const link of links) link.addEventListener("click", event => {
      event.preventDefault();
      ativar(mapa,link);
      const nota = mapa.querySelector(".explica-no");
      if (nota.getBoundingClientRect().top > window.innerHeight-95)
        nota.scrollIntoView({block:"nearest"});
    });
  }
  chaves.addEventListener("click", e => {
    const btn = e.target.closest("button");
    if (btn) mostrarMapa(btn.getAttribute("aria-controls"));
  });
  mostrarMapa("mapa-plano");
  chaves.hidden=false;
  raiz.querySelector(".trilha").hidden=false;
  raiz.querySelector('[data-acao="reiniciar"]').hidden=false;
  raiz.classList.add("pronta");
  exibir(0, false);

  function destino() {
    const hash = location.hash.slice(1);
    if (hash==="votar" || hash==="apuracao") {
      s=nova();
      if (hash==="apuracao") {
        s.voto=modelo();
        s.registrado=true;
      }
      exibir(s.registrado?4:3);
    }
    const destinoDoMapa = document.getElementById(hash);
    const mapa = destinoDoMapa?.closest(".organograma");
    if (mapa) {
      mostrarMapa(mapa.id);
      const link = [...mapa.querySelectorAll("figure a")].find(a=>a.hash===location.hash);
      if (link) ativar(mapa,link);
    }
    if (mapa || hash==="organogramas")
      raiz.querySelector(".organizacao").scrollIntoView({block:"start"});
  }
  destino();
  window.addEventListener("hashchange",destino);
})();
