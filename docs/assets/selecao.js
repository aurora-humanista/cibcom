/* Formação dos conselhos. Cada setor tem uma função neste recorte municipal. */
"use strict";
const Selecao = (() => {
  const cadeiras = 12;
  const suplencias = 2;
  const candidato = "P07";
  const setores = [
    { nome: "Abastecimento", id: "A", pessoas: 120, fonte: "Farinha do moinho", unidade: "kg",
      saldo: 100, pedidos: [70, 50], pisos: [50, 40] },
    { nome: "Energia", id: "E", pessoas: 80, fonte: "Energia da central", unidade: "kWh",
      saldo: 80, pedidos: [55, 35], pisos: [40, 30] },
    { nome: "Transporte", id: "T", pessoas: 60, fonte: "Viagens da frota", unidade: "viagens",
      saldo: 60, pedidos: [50, 40], pisos: [20, 25] },
    { nome: "Lavanderia", id: "L", pessoas: 40, fonte: "Enxovais limpos", unidade: "kits",
      saldo: 90, pedidos: [65, 45], pisos: [40, 35] },
  ];
  const soma = valores => valores.reduce((a, b) => a + b, 0);

  // Método dos maiores restos. Comparar os numeradores evita empates por arredondamento.
  function distribuir(pessoas) {
    if (pessoas.length !== setores.length || pessoas.some(x => !Number.isInteger(x) || x <= 0)) {
      throw new RangeError("Informe o número de trabalhadores dos quatro setores.");
    }
    const total = soma(pessoas);
    const iguais = pessoas.map(() => cadeiras / pessoas.length);
    const cotas = pessoas.map(x => x * cadeiras);
    const inteiras = cotas.map(x => Math.floor(x / total));
    const proporcionais = inteiras.slice();
    const ordem = pessoas.map((_, i) => i).sort((a, b) => (cotas[b] % total) - (cotas[a] % total) || a - b);
    const extras = ordem.slice(0, cadeiras - soma(inteiras));
    for (const i of extras) proporcionais[i]++;
    return { total, iguais, proporcionais, inteiras, extras };
  }

  function avaliar(indice, falta, norte, caso = "regular", revisado = false) {
    const { pedidos, pisos, saldo } = setores[indice];
    const entregas = [norte, saldo - norte];
    const faltas = pedidos.map((x, i) => x - entregas[i]);
    const calculo = soma(faltas) === falta;
    const limites = entregas.every((x, i) => Number.isInteger(x) && x >= pisos[i] && x <= pedidos[i]);
    const comum = caso === "comum";
    const aceito = limites && (!comum || faltas[0] === faltas[1]);
    const pareceres = [[calculo, calculo], [aceito, aceito]];
    if (caso === "divergencia") pareceres[1] = [limites, !limites, limites];
    const maioria = pareceres.map(votos => votos.filter(Boolean).length > votos.length / 2);
    const pendente = comum && !revisado;
    const apto = maioria[0] && (comum && revisado ? limites : maioria[1]);
    // Duas outras respostas válidas também foram recusadas pela exigência indevida.
    const reparados = comum ? 2 + Number(calculo && limites && !aceito) : 0;
    return { entregas, faltas, calculo, limites, pareceres, maioria, pendente, apto, reparados };
  }

  function listas(indice, prova, reduzido = false) {
    if (prova.pendente) throw new Error("Há um recurso pendente.");
    return setores.map(({ id }, i) => {
      const curta = reduzido && i === (indice + 1) % setores.length;
      const codigos = Array.from({ length: curta ? 1 : 10 }, (_, j) => id + (10 + j));
      if (!curta && i < 2) codigos.push("D01"); // Uma pessoa habilitada em duas funções.
      if (i === indice && prova.apto) codigos.push(candidato);
      return codigos.sort();
    });
  }

  function novasListas(anterior) {
    return anterior.resultados.map(r => r.faltam ?
      Array.from({ length: 10 }, (_, j) => "R" + (10 + j)) : []);
  }

  const hex = bytes => Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
  const contribuir = () => Array.from({ length: 3 }, () => hex(crypto.getRandomValues(new Uint8Array(16))));
  async function hash(texto) {
    return new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(texto)));
  }

  // Fisher–Yates com rejeição da faixa incompleta no fim de cada intervalo de 32 bits.
  async function permutar(entrada, prefixo) {
    const fila = entrada.slice().sort();
    let bloco = 0, palavras = [];
    for (let i = fila.length - 1; i > 0; i--) {
      const tamanho = i + 1;
      const teto = 0x100000000 - (0x100000000 % tamanho);
      let x;
      do {
        if (!palavras.length) {
          const bytes = await hash(prefixo + "|" + bloco++);
          const view = new DataView(bytes.buffer);
          palavras = Array.from({ length: 8 }, (_, j) => view.getUint32(j * 4));
        }
        x = palavras.shift();
      } while (x >= teto);
      const j = x % tamanho;
      [fila[i], fila[j]] = [fila[j], fila[i]];
    }
    return fila;
  }

  async function sortear(vagas, listasFinais, partes, anterior = null, movimento = null) {
    if (vagas.length !== setores.length || listasFinais.length !== setores.length ||
        vagas.some(v => !Number.isInteger(v) || v < 0) || soma(vagas) !== cadeiras ||
        listasFinais.some(l => new Set(l).size !== l.length) ||
        partes.length !== 3 || partes.some(p => !/^[0-9a-f]{32}$/.test(p))) {
      throw new Error("Confira o edital, as listas e as contribuições.");
    }
    const edicao = movimento || (anterior ? "reposicao" : "inicial");
    const entradas = listasFinais.map(l => l.slice().sort());
    const resultados = setores.map((_, i) => ({
      titulares: anterior ? anterior.resultados[i].titulares.slice() : [],
      suplentes: anterior ? anterior.resultados[i].suplentes.slice() : [],
      ordem: {},
    }));
    const ocupados = new Set(resultados.flatMap(r => r.titulares.concat(r.suplentes)));
    const semente = hex(await hash(partes.join("")));
    for (const fase of ["titulares", "suplentes"]) {
      for (const [i, setor] of setores.entries()) {
        const r = resultados[i];
        const quantos = (fase === "titulares" ? vagas[i] : suplencias) - r[fase].length;
        const livres = entradas[i].filter(c => !ocupados.has(c));
        const prefixo = ["cdt-v1", semente, edicao, setor.id, fase].join("|");
        r.ordem[fase] = await permutar(livres, prefixo);
        for (const codigo of r.ordem[fase].slice(0, quantos)) {
          r[fase].push(codigo);
          ocupados.add(codigo);
        }
        r.faltam = vagas[i] + suplencias - r.titulares.length - r.suplentes.length;
      }
    }
    // Na primeira composição, metade das cadeiras vence no primeiro ano.
    const titulares = resultados.flatMap(r => r.titulares);
    const faltam = soma(resultados.map(r => r.faltam));
    const rotacao = faltam || movimento ? [] : (await permutar(titulares, `cdt-v1|${semente}|${edicao}|rotacao`)).slice(0, cadeiras / 2);
    return { vagas: vagas.slice(), entradas, partes: partes.slice(), semente, edicao, resultados, faltam, rotacao };
  }

  return { distribuir, avaliar, listas, novasListas, contribuir, sortear, setores, candidato, cadeiras, suplencias };
})();
if (typeof module !== "undefined") module.exports = Selecao;
