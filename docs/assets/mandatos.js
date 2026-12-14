/* Prazos pertencem às vagas. Uma substituição mantém o vencimento da cadeira. */
"use strict";
const Mandatos = ((selecao) => {
  function apurar({ assinaturas, presentes, sim }, lei) {
    if (![assinaturas, presentes, sim].every(x => Number.isInteger(x) && x >= 0 && x <= lei.eleitores) ||
        sim > presentes) throw new RangeError("Confira a petição e as cédulas.");
    const minimo = Math.ceil(lei.eleitores * lei.assinaturas / 100);
    const quorum = Math.ceil(lei.eleitores * lei.quorum / 100);
    const nao = presentes - sim;
    const decisao = assinaturas < minimo ? "peticao" : presentes < quorum ? "quorum" :
      sim === nao ? "empate" : sim > nao ? "destituir" : "manter";
    return { minimo, quorum, nao, decisao };
  }

  function listaVigente(atas, setor) {
    // O edital anual abre uma nova turma. Dentro da mesma edição, as listas
    // incluem as habilitações complementares que preencheram vagas descobertas.
    let inicio = atas.length - 1;
    while (inicio > 0 && atas[inicio].movimento?.tipo !== "anual") inicio--;
    const candidatos = atas.slice(inicio).flatMap(a =>
      [...(a.incompleta?.entradas[setor] || []), ...a.entradas[setor]]);
    return [...new Set(candidatos)].sort();
  }

  function turma(edicao, i) {
    const prefixo = selecao.setores[i].id + edicao + "-";
    return Array.from({ length: 10 }, (_, j) => prefixo + (j + 10));
  }

  async function efetivar(atas, movimento, lei, sorteio = null) {
    const anterior = atas.at(-1);
    if (!anterior || anterior.faltam) throw new Error("Complete a seleção inicial.");
    const { tipo, setor, alvo } = movimento;
    const anual = tipo === "anual";
    const mantidos = anterior.resultados.map(r => ({
      titulares: r.titulares.slice(), suplentes: r.suplentes.slice(),
    }));
    const edicao = atas.length + 1;
    const entradas = mantidos.map(() => []);
    let saidas;
    if (anual) {
      saidas = anterior.rotacao.slice();
      for (const [i, r] of mantidos.entries()) {
        r.titulares = r.titulares.filter(c => !saidas.includes(c));
        r.suplentes = [];
        entradas[i] = turma(edicao, i);
      }
    } else {
      if (!["individual", "coletiva"].includes(tipo) || !mantidos[setor] ||
          apurar(movimento, lei).decisao !== "destituir") {
        throw new Error("A petição não autoriza esta substituição.");
      }
      const r = mantidos[setor];
      if (tipo === "individual") {
        const vaga = r.titulares.indexOf(alvo);
        if (vaga < 0) throw new Error("O titular mudou.");
        saidas = [alvo];
        r.titulares[vaga] = r.suplentes.shift();
      } else {
        if (alvo !== r.titulares.join(",")) throw new Error("A composição do conselho mudou.");
        saidas = r.titulares;
        r.titulares = [];
        r.suplentes = [];
      }
      const fora = new Set([...saidas, ...mantidos.flatMap(item => item.titulares.concat(item.suplentes))]);
      entradas[setor] = listaVigente(atas, setor).filter(c => !fora.has(c));
    }
    const { vagas } = anterior;
    const chave = tipo + "-" + edicao;
    const partes = sorteio ? (sorteio.incompleta || sorteio).partes : selecao.contribuir();
    const primeira = await selecao.sortear(vagas, entradas, partes, { resultados: mantidos }, chave);
    let nova = primeira;
    if (primeira.faltam) {
      // Antes da nova semente, uma turma suplementar faz a prova do mesmo edital.
      const outras = primeira.resultados.map((r, i) => r.faltam ? turma(edicao, i) : []);
      const extra = sorteio ? sorteio.partes : selecao.contribuir();
      nova = await selecao.sortear(vagas, outras, extra, primeira, chave + "-complemento");
      nova.incompleta = primeira;
    }
    if (nova.faltam) throw new Error("A reposição não preencheu as vagas.");
    const novos = nova.resultados.flatMap(r => r.titulares);
    const antigos = anterior.resultados.flatMap(r => r.titulares);
    nova.rotacao = anual ? novos.filter(c => antigos.includes(c)) :
      novos.filter((_, i) => anterior.rotacao.includes(antigos[i]));
    nova.movimento = { ...movimento };
    nova.saidas = saidas;
    nova.entradasCDT = novos.filter(c => !antigos.includes(c));
    return nova;
  }

  return { apurar, efetivar };
})(typeof module === "undefined" ? Selecao : require("./selecao.js"));
if (typeof module !== "undefined") module.exports = Mandatos;
