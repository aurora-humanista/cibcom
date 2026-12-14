/* Regras do exemplo de abastecimento e de apuração de planos.
   Preferências omitidas empatam abaixo das listadas (Algoritmos, §6). */
"use strict";
const Votacao = (() => {
  const regras = Object.freeze({
    eleitores: 120, assinaturas: 2, quorum: 50, primeira: 30, duas: 50, rodadas: 3,
  });
  const exigidas = Math.ceil(regras.eleitores * regras.assinaturas / 100);
  const perfis = {
    guia: { nome: "Votação do guia", grupos: [["ABC", 42], ["BCA", 34], ["CBA", 23]],
      motivo: "A aparece mais vezes em primeiro. Observe quem vence em cada comparação." },
    desempate: { nome: "Um voto pode decidir", grupos: [["ABC", 49], ["BAC", 49], ["C", 1]],
      motivo: "A e B chegam empatados ao seu voto. Coloque uma opção acima da outra." },
    quorum: { nome: "Pouca participação", grupos: [["ABC", 20], ["BCA", 17], ["CBA", 11]],
      motivo: "O mínimo é de 60. Uma cédula a mais ainda deixa a participação abaixo do quórum." },
    ciclo: { nome: "Maiorias em círculo", grupos: [["ABC", 33], ["BCA", 33], ["CAB", 33]],
      motivo: "A supera B, B supera C e C supera A. Um voto a mais não desfaz o ciclo." },
    adesao: { nome: "Pouca adesão", grupos: [["ABC", 18], ["BCA", 15], ["CBA", 10], ["", 56]],
      motivo: "56 pessoas registraram abstenção. Entram no total de participantes sem apoiar um plano." },
  };

  // Nesta história, o CDT incorpora uma divisão viável que difere das duas originais.
  // A alternativa que o bairro defende pode chegar à cédula por iniciativa popular.
  function opcoes(norte, assinaturas, anteriores = null) {
    if (!Number.isInteger(norte) || norte < 0 || norte > 100) throw new RangeError("Divisão inválida");
    const viavel = norte >= 50 && norte <= 60;
    const minuta = anteriores || { A: 60, B: 50 };
    const incorporada = viavel && !Object.values(minuta).includes(norte);
    const planos = { A: minuta.A, B: incorporada ? norte : minuta.B };
    const popular = minuta.C ?? (planos.B === 50 ? 55 : 50);
    if (minuta.C || assinaturas >= exigidas) planos.C = popular;
    return { viavel, incorporada, planos, popular };
  }

  // null = ausência, "" = abstenção registrada, "0" = nenhuma opção (branco).
  function cedulas(perfil, planos, voto) {
    const outros = perfis[perfil].grupos.flatMap(([ordem, n]) =>
      Array(n).fill([...ordem].filter(id => planos.includes(id)).join("")));
    return voto === null ? outros : [...outros, voto];
  }

  function comparar(ordem, a, b) {
    const pos = id => ordem.includes(id) ? ordem.indexOf(id) : ordem.length;
    return Math.sign(pos(b) - pos(a));
  }

  function apurar(planos, votos, rodada, lei = regras) {
    const ids = [...planos, "0"];
    if (planos.length < 2 || new Set(ids).size !== ids.length || votos.length > lei.eleitores ||
        !Number.isInteger(rodada) || rodada < 1 || rodada > 2 * lei.rodadas)
      throw new RangeError("Confira as opções, o eleitorado e a rodada");
    const linhas = Object.fromEntries(ids.map(id => [id, {
      primeira: 0, duas: 0, contra: Object.fromEntries(ids.map(rival => [rival, 0])),
    }]));
    for (const voto of votos) {
      if (typeof voto !== "string" || new Set(voto).size !== voto.length ||
          [...voto].some(id => !ids.includes(id))) throw new TypeError("Ordem de preferência inválida");
      for (const [i, id] of [...voto].entries()) {
        const linha = linhas[id];
        if (i === 0) linha.primeira++;
        if (i < 2) linha.duas++;
        for (const rival of ids) if (comparar(voto, id, rival) > 0) linha.contra[rival]++;
      }
    }
    const n = votos.length;
    for (const id of ids) {
      const linha = linhas[id];
      const margens = ids.filter(x => x !== id).map(x => linha.contra[x] - linhas[x].contra[id]);
      linha.pontos = margens.reduce((a, b) => a + b, 0);
      linha.vence = margens.every(m => m > 0);
      linha.adesao = n > 0 && (100 * linha.primeira >= lei.primeira * n || 100 * linha.duas >= lei.duas * n);
    }
    const quorum = 100 * n >= lei.quorum * lei.eleitores;
    const maioria = planos.find(id => linhas[id].vence);
    const base = { n, linhas, maioria, quorum, rodada };
    if (maioria && quorum && linhas[maioria].adesao)
      return { ...base, tipo: "aprovado", plano: maioria };
    if (rodada < lei.rodadas * 2)
      return { ...base, tipo: rodada === lei.rodadas ? "sorteio" : "revisao" };

    // "Nenhuma" entra nas margens, mas não disputa o mandato provisório.
    const porMargem = (a, b) => linhas[b].pontos - linhas[a].pontos || linhas[b].primeira - linhas[a].primeira;
    const [primeiro, segundo] = [...planos].sort(porMargem);
    if (!porMargem(primeiro, segundo)) return { ...base, tipo: "empate" };
    return { ...base, tipo: "provisorio", plano: primeiro };
  }

  return { regras, exigidas, perfis, opcoes, cedulas, comparar, apurar };
})();
if (typeof module !== "undefined") module.exports = Votacao;
