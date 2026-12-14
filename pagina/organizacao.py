"""Relações entre as instituições do Cibcom. A leitura completa dispensa JavaScript."""
from html import escape

# Identificador, título curto, ação, título da explicação, competência, exemplo e destino.
PLANO = (
    ("assembleias", "Assembleias", "Propõem emendas", "Trabalhadores e moradores",
     "Os conselhos das unidades informam o que conseguem produzir. Os bairros apresentam necessidades. Ambos podem emendar a minuta e exigir uma resposta pública.",
     "Os dois bairros podem propor uma divisão da farinha. A assembleia que apresenta a emenda não precisa colher assinaturas para isso.",
     "trabalho.html#como-emendar-o-plano", "Como apresentar uma emenda"),
    ("sacci", "SACCI", "Calcula", "O sistema de cálculo",
     "O SACCI calcula o que cada opção exige em materiais e em horas. Equipes independentes repetem os cálculos para que todos possam conferir as diferenças.",
     "Se o Norte receber 65 kg, o Sul ficará com 35 kg. O sistema aponta que faltam 5 kg para o mínimo do Sul. A escolha entre divisões viáveis cabe à população.",
     "sacci.html", "Como circula a informação"),
    ("cdt", "CDT", "Elabora os planos", "Conselhos técnicos setoriais",
     "O Corpo Deliberativo Técnico reúne os conselhos de cada setor. Concilia os recursos e prepara ao menos duas opções completas. Deve publicar os cálculos e justificar o que fez com cada emenda.",
     "Alimentação e transporte conferem se a farinha existe e se o caminhão chega aos dois bairros. O CDT responde pela minuta e pode ser destituído.",
     "democracia.html#de-onde-vem-as-opcoes", "Como se formam as opções"),
    ("minipublico", "Minipúblico", "Recomenda", "Cidadãos sorteados para deliberar",
     "Um grupo sorteado ouve os proponentes, consulta as simulações e publica uma recomendação fundamentada. Seu parecer fica disponível a todo o eleitorado.",
     "O grupo pode recomendar que a falta seja dividida igualmente. Cada pessoa continua livre para escolher outra prioridade.",
     "democracia.html#de-onde-vem-as-opcoes", "Como o parecer chega à cédula"),
    ("eleitores", "População", "Vota", "A decisão cabe à população",
     "Vota quem pertence à menor esfera que reúne as comunidades afetadas. A escolha de um plano é pessoal. Cada votante ordena as opções e pode rever a cédula até o encerramento.",
     "Neste exemplo, o moinho atende duas células do mesmo município. Votam os 120 eleitores do município, inclusive quem não trabalha nas padarias.",
     "democracia.html#como-se-vota", "Como se vota"),
    ("iniciativa", "Iniciativa", "Propõe", "Propostas de origem popular",
     "Com as assinaturas exigidas, um grupo de cidadãos pode levar um plano próprio à votação. Tem direito às mesmas simulações que as opções da equipe técnica.",
     "Com 120 eleitores e um limite de 2%, duas assinaturas ainda são insuficientes. A terceira põe a alternativa do bairro na cédula.",
     "democracia.html#de-onde-vem-as-opcoes", "Emenda e iniciativa popular"),
    ("executivo", "Executivo", "Cumpre o mandato", "O corpo executivo",
     "A população elege e pode destituir o Executivo. Ele cumpre o plano aprovado e presta contas das entregas. Uma mudança de meta exige nova decisão da esfera responsável.",
     "Se o plano destinou 55 kg ao Norte e 45 kg ao Sul, a equipe de execução deve garantir essas quantidades e publicar o resultado.",
     "verificacao.html", "Como fiscalizar a execução"),
    ("unidades", "Unidades", "Organizam o trabalho", "Os conselhos de trabalhadores",
     "Cada unidade organiza as tarefas, as técnicas e os turnos dentro dos compromissos aprovados. O conselho pode contestar uma ordem e decide sobre mudanças de jornada pelas regras do plano.",
     "A equipe da padaria define a sequência das fornadas. Os bairros conferem se o pão chegou no horário e nas condições combinadas.",
     "trabalho.html#quem-pode-mudar-a-jornada", "Quem pode mudar a jornada"),
)

