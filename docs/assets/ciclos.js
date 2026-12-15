/* Um percurso por ano. A Central só recebe a decisão ao fim da etapa 18. */
"use strict";
const Ciclos = ((p, h) => {
  function iniciar() {
    return { ...h.iniciar(p.inicial()), fase: "percurso", bases: [], atual: null,
      metaEscolhida: false, obraEscolhida: false };
  }

  function receber(c, s, etapa, trava) {
    if (c.fase !== "percurso" || s.ciclo !== c.fechados + 1 || c.fechados >= h.anos ||
        etapa !== "revisao" || trava) throw new Error("Conclua o percurso deste ano.");
    const atual = h.retrato(s, p.calcular(s));
    return { ...c, fase: "decisao", atual };
  }

  function escolher(c, campo, valor) {
    if (c.fase !== "decisao") throw new Error("A Central está em modo de consulta.");
    const e = { ...c.escolhas.at(-1) };
    const novo = { ...c, escolhas: [...c.escolhas.slice(0, -1), e] };
    if (campo === "aumento" && !c.fechados) {
      novo.aumento = Number(valor);
      novo.metaEscolhida = true;
    } else if (campo === "obra") {
      if ((valor === "moinho" && c.atual.moinho === 108) || (valor === "rede" && c.atual.rede === 88)) {
        throw new Error("A obra já foi concluída.");
      }
      e.obra = valor;
      novo.obraEscolhida = true;
    } else if (campo === "incidente" || campo === "corte") {
      if (e[campo] === (campo === "corte" ? Number(valor) : valor)) return c;
      if (campo === "incidente") e.incidente = valor;
      e.corte = campo === "corte" ? Number(valor) : 0;
      e.equipe = "";
      e.repetir = false;
      e.recurso = "";
    } else if (campo === "equipe" || campo === "repetir") {
      if (campo === "equipe") e.equipe = valor;
      e.repetir = campo === "repetir" && valor === "ano";
      e.recurso = "";
    } else if (campo === "peticao" || campo === "recurso") {
      e.recurso = valor;
    } else throw new Error("Esta escolha não está disponível.");
    if (!h.valido(novo)) throw new Error("Escolha inválida.");
    return novo;
  }

  function pendencia(c) {
    if (c.fase !== "decisao") return "Conclua o percurso deste ano.";
    if (!c.metaEscolhida && !c.obraEscolhida) return "Escolha a meta e o investimento para liberar o ano 2.";
    if (!c.metaEscolhida) return "Escolha a meta para os seis anos.";
    if (!c.obraEscolhida) return "Decida como usar as horas de investimento deste ano.";
    return "";
  }

  function encerrar(c, s) {
    const motivo = pendencia(c);
    if (motivo) throw new Error(motivo);
    if (s.ciclo !== c.fechados + 1 || JSON.stringify(h.retrato(s, p.calcular(s))) !== JSON.stringify(c.atual)) {
      throw new Error("O plano diverge do percurso deste ano.");
    }
    // A decisão e o plano de cada ano ficam juntos. Os anos seguintes
    // usam os próprios dados, inclusive se o município mudar de proposta.
    const proximo = h.avancar(c.atual, c);
    const final = proximo.fechados === h.anos;
    const sequencia = { ...proximo, fase: final ? "final" : "percurso",
      bases: [...c.bases, c.atual], atual: null, obraEscolhida: false };
    if (final) return { sequencia, estado: s };
    const estado = minuta(c, s, h.projetar(c.atual, c));
    return { sequencia, estado };
  }

  // A prévia da Central e o começo do percurso usam a mesma minuta.
  function minuta(c, s, anos) {
    if (s.ciclo >= h.anos) return null;
    const fechado = anos[c.fechados];
    const seguinte = anos[s.ciclo];
    const estado = p.proxima(s);
    estado.rede = seguinte.rede;
    estado.moinho = seguinte.moinho;
    estado.fila = fechado.balanco.fila;
    estado.adicionalSul = s.ciclo * c.aumento / (h.anos - 1);
    const b = fechado.base;
    const d = p.preparar(estado);
    estado.anterior.efeitos = {
      ano: s.ciclo, norte: [b.demanda, d.demanda], sul: [b.demandaSul, d.demandaSul],
      moinho: [s.moinho, estado.moinho], rede: [s.rede, estado.rede], fila: [s.fila, estado.fila],
      obra: fechado.obra, etapa: fechado.etapa, limite: d.limiteB, paes: d.original.total,
      corte: fechado.balanco.amanha.corte, equipe: fechado.escolha.equipe,
      projecao: seguinte.total, pares: b.pares,
    };
    return estado;
  }

  function valido({ estado: s, sequencia: c, formacao, atual }) {
    if (!s || !h.valido(c) || !Array.isArray(c.bases) || c.bases.length !== c.fechados ||
        !["percurso", "decisao", "final"].includes(c.fase) ||
        (c.fase === "final") !== (c.fechados === h.anos) ||
        s.ciclo !== Math.min(h.anos, c.fechados + 1) || !p.etapas[atual] ||
        !Array.isArray(formacao?.atas) || !Array.isArray(formacao.pessoas) ||
        (c.fechados && !c.metaEscolhida) || (c.fase !== "decisao" && (c.atual || c.obraEscolhida))) return false;
    const d = p.calcular(s);
    if (c.fase !== "percurso") {
      if (!formacao.atas.length || p.etapas[atual] !== "revisao" || d.bloqueio ||
          JSON.stringify(c.atual || c.bases.at(-1)) !== JSON.stringify(h.retrato(s, d))) return false;
    }
    if (c.fechados) {
      if (!s.anterior?.efeitos || !formacao.atas.length) return false;
      if (c.bases.some((b, i) => b.ciclo !== i + 1)) return false;
      const anos = h.projetar(c.bases.at(-1), c);
      const ano = anos[s.ciclo - 1];
      if (s.rede !== ano.rede || s.moinho !== ano.moinho || s.fila !== ano.fila ||
          s.adicionalSul !== (s.ciclo - 1) * c.aumento / (h.anos - 1)) return false;
    }
    return true;
  }

  return { iniciar, receber, escolher, pendencia, encerrar, minuta, valido };
})(typeof module === "undefined" ? Percurso : require("./percurso.js"),
   typeof module === "undefined" ? Horizonte : require("./horizonte.js"));
if (typeof module !== "undefined") module.exports = Ciclos;
