/* O balanço só lê anos encerrados. Cada comparação reexecuta o mesmo município. */
"use strict";
const Balanco = (h => {
  const mil = valor => Math.round(valor * 1000);
  const horas = a => (mil(a.balanco.horas) + mil(a.obraHoras) + mil(a.balanco.horasReparo)) / 1000;

  function encerrado(plano) {
    return plano?.fase === "final" && plano.fechados === h.anos &&
      plano.bases?.length === h.anos && plano.escolhas?.length === h.anos;
  }

  function apurar(plano, anos) {
    if (!encerrado(plano) || anos.length !== h.anos || anos.some((a, i) => a.ano !== i + 1)) {
      throw new Error("O balanço requer os seis anos encerrados em ordem.");
    }
    const soma = obter => anos.reduce((total, a) => total + obter(a, a.balanco), 0);
    // Cada fila inicial já entrou como demanda no ano de origem.
    const recebidos = soma((a, r) => r.recebidos - a.fila);
    const fila = anos.at(-1).balanco.fila;
    return {
      pedidos: soma((a, r) => r.pedidosPao), paes: soma((a, r) => r.soma),
      falta: soma((a, r) => r.semPao), norte: soma((a, r) => r.faltaNorte), sul: soma((a, r) => r.faltaSul),
      recebidos, atendidos: recebidos - fila, fila, pecas: soma((a, r) => r.pecas),
      producao: soma((a, r) => mil(r.horas)) / 1000, obras: soma(a => a.obraHoras),
      plantao: soma((a, r) => r.horasReparo), horas: soma(a => mil(horas(a))) / 1000,
    };
  }

  function cenarios(plano) {
    if (!encerrado(plano)) return [];
    const ampliado = plano.bases[0].moinho === 108;
    const lista = [{ id: "sem", nome: "Sem novas obras", nota: "A capacidade inicial permanece a mesma nos seis anos. Nenhuma hora vai para obras." }];
    if (!ampliado) lista.push({ id: "moinho", nome: "Moinho primeiro", nota: "A equipe conclui o moinho nos anos 1 e 2 e a rede nos anos 3 e 4, sem pausas." });
    lista.push({ id: "rede", nome: ampliado ? "Rede sem pausas" : "Rede primeiro", nota: ampliado ?
      "O moinho já está ampliado. A equipe conclui a rede nos anos 1 e 2." :
      "A equipe conclui a rede nos anos 1 e 2 e o moinho nos anos 3 e 4, sem pausas." });
    if (plano.escolhas.some(e => h.eventos.includes(e.evento) && e.resposta === "agir")) {
      lista.push({ id: "manter", nome: "Sem intervir nos imprevistos",
        nota: "Mesmas obras e imprevistos, sem recorrer à reserva de farinha, a plantões nem a transferências de pão." });
    }
    return lista;
  }

  function simular(plano, id) {
    if (!cenarios(plano).some(op => op.id === id)) throw new Error("Comparação indisponível para este plano.");
    const base = plano.bases[0];
    const escolhas = plano.escolhas.map(e => {
      if (id === "manter" && h.eventos.includes(e.evento)) return { ...e, resposta: "manter" };
      if (id === "moinho" || id === "rede") return { ...e, obra: id };
      return { ...e };
    });
    // O calendário muda a energia disponível. Uma mudança de turno pode
    // passar a exigir anuência numa hipótese, mesmo com os mesmos pedidos.
    const projetar = () => h.projetar(base, { ...plano, escolhas }, id === "sem");
    let serie = projetar();
    for (const [i, e] of escolhas.entries()) {
      const { regra, amanha } = serie[i].balanco;
      const semAceite = regra.equipe && !e.equipe;
      const recusado = e.equipe === "nao" && amanha.corte;
      if (semAceite || recusado) {
        Object.assign(e, { corte: 0, equipe: "", repetir: false, recurso: "" });
      } else if (regra.pendente || (regra.inicio && e.recurso === "nao")) {
        Object.assign(e, { repetir: false, recurso: "" });
      } else continue;
      // A fila resultante pode alterar a necessidade de trabalho do ano seguinte.
      serie = projetar();
    }
    return serie;
  }

  const formato = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 3 });
  const n = x => formato.format(x);
  const sinais = x => (x > 0 ? "+" : x < 0 ? "−" : "") + n(Math.abs(x));
  const medidas = {
    pao: { nome: "Pães por dia, em média", ler: a => a.balanco.media },
    fila: { nome: "Pedidos na fila da lavanderia no fim do ano", ler: a => a.balanco.fila },
    horas: { nome: "Horas de produção, obras e plantões no ano", ler: horas },
    moinho: { nome: "Farinha disponível no dia 1, em kg", ler: a => a.moinho },
    rede: { nome: "Energia disponível no dia 1, em kWh", ler: a => a.rede },
  };
  const contas = [
    ["pedidos", "Pães pedidos"], ["paes", "Pães produzidos"], ["falta", "Pães em falta"],
    ["norte", "Falta na Vila Norte"], ["sul", "Falta na Vila Sul"],
    ["recebidos", "Pedidos de lavagem das famílias"], ["atendidos", "Pedidos atendidos"],
    ["fila", "Ainda na fila ao fim do ano 6"], ["pecas", "Peças lavadas, incluindo o abrigo"],
    ["producao", "Horas de produção"], ["obras", "Horas de obras"],
    ["plantao", "Horas de plantão"], ["horas", "Total de horas"],
  ];

  const diferenca = (valor, outro) => (mil(valor) - mil(outro)) / 1000;

  function tabela(plano, anos, hipotese, opcao) {
    const total = apurar(plano, anos), outro = apurar(plano, hipotese);
    const linhas = [["Período", "Indicador", "Seu plano", `Hipótese · ${opcao.nome}`, "Diferença (plano menos hipótese)"]];
    const linha = (periodo, nome, a, b) => linhas.push([periodo, nome, a, b, diferenca(a, b)]);
    for (const [chave, nome] of contas) linha("Seis anos", nome, total[chave], outro[chave]);
    for (const [i, a] of anos.entries()) {
      for (const { nome, ler } of Object.values(medidas)) linha(`Ano ${a.ano}`, nome, ler(a), ler(hipotese[i]));
    }
    return linhas;
  }

  function obra(a) {
    if (!a.obra) return a.moinho === 108 && a.rede === 88 ?
      `O ano começou com ${n(a.moinho)} kg de farinha e ${n(a.rede)} kWh por dia. As duas obras já estavam prontas.` : "A equipe pausou as obras. A capacidade permaneceu a mesma neste ano.";
    const local = a.obra === "moinho" ? "do moinho" : "da rede";
    const oferta = a.obra === "moinho" ? "108 kg de farinha" : "88 kWh de energia";
    const etapa = a.etapa === 1 ? "A primeira etapa ainda não amplia a oferta." :
      a.ano === h.anos ? "A segunda etapa terminou no último ano. A ampliação ficou para o próximo plano." :
      `Com a segunda etapa concluída, o ano ${a.ano + 1} começa com ${oferta} por dia.`;
    return `A equipe dedicou ${n(a.obraHoras)} h à obra ${local}. ${etapa}`;
  }

  function ajustes(a) {
    const r = a.balanco;
    const g = r.regra;
    if (!r.alternativa.corte) return "";
    if (!g.aprovado) return "A equipe recusou a mudança de jornada e manteve a divisão de energia.";
    const dia = `${g.equipe ? "Com o aceite da equipe, o" : "O"} ajuste do dia 2 liberou ${n(r.amanha.corte * .04)} kWh para a lavanderia.`;
    if (g.votado && !g.inicio) return dia + " A população rejeitou a continuidade do ajuste.";
    if (!g.inicio) return dia;
    const motivo = g.votado ? "Com aprovação popular, o" : g.excecao ? "Sem contestação, o" : "O";
    return dia + ` ${motivo} ajuste voltou a valer no dia ${g.inicio}.`;
  }

  function imprevisto(a) {
    const r = a.balanco;
    const e = a.escolha;
    if (e.evento === "farinha") return e.resposta === "agir" ?
      `Na falha do moinho, o conselho usou ${n((a.estoque - r.estoqueFinal) / 1000)} kg da reserva. Restaram ${n(r.estoqueFinal / 1000)} kg.` :
      `Na falha do moinho, o conselho preservou os ${n(a.estoque / 1000)} kg da reserva.`;
    if (e.evento === "energia") return r.horasReparo ?
      `A equipe aceitou ${n(r.horasReparo)} h de plantão. A restrição de energia durou ${h.diasPlantao} dias.` :
      `Sem plantão, a restrição de energia durou ${h.duracaoFalha} dias.`;
    if (e.evento === "procura") return r.realocado ?
      `Com mais pedidos no Sul, a população aprovou a transferência de ${n(r.realocado)} pães avulsos do Norte para o Sul. A produção total ficou igual.` :
      "Com mais pedidos no Sul, a população votou por manter a divisão entre as vilas.";
    return "";
  }

  function relatar(a) {
    const r = a.balanco;
    const anual = a.base.plano === "A" ?
      "A população aprovou a proposta anual A. A retirada no Norte ficou para as 10h e a lavanderia teve uma reserva de 16 kWh por dia." :
      `A população aprovou a proposta anual B. A retirada no Norte ficou para as 8h e os fornos puderam usar até ${a.base.limite} kWh por dia.`;
    const pao = !r.semPao ? "A produção cobriu todos os pedidos de pão." :
      !r.saldoMeta ? `A produção atingiu a meta e ainda faltaram ${n(r.semPao)} pães no ano.` :
      `Faltaram ${n(r.semPao)} pães no ano.`;
    const fila = r.fila ? `A lavanderia fechou o ano com ${n(r.fila)} ${r.fila === 1 ? "pedido" : "pedidos"} na fila.` :
      a.fila ? `A lavanderia eliminou a fila inicial de ${n(a.fila)} pedidos.` : "A lavanderia fechou o ano sem fila.";
    return [anual, obra(a), ajustes(a), imprevisto(a), pao + " " + fila].filter(Boolean);
  }

  function resumo(plano, anos, total) {
    const { ata, diretriz } = plano;
    const inicio = anos[0], fim = anos.at(-1);
    const proposta = h.proposta(diretriz, inicio.moinho);
    const voto = ata.voto === diretriz ? "" : `Você votou em ${ata.voto}. `;
    const cobertura = n(Math.round(1000 * total.paes / total.pedidos) / 10);
    return voto + `Na votação dos seis anos, ${diretriz} (${proposta.titulo}) venceu por ${ata[diretriz]} votos a ${ata[diretriz === "M" ? "R" : "M"]}. ` +
      `A média diária foi de ${n(inicio.balanco.media)} pães no ano 1 e ${n(fim.balanco.media)} no ano 6. ` +
      `Em seis anos, as padarias produziram ${n(total.paes)} dos ${n(total.pedidos)} pães pedidos (${cobertura}%).`;
  }

  function diferencaAnual(medida, saldo, ano) {
    const valor = n(Math.abs(saldo));
    const sentido = saldo > 0 ? "a mais" : "a menos";
    const unidade = (singular, plural) => Math.abs(saldo) === 1 ? singular : plural;
    const frase = {
      pao: `produziu ${valor} ${unidade("pão", "pães")} ${sentido} por dia, em média`,
      fila: `terminou com ${valor} ${unidade("pedido", "pedidos")} ${sentido} na fila`,
      horas: `exigiu ${valor} h ${sentido} de trabalho`,
      moinho: `começou com ${valor} kg ${sentido} de farinha por dia`,
      rede: `começou com ${valor} kWh ${sentido} por dia`,
    };
    return `No ano ${ano}, seu plano ${frase[medida]}.`;
  }

  // As colunas do gráfico e os seis botões compartilham o mesmo eixo.
  function desenhar(svg, eixo, plano, hipotese, indice) {
    const largura = svg.clientWidth;
    if (!largura) return;
    const altura = Math.round(Math.max(185, Math.min(280, largura * .34)));
    const margem = eixo.offsetWidth;
    const coluna = (largura - margem) / h.anos;
    const x = i => margem + (i + .5) * coluna;
    const valores = plano.concat(hipotese);
    const maior = Math.max(...valores), menor = Math.min(...valores);
    const escala = Math.max(1, (maior - menor) / 4);
    const potencia = 10 ** Math.floor(Math.log10(escala));
    const passo = [1, 2, 2.5, 5, 10].map(v => v * potencia).find(v => v >= escala);
    const min = Math.max(0, (Math.floor(menor / passo) - (maior === menor ? 1 : 0)) * passo);
    const max = Math.max(min + 2 * passo, Math.ceil(maior / passo) * passo);
    const y = valor => altura - 21 - (altura - 43) * (valor - min) / (max - min);
    const camada = svg.querySelector("g");
    svg.setAttribute("viewBox", `0 0 ${largura} ${altura}`);
    camada.replaceChildren();
    function item(tipo, classe, dados, rotulo) {
      const el = document.createElementNS(svg.namespaceURI, tipo);
      el.setAttribute("class", classe);
      for (const [chave, valor] of Object.entries(dados)) el.setAttribute(chave, valor);
      if (rotulo !== undefined) el.textContent = rotulo;
      camada.append(el);
    }
    item("rect", "ano-em-foco", { x: x(indice) - coluna / 2, y: 0, width: coluna, height: altura });
    for (let v = min; v <= max; v += passo) {
      item("line", "guia-y", { x1: margem, x2: largura, y1: y(v), y2: y(v) });
      item("text", "unidade-y", { x: margem - 6, y: y(v) + 4, "text-anchor": "end" }, n(v));
    }
    for (let i = 0; i < h.anos; i++) {
      item("line", "guia-x", { x1: x(i), x2: x(i), y1: 0, y2: altura });
    }
    const linha = (serie, classe) => item("polyline", classe, {
      points: serie.map((v, i) => `${x(i)},${y(v)}`).join(" "),
    });
    linha(plano, "traco-producao");
    linha(hipotese, "traco-demanda");
    plano.forEach((v, i) => {
      const cx = x(i), cy = y(hipotese[i]);
      const raio = Math.abs(cy - y(v)) < 12 ? 10 : 6;
      item("polygon", "ponto-demanda", { points: `${cx},${cy - raio} ${cx + raio},${cy} ${cx},${cy + raio} ${cx - raio},${cy}` });
      item("circle", "ponto passado", { cx, cy: y(v), r: 4 });
      if (i === indice) item("circle", "anel", { cx, cy: y(v), r: 7 });
      item("rect", "alvo-final", { x: cx - coluna / 2, y: 0, width: coluna, height: altura, "data-ponto-final": i + 1 });
    });
  }

  function montar(raiz, abrirRegistro, baixarCSV) {
    const um = seletor => raiz.querySelector(seletor);
    const escrever = (id, valor) => { um("#" + id).textContent = valor; };
    const grafico = um("#serie-final");
    const seletor = um("#cenario-final");
    const botoes = [...raiz.querySelectorAll("[data-ano-final], [data-medida-final]")];
    let plano, anos, total, opcao, hipotese;
    let indice = h.anos - 1, medida = "pao";

    function comparar() {
      const outro = apurar(plano, hipotese);
      const corpo = um("#contas-final");
      corpo.replaceChildren();
      escrever("coluna-final", opcao.nome);
      for (const [chave, nome] of contas) {
        const tr = corpo.insertRow();
        tr.dataset.totalFinal = chave;
        const th = document.createElement("th");
        th.scope = "row";
        th.textContent = nome;
        tr.append(th);
        const saldo = diferenca(total[chave], outro[chave]);
        const valores = [n(total[chave]), n(outro[chave]), sinais(saldo)];
        const rotulos = ["Seu plano", "Hipótese", "Diferença"];
        valores.forEach((valor, i) => {
          const td = tr.insertCell();
          td.textContent = valor;
          td.dataset.rotulo = rotulos[i];
        });
      }
      if (total.paes === outro.paes && total.atendidos === outro.atendidos && total.horas === outro.horas) {
        escrever("saldo-final", `Na hipótese “${opcao.nome}”, a produção de pão, os pedidos de lavagem atendidos e as horas de trabalho têm os mesmos totais do seu plano.`);
        return;
      }
      const delta = (chave, nome, singular) => {
        const valor = diferenca(total[chave], outro[chave]);
        return valor === 0 ? `a mesma quantidade de ${nome}` :
          `${n(Math.abs(valor))} ${Math.abs(valor) === 1 ? singular : nome} a ${valor > 0 ? "mais" : "menos"}`;
      };
      escrever("saldo-final", `Em relação à hipótese “${opcao.nome}”, seu plano produziu ${delta("paes", "pães", "pão")}, ` +
        `atendeu ${delta("atendidos", "pedidos de lavagem", "pedido de lavagem")} e exigiu ${delta("horas", "horas de trabalho", "hora de trabalho")}.`);
    }

    function atualizarGrafico() {
      if (raiz.hidden || !hipotese) return;
      const { ler } = medidas[medida];
      desenhar(grafico, um(".eixo-anos span"), anos.map(ler), hipotese.map(ler), indice);
    }

    function mostrar() {
      const { nome, ler } = medidas[medida];
      const a = anos[indice], serie = anos.map(ler), outra = hipotese.map(ler);
      const valor = serie[indice], alternativo = outra[indice];
      const saldo = diferenca(valor, alternativo);
      const mesmo = serie.every((v, i) => v === outra[i]);
      const leitura = mesmo ? "As linhas coincidem nos seis anos." : !saldo ?
        `No ano ${a.ano}, os dois resultados coincidem.` :
        diferencaAnual(medida, saldo, a.ano);
      for (const b of botoes) {
        const d = b.dataset;
        b.setAttribute("aria-pressed", String(d.medidaFinal === medida || Number(d.anoFinal) === a.ano));
      }
      escrever("unidade-final", `Ano ${a.ano} · ${nome}`);
      escrever("valor-plano-final", n(valor));
      escrever("valor-cenario-final", n(alternativo));
      escrever("diferenca-final", leitura);
      escrever("serie-final-titulo", `${nome}. Seu plano e a hipótese “${opcao.nome}”.`);
      escrever("serie-final-desc", serie.map((v, i) =>
        `Ano ${i + 1}, plano ${n(v)}, hipótese ${n(outra[i])}.`).join(" "));
      atualizarGrafico();

      escrever("ano-selecionado", `Seu plano · Meta de ${n(a.meta)} pães/dia`);
      escrever("titulo-decisao-final", `Decisões do ano ${a.ano}`);
      const relato = relatar(a);
      um("#decisoes-final").replaceChildren(...relato.map(texto => {
        const paragrafo = document.createElement("p");
        paragrafo.textContent = texto;
        return paragrafo;
      }));
      escrever("ver-registro-final", `Abrir registro do ano ${a.ano} ↓`);
      escrever("anuncio-final", `Ano ${a.ano}. ${nome}. Seu plano, ${n(valor)}. ${opcao.nome}, ${n(alternativo)}. ${leitura}`);
    }

    function escolher() {
      opcao = cenarios(plano).find(op => op.id === seletor.value);
      hipotese = simular(plano, opcao.id);
      escrever("nome-cenario-final", opcao.nome);
      const restritos = anos.filter((a, i) => a.balanco.amanha.corte !== hipotese[i].balanco.amanha.corte ||
        a.balanco.regra.inicio !== hipotese[i].balanco.regra.inicio);
      const limite = restritos.length ? ` A hipótese mantém só os ajustes autorizados e viáveis ${restritos.length === 1 ? "no ano" : "nos anos"} ${restritos.map(a => a.ano).join(", ")}.` : "";
      escrever("hipotese-final", opcao.nota + limite);
      comparar();
      mostrar();
    }

    seletor.addEventListener("change", escolher);
    um("#baixar-comparacao-final").addEventListener("click", () => {
      baixarCSV(tabela(plano, anos, hipotese, opcao), `cibcom-balanco-${opcao.id}.csv`);
    });
    um("#ver-registro-final").addEventListener("click", () => abrirRegistro(indice));
    raiz.addEventListener("click", evento => {
      const d = evento.target.dataset;
      if (d.medidaFinal) medida = d.medidaFinal;
      else if (d.anoFinal || d.pontoFinal) indice = Number(d.anoFinal || d.pontoFinal) - 1;
      else return;
      mostrar();
    });
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(atualizarGrafico).observe(grafico);
    else window.addEventListener("resize", atualizarGrafico);

    return (fechado, registros) => {
      raiz.hidden = !encerrado(fechado);
      if (raiz.hidden) {
        plano = anos = total = hipotese = null;
        um(".metodo-final").open = false;
        return;
      }
      if (fechado === plano) return atualizarGrafico();
      plano = fechado;
      anos = registros;
      total = apurar(plano, anos);
      indice = h.anos - 1;
      medida = "pao";
      escrever("resultado-final", resumo(plano, anos, total));
      seletor.replaceChildren(...cenarios(plano).map(op => new Option(op.nome, op.id)));
      escolher();
    };
  }

  return { apurar, horas, cenarios, simular, tabela, montar };
})(typeof module === "undefined" ? Horizonte : require("./horizonte.js"));

if (typeof module !== "undefined") module.exports = Balanco;