MANDATO = (
    ("regras", "População", "Aprova as regras", "Quem define a aptidão",
     "A população da esfera define as funções, as competências e o mínimo exigido antes das inscrições. A formação e a prova prática são gratuitas.",
     "A prova pode exigir o cálculo da farinha disponível. Quem prefere priorizar o Sul ou o Norte tem os mesmos direitos diante dos critérios técnicos.",
     "democracia.html#quem-ocupa-os-conselhos-tecnicos", "Regras de acesso"),
    ("edital", "Células", "Publicam o edital", "Quem organiza a seleção",
     "As células recebem inscrições, verificam requisitos objetivos e organizam sorteios públicos. A recusa de uma inscrição precisa de justificativa e admite recurso.",
     "Uma exigência de diploma que não estava na regra votada pode ser contestada antes do início das inscrições.",
     "democracia.html#quem-prepara-e-fiscaliza-as-provas", "Como fiscalizar as provas"),
    ("prova", "Prova prática", "Banca sorteada", "Quem elabora as tarefas",
     "Trabalhadores e especialistas de unidades distintas compõem a banca de elaboração por sorteio. Quem prepara o problema fica fora da correção e dos recursos. O CDT em exercício não escolhe a banca.",
     "O enunciado fornece pedidos, estoque e mínimos. A pessoa deve calcular a falta e demonstrar que a sua divisão respeita os limites.",
     "democracia.html#quem-prepara-e-fiscaliza-as-provas", "Exemplo de prova"),
    ("correcao", "Corretores", "Avaliam", "Quem corrige as respostas",
     "Dois avaliadores sorteados corrigem por código, separadamente. Se discordarem, um terceiro examina a resposta segundo os critérios publicados.",
     "Destinar 60 kg ao Norte e 40 kg ao Sul é admissível. Destinar 50 kg a cada bairro também é. O corretor precisa aceitar ambas as respostas se a conta estiver completa.",
     "democracia.html#quem-prepara-e-fiscaliza-as-provas", "Critérios de avaliação"),
    ("recurso", "Banca", "Julga recursos", "Quem julga o recurso",
     "Uma banca distinta revê decisões contestadas. Quem tomou a decisão original fica impedido de participar. Uma falha comum exige reexaminar todas as respostas atingidas.",
     "Se a correção exigiu que a falta fosse igual, a revisão alcança até quem não entrou com recurso.",
     "democracia.html#quem-prepara-e-fiscaliza-as-provas", "Como corrigir uma injustiça"),
    ("painel", "Painel", "Fiscaliza", "Fiscalização por cidadãos sorteados",
     "O painel confere o edital, os impedimentos, o sigilo e o sorteio. Pode suspender uma etapa irregular e exigir correção. A avaliação das respostas continua a cargo das bancas.",
     "O painel pode exigir uma nova correção. As bancas atribuem as notas e o sorteio define quem ocupará as vagas.",
     "glossario.html#painel-cidadao-de-fiscalizacao", "Competência do painel"),
    ("sorteio", "Sorteio", "Entre habilitados", "Uma chance igual por função",
     "Encerrados os recursos, fecha-se a lista de habilitados antes de conhecer a semente do sorteio. A nota só determina se a pessoa atingiu o mínimo. Sorteiam-se titulares e depois suplentes.",
     "Duas pessoas habilitadas para a mesma vaga têm a mesma chance, ainda que uma delas tenha acertado a prova inteira.",
     "democracia.html#quem-ocupa-os-conselhos-tecnicos", "Como se ocupa uma vaga"),
    ("mandato", "Mandato", "Revogável", "Quem pode revogar o mandato",
     "Os mandatos têm rotação. Por petição e voto pessoal, a população pode destituir um integrante ou o conselho técnico de um setor inteiro. No primeiro caso, assume o suplente. No segundo, há novo sorteio.",
     "Uma série de três rodadas sem decisão também dissolve o CDT inteiro, pelo parâmetro usado nesta simulação. É um mecanismo separado da revogação por voto.",
     "democracia.html#quando-falta-acordo", "Como se resolve o impasse"),
)


def fios(caminho):
    return (f'<svg class="fios" viewBox="0 0 600 32" preserveAspectRatio="none" aria-hidden="true">'
            f'<path d="{caminho}"/></svg>')


def mapa(nome, titulo, papeis):
    def no(i):
        chave, rotulo, acao, *_ = papeis[i]
        return (f'<a href="#papel-{chave}"><b>{escape(rotulo)}</b>'
                f'<span>{escape(acao)}</span></a>')

    plano = nome == "plano"
    ligacoes = [
        "M150 0v12h300V0M300 12v18m-6-7 6 7 6-7",
        "M300 0v30m-6-7 6 7 6-7" if plano else
        "M100 30V12h400v18M300 0v30M94 23l6 7 6-7m188 0 6 7 6-7m188 0 6 7 6-7",
        "M300 0v12H150v18M300 12h150v18M144 23l6 7 6-7m288 0 6 7 6-7" if plano else
        "M100 0v12h200V0M150 12v18m-6-7 6 7 6-7",
    ]
    notas = []
    for chave, _, _, assunto, poder, exemplo, url, destino in papeis:
        notas.append(f"""<section id="papel-{chave}" tabindex="-1">
<h4>{escape(assunto)}</h4>
<p>{escape(poder)}</p>
<p>{escape(exemplo)}</p>
<a href="{url}">{escape(destino)}</a>
</section>""")
    return f"""<section class="organograma" id="mapa-{nome}" aria-labelledby="titulo-{nome}">
<h3 id="titulo-{nome}">{titulo}</h3>
<div class="pares">
<figure aria-label="{titulo}">
<div class="linha-nos">{no(0)}{no(1)}</div>
{fios(ligacoes[0])}
<div class="linha-nos">{no(2)}</div>
{fios(ligacoes[1])}
<div class="linha-nos">{no(3)}{no(4)}{no(5)}</div>
{fios(ligacoes[2])}
<div class="linha-nos">{no(6)}{no(7)}</div>
</figure>
<div class="explica-no" aria-live="polite">{"".join(notas)}</div>
</div>
</section>"""


def organogramas():
    return (mapa("plano", "Quem decide o plano", PLANO)
            + mapa("selecao", "Como se forma o CDT", MANDATO))
