/* Um percurso por ano. A Central só recebe a decisão ao fim da etapa 18. */
"use strict";
const Ciclos = ((p, h) => {
  function iniciar() {
    return { ...h.iniciar(p.inicial()), fase: "percurso", bases: [], atual: null,
      diretriz: null, ata: null, obraSeguinte: null };
  }

  function votar(c, s, voto, maioria, participacao, crescimentoSul) {
    if (s.ciclo !== 1 || c.fechados || c.diretriz || c.fase !== "percurso" ||
        (c.ata && (participacao !== 500 || crescimentoSul !== c.crescimentoSul)) ||
        ![0, 20, 40].includes(crescimentoSul)) throw new Error("Confira a consulta de longo prazo.");
    const ata = h.apurarDiretrizes(voto, maioria, participacao, c.ata ? 2 : 1);
    const proxima = { ...c, ata, crescimentoSul };
    if (!ata.plano) return { sequencia: proxima, estado: s };
    const plano = h.proposta(ata.plano, s.moinho);
    const sequencia = { ...proxima, diretriz: ata.plano, escolhas: [h.decisao(plano.calendario[0])] };
    const estado = { ...s, teto: plano.teto, meta: plano.metas[0], cotaPao: null };
    return { sequencia, estado };
  }

  function metas(c, s) {
    return h.proposta(c.diretriz, c.bases[0]?.moinho ?? s.moinho);
  }

  function aprovado(c, s) {
    if (!c.diretriz || !c.ata || c.ata.plano !== c.diretriz) return false;
    const plano = metas(c, s);
    return s.meta === plano.metas[s.ciclo - 1] && s.teto === plano.teto &&
      s.adicionalSul === (s.ciclo - 1) * c.crescimentoSul +
        c.escolhas.slice(0, s.ciclo - 1).reduce((soma, e) => soma + h.novosSul(e), 0) &&
      c.escolhas[0].obra === plano.calendario[0];
  }

  function receber(c, s, etapa, trava, surpresa = false) {
    if (!aprovado(c, s)) throw new Error("A população precisa votar as diretrizes.");
    if (c.fase !== "percurso" || s.ciclo !== c.fechados + 1 || c.fechados >= h.anos ||
        etapa !== "revisao" || trava) throw new Error("Conclua o percurso deste ano.");
    const atual = h.retrato(s, p.calcular(s));
    const decisao = { ...c, fase: "decisao", atual };
    return surpresa ? escolher(decisao, "evento", "sortear") : decisao;
  }

  function escolher(c, campo, valor) {
    if (c.fase !== "decisao") throw new Error("A Central está em modo de consulta.");
    const e = { ...c.escolhas.at(-1) };
    const novo = { ...c, escolhas: [...c.escolhas.slice(0, -1), e] };
    if (campo === "obra") {
      if (c.fechados + 1 >= h.anos) throw new Error("Este é o último ano.");
      if (!["moinho", "rede", "pausa"].includes(valor)) throw new Error("Escolha inválida.");
      const seguinte = h.projetar(c.atual, c)[c.fechados + 1];
      if ((valor === "moinho" && seguinte.moinho === 108) || (valor === "rede" && seguinte.rede === 88)) {
        throw new Error("A obra já foi concluída.");
      }
      novo.obraSeguinte = valor;
    } else if (campo === "evento") {
      if (valor !== "sortear" && !["nenhum", ...h.eventos].includes(valor)) throw new Error("Imprevisto inválido.");
      if (e.evento === valor) return c;
      e.sorteado = valor === "sortear";
      e.evento = e.sorteado ? h.sortear() : valor;
      e.resposta = "";
    } else if (campo === "resposta") {
      if (!h.eventos.includes(e.evento) || !["manter", "agir"].includes(valor)) throw new Error("Resposta inválida.");
      const a = h.projetar(c.atual, c)[c.fechados];
      if (a.balanco.regra.pendente) throw new Error("Conclua o ajuste da execução.");
      if (valor === "agir" && !h.podeAgir(a)) throw new Error("A alternativa não é viável neste ano.");
      e.resposta = valor;
    } else if (campo === "incidente" || campo === "corte") {
      if (e[campo] === (campo === "corte" ? Number(valor) : valor)) return c;
      if (campo === "incidente") e.incidente = valor;
      e.corte = campo === "corte" ? Number(valor) : 0;
      e.equipe = "";
      e.repetir = false;
      e.recurso = "";
    } else if (campo === "equipe" || campo === "repetir") {
      if (campo === "equipe") {
        if (e.equipe === valor) return c;
        e.equipe = valor;
        e.repetir = false;
      } else {
        if (e.repetir === (valor === "ano")) return c;
        e.repetir = valor === "ano";
      }
      e.recurso = "";
    } else if (campo === "peticao" || campo === "recurso") {
      // A consulta continua assinalada depois de apurado o voto.
      const jaVotou = campo === "peticao" && valor === "consulta" && ["sim", "nao"].includes(e.recurso);
      if (jaVotou || e.recurso === valor) return c;
      e.recurso = valor;
    } else throw new Error("Esta escolha não está disponível.");
    // Mudar a escala ou a repartição no início do ano exige reavaliar o
    // imprevisto. Trocar a obra do ano seguinte não altera o que já aconteceu.
    if (!["obra", "evento", "resposta"].includes(campo)) e.resposta = "";
    if (!h.valido(novo)) throw new Error("Escolha inválida.");
    return novo;
  }

  function faltaResposta(c) {
    const e = c.escolhas.at(-1);
    return c.fase === "decisao" && h.eventos.includes(e.evento) && !e.resposta;
  }

  function pendencia(c) {
    if (c.fase !== "decisao") return "Conclua o percurso deste ano.";
    if (faltaResposta(c)) return "Decida como responder ao imprevisto para fechar o ano.";
    if (c.fechados + 1 < h.anos && !c.obraSeguinte) {
      return `Escolha o investimento do ano ${c.fechados + 2} para avançar.`;
    }
    return "";
  }

  function encerrar(c, s) {
    const motivo = pendencia(c);
    if (motivo) throw new Error(motivo);
    if (!aprovado(c, s) || s.ciclo !== c.fechados + 1 || JSON.stringify(h.retrato(s, p.calcular(s))) !== JSON.stringify(c.atual)) {
      throw new Error("O plano diverge do percurso deste ano.");
    }
    // A ata do plano de seis anos é comum. Cada ano conserva sua própria
    // decisão de execução, mesmo que o município mude de proposta anual.
    const proximo = h.avancar(c.atual, c);
    const final = proximo.fechados === h.anos;
    const sequencia = { ...proximo, fase: final ? "final" : "percurso",
      bases: [...c.bases, c.atual], atual: null };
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
    estado.adicionalSul = s.adicionalSul + c.crescimentoSul + h.novosSul(fechado.escolha);
    estado.meta = seguinte.meta;
    const b = fechado.base;
    const d = p.preparar(estado);
    estado.anterior.efeitos = {
      ano: s.ciclo, norte: [b.demanda, d.demanda], sul: [b.demandaSul, d.demandaSul],
      moinho: [s.moinho, estado.moinho], rede: [s.rede, estado.rede], fila: [s.fila, estado.fila],
      obra: fechado.obra, etapa: fechado.etapa, limite: d.limiteB, paes: d.original.total,
      meta: seguinte.meta, obraSeguinte: c.obraSeguinte ?? null, demanda: d.pedido,
      corte: fechado.balanco.amanha.corte, equipe: fechado.escolha.equipe,
      projecao: seguinte.total, pares: b.pares,
      evento: fechado.escolha.evento || "nenhum", resposta: fechado.escolha.resposta,
      novosSul: h.novosSul(fechado.escolha), estoque: fechado.balanco.estoqueFinal,
      horasReparo: fechado.balanco.horasReparo, realocado: fechado.balanco.realocado,
    };
    return estado;
  }

  function valido({ estado: s, sequencia: c, formacao, atual }) {
    if (!s || !h.valido(c) || !Array.isArray(c.bases) || c.bases.length !== c.fechados ||
        !["percurso", "decisao", "final"].includes(c.fase) ||
        (c.fase === "final") !== (c.fechados === h.anos) ||
        s.ciclo !== Math.min(h.anos, c.fechados + 1) || !p.etapas[atual] ||
        !Array.isArray(formacao?.atas) || !Array.isArray(formacao.pessoas) ||
        (c.fase !== "decisao" && (c.atual || c.obraSeguinte))) return false;
    if (c.ata) {
      if (!formacao.atas.length || c.diretriz !== c.ata.plano) return false;
      const { voto, maioria, participacao, rodada } = c.ata;
      if (rodada === 2 && participacao !== 500) return false;
      if (JSON.stringify(h.apurarDiretrizes(voto, maioria, participacao, rodada)) !== JSON.stringify(c.ata)) return false;
    }
    if (c.diretriz) {
      if (!aprovado(c, s)) return false;
    } else if (c.fechados || c.fase !== "percurso" || s.meta !== null || atual > p.etapas.indexOf("diretrizes")) return false;
    if (c.obraSeguinte && s.ciclo === h.anos) return false;
    if (c.fase === "percurso" && h.eventos.includes(c.escolhas.at(-1).evento)) return false;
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
          s.meta !== ano.meta) return false;
    }
    return true;
  }

  return { iniciar, votar, receber, escolher, pendencia, faltaResposta, encerrar, minuta, valido };
})(typeof module === "undefined" ? Percurso : require("./percurso.js"),
   typeof module === "undefined" ? Horizonte : require("./horizonte.js"));
if (typeof module !== "undefined") module.exports = Ciclos;
