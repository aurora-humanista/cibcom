"""Produce the offline, paired experiment and the audit trail using only the standard library."""

from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
import csv
import json

from .account import account, disposition, initiative, register, Receipt
from .model import Case, Move, Policy, outcomes, posterior
from .portfolio import EXAMPLE, portfolios
from .reports import experiment, loss, series, summarize, manipulation, responses

ROOT = Path(__file__).resolve().parents[1]


def packages():
    data = {}
    for slots in range(17):
        options = portfolios(EXAMPLE, (slots,))
        greedy = ""
        free = slots
        for job in sorted(EXAMPLE, key=lambda p: -p.net):
            if job.slots[0] <= free:
                greedy += job.name
                free -= job.slots[0]
        listed = next(x for x in options if x.names == greedy)
        data[str(slots)] = dict(
            best=asdict(options[0]),
            first=asdict(listed),
            loss=options[0].net - listed.net,
            options=[asdict(x) for x in options],
        )
    return data


def annual(record):
    s = record.step
    return [
        s.move.name,
        s.freight,
        s.train,
        s.build,
        s.service,
        s.crews,
        s.end.steel,
        s.maintenance,
        s.drying,
        s.used,
        s.recovered,
    ]


def cases(priors=tuple(i / 100 for i in range(5, 100, 5))):
    """Only the second decision is manually overridden. All continuations reoptimize."""
    data = {}
    ledger = []
    for low, p, spur in product((8, 20), priors, (False, True)):
        c = Case(low=low, prior=p, spur=spur)
        policy = Policy(c)
        start = policy.menu(0, c.initial, "?")[0].step
        planned = account(policy, False, False).planned
        baseline = policy.value() + planned
        no_rail = Policy(replace(c, rail=False)).value()
        key = f"{low}-{round(100 * p)}-{int(spur)}"
        signals = []
        for signal in (False, True):
            menu = policy.menu(1, start.end, "+" if signal else "-")
            options = []
            for i, choice in enumerate(menu):
                paths = []
                for high in (False, True):
                    a = account(policy, signal, high, {1: choice.step.move})
                    path = dict(
                        net=a.net,
                        news=a.news,
                        base=a.base,
                        pv=a.trace.pv,
                        years=[annual(r) for r in a.trace.log],
                    )
                    paths.append(path)
                    # The reference audit file exposes every feasible second-year
                    # decision, not just the one favoured by the model.
                    if p == Case.prior:
                        for r in a.trace.log:
                            step = r.step
                            ledger.append(
                                dict(
                                    case=key,
                                    signal=signal,
                                    high=high,
                                    intervention=choice.step.move.name,
                                    preferred=i == 0,
                                    year=r.year + 1,
                                    info=r.info,
                                    opening=r.opening.site,
                                    stock=r.opening.steel,
                                    action=step.move.name,
                                    recommendation=r.recommended.name,
                                    crews=step.crews,
                                    steel_used=step.used,
                                    returned=step.recovered,
                                    stock_end=step.end.steel,
                                    closing=step.end.site,
                                    dryer_end=step.end.dryer,
                                    loads=step.freight,
                                    by_rail=step.train,
                                    maintenance=step.maintenance,
                                    drying=step.drying,
                                    construction=step.build,
                                    service=step.service,
                                    total=step.total,
                                    discounted=step.total / (1 + c.rate) ** r.year,
                                    remaining_cost=r.expected,
                                    decision_gap=r.avoidable,
                                    next_cost_revision=r.surprise,
                                    expected_base=baseline,
                                    expected_no_rail=no_rail,
                                    base_pv=a.base,
                                    path_pv=a.trace.pv,
                                    planned_saving=planned,
                                    net_saving=a.net,
                                    news=a.news,
                                )
                            )
                options.append(
                    dict(
                        move=choice.step.move.name,
                        cost=choice.cost,
                        gap=choice.cost - menu[0].cost,
                        paths=paths,
                    )
                )
            signals.append(dict(prob=posterior(c, signal), menu=options))
        data[key] = dict(
            initial=start.move.name,
            baseline=baseline,
            no_rail=no_rail,
            planned=planned,
            signals=signals,
            choices=[dict(move=m.step.move.name, cost=m.cost) for m in policy.menu(0, c.initial, "?")],
        )
    return data, ledger


