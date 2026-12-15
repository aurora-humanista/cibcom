/* Guia opcional do percurso. As dicas leem os resultados da simulação.
   Só a visibilidade e o primeiro ano de cada assunto ficam na memória do guia. */
"use strict";
const Dicas = ((p, sel, h) => {
  const formato = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 3 });
  const n = x => formato.format(x);
  const dica = (tema, titulo, texto, destaque = "") => ({ tema, titulo, texto, destaque });

  function edital(f, anterior, alterouPessoas) {
    const regra = f.regra;
    const vagas = sel.distribuir(f.pessoas);
    if (alterouPessoas) {
      const i = f.destaque;
      const pessoas = f.pessoas[i];
      const qtd = vagas[regra][i];
      const total = `${qtd} ${qtd === 1 ? "vaga" : "vagas"}`;
      const orientacao = regra === "iguais" ? "Mudar o tamanho do setor não altera a divisão igual." :
        "Compare a nova distribuição com a coluna de vagas iguais.";
      return { ...dica("edital", "Vagas por setor",
        `${sel.setores[i].nome} tem ${pessoas} pessoas e ${total}. ${orientacao}`, total), linha: i };
    }
    const lavar = sel.setores.findIndex(setor => setor.id === "L");
    const qtd = vagas[regra][lavar];
    if (anterior && anterior !== regra) {
      const antes = vagas[anterior][lavar];
      const salto = `${antes} para ${qtd} ${qtd === 1 ? "vaga" : "vagas"}`;
      const efeito = antes === qtd ? `A Lavanderia tem ${qtd} vagas nas duas regras.` :
        `A Lavanderia passou de ${salto}.`;
      return { ...dica("edital", "O que mudou", `${efeito} Escolha a regra que prefere antes de ir à prova.`, salto), linha: lavar };
    }
    const alternativa = regra === "iguais" ? "Proporcionais" : "Iguais por setor";
    return dica("edital", "Experimente", `Escolha ${alternativa} e veja o que muda nas vagas da Lavanderia.`, alternativa);
  }

  function selecao(nome, { formacao: f, sequencia, regraAnterior, alterouPessoas, sorteando }) {
    if (sequencia.ata && nome !== "sorteio") {
      return dica("registro", "Etapa concluída", "A votação já registrou o corpo técnico. Na etapa 4, confira os mandatos e veja como propor uma revogação.");
    }
    if (nome === "edital") return edital(f, regraAnterior, alterouPessoas);
    const prova = sel.avaliar(f.setor, f.falta, f.norte, f.caso, f.revisado);
    if (nome === "prova") {
      const setor = sel.setores[f.setor];
      const limite = prova.limites ? "Confira os mínimos das duas vilas antes de entregar." :
        "Uma vila ficou abaixo do mínimo. Ajuste a divisão do estoque.";
      return dica("prova", "Você é P07", `Some os pedidos e desconte o estoque de ${setor.nome}. ${limite}`);
    }
    if (nome === "recurso") {
      if (prova.pendente) return dica("revisao-prova", "Cabe recurso",
        "A banca exigiu uma divisão que o edital não previa. Peça revisão e confira quem mais foi afetado.");
      if (f.revisado) return dica("revisao-prova", "O que mudou",
        `A banca reviu ${prova.reparados} respostas prejudicadas. Confira se P07 cumpriu os dois critérios do edital.`);
      return dica("recurso", "Confira a correção", "Compare os pareceres. Escolha Erro comum para ver como uma pessoa pode contestar o critério da banca.", "Erro comum");
    }
    const ata = f.atas.at(-1);
    if (sorteando) return dica("sorteio", "Conselhos", "Aguarde o registro da ata antes de prosseguir.");
    if (!ata) return dica("sorteio", "Experimente", "Sorteie os conselhos e procure P07 nas listas. Passar na prova dá o direito de concorrer a uma vaga.");
    if (ata.faltam) return dica("reposicao", "Lista incompleta", "Abra nova prova e reposição. Quem já entrou mantém a vaga e só os postos em aberto vão a sorteio.");
    return dica("sorteio", "Conselhos formados", "Confira titulares e suplentes na ata. Você pode simular uma revogação ou seguir para as propostas do plano.");
  }

  function diretrizes(s, { sequencia: c, cedula, anoComparado = h.anos, participacao }) {
    if (c.diretriz) return dica("diretrizes", "Decisão da população",
      `A população aprovou ${c.diretriz}. A meta do ano ${s.ciclo} é de ${n(s.meta)} pães por dia. Na etapa 10, você vota como executar o plano anual.`);
    if (c.ata && !cedula) return dica("nova-consulta", "Segunda rodada",
      "Faltou quórum na primeira consulta. Escolha M ou R para votar de novo e confira o resultado da apuração.");
    if (cedula) return dica("diretrizes", "Sua cédula", participacao < p.quorum ?
      "Apure os votos e confira se a participação atingiu o quórum da consulta." :
      `Você escolheu ${cedula}. Apure os votos e veja se a maioria escolheu o mesmo plano.`, "Apure os votos");
    return dica("diretrizes", "Diretrizes do município",
      `Compare as metas de pão e os lotes de roupa de M e R no ano ${anoComparado}. Escolha uma proposta para os seis anos.`);
  }

  function mesa(s, d) {
    const b = d.original;
    if (s.mesa === 0) return dica("pedidos", "Dois serviços, uma rede",
      `Mude o número de famílias. Para atender todos os pedidos, seriam necessários ${n(d.energiaPedida)} kWh. A rede fornece ${s.rede} kWh.`);
    if (s.mesa === 2) return dica("propostas", "Compare as propostas",
      "Alterne entre A e B. Veja quantas peças cada uma lava e quantas horas de trabalho exige. A escolha vai a voto na etapa 10.");
    if (s.lavagem === "consulta") return dica("autorizacao", "Quem decide",
      "A estimativa supõe que dá para juntar pedidos. A equipe da lavanderia precisa dizer quantos pares aceita antes de comparar propostas.");
    return dica("conciliacao", "Experimente",
      `Ajuste a energia dos fornos e acompanhe a fila. Com ${n(b.energia)} kWh para o pão, sobram ${n(b.lavanderia)} kWh para lavar roupa.`);
  }

  function etapa(nome, s, d, contexto = {}) {
    switch (nome) {
      case "edital": case "prova": case "recurso": case "sorteio":
        return selecao(nome, contexto);
      case "diretrizes": return diretrizes(s, contexto);
      case "cestas": return dica(nome, "O que vem primeiro",
        `Mude as cestas de uma vila. As duas padarias precisam reservar ${n(d.piso + d.pisoSul)} pães por dia antes das retiradas avulsas.`);
      case "procura":
        if (s.anterior) return dica(s.fila ? "nova-fila" : "novo-ano", `Começa o ano ${s.ciclo}`,
          `Confira o que veio do ano ${s.ciclo - 1}. ` + (s.fila ?
            `A lavanderia recebe ${n(s.fila)} ${s.fila === 1 ? "pedido pendente" : "pedidos pendentes"}. ` :
            "A lavanderia começa sem fila. ") + "Reveja a procura de pão.");
        return dica(nome, "Interprete as retiradas", s.periodo ?
          `Compare meio dia com um dia inteiro. O horário em que o pão acaba muda a estimativa de ${n(d.avulsos)} avulsos por dia.` :
          "Com o estoque vazio, as vendas não revelam a procura. Veja quantos pedidos a consulta ao bairro identificou.");
      case "minuta": return mesa(s, d);
      case "emenda": return dica(nome, "Quem recebe a diferença", s.emenda ?
        `Dos ${s.emenda} pães solicitados, a proposta B pode transferir ${d.transferida} do Sul para o Norte. Teste outro valor e confira o piso de cada vila.` :
        "Escolha um valor para a emenda e compare as vilas. A transferência muda a divisão dos pães e preserva as cestas.");
      case "votacao":
        if (!d.plano) return dica("quorum", "A votação não valeu", "Sem quórum, o plano anual volta à revisão. Reabra a minuta e confira a emenda antes da segunda rodada.");
        return dica(nome, "Seu voto neste ano",
          `Inverta a ordem na cédula e confira o resultado. Com a proposta ${d.plano}, a retirada no Norte começa às ${d.eleito.horario}.`);
      case "bairro": return dica(nome, "Uma decisão, várias ordens",
        `Selecione outra unidade. A ordem de ${n(d.lote)} pães para o Norte exige ${n(d.farinha)} kg de farinha e ${n(d.energia)} kWh.`);
      case "conselhos": return dica(nome, "Prepare a rota",
        `Escolha as horas livres da equipe. No próximo passo, teste um desvio que ultrapasse ${s.folga ? "essa folga de " + s.folga + " h" : "a escala atual"}.`);
      case "transporte": return dica(nome, "Compare com a escala", d.extra ?
        `O desvio exige ${d.extra} h além da escala. Na assembleia, veja como a equipe pode aceitar ou recusar a mudança.` :
        "A rota cabe no horário aprovado. Aumente o desvio para descobrir quando a equipe precisa ser consultada.");
      case "assembleia":
        if (!d.extra) return dica(nome, "Autonomia da equipe", "Teste um desvio de 3 h para simular uma decisão sobre a jornada, ou prossiga com a escala aprovada.");
        if (!s.aceite) return dica("jornada-extra", "A equipe decide",
          `A rota exige mais ${d.extra} h. Aceite ou recuse o pedido e observe quem assume o transporte.`);
        return dica("jornada-extra", "O que mudou", d.apoio ?
          "Outra equipe assume a rota. Acompanhe na padaria como o trajeto da segunda garagem entra nas horas do lote." :
          `A equipe aceitou mais ${d.acrescimo} h. Confira como o frete entra na conta da padaria.`);
      case "moinho":
        if (s.recebimento === "pendente") return dica("conferencia", "Entrega em aberto", "Faltam 2 kg. Use Conferir a carga para localizar a diferença antes de iniciar a fornada.", "Conferir a carga");
        if (s.recebimento === "corrigido") return dica("conferencia", "Carga conferida", `Com os ${n(d.recebido)} kg recebidos, a padaria pode iniciar o lote.`);
        return dica(nome, "Confira a entrega", "Simule uma pesagem com 2 kg a menos. Observe por que a padaria precisa conferir a carga antes de produzir.");
      case "padaria": return dica(nome, "Horas do lote",
        `Varie as horas da padaria. O lote soma ${n(d.total)} h, incluindo o trabalho que já entrou na farinha, na energia e no frete.`);
      case "retirada": return dica(nome, "Acompanhe o lote", d.oferta ?
        `Mude as retiradas avulsas e confira o destino das sobras. Os ${n(d.piso)} pães das cestas continuam garantidos.` :
        "Todo o lote foi reservado para as cestas. Siga para a revisão e veja como o bairro estima a procura sem oferta avulsa.");
      case "revisao":
        if (s.surpresa) return dica("sorteio-evento", "Próxima decisão",
          "A Central vai sortear um imprevisto. Ao entrar, você encerra estas etapas e passa a decidir como responder ao caso.");
        return dica(nome, "Antes de ir à Central", (d.sinal === null ?
          "Sem retiradas avulsas, o bairro mantém o pedido." : d.confirmado ?
            `O bairro confirmou ${n(d.revisao)} pães por dia.` : "Compare um dia isolado com a consulta de 90 dias.") +
          " Ao entrar na Central, você encerra estas etapas do ano.");
    }
  }

  function imprevisto(a, viavel) {
    const { evento, resposta } = a.escolha;
    const b = a.balanco;
    if (!h.eventos.includes(evento)) return dica("eventos", "Experimente",
      "Escolha um imprevisto ou faça um sorteio. A tabela compara três desfechos para o mesmo ano. Você também pode seguir sem imprevisto.");
    if (!resposta) {
      if (!viavel) return dica("limite-" + evento, "Confira o limite",
        "Compare os resultados na tabela. Se a mudança não cabe no plano, use Confirmar limite para registrar a decisão.", "Confirmar limite");
      return dica("evento-" + evento, "Antes de decidir", {
        farinha: "Compare o uso da reserva com a opção de poupá-la. Confira os pães recuperados e a fila da lavanderia.",
        energia: "Compare as horas de plantão com a fila de roupa que a equipe consegue evitar ao restabelecer a energia mais cedo.",
        procura: "Acompanhe os avulsos das duas vilas. Vote sobre a transferência e confira o que resta em cada uma, além das cestas.",
      }[evento]);
    }
    const fila = b.fila ? `${n(b.fila)} ${b.fila === 1 ? "pedido na fila" : "pedidos na fila"}` : "nenhum pedido na fila";
    const efeito = {
      farinha: `A reserva termina o ano com ${n(b.estoqueFinal / 1000)} kg e a lavanderia com ${fila}.`,
      energia: `A equipe registrou ${n(b.horasReparo)} h de plantão. A lavanderia termina com ${fila}.`,
      procura: `O Sul recebe ${n(b.somaSul)} pães no ano. Confira na tabela quantos pedidos ficaram sem atendimento em cada vila.`,
    }[evento];
    return dica("evento-" + evento, "Com sua decisão", efeito);
  }

  function execucao(a) {
    const { regra, fila, opcoes } = a.balanco;
    if (regra.pendente) {
      if (!a.escolha.equipe && regra.equipe) return dica("turno", "A equipe decide",
        "A mudança exige mais trabalho ou triagem. Aceite ou recuse o ajuste e confira a fila da lavanderia.");
      return a.escolha.recurso === "consulta" ?
        dica("recurso-publico", "Votação aberta", "A população pediu uma votação. Aprove ou rejeite a mudança e confira por quanto tempo a divisão de energia vale.") :
        dica("contestacao", "Prazo de contestação", "O ajuste prolongado ultrapassa a margem do plano. Simule o fim do prazo ou uma votação a pedido da população.");
    }
    if (a.escolha.corte) return dica("ajuste", "Compare os prazos", regra.aprovado ?
      `Confira a fila projetada no fim do ano (${n(fila)}). Compare o ajuste por um dia com a proposta de mantê-lo por mais tempo.` :
      "A equipe recusou o ajuste. A divisão anterior continua valendo. Veja o efeito na fila ou teste outra divisão.");
    return dica("execucao", "Experimente", opcoes.length > 1 ?
      "Compare as opções de energia para o dia 2. Observe como a quantidade de pães e a fila da lavanderia mudam juntas." :
      "Simule dois pedidos tardios e veja se a energia disponível permite mudar a distribuição no dia 2.");
  }

  function investimento(anos, seguinte) {
    const { obra, ano } = seguinte;
    if (!obra) return dica("investimento", "Antes de confirmar",
      `O ano ${ano} fica sem nova obra. Confira na prévia o que a equipe pode produzir com as instalações disponíveis.`);
    // Se o investimento mudar, o calendário pode intercalar as duas obras.
    const uso = anos.find(x => x.ano > ano && x[obra] > seguinte[obra]);
    if (!uso) return dica("obra-futura", "Além do plano",
      `No calendário do gráfico, a obra do ano ${ano} só aumenta a capacidade depois do sexto ano. Compare com a pausa.`);
    const recurso = obra === "moinho" ? `${uso.moinho} kg de farinha` : `${uso.rede} kWh de energia`;
    return dica("investimento", "Quando a obra entra em uso",
      `No gráfico, o ano ${uso.ano} já conta com ${recurso} por dia. A previsão diária é de ${n(uso.balanco.media)} pães para ${n(uso.balanco.demandaMedia)} pedidos. Confira também a fila.`,
      `ano ${uso.ano}`);
  }

  function central({ aba, plano, a, anos, edita, exemplo, previa, resolver, viavel }) {
    if (exemplo) return dica("exemplo", "Somente leitura",
      "Explore este exemplo sem alterar seu plano. Use o link de retorno no início da Central para retomar o percurso.");
    if (previa) return dica("evolucao", "Projeção", "Observe em que ano as obras entram em uso. Sair da prévia traz você de volta ao seu plano.");
    if (aba === "historico") return plano.fase === "final" ?
      dica("balanco", "Os seis anos", "Escolha um ano no gráfico para rever as decisões. Troque a hipótese e compare o que mudou no atendimento e nas horas de trabalho. Seu plano continua encerrado.") :
      dica("historico", "Acompanhe os anos", "Compare as linhas da tabela. Os anos encerrados guardam o que aconteceu. Os seguintes mostram projeções.");
    if (plano.fase === "final") return dica("fechado", "Plano concluído", "Consulte os anos encerrados. Para rever o resultado conjunto, abra o Histórico.");
    if (!edita) {
      if (plano.fase === "percurso") return dica("previa", "Durante o percurso",
        "Veja como as escolhas alteram a projeção. A Central abre para decisões quando você conclui a etapa 18.");
      return dica("outro-ano", "Ano em consulta",
        `Para decidir, volte ao ano ${plano.fechados + 1} em Plano de seis anos. Consultar uma projeção preserva as escolhas já feitas.`);
    }
    if (resolver === "execucao" && aba !== resolver) return dica("resolver-ajuste", "Decisão pendente",
      "Abra Execução e ajustes. A decisão sobre a energia do dia 2 pode mudar o resultado do restante do ano.", "Execução e ajustes");
    if (aba === "execucao") return execucao(a);
    if (aba === "imprevistos") return imprevisto(a, viavel);
    if (resolver === "imprevistos") return dica("resolver-evento", "Decisão pendente",
      "Em Imprevistos, escolha como responder ao caso ou volte ao cenário sem imprevisto antes de fechar o ano.", "Imprevistos");
    const seguinte = anos[a.ano];
    if (!seguinte) return dica("ultimo", "Última decisão",
      "Confira o resultado e os ajustes do último ano. Conclua os seis anos para ver o balanço no Histórico.");
    if (plano.obraSeguinte) return investimento(anos, seguinte);
    const moinho = seguinte.moinho < 108;
    const rede = seguinte.rede < 88;
    if (!moinho && !rede) return dica("obras-prontas", "Obras concluídas",
      "As duas ampliações já estarão em uso. Selecione Manter as instalações e compare a produção com a demanda.", "Manter as instalações");
    const escolha = moinho && rede ? "escolha uma obra" : moinho ? "avalie ampliar o moinho" : "avalie ampliar a rede";
    return dica("obra", "Experimente",
      `Para fechar o ano ${a.ano}, ${escolha} para o ano ${seguinte.ano} ou pause. Compare a produção e a fila antes de confirmar.`);
  }

  function montar(raiz) {
    const chave = "cibcom-guia-v1";
    let oculto = false;
    let vistos = new Map();
    try {
      const memoria = JSON.parse(sessionStorage.getItem(chave));
      if (memoria) {
        oculto = memoria.oculto === true;
        vistos = new Map(memoria.vistos);
      }
    } catch { /* A orientação também funciona sem armazenamento. */ }
    function guardar() {
      try {
        sessionStorage.setItem(chave, JSON.stringify({ oculto, vistos: [...vistos] }));
      } catch { /* O navegador conserva apenas a escolha da página aberta. */ }
    }

    const quadros = [];
    const linhas = [...raiz.querySelectorAll(".quadro-vagas tbody tr")];
    function quadro(id) {
      const area = raiz.querySelector("#guia-" + id);
      const botao = area.querySelector("button");
      const titulo = area.querySelector("strong");
      const texto = area.querySelector("p");
      let atual, manual = false;
      function exibir() {
        if (!atual) return;
        const { info, ano } = atual;
        const { tema, linha, destaque } = info;
        const aberto = !oculto && (manual || ano === 1 || !vistos.has(tema) || vistos.get(tema) === ano);
        if (aberto && !vistos.has(tema)) {
          vistos.set(tema, ano);
          guardar();
        }
        if (id === "percurso") linhas.forEach((tr, i) => tr.classList.toggle("em-foco", aberto && i === linha));
        area.hidden = false;
        area.classList.toggle("recolhido", !aberto);
        titulo.hidden = texto.hidden = !aberto;
        botao.setAttribute("aria-expanded", String(aberto));
        const rotulo = aberto ? "Ocultar guia" : "Mostrar guia";
        if (botao.textContent !== rotulo) botao.textContent = rotulo;
        if (!aberto) return;
        if (titulo.textContent !== info.titulo) titulo.textContent = info.titulo;
        if (texto.textContent === info.texto) return;
        const i = destaque ? info.texto.indexOf(destaque) : -1;
        if (i < 0) texto.textContent = info.texto;
        else {
          const b = document.createElement("b");
          b.textContent = destaque;
          texto.replaceChildren(info.texto.slice(0, i), b, info.texto.slice(i + destaque.length));
        }
      }
      botao.addEventListener("click", () => {
        oculto = !texto.hidden;
        manual = !oculto;
        guardar();
        for (const atualizar of quadros) atualizar();
      });
      quadros.push(exibir);
      return (info, ano, painel) => {
        if (!atual || atual.painel !== painel || atual.ano !== ano) manual = false;
        atual = { info, ano, painel };
        exibir();
      };
    }

    const passo = quadro("percurso");
    const painel = quadro("central");
    const guia = raiz.querySelector("#guia-percurso");
    const atlas = raiz.querySelector(".atlas");
    const leitor = raiz.querySelector(".leitor");
    let edicao = {};
    return {
      percurso(nome, s, d, contexto) {
        const { formacao, sequencia, modo } = contexto;
        if (sequencia.fase !== "percurso") return;
        const noQuadro = ["edital", "prova", "recurso", "sorteio", "diretrizes", "minuta"].includes(nome);
        const lugar = noQuadro ? atlas : leitor;
        if (guia.parentElement !== lugar) lugar.prepend(guia);
        if (nome !== "edital") edicao = {};
        else if (formacao.regra !== edicao.regra) {
          edicao = { regra: formacao.regra, regraAnterior: edicao.regra, pessoas: formacao.pessoas.slice() };
        } else if (formacao.pessoas.some((total, i) => total !== edicao.pessoas[i])) {
          edicao = { regra: formacao.regra, alterouPessoas: true, pessoas: formacao.pessoas.slice() };
        }
        const info = modo === "lista" || modo === "memoria" ?
          dica(modo, modo === "lista" ? "Lista de etapas" : "Memória de cálculo",
            modo === "lista" ? "Escolha uma etapa para conferir suas decisões. O primeiro botão de visualização traz o quadro de volta." :
              "Escolha uma vila e abra uma linha da conta. Os números vêm das escolhas do plano.") :
          etapa(nome, s, d, { ...contexto, ...edicao });
        passo(info, s.ciclo, nome);
      },
      central(dados) {
        painel(central(dados), dados.ciclo, dados.aba);
      },
      reiniciar() {
        edicao = {};
        vistos.clear();
        guardar();
      },
    };
  }

  return { montar, etapa, central };
})(typeof module === "undefined" ? Percurso : require("./percurso.js"),
   typeof module === "undefined" ? Selecao : require("./selecao.js"),
   typeof module === "undefined" ? Horizonte : require("./horizonte.js"));
if (typeof module !== "undefined") module.exports = Dicas;
