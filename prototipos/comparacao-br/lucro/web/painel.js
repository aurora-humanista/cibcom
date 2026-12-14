"use strict"
const el=id=>document.getElementById(id)
const D=JSON.parse(el("data").textContent)
const fmt=(n,d=2)=>Number(n).toLocaleString("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d})
const pct=n=>fmt(n)+"%"
const signed=(n,d=2)=>(Math.abs(n)<.5*10**-d?"":n>0?"+":"−")+fmt(Math.abs(n),d)
const say=(id,value)=>{el(id).textContent=value}
const numeric=(n,key)=>key==="labor_per_service"?fmt(n,3):pct(n)
const near=(n,d=2)=>Math.abs(n)<.5*10**-d
const descriptions={
  steady:"Os gostos oscilam em torno da referência. Não há interrupção estrutural.",
  supply_cut:"Por 60 dias, chega às lojas apenas 70% do que foi despachado de sete alimentos.",
  harvest:"A colheita reduz a capacidade de nove produtos por 180 dias. A entrega responde com atraso.",
  demand_shift:"Os consumidores mudam a composição das compras. O orçamento agregado permanece igual.",
  innovation:"Há menos insumos. Uma técnica alternativa pode poupar recursos ao custo de mais trabalho.",
  combined:"A perda de remessas coincide com escassez de insumos e mudança da demanda.",
  forecast:"Os choques combinados ocorrem e os decisores superestimam a reação dos compradores aos preços.",
  repeated:"Interrupções logísticas de 60 dias se repetem. A primeira janela é a mesma do corte simples."
}
const comparisons={
  "plan_cap+buyer":"Mesmo limite de horas · com proteção",
  "nofloor_cap+free":"Mesmo limite de horas · sem proteção",
  "plan95+buyer":"Teto fixo de 95% no Cibcom com proteção",
  "nofloor95+free":"Teto fixo de 95% no Cibcom sem proteção",
  "cibcom30+buyer":"Piso do Cibcom e compra voluntária",
  "nofloor+free":"Sem piso alimentar e com a mesma verba",
  "cibcom30+income":"Cibcom e mercado sem compra pública ou transferência",
  "cibcom30+free":"Cibcom e empresas com parcelas de verba fixas",
  "private+released":"Remover só a obrigação de 20%",
  "contract+buyer":"Leilão com piso e compra voluntária",
  "released+free":"Leilão e preços próprios sem mínimo",
  "free+income":"Fixar as parcelas ou seguir a renda",
  "equal+free":"Dividir a verba igualmente",
  "buyer+free":"Incluir o comprador público",
  "refund+buyer":"Devolver ou reservar a verba sem entrega",
  "plan_equal+buyer_equal":"Verba igual com proteção alimentar",
  "nofloor_equal+equal":"Verba igual sem piso alimentar",
  "buyer_income+income":"Compra pública sem redistribuição da renda",
  "cibcom30+refund":"Piso e compra com saldo devolvido",
  "cibcom30+nofloor":"Cibcom com e sem piso alimentar"
}
const rules={
  plan_cap:"O plano protege a alimentação e só pode usar até as horas gastas com a compra voluntária no mesmo mês e sorteio. Exercício retrospectivo.",
  nofloor_cap:"Sem prioridade alimentar, o plano só pode usar até as horas gastas pelas empresas no mesmo mês e sorteio. Exercício retrospectivo.",
  plan95:"O plano protege a alimentação e limita o trabalho a 95% das horas de cada mês. As firmas dispõem do teto integral.",
  nofloor95:"Sem prioridade alimentar, o plano usa no máximo 95% das horas a cada mês. As firmas dispõem do teto integral.",
  income:"Preços e produção próprios. A participação nos gastos acompanha os salários e a renda de propriedade do mês anterior, sem transferência ou compra pública.",
  free:"Preços e produção próprios. Sem compra pública. As transferências preservam as parcelas de 12%, 16%, 20%, 24% e 28% da verba.",
  equal:"As firmas escolhem preços e volumes. Cada quinto tem 20% da verba. Sem compra pública.",
  buyer:"As firmas podem recusar o pedido público. A verba livre se divide nas mesmas parcelas fixas. O saldo da compra não entregue fica reservado.",
  buyer_income:"A compra pública é voluntária. A participação privada acompanha salários e renda de propriedade, sem transferências adicionais.",
  buyer_equal:"As firmas podem recusar o pedido público. Cada quinto tem 20% da verba livre.",
  refund:"O comprador propõe um preço. A venda é voluntária. As famílias podem gastar a parcela não entregue no varejo, nas proporções fixas.",
  cibcom30:"Encomendas conjuntas. O piso de 11 alimentos tem prioridade. A parcela livre dos vales se divide em 12%, 16%, 20%, 24% e 28%.",
  nofloor:"O plano mantém o mínimo técnico de 20%. Sem entrega alimentar prioritária. As parcelas de vales são fixas e desiguais.",
  plan_equal:"O Cibcom prioriza o piso alimentar. Cada quinto recebe 20% dos vales livres.",
  nofloor_equal:"O Cibcom mantém o mínimo técnico de 20%, sem prioridade alimentar. Cada quinto tem a mesma verba.",
  private:"Leilão de fatores e mínimo técnico obrigatório de 20%. Não há piso alimentar. Parcelas de renda fixas.",
  released:"O mesmo leilão de fatores, retirando a obrigação de 20%. Sem piso alimentar. Parcelas de renda fixas.",
  contract:"Mínimo técnico de 20%, com contratos que o elevam a 80% nos 11 alimentos. Leilão simultâneo e parcelas de renda fixas."
}
const titles={
  plan_cap:"Plano limitado",nofloor_cap:"Plano limitado",plan95:"Plano a 95%",nofloor95:"Plano a 95%",
  income:"Pela renda",free:"Verba fixa",equal:"Verba igual",buyer:"Compra voluntária",buyer_income:"Com compra",
  buyer_equal:"Empresas",refund:"Devolução",cibcom30:"Cibcom",nofloor:"Sem piso",plan_equal:"Cibcom",
  nofloor_equal:"Cibcom",private:"Mínimo de 20%",released:"Mínimo zero",contract:"Leilão com piso"
}
const measures={d20_60:"Falta de alimentos",service:"Cobertura da cesta",labor_per_service:"Trabalho por cesta"}
const scenarios=["case","order-case","stress-case"]
function options(id,obj,selected){
  for(const [key,name] of Object.entries(obj)) el(id).add(new Option(name,key))
  el(id).value=selected
}
function demo(){
  const bid=+el("bid").value,cost=+el("cost").value
  const [price,free,publicSale,profit]=D.shop[4*(cost-8)][4*(bid-8)]
  const total=free+publicSale
  say("bid-num",fmt(bid))
  say("cost-num",fmt(cost))
  for(const [id,n] of [["bid",bid],["cost",cost]]) el(id).setAttribute("aria-valuetext",fmt(n)+" por unidade")
  el("units").innerHTML=Array.from({length:10},(_,i)=>`<i class="${i<publicSale?"sold":i<total?"store":"idle"}"></i>`).join("")
  const sentence=total===0?"Nenhuma venda prevista compensa fabricar. A firma para.":`${publicSale} para o comprador público e ${free} para a loja${free?`, ao preço de ${fmt(price)}`:""}.`
  el("deal").innerHTML=`<div><strong>Produzir ${total} de 10</strong><strong>Lucro de ${fmt(profit)}</strong></div><p>${sentence}</p>`
  say("formula",`Receita pública de ${fmt(bid*publicSale)} e receita no varejo de ${fmt(price*free)}, descontado o custo de ${fmt(total*cost)}. Lucro esperado de ${fmt(profit)}. No empate com a opção de parar, a firma dispensa a fabricação.`)
}
function oldAuction(){
  const ex=D.example
  say("rice",`No dia 180 dos choques combinados, sequência 2001, o arroz beneficiado tinha preço público de ${fmt(ex.public_price)} e custo unitário com financiamento de ${fmt(ex.cost)}. A parcela contratada ficava abaixo do custo. As demais vendas podiam compensar a diferença.`)
  const cases=Object.values(D.means)
  const largest=Math.max(...cases.map(r=>Math.abs(r.private.service-r.released.service)))
  const cut=D.means.supply_cut
  say("audit",`Ao retirar só a obrigação de 20%, algum setor parou em ${D.halted} de ${D.audited} trajetórias. A diferença máxima na cobertura média da cesta foi de ${fmt(largest,4)} ponto percentual entre os cenários. No corte logístico, a falta alimentar foi de ${pct(cut.private.d20_60)} com a obrigação e de ${pct(cut.released.d20_60)} sem ela.`)
  say("steel",`No setor de semiacabados, laminados e tubos de aço, o leilão sem piso alimentar encomendou ${pct(100*D.steel.private)} da referência, exatamente a obrigação técnica. Sem essa exigência, o mesmo leilão encomendou ${pct(100*D.steel.released)}. Um lote antigo ainda pode chegar e gerar vendas no mês em que a firma suspende a fabricação.`)
  const r=D.detail
  say("ledger",`${r.good}. No mês iniciado no dia 180, a loja anunciou ${fmt(r.posted)} e o comprador público oferecia ${fmt(r.price)}. Para cada 100 unidades solicitadas, a firma entregou ${fmt(100*r.public_sale/r.public_bid)}, não dispunha de ${fmt(100*r.public_short/r.public_bid)} e reservou ${fmt(100*r.public_refused/r.public_bid)} para a venda privada. Recebeu ${fmt(r.sales)} no mês e o lote que chegou no período custou ${fmt(r.arrival_cost)}. Ao decidir o próximo lote, estimou um ganho adicional diário de ${fmt(r.incremental)}.`)
}
const row=(a,b,c,cls="")=>`<tr class="${cls}"><th scope="row">${a}</th><td>${b}</td><td>${c}</td></tr>`
const names=(a,b)=>[titles[a],titles[b]]
function hours(){
  const c=el("case").value, key=el("work-case").value
  const [plan,cap,fixed]=key==="buyer"?["cibcom30","plan_cap","plan95"]:["nofloor","nofloor_cap","nofloor95"]
  const m=D.means[c]
  const lines=[[key,"Firmas"],[plan,"Cibcom"],[cap,"Cibcom · teto mensal"],[fixed,"Cibcom · teto de 95%"]]
  say("work-caption",D.cases[c]+" · horas em 900 dias e cobertura em 360 dias")
  el("hours").innerHTML=lines.map(([k,name])=>`<tr class="${k===cap?"picked":""}"><th scope="row">${name}</th><td>${pct(m[k].effort)}</td><td>${pct(m[k].service)}</td><td>${fmt(m[k].labor_per_service,3)}</td></tr>`).join("")
  const value=k=>signed(m[k].service-m[key].service)
  say("work-story",`A diferença de cobertura do Cibcom em relação às firmas foi de ${value(plan)} p.p. com as horas disponíveis, ${value(cap)} p.p. com o teto mensal e ${value(fixed)} p.p. com o teto fixo. Valores negativos indicam menor cobertura do Cibcom.`)
}
function comparison(){
  const c=el("case").value, pair=el("pair").value,metric=el("metric").value
  const [x,y]=pair.split("+"),[left,right]=names(x,y)
  const m=D.means[c], a=m[x], b=m[y]
  const res=D.pairs[c][pair][metric]
  const labels=[
    ["d20_60","Falta de alimentos","Quinto de menor renda · 60 dias"],
    ["service","Cobertura da cesta","Todas as famílias · 360 dias"],
    ["labor_per_service","Trabalho por cesta","Índice · 900 dias, menor é melhor"],
    ["service20","Cobertura da cesta","Quinto de menor renda · 360 dias"],
    ["effort","Trabalho utilizado","% das horas disponíveis · 900 dias"]
  ]
  say("scenario",descriptions[c])
  for(const id of ["left","all-left"])say(id,left)
  for(const id of ["right","all-right"])say(id,right)
  el("treatments").innerHTML=[x,y].map((id,i)=>`<div class="side ${i?"wine":"blue"}"><strong>${D.labels[id]}</strong><p>${rules[id]}</p></div>`).join("")
  el("compare").innerHTML=labels.map(([k,name,explain])=>row(name+`<em>${explain}</em>`,numeric(a[k],k),numeric(b[k],k),metric===k?"picked":"")).join("")
  const work=metric==="labor_per_service", n=work?4:2
  const diff=res.gain, unit=work?" no índice":" p.p."
  const words=work?"Menos trabalho":metric==="service"?"Maior cobertura":"Menos falta"
  const result=near(diff,n)?"Diferença abaixo da precisão exibida":`${words} em média · ${diff>0?left:right}`
  say("effect",result)
  say("magnitude",signed(diff,n)+unit)
  say("interval",`Intervalo de 95% de ${signed(res.low,n)} a ${signed(res.high,n)}${unit}. Valores positivos favorecem a primeira coluna.`)
  say("wins",`Em 30 pares, o primeiro resultado foi melhor em ${res.better}, igual em ${res.tie} e pior em ${res.worse}.`)
  say("baseline",`Sem o choque, a falta seria de ${pct(a.no_shock)} na primeira coluna e ${pct(b.no_shock)} na segunda. A variação neste cenário foi de ${signed(a.extra_gap)} e ${signed(b.extra_gap)} pontos percentuais, respectivamente.`)
  say("income",`Sem compra pública, a falta com preços próprios foi de ${pct(m.income.d20_60)} seguindo a renda de salários e propriedade, ${pct(m.free.d20_60)} com as parcelas fixas e ${pct(m.equal.d20_60)} dividindo a verba em partes iguais.`)
  say("all-label",D.labels[x]+" × "+D.labels[y])
  say("all-caption",measures[metric]+(work?" · índice de 900 dias":metric==="service"?" · 360 dias":" · 60 dias"))
  el("all-body").innerHTML=Object.entries(D.cases).map(([k,v])=>row(v,numeric(D.means[k][x][metric],metric),numeric(D.means[k][y][metric],metric),k===c?"picked":"")).join("")
}

function tender(){
  const m=D.means[el("order-case").value], rule=el("tender").value, a=m[rule]
  const parts=[["delivered60","Entregues ao comprador público"],["short60","Indisponíveis para ofertar"],["private60","Destinadas ao varejo mais rentável"],["missed60","Aceitas e depois não entregues"]]
  el("ribbon").innerHTML=parts.map(([key])=>`<i class="${key}" style="width:${a[key]}%"></i>`).join("")
  el("reason").innerHTML=parts.map(([key,name])=>`<div><i class="${key}" aria-hidden="true"></i><span>${name}</span><b>${fmt(a[key])}</b></div>`).join("")
  el("household").innerHTML=`Das ${fmt(100-a.delivered60)} unidades que faltaram na entrega pública, o quinto de menor renda inicial conseguiu cobrir ${fmt(a.offset60)} com compras próprias. <strong>Faltaram ${pct(a.d20_60)} do mínimo.</strong>`
  say("refund",`Com as parcelas fixas, a falta foi de ${pct(m.buyer.d20_60)} mantendo o saldo reservado e ${pct(m.refund.d20_60)} devolvendo o saldo às famílias. A cobertura da cesta passou de ${pct(m.buyer.service)} para ${pct(m.refund.service)}.`)
}
function stress(){
  const c=el("stress-case").value, key=el("variant").value
  const rows=[["base","Regra central"],...Object.entries(D.checks)]
  const line=k=>D.means[c][k==="base"?key:key+"_"+k]
  el("stress").innerHTML=rows.map(([k,name])=>{
    const m=line(k)
    return `<tr class="${k==="base"?"picked":""}"><th scope="row">${name}</th><td>${pct(m.d20_60)}</td><td>${pct(m.service)}</td><td>${fmt(m.labor_per_service,3)}</td></tr>`
  }).join("")
  const values=rows.map(([k])=>line(k).service)
  const ref=D.means[c][key==="free"?"nofloor":"cibcom30"]
  say("stress-note",`A cobertura das firmas variou entre ${pct(Math.min(...values))} e ${pct(Math.max(...values))}. O Cibcom ${key==="free"?"sem piso alimentar":"com piso alimentar"} atingiu ${pct(ref.service)}. A faixa reflete as regras testadas. As diferenças também dependem de como os preços são formados e de como as firmas aprendem.`)
}
for(const id of scenarios) {
  options(id,D.cases,"supply_cut")
  el(id).addEventListener("change",()=>{
    for(const s of scenarios)el(s).value=el(id).value
    comparison()
    hours()
    tender()
    stress()
  })
}
options("pair",comparisons,"cibcom30+buyer")
for(const id of ["pair","metric"])el(id).addEventListener("change",comparison)
for(const id of ["bid","cost"])el(id).addEventListener("input",demo)
for(const b of document.querySelectorAll("[data-demo]"))b.addEventListener("click",()=>{
  const values=b.dataset.demo.split(",")
  el("bid").value=values[0]
  el("cost").value=values[1]
  demo()
})
for(const link of document.querySelectorAll("[data-route]"))link.addEventListener("click",()=>{
  el("pair").value=link.dataset.route
  el("metric").value="d20_60"
  comparison()
})
el("work-case").addEventListener("change",hours)
el("tender").addEventListener("change",tender)
el("variant").addEventListener("change",stress)
demo()
oldAuction()
comparison()
hours()
tender()
stress()