def grid(
    priors=(0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95),
    horizons=(4, 6, 8),
    rates=(0.0, 0.02, 0.05),
    stocks=(5, 6, 7),
):
    """Full factorial synthetic stress test. Availability and realization are distinct."""
    for low, p, accuracy, years, rate, steel in product(
        (8, 20), priors, (0.5, 0.8, 0.95), horizons, rates, stocks
    ):
        c = Case(low=low, prior=p, accuracy=accuracy, years=years, rate=rate, steel=steel)
        a = Policy(c)
        opening = a.menu(0, c.initial, "?")[0].step
        pivot = Policy(replace(c, spur=False)).value()
        no_rail = Policy(replace(c, rail=False)).value()
        tests = [(w, account(a, s, d)) for s, d, w in outcomes(c)]
        exp = sum(w * x.trace.pv for w, x in tests)
        if abs(exp - a.value()) > 1e-7 or a.value() > min(no_rail, pivot) + 1e-7:
            raise ArithmeticError("Policy valuation disagrees with a physical path or nested choice.")
        yield dict(
            low=low,
            prior=p,
            accuracy=accuracy,
            years=years,
            rate=rate,
            steel=steel,
            initial=opening.move.name,
            cost=a.value(),
            if_weak=a.menu(1, opening.end, "-")[0].step.move.name,
            if_strong=a.menu(1, opening.end, "+")[0].step.move.name,
            without_rail=no_rail,
            without_spur=pivot,
            option=pivot - a.value(),
            planned=tests[0][1].planned,
            worst=min(x.net for w, x in tests),
            risk=sum(w for w, x in tests if x.net < -1e-7),
        )


def grid_summary(rows):
    return dict(
        count=len(rows),
        start=sum(r["initial"] == "start" for r in rows),
        switch=sum(r["if_weak"] != r["if_strong"] for r in rows),
        useful=sum(r["option"] > 1e-7 for r in rows),
        risk=sum(r["planned"] > 1e-7 and r["worst"] < -1e-7 for r in rows),
    )


def reviews():
    p = Policy(Case())
    # Confirmations are inputs established independently after a hearing.
    examples = [
        ("surprise", True, False, None, {}, Receipt(8, 8), 0),
        ("lucky", False, True, {1: Move("line")}, {}, Receipt(100, 100), 0),
        ("overrun", True, True, None, {1: 18}, Receipt(100, 100), 0),
        ("conflict", False, True, None, {}, Receipt(8, 100), 0),
        ("repeated", True, True, None, {}, Receipt(100, 100), 2),
    ]
    items = []
    for key, s, h, override, extra, evidence, confirmed in examples:
        a = account(p, s, h, override, extra)
        status = disposition(a, evidence, confirmed=confirmed)
        y = register(p.case, evidence)
        items.append(
            dict(
                key=key,
                signal=s,
                dispatch=evidence.dispatch,
                receipt=evidence.receipt,
                action=a.trace.steps[1].move.name,
                recommendation=a.trace.log[1].recommended.name,
                prior=p.case.prior,
                score=None if status == "verify" else loss(p.case.prior, y),
                gap=a.gap,
                extra=a.extra,
                planned=a.planned,
                news=a.news if y is not None else None,
                net=a.net if y is not None else None,
                confirmed=confirmed,
                status=status,
            )
        )
    return items


def delays():
    """Low demand after a positive survey. The sole operator keeps the line
    running for d years despite the request to dismantle it. Reoptimize as
    soon as the hold ends. No steel is credited before actual dismantling.
    """
    plan = Policy(Case())
    normal = account(plan, True, False)
    rows = []
    for delay in range(plan.case.years - 1):
        forced = {t: Move("wait") for t in range(2, 2 + delay)}
        a = account(plan, True, False, forced)
        steps = a.trace.steps
        rows.append(
            dict(
                delay=delay,
                delivered=sum(x.freight for x in steps),
                recovered=sum(x.recovered for x in steps),
                available=next((t + 2 for t, x in enumerate(steps) if x.recovered), None),
                dryer_start=next((t + 1 for t, x in enumerate(steps) if x.move.dryer), None),
                net=a.net,
                loss=normal.net - a.net,
                extra_expected=a.gap,
            )
        )
    return rows


