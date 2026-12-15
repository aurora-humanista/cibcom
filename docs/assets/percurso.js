/* Recorte de um plano anual em quantidades de um dia representativo.
   O município tem duas padarias, um moinho e uma lavanderia.
   Gramas, Wh e milésimos de hora evitam arredondamento entre etapas. */
"use strict";
const Percurso = ((urna) => {
  const moradores = { norte: 500, sul: 300 };
  const cota = 2;
  const energiaComum = 80;
  const abrigo = 8;
  const pecasPorLote = 10;
  const autorizacao = { separada: 0, consulta: 4, recusa: 0, parcial: 2, integral: 4 };
  const forno = { norte: 1000, sul: 900 };
  const sulAvulsos = 200;
  const pedidos = 200;
  const centesimosVT = 4;
  const lei = { ...urna.regras, eleitores: 600 };
  const quorum = Math.ceil(lei.eleitores * lei.quorum / 100);
  const etapas = ["edital", "prova", "recurso", "sorteio",
    "diretrizes", "cestas", "procura", "minuta", "emenda", "votacao",
    "bairro", "conselhos", "transporte", "assembleia", "moinho", "padaria", "retirada", "revisao"];

  function inicial() {
    return {
      ciclo: 1, teto: 72, moinho: 96, rede: energiaComum, fila: 0, adicionalSul: 0, meta: null, norte: 400, sul: 250,
      mesa: 0, familias: 8, cotaPao: null, lavagem: "separada",
      observadas: 100, periodo: 0.5, minuta: "B", emenda: 100, voto: "BA",
      participacao: 500, maioria: "igual", rodada: 1,
      ordem: "padaria", folga: 1, desvio: 0, aceite: "", recebimento: "confere",
      jornada: 0, extras: null, fim: 1, janela: 1, anterior: null,
    };
  }

  function insumos(lote) {
    return { farinha: lote * 60 / 1000, energia: lote * 40 / 1000 };
  }

  function conta(lote, cedo, transporte = 0, jornada = 0) {
    const desgaste = 2;
    const materiais = lote * (12 + 2 + 1); // por mil pães, farinha, energia e outros
    const frete = (cedo ? 5 : 4) + transporte;
    const direto = (cedo ? 11 : 14) + jornada;
    const insumos = (materiais + frete * 1000) / 1000;
    const total = (materiais + (desgaste + frete + direto) * 1000) / 1000;
    return { desgaste, frete, insumos, direto, total };
  }

  // Um pedido representa dez peças. Oito lotes do abrigo têm prioridade e ciclos
  // exclusivos. Só pedidos familiares compatíveis podem compartilhar uma máquina.
  function lavar(disponivelWh, familias, autorizados) {
    const ciclosDisponiveis = Math.min(20, Math.floor(disponivelWh / 1000));
    if (!Number.isInteger(disponivelWh) || ciclosDisponiveis < abrigo ||
        !Number.isInteger(familias) || familias < 0 || !Number.isInteger(autorizados) ||
        autorizados < 0 || autorizados > 4) throw new RangeError("Confira a escala da lavanderia.");
    const comuns = ciclosDisponiveis - abrigo;
    // Cada par acrescenta um atendimento em um ciclo existente. Forme apenas
    // os pares necessários para o melhor atendimento possível com este saldo.
    const pares = Math.min(autorizados, comuns, Math.max(0, familias - comuns));
    const atendidas = Math.min(familias, comuns + pares);
    const pedidos = abrigo + atendidas;
    const ciclos = pedidos - pares;
    const triagem = pares * 250;
    const desgaste = ciclos * 20;
    const insumos = ciclos * 80;
    const direto = pedidos * 150 + triagem;
    return { abrigo, familias: atendidas, fila: familias - atendidas, pares, ciclos,
      pecas: pedidos * pecasPorLote, livre: (disponivelWh - ciclos * 1000) / 1000,
      desgaste: desgaste / 1000, insumos: insumos / 1000, direto: direto / 1000,
      triagem: triagem / 1000, horas: (desgaste + insumos + direto) / 1000 };
  }

  function opcao(norte, sul, cedo, familias, pares, rede) {
    const total = norte + sul;
    const farinha = insumos(total).farinha;
    const energia = insumos(total).energia;
    const disponivelWh = rede * 1000 - total * 40;
    const lavanderia = disponivelWh / 1000;
    const roupa = lavar(disponivelWh, familias, pares);
    const horasNorte = conta(norte, cedo).total;
    const horasSul = conta(sul, false).total;
    const horas = Math.round((horasNorte + horasSul) * 1000) / 1000;
    const horasConjuntas = Math.round((horas + roupa.horas) * 1000) / 1000;
    return { norte, sul, total, farinha, energia, lavanderia, roupa, horasConjuntas, horasNorte, horasSul, horas,
      horario: cedo ? "8h" : "10h" };
  }

  function apurar(s) {
    // Uma abstenção registrada e uma cédula do visitante. As demais são fictícias.
    const lado = (s.participacao - 2) / 2;
    const vantagem = { A: 50, igual: 0, B: -50 }[s.maioria];
    const votos = [...Array(lado + vantagem).fill("AB"), ...Array(lado - vantagem).fill("BA"), "", s.voto];
    return urna.apurar(["A", "B"], votos, s.rodada, lei);
  }

  // A minuta reserva energia para os pedidos do dia e até dois atrasados.
  // O teto dos fornos é negociado em blocos de 2 kWh, com as cestas protegidas.
  function reserva(rede, familias, fila, pares) {
    const lotes = familias + Math.min(fila, 2);
    const ciclos = Math.min(20, abrigo + lotes - Math.min(Math.floor(lotes / 2), pares));
    return Math.max(60, 2 * Math.floor((rede - ciclos) / 2));
  }

  function preparar(s) {
    const piso = s.norte * cota;
    const pisoSul = s.sul * cota;
    const avulsos = s.periodo ? s.observadas / s.periodo : pedidos;
    const demanda = piso + avulsos;
    const demandaSul = pisoSul + sulAvulsos + s.adicionalSul;
    const pedido = demanda + demandaSul;
    const porFarinha = Math.floor(s.moinho * 1000 / 60);
    const porEnergia = Math.floor(s.teto * 1000 / 40);
    const capacidade = Math.min(porFarinha, porEnergia, s.meta ?? Infinity);
    if (piso > forno.norte || pisoSul > forno.sul || piso + pisoSul > capacidade) {
      throw new RangeError("Os dois pisos precisam caber antes de se oferecerem avulsos");
    }

    const pedidosLavagem = s.fila + s.familias;
    const pedidoRoupa = (abrigo + pedidosLavagem) * pecasPorLote;
    const energiaPedida = (pedido * 40 + (abrigo + pedidosLavagem) * 1000) / 1000;
    const pares = autorizacao[s.lavagem];
    const sugestao = s.ciclo === 1 ? s.teto : reserva(s.rede, s.familias, s.fila, pares);
    const limiteB = Math.min(s.teto, s.cotaPao ?? sugestao);
    if (limiteB < 60 || limiteB % 2 !== 0 || ![4, 8, 12].includes(s.familias) ||
        !Object.hasOwn(autorizacao, s.lavagem)) throw new RangeError("Confira os dados da mesa setorial.");
    // A preserva 16 kWh e usa ciclos separados. B respeita as diretrizes e o
    // limite pactuado entre os setores. As duas atendem a fila do Sul primeiro.
    function minuta(limite, cedo) {
      const teto = Math.min(capacidade, limite);
      const sul = Math.min(demandaSul, forno.sul, teto - piso);
      const norte = Math.min(demanda, forno.norte, teto - sul);
      return opcao(norte, sul, cedo, pedidosLavagem, cedo ? pares : 0, s.rede);
    }
    const A = minuta((s.rede - 16) * 1000 / 40, false);
    const original = minuta(limiteB * 1000 / 40, true);
    const transferivel = Math.min(original.sul - pisoSul, demanda - original.norte,
      forno.norte - original.norte);
    const transferida = Math.min(s.emenda, transferivel);
    const B = opcao(original.norte + transferida, original.sul - transferida, true, pedidosLavagem, pares, s.rede);
    return { piso, pisoSul, avulsos, demanda, demandaSul, pedido, porFarinha, porEnergia,
      capacidade, limiteB, pedidosLavagem, pedidoRoupa, energiaPedida, A, original, B, transferida, transferivel,
      necessario: insumos(pedido) };
  }

  function calcular(s) {
    const geral = preparar(s);
    if (s.lavagem === "consulta") return { ...geral, plano: null, bloqueio: "minuta" };
    const ata = apurar(s);
    const plano = ata.plano;
    const inicio = { ...geral, ata, plano };
    if (!plano) return { ...inicio, bloqueio: "votacao" };

    const eleito = geral[plano];
    const lote = eleito.norte;
    const { farinha, energia } = insumos(lote);
    const previsto = eleito.horasNorte;
    const extra = Math.max(0, s.desvio - s.folga);
    if (extra && !s.aceite) {
      return { ...inicio, eleito, lote, farinha, energia, previsto, extra, bloqueio: "assembleia" };
    }
    const apoio = extra > 0 && s.aceite === "nao";
    const acrescimo = extra && !apoio ? extra : 0;
    // Uma segunda equipe já tem capacidade livre para assumir a rota.
    // O deslocamento a partir de outra garagem requer mais uma hora.
    const transporte = s.desvio + (apoio ? 1 : 0);
    const recebido = s.recebimento === "pendente" ? (lote * 60 - 2000) / 1000 : farinha;
    const ordem = { ...inicio, eleito, lote, farinha, energia, previsto, extra, acrescimo,
      apoio, transporte, recebido };
    if (recebido !== farinha) return { ...ordem, bloqueio: "moinho" };

    const trabalho = conta(lote, plano === "B", transporte, s.jornada);
    const oferta = lote - geral.piso;
    const extras = Math.min(oferta, s.extras ?? oferta);
    const sobra = oferta - extras;
    const vales = extras * centesimosVT / 100;
    const fim = !oferta ? 0 : sobra > 0 ? 1 : s.fim;
    const sinal = extras ? extras / fim : null;
    // Um dia isolado não fixa a próxima meta. A simulação separa um sinal
    // da loja de uma consulta posterior que confirma o pedido para a minuta.
    const confirmado = s.janela === 90 && sinal !== null;
    const novoPedido = confirmado ? sinal : geral.avulsos;
    const revisao = geral.piso + novoPedido;
    return { ...ordem, ...trabalho, oferta, extras, sobra, vales, fim, sinal, confirmado,
      novoPedido, revisao };
  }

  function proxima(s) {
    const d = calcular(s);
    if (d.bloqueio) throw new Error("Conclua a votação e a entrega antes da próxima minuta");
    return { ...inicial(), ciclo: s.ciclo + 1, teto: s.teto, moinho: s.moinho,
      norte: s.norte, sul: s.sul, familias: s.familias, observadas: d.confirmado ? d.extras : s.observadas,
      periodo: d.confirmado ? d.fim : s.periodo, emenda: 0,
      anterior: { plano: d.plano, lote: d.lote, realizado: d.total, retirados: d.piso + d.extras,
        roupa: d.eleito.roupa.pecas, fila: d.eleito.roupa.fila, revisao: d.revisao, confirmado: d.confirmado } };
  }

  return { inicial, calcular, preparar, proxima, insumos, etapas, moradores, cota, energiaComum, forno,
    conta, lavar, reserva, abrigo, pecasPorLote, sulAvulsos, pedidos, centesimosVT, quorum, lei, autorizacao };
})(typeof module === "undefined" ? Votacao : require("./votacao.js"));
if (typeof module !== "undefined") module.exports = Percurso;