def number(x):
    return f"{x:.2f}".replace(".", ",")


def summary(data):
    g = data["grid"]
    ref = data["cases"]["8-65-1"]
    weak, strong = ref["signals"]
    chosen = weak["menu"][0]
    force = next(k for k in weak["menu"] if k["move"] == "line")
    parts = [
        "# Investimentos e responsabilidade",
        "",
        "Dados ilustrativos. As horas são trazidas ao início do primeiro ano. "
        "O horizonte de referência é de seis anos, com desconto de 2% ao ano.",
        "",
        "## Obras que disputam equipes",
        "",
        "Com dez equipes, A poupa 90 h. B + C poupam 140 h em conjunto. "
        "Começar por A deixa de poupar 50 h. A comparação mantém a mesma disponibilidade de equipes.",
        "",
        "## A ferrovia",
        "",
        "A probabilidade inicial de carga alta é de 65%. A sondagem favorável a eleva para "
        f"{number(100 * strong['prob'])}%. A desfavorável a reduz para {number(100 * weak['prob'])}%. "
        "Atendem-se os mesmos lotes de carga e a mesma secagem de grãos por todos os caminhos. "
        "A economia prevista do conjunto frente à estrada e à secagem existentes é de "
        f"{number(ref['planned'])} h.",
        "",
        f"Sem investir, o custo previsto é {number(ref['baseline'])} h. Se a ferrovia for excluída e o "
        f"secador puder ser trocado, o mínimo é {number(ref['no_rail'])} h. Com todas as opções, "
        f"cai para {number(ref['choices'][0]['cost'])} h. Portanto, poder escolher a ferrovia vale "
        f"{number(ref['no_rail'] - ref['choices'][0]['cost'])} h frente ao melhor plano sem ela.",
        "",
        "| Sondagem | Carga anual após a sondagem | Segundo ano | Economia do conjunto (h) |",
        "|---|---:|---|---:|",
    ]
    for title, s, action in (
        ("Desfavorável", weak, "Conservar a base"),
        ("Favorável", strong, "Concluir a linha"),
    ):
        for load, path in zip((8, 100), s["menu"][0]["paths"]):
            parts.append(f"| {title} | {load} | {action} | {number(path['net'])} |")
    parts.extend(
        [
            "",
            f"Depois da sondagem desfavorável, concluir a linha custa {number(force['gap'])} h "
            "a mais em expectativa que conservar a base por um ano. Se a carga depois for alta, "
            f"concluir logo acaba poupando {number(force['paths'][1]['net'] - chosen['paths'][1]['net'])} h "
            "a mais que esperar. Essa informação só chega no terceiro ano.",
            "",
            "## A proposta de ramal",
            "",
            "| Carga baixa | Ganho se a técnica funcionar (h) | Ganho esperado do teste já descontadas 6 h (h) |",
            "|---:|---:|---:|",
        ]
    )
    for r in data["pilot"]:
        parts.append(f"| {r['low']} | {number(r['option'])} | {number(r['trial_net'])} |")
    parts.extend(
        [
            "",
            "A chance de sucesso adotada para o ensaio preliminar é de 50%. "
            "As seis horas saem do tempo de experimentação antes do início das obras.",
            "",
            "## Alcance do teste",
            "",
            f"Em {g['count']} configurações, a terraplenagem começa logo em {g['start']}. "
            f"A segunda decisão muda com a sondagem em {g['switch']}. "
            f"A opção do ramal reduz o custo esperado em {g['useful']}. "
            f"Uma economia prevista positiva convive com uma perda em pelo menos um desfecho em {g['risk']} casos. "
            "Essas contagens descrevem a grade escolhida.",
            "",
            "## Previsões e responsabilidade",
            "",
            "Os mesmos corredores sintéticos são avaliados em todas as regras. A última coluna compara "
            "o custo esperado da política adotada com o de uma política que conhece a probabilidade geradora, "
            "sem antecipar a sondagem ou a carga realizada.",
            "",
            "| Previsão | Casos | Terraplenagens no ano 1 | Erro quadrático médio | Excesso médio (h) |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for r in data["summaries"]:
        score = f"{r['brier']:.4f}".replace(".", ",")
        parts.append(
            f"| {data['rules'][r['rule']]} | {r['count']} | {r['starts']} | {score} | {number(r['excess'])} |"
        )
    parts.extend(
        [
            "",
            "## Se o proponente puder escolher a previsão que mais lhe convém",
            "",
            "Os três estimam 40%. O proponente atribui quatro pontos privados à aprovação da terraplenagem. "
            "Cada desvio da estimativa tem um custo esperado de 100 vezes o quadrado do desvio em fração. "
            "O cálculo percorre [101 declarações por regra](incentivos.csv).",
            "",
            "| Quem decide a previsão | Declaração preferida | Previsão usada | Perda de nota | Excesso social (h) |",
            "|---|---:|---:|---:|---:|",
            *[
                f"| {data['rules'][r['rule']]} | {r['report']:.0%} | {number(r['forecast'] * 100)}% "
                f"| {number(r['penalty'])} | {number(r['excess'])} |"
                for r in data["incentives"]
            ],
            "",
            "Os pontos descrevem uma preferência hipotética. O plano não paga um prêmio pela autorização de uma obra.",
            "",
            "## Quando o único operador mantém a linha em uso",
            "",
            "Depois da sondagem favorável e da carga baixa, a linha deve ser desmontada no ano 3. "
            "Isso libera quatro lotes de aço para o ano 4. Com um ano de atraso o novo secador deixa de compensar "
            f"no prazo restante e o trabalho adicional chega a {number(data['delays'][1]['loss'])} h. "
            f"Se a linha continuar até o fim, são {number(data['delays'][-1]['loss'])} h a mais. "
            "Os cinco [prazos de liberação](retencao.csv) preservam todas as entregas.",
            "",
            "Os [casos de revisão](revisao.csv) distinguem surpresa, decisão, execução, "
            "registro contestado e reincidência confirmada. A [documentação](../GUIA.md) explica as hipóteses.",
        ]
    )
    return "\n".join(parts) + "\n"


def save(path, rows):
    with path.open("w", encoding="utf8", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def render(data):
    def web(name):
        return (ROOT / "web" / name).read_text(encoding="utf8").rstrip()

    def rounded(value):
        if isinstance(value, float):
            return round(value, 7)
        if isinstance(value, list):
            return [rounded(v) for v in value]
        if isinstance(value, dict):
            return {k: rounded(v) for k, v in value.items()}
        return value

    payload = json.dumps(rounded(data), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return (
        web("panel.html")
        .replace("{{style}}", web("panel.css"))
        .replace("{{program}}", web("panel.js"))
        .replace("{{data}}", payload)
        + "\n"
    )


def build(out, small=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    study, ledger = cases((0.65,)) if small else cases()
    stress = list(grid((0.65,), (6,), (0.02,), (6,))) if small else list(grid())
    attempts = manipulation()
    forecasts = experiment(series(n=8 if small else 320))
    data = dict(
        cases=study,
        packages=packages(),
        audit=reviews(),
        delays=delays(),
        incentives=responses(attempts, 4),
        thresholds=responses(attempts, 101),
        grid=grid_summary(stress),
        summaries=summarize(forecasts),
        pilot=[],
        rules=dict(
            sponsor="Só o proponente",
            equal="Pesos iguais",
            history="Histórico dos três",
            independent="Dois independentes",
            joint_bias="Dois com o mesmo viés",
            honest="Três sem viés imposto",
        ),
    )
    for low in (8, 20):
        x = initiative(Case(low=low))
        data["pilot"].append(dict(low=low, option=x.option, trial_net=x.trial_net, **asdict(x)))
    save(out / "trajetorias.csv", ledger)
    save(out / "cenarios.csv", stress)
    save(out / "previsoes.csv", forecasts)
    save(out / "incentivos.csv", attempts)
    save(out / "retencao.csv", data["delays"])
    save(out / "revisao.csv", data["audit"])
    save(out / "iniciativa.csv", data["pilot"])
    (out / "resumo.md").write_text(summary(data), encoding="utf8", newline="\n")
    (out / "painel.html").write_text(render(data), encoding="utf8", newline="\n")
    return data
