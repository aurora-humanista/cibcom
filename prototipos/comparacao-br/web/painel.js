"use strict"
const D=JSON.parse(document.getElementById("data").textContent)
const $=id=>document.getElementById(id)
const value=id=>$(id).value
const set=(id,html)=>{$(id).innerHTML=html}
const listen=(id,fn,type="change")=>$(id).addEventListener(type,fn)
const esc=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;")
const nf=new Map()
function fmt(v,d=2){
  if(v===null||!Number.isFinite(v))return "—"
  if(!nf.has(d))nf.set(d,new Intl.NumberFormat("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d}))
  return nf.get(d).format(Math.abs(v)<.5*10**(-d)?0:v).replace("-","−")
}
const pc=(n,d=2)=>n===null?"—":fmt(n,d)+"%"
const signed=(x,d=3)=>(x>=.5*10**(-d)?"+":"")+fmt(x,d)
const options=(id,dict,initial,describe=x=>x)=>{
  $(id).replaceChildren(...Object.entries(dict).map(([k,v])=>new Option(describe(v,k),k)))
  if(initial!==undefined)$(id).value=initial
}
const explanations={
  cibcom:"Encomendas conjuntas a cada 180 dias com os registros dos 90 anteriores. A proteção alimentar foi acrescentada ao protótipo.",
  cibcom30:"As unidades reúnem as retiradas e os vales dos 30 dias anteriores para rever as encomendas em conjunto.",
  contract:"Empresas usam vendas, preços, estoque e custos. Disputam trabalho e insumos em leilão mensal e entregam o piso contratado.",
  contract180:"As empresas mantêm a previsão por 180 dias e usam os 90 dias anteriores na revisão. Os fatores continuam negociados por mês.",
  private:"Empresas mensais e preços anunciados. Cada quinto recebe de 12% a 28% da verba total. Toda a cesta depende das compras.",
  hybrid:"Empresas com o mesmo piso incluem na previsão as remessas já contratadas que ainda estão a caminho.",
  spot:"Com o piso protegido e uma reserva em loja, as ofertas restantes são leiloadas diariamente por preços monetários.",
  spot_plan:"As lojas reservam estoque e leiloam o saldo em vales a cada dia. A produção segue a revisão conjunta mensal.",
  guard:"O Cibcom mensal mantém na loja parte do saldo para os próximos dias antes de aceitar pedidos adicionais.",
  guard180:"A revisão conjunta continua a cada 180 dias. A loja reserva parte do saldo antes das escolhas adicionais.",
  guard_contract:"As empresas mensais usam a mesma reserva da loja e continuam com preços anunciados antes das compras.",
  owners:"O gasto total é fixo. A divisão da verba acompanha salários, rendas de insumos, juros e dividendos do último mês.",
  equal:"Revisão conjunta em 180 dias. Cada grupo tem um quinto da verba para escolhas depois do piso.",
  nofloor:"A revisão conjunta é mensal. A distribuição depende de vales desiguais, sem reserva de alimentos por pessoa.",
  transfer:"Transferências igualam toda a verba dos cinco grupos. Não há entrega física garantida. As empresas decidem mensalmente.",
  contract_equal:"Empresas com revisão de 180 dias e o mesmo piso. Transferências igualam as parcelas da verba livre.",
  tuned_plan:"Revisão conjunta mensal com os parâmetros escolhidos em 12 episódios de treino, antes da avaliação.",
  tuned_firms:"Empresas mensais com a mesma grade de nove opções e os mesmos episódios de treino. Ambas as regras escolheram os ganhos 0,85 e 0,35.",
}
const scenarios={
  steady:"Os gostos variam de um dia para o outro. Não há mudança estrutural. Os primeiros 60 dias do teste começam no dia 180, como nos demais cenários.",
  supply_cut:"No dia 180, começa um corte de 30% nas entregas de sete alimentos. A perda termina no dia 240. Os prazos da nova produção variam de 30 a 120 dias.",
  harvest:"A produção máxima de nove bens agrícolas e alimentares cai a 55% da base por 180 dias. O prazo separa a quebra de safra do momento em que a loja a sente.",
  demand_shift:"No dia 180, o peso dos perecíveis cai 20% e o dos duráveis sobe 20%. A mudança persiste. Acompanhe a cesta além do piso.",
  innovation:"Dois insumos escasseiam e cai a capacidade de produzir automóveis. No dia 270, chega uma técnica que substitui insumos por mais trabalho.",
  combined:"Ao mesmo tempo, mudam preferências, caem as entregas e escasseiam insumos. Uma técnica alternativa surge no dia 270. A escassez temporária termina no dia 360 e a reserva é recomposta até o dia 480.",
  forecast:"Repetimos os choques combinados. A partir do dia 180 os dois lados dobram a estimativa de quanto as compras reagem aos preços ou aos valores em vales.",
  repeated:"Há três cortes de 30% nas entregas, de 60 dias cada. Começam nos dias 180, 360 e 540. Selecione os 900 dias para observar o terceiro.",
}
function table(head,rows,caption="",style="duo"){
  const columns=head.map((h,i)=>`<th scope="col" class="${style==="duo"?["","blue","wine"][i]||"":""}">${h}</th>`).join("")
  return `<table class="${style}">${caption?`<caption>${caption}</caption>`:""}<thead><tr>${columns}</tr></thead><tbody>${rows.map(([title,...cells])=>`<tr><th scope="row">${title}</th>${cells.map(x=>`<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table>`
}
function compare(title,left,right,rows,caption=""){
  return table([title,left,right],rows,caption)
}
const openingPairs=[["reserve","Preços e vales anunciados"],["auction","Leilão diário do saldo"]]
function heading(){
  const m=D.means.supply_cut
  set("lead",`As lojas guardam parte do estoque para os próximos dias. Com preços e vales anunciados, faltaram <strong>${pc(m.guard.d20_60)} do mínimo no Cibcom</strong> e <strong>${pc(m.guard_contract.d20_60)} no mercado com piso</strong>.`)
  const max=Math.max(...openingPairs.flatMap(([k])=>D.pairs[k].slice(0,2).map(rule=>m[rule].d20_60)))
  const bar=(rule,color)=>`<span class="hist ${color}"><i style="--v:${m[rule].d20_60/max*100}%" aria-hidden="true"></i><b>${pc(m[rule].d20_60)}</b></span>`
  set("bars",openingPairs.map(([key,title])=>{
    const [a,b]=D.pairs[key]
    return `<button type="button" data-pair="${key}" aria-label="${title}. Cibcom ${pc(m[a].d20_60)}. Mercado ${pc(m[b].d20_60)}. Examinar"><span class="bar-title">${title} <span aria-hidden="true">↘</span></span>${bar(a,"blue")}${bar(b,"wine")}</button>`
  }).join(""))
  for(const el of $("bars").querySelectorAll("button"))el.onclick=()=>{
    $("case").value="supply_cut"
    $("pair").value=el.dataset.pair
    $("curve").value="0"
    $("span").value="near"
    main()
    $("case").focus({preventScroll:true})
    $("comparar").scrollIntoView()
  }
}
function graph(id,slider,a,b,meta){
  const root=$(id),input=$(slider)
  const width=Math.max(245,Math.floor(root.getBoundingClientRect().width))
  const h=width<445?210:240
  const L=46,R=15,T=24,B=32,xRange=width-L-R
  const extrema=[...a,...b]
  let low=Math.min(...extrema),high=Math.max(...extrema)
  if(meta.zero)low=0
  const step=[.1,.2,.5,1,2,3,5,10,15,20,25,50,100].find(x=>x*4>=Math.max(.4,high-low))||100
  const bottom=Math.max(0,Math.floor((low-.05*(high-low))/step)*step)
  const top=Math.max(bottom+step*2,Math.ceil((high+.02*(high-low))/step)*step)
  const x=i=>L+xRange*i/(a.length-1)
  const y=v=>T+(h-B-T)*(1-(v-bottom)/(top-bottom))
  const path=series=>series.map((v,i)=>(i?"L":"M")+x(i).toFixed(2)+" "+y(v).toFixed(2)).join(" ")
  const p=Number(input.value)-Number(input.min)
  let svg=`<svg viewBox="0 0 ${width} ${h}" height="${h}" role="img" aria-label="${esc(meta.alt)}">`
  if(meta.zone){
    const [lo,hi]=meta.zone
    const start=x(lo-.5),end=x(hi-.5)
    svg+=`<rect class="field" x="${start}" y="${T}" height="${h-T-B}" width="${end-start}"></rect>`
  }
  for(let k=bottom;k<=top+1e-7;k+=step){
    svg+=`<line class="grid" x1="${L}" y1="${y(k)}" x2="${width-R}" y2="${y(k)}"/><text x="${L-7}" y="${y(k)+4}" text-anchor="end">${pc(k,step<1?1:0)}</text>`
  }
  for(const i of meta.ticks){
    svg+=`<text x="${x(i)}" y="${h-8}" text-anchor="middle">${meta.tick(i)}</text>`
  }
  svg+=`<path class="traceA" d="${path(a)}"/><path class="traceB" d="${path(b)}"/><line class="tick" x1="${x(p)}" x2="${x(p)}" y1="${T}" y2="${h-B}"/><circle class="dotA" cx="${x(p)}" cy="${y(a[p])}" r="5"/><circle class="dotB" cx="${x(p)}" cy="${y(b[p])}" r="3.1"/></svg>`
  root.innerHTML=svg
  root.onclick=e=>{
    const left=root.getBoundingClientRect().left
    const i=Math.max(0,Math.min(a.length-1,Math.round((e.clientX-left-L)/xRange*(a.length-1))))
    input.value=Number(input.min)+i
    input.dispatchEvent(new Event("input"))
  }
}
function plot(){
  const c=value("case"),[l,r]=D.pairs[value("pair")],index=Number(value("curve"))
  const near=value("span")==="near"
  const begin=near?30:0,end=near?60:180
  const lines=[l,r].map(k=>D.curves[c][k][index].slice(begin,end))
  const input=$("probe")
  input.min=begin
  input.max=end-1
  if(!input.dataset.ready){input.value=42;input.dataset.ready="1"}
  const day=Number(input.value)*5,i=Number(input.value)-begin
  const metric=$("curve").selectedOptions[0].text
  graph("line","probe",...lines,{zero:!index,zone:[36-begin,48-begin],alt:metric+" por cinco dias para "+D.labels[l]+" e "+D.labels[r]+". Use o controle abaixo para ler cada período.",
    ticks:near?[0,6,12,18,24,29]:[0,36,72,108,144,179],tick:i=>(i+begin)*5})
  set("probe-read",`Dias ${day}–${day+4} &nbsp; <span class="marker blue" aria-label="${D.labels[l]}">${pc(lines[0][i])}</span> &nbsp; <span class="marker wine" aria-label="${D.labels[r]}">${pc(lines[1][i])}</span>`)
  input.setAttribute("aria-valuetext",`Dias ${day} a ${day+4}. ${D.labels[l]} ${pc(lines[0][i])}. ${D.labels[r]} ${pc(lines[1][i])}`)
  const overlap=lines[0].every((v,i)=>Math.abs(v-lines[1][i])<.005)
  $("series-note").textContent="Médias de cinco dias e 30 sequências. A faixa azul marca os dias 180 a 239. "+(overlap?"As duas linhas coincidem na escala exibida. ":"")+(index===3?"O volume inclui excedentes e pode ultrapassar 100%.":"")
}

function main(){
  const c=value("case"),pair=value("pair")
  const [l,r]=D.pairs[pair],m=D.means[c],a=m[l],b=m[r]
  const names=[D.labels[l],D.labels[r]]
  const [gain,lo,hi,w,t,loss,tail]=D.stats[c][pair].d20_60
  const sign=lo>0?"O intervalo favorece a primeira regra.":hi<0?"O intervalo favorece a segunda regra.":lo===hi?"A diferença é zero em todas as sequências.":"O intervalo inclui zero. A comparação não distingue uma vantagem clara nesta medida."
  $("scenario").textContent=scenarios[c]
  set("sides",[l,r].map((k,i)=>`<div class="side ${i?"wine":"blue"}"><strong class="marker">${D.labels[k]}</strong><p>${explanations[k]}</p></div>`).join(""))
  $("effect-label").textContent="Falta no quinto de menor renda · 60 dias"
  set("effect",`<b class="big">${signed(gain)} p.p.</b><p>${pc(a.d20_60,3)} com <b class="blue">${names[0]}</b> e ${pc(b.d20_60,3)} com <b class="wine">${names[1]}</b>.</p><p>O sinal positivo indica menos falta na primeira regra. Intervalo de 95% entre <b>${signed(lo)} e ${signed(hi)}</b> pontos percentuais.</p>`)
  set("interval",`<p>${sign}</p><p>Em 30 pares, a primeira regra teve menos falta em <b>${w}</b>, a segunda em <b>${loss}</b>. Empates em <b>${t}</b>. Nos três piores pares para a primeira, o ganho médio foi de ${signed(tail)} p.p.</p>`)
  const rows=[
    ["Falta alimentar","dias 180 a 239","d20_60",3],
    ["Falta com substituição ampla","mesmo período, dentro dos dois grupos alimentares","d20_sub"],
    ["Falta ponderada pelo trabalho","mesmo período, com pesos desiguais","d20_weight"],
    ["Cesta atendida","dias 180 a 239","service_60"],
    ["Falta alimentar","dias 180 a 539","d20"],
    ["Cesta atendida","dias 180 a 539","service"],
    ["Cesta do quinto de menor renda","dias 180 a 539","service20"],
    ["Cesta segundo os gostos livres","alvo alternativo sem piso, dias 180 a 539","service_taste"],
    ["Falta alimentar","dias 180 a 899","d20_long"],
    ["Descarte por vencimento","900 dias, em trabalho da base","spoil",3],
    ["Trabalho por cesta atendida","índice dos 900 dias","labor_per_service",4],
  ].map(([label,d,k,precision])=>[label+`<em>${d}</em>`,...[a,b].map(z=>k==="labor_per_service"?fmt(z[k],precision):pc(z[k],precision))])
  if(!["steady","innovation","demand_shift"].includes(c))rows.push(["Retorno a 95% do piso por uma semana<em>dias até o início da semana, só entre retornos observados</em>",...[a,b].map(z=>z.recover_n?fmt(z.recover,1)+` (${z.recover_n}/30)`:"0 de 30 retornos")])
  set("score",compare("Resultado",...names,rows,"Acesso, escolhas e trabalho"))
  const resources=[
    ["Trabalho mobilizado","effort"],["Uso do primeiro insumo","ore"],["Uso do segundo insumo","water"],
    ["Trabalho em expansão e transição","investment"],["Trabalho com a técnica alternativa","alternative"],
    ["Perdas de remessas","lost"],["Verba média do piso entregue","public_bill"],["Saldo livre sem uso · dias 180 a 539","unspent"],
    ["Reserva final em dias","reserve_end","number"],["Ampliações ao longo dos meses","expansion","number"],
    ["Operadores substituídos","firms_replaced","firm"],["Vendas","sales","firm"],["Salários da produção","wages","firm"],
    ["Aluguéis dos insumos","rents","firm"],["Juros","interest","firm"],["Resultado antes das ampliações","profit","firm"],
    ["Dividendos","dividends","firm"],["Recapitalizações","recap","firm"],["Transferências entre grupos","transfer","firm"],
  ].map(([name,k,mode])=>[name,...[a,b].map(z=>mode==="firm"&&!z.sales?"—":mode?fmt(z[k],1):pc(z[k],3))])
  set("accounts",compare("Conta dos 900 dias",...names,resources))
  product()
  overview()
  adjustments()
  plot()
}
function product(){
  const c=value("case"),[l,r]=D.pairs[value("pair")],i=Number(value("good")),p=D.products[i]
  const data=[l,r].map(rule=>D.goods[c][rule][i])
  const fields=[["Recebido nos primeiros 60 dias",1],["Produzido em 360 dias",2],
    ["Recebido em 360 dias",3],["Alvo da cesta em 360 dias",4],["Descarte em 360 dias",5],["Perda de remessas em 360 dias",6]]
  if(p.food)fields.unshift(["Falta no quinto inicial em 60 dias",0],["Falta no quinto inicial em 360 dias",7])
  const intro=`${p.code} · Prazo de ${p.lag} dias · ${p.shelf?"Validade de "+p.shelf+" dias":"Sem vencimento no modelo"}${p.food?" · Parte do mínimo":""}`
  set("product-result",compare("Média diária",D.labels[l],D.labels[r],fields.map(([name,k])=>[name,...data.map(row=>(k===0||k===7)?pc(row[k]):fmt(row[k],4))]),intro))
}
function stress(){
  const key=value("stress"),data=D.stress[key]
  const subset=["cibcom30","contract","guard","guard_contract","spot","hybrid"]
  const label=["severe","low_floor","high_floor"].includes(key)?"Interrupção logística":["limit4","limit16","unbounded"].includes(key)?"Quebra de safra":"Choques combinados"
  set("changed",table(["Regra","Falta<br>60 dias","Cesta<br>360 dias","Pico médio<em>× base</em>"],subset.map(k=>[D.labels[k],pc(data[k].d20_60),pc(data[k].service),fmt(data[k].signal_peak,1)]),label+" · "+(data.contract.n===1?"uma trajetória sem ruído":data.contract.n+" sequências"),"four")+
    `<p class="note">O avaliador mantém o mínimo de 80% mesmo quando a garantia muda. O pico é a média dos maiores preços ou valores em vales de cada sequência, considerando todos os bens e dias. ${key==="unbounded"?"Pequenas quantidades à venda podem concentrar quase toda a verba. O preço extremo indica um problema da função de demanda.":""} <a href="robustez.csv">Comparações completas ↓</a></p>`)
}
function frontier(){
  const entry=D.bounds[value("bound")]
  const stages=[["Falta observada","actual","O estoque serve ao piso e às compras extras. As ordens seguem a regra escolhida."],
    ["Prioridade ao piso","stock_only","As mesmas remessas chegam. Guardamos o saldo para os próximos dias e atendemos primeiro os mínimos."],
    ["Limite físico","minimum","O corte é conhecido desde o início. A produção extra chega assim que os prazos permitem."]]
  set("steps",stages.map(([title,k,explain])=>`<div class="step"><h3>${title}</h3><div class="base"><i style="width:${entry[k]/entry.actual*100}%"></i></div><span>${pc(entry[k])}</span><p>${explain}</p></div>`).join(""))
  set("bound-note",`A mudança de prioridade na loja reduziria a falta em <b>${fmt(entry.stock_gap)} p.p.</b> O reforço ideal da produção poderia retirar outros <b>${fmt(entry.schedule_gap)} p.p.</b> É uma conta do que seria fisicamente possível com informação antecipada.`)
}
function phase(){
  const k=value("side"),act=value("action"),policy=k+"."+act,base=k+".base"
  const data=Array.from({length:30},(_,i)=>D.dates[i])
  const [a,b]=[policy,base].map(arm=>data.map(r=>r[arm].d20))
  const t=Number(value("day"))
  graph("phase-chart","day",a,b,{zero:true,alt:"Falta nos primeiros 60 dias segundo a antecedência do corte em relação à revisão. Selecione o dia para ler os dois valores.",ticks:[0,5,10,15,20,25,29],tick:i=>i})
  const label=t===0?"Mesmo dia":t===1?"Um dia antes":t+" dias antes"
  set("phase-read",`${label} &nbsp; <span class="marker blue">${pc(a[t])}</span> &nbsp; <span class="marker wine">${pc(b[t])}</span>`)
  $("day").setAttribute("aria-valuetext",`${label}. Mudança ${pc(a[t])}. Regra habitual ${pc(b[t])}`)
  const old=D.month[base],updated=D.month[policy]
  const [delta,lo,hi]=D.monthStats.full[k+"_"+act+"_base"].d20
  set("phase-effect",`<b class="big">${pc(old.d20)} → ${pc(updated.d20)}</b><p>Falta média no quinto de menor renda. A redução é de <strong>${fmt(delta)} pontos percentuais</strong>. O intervalo de 95% vai de ${fmt(lo)} a ${fmt(hi)}.</p><p>Em 120 dias, a parcela atendida da cesta passou de ${pc(old.service)} para ${pc(updated.service)}.</p>`)
  $("phase-info").textContent=act==="both"?"A loja guarda o saldo e os produtores compensam a perda observada na véspera da revisão.":"A loja guarda o saldo se a entrega ficou abaixo do piso. A ordem só muda após dois dias insuficientes seguidos."
}
function episodes(){
  const k=value("side"),ep=value("episode")
  const tests=D.tests[ep],get=key=>tests[k+"."+key]
  set("test-table",table(["Regra","Falta<br>60 dias","Cesta<br>120 dias","Descarte<br>120 dias"],Object.entries(D.actions).map(([key,label])=>[label,pc(get(key).d20),pc(get(key).service),pc(get(key).spoil,3)]),D.labels[k]+" · 30 novas sequências","four"))
  const why={
    one:"Uma perda registrada antes da decisão permite reforçar a produção já na primeira revisão. Confirmar em dois dias faz perder essa oportunidade.",
    same:"A primeira perda só é observada depois da revisão. O reforço chega tarde demais para reduzir a falta nos 60 dias.",
    brief:"A interrupção acaba antes de qualquer reforço chegar. Reagir ao primeiro sinal aumenta o descarte sem reduzir a falta.",
    mild:"As remessas continuam acima do mínimo. Bloquear as escolhas só porque houve perda pode deixar o alimento vencer.",
    long:"O corte dura 90 dias. A falta ao longo do episódio inteiro é "+pc(get("base").event)+" na regra habitual e "+pc(get("both").event)+" ao adotar as duas medidas.",
    severe:"Com apenas 30% das remessas chegando, mesmo a capacidade ampliada é insuficiente. O reforço pode reduzir a falta e deslocar produção de outros bens.",
    seven:"Há tempo de confirmar a falha antes da revisão. Uma parte maior do segundo mês ainda recebe o reforço.",
    half:"O reforço demora um mês para chegar após a revisão. Restam cerca de quinze dias de corte.",
    late:"O choque começa 29 dias antes da revisão. Somando os 30 dias de produção, o reforço só alcança o fim do corte."
  }
  $("test-read").textContent=why[ep]
}

const geography={
  a:"Nos sete alimentos afetados, A recebe 40% da quantidade prevista e B recebe 100% antes de qualquer remanejamento.",
  b:"A recebe 100% e B recebe 40% da quantidade prevista. Mantemos a localização das famílias. Compare a falta por renda e a falta no pior bairro.",
  blocked:"O bairro A recebe menos. Durante os primeiros 30 dias, a estrada entre bairros está fechada. No segundo mês, volta a operar.",
  loss:"Para cada dez unidades enviadas, nove chegam ao outro bairro. A perda é descontada da mercadoria recebida.",
  current:"O bairro atingido se inverte a cada dez dias. Os responsáveis pela rota conhecem estoques e cargas do dia.",
  stale:"O bairro atingido se inverte a cada dez dias. A equipe trabalha com boletins de sete dias atrás. Pode acabar enviando produtos para o lugar errado.",
  confirmed:"O bairro atingido se inverte a cada dez dias. As lojas ainda informam os estoques com uma semana de atraso. A equipe confere a carga que está de fato disponível.",
  inflated:"O corte atinge B. O bairro A declara um mínimo 30% maior ao pedir remanejamento. O avaliador conserva a necessidade original nos dois locais.",
  cost:"A equipe e o transporte reservam juntos 2,5% da capacidade de trabalho nos dias de emergência, dez vezes o custo habitual da rota aberta.",
  shift:"As preferências por carnes e alimentos à base de cereais se invertem entre os bairros. As preferências médias permanecem as mesmas. O corte atinge A.",
  mixed:"Além da entrega menor em A, mudam os gostos e escasseiam dois insumos. A produção local precisa se adaptar."
}
function district(){
  const name=value("geo"),pair=value("local-pair")
  const [l,r]=D.localPairs[pair],sample=D.local[name],a=sample[l],b=sample[r]
  $("geo-story").textContent=geography[name]
  set("districts",[l,r].map((k,i)=>{
    const row=sample[k]
    const bars=[["Bairro A",row.area_a],["Bairro B",row.area_b]].map(([h,v])=>
      `<p>${h}</p><div class="hist ${i?"wine":"blue"}"><i style="--v:${v/Math.max(1,a.area_a,a.area_b,b.area_a,b.area_b)*100}%"></i><b>${pc(v)}</b></div>`).join("")
    return `<div class="side ${i?"wine":"blue"}"><strong class="marker">${D.routes[k]}</strong>${bars}</div>`
  }).join(""))
  const fields=[["Falta no quinto de menor renda","d20_60"],["Falta na população","gap_all_60"],["Falta no bairro em pior situação a cada dia","worst"],
    ["Alimentos abaixo de meio piso no quinto inicial","severe"],["Cesta atendida","service_60"],["Carga de A para B","a_to_b"],
    ["Carga de B para A","b_to_a"],["Trabalho reservado para a rota","operation"],["Perda adicional no trajeto","travel_loss"]]
  set("local-results",compare("Média dos 60 dias",D.routes[l],D.routes[r],fields.map(([label,k])=>[label,pc(a[k]),pc(b[k])])))
  const [gain,lo,hi]=D.localStats[name][pair].d20_60
  $("local-note").textContent=`Ganho da primeira regra na falta do quinto inicial de ${signed(gain)} p.p. Intervalo de 95% de ${signed(lo)} a ${signed(hi)}. O contrato por unidade só desvia o que sobra depois do piso local. A cobertura reparte a escassez. A carga é uma fração do fluxo diário de referência dos sete alimentos de um bairro. A rota pode desviar até 30%.`
}
function diagnostic(){
  const timing=value("timing"),policy=value("response-type")
  const rows=Object.entries(D.components).map(([key,label])=>{
    const x=D.factor[timing+"."+key]
    return [label,x[policy+".plan"],x[policy+".market"]]
  })
  const [_,plan,firms]=rows.at(-1)
  set("factor-table",compare("Choque","Cibcom mensal","Mercado com piso",rows.map(([label,a,b])=>[label,pc(a.d20_60,3),pc(b.d20_60,3)]),"Falta média no quinto de menor renda, 60 dias desde o início do corte"))
  set("why-factor","Com todos os choques, a encomenda no dia 180 para os seis alimentos de prazo curto foi de <b>"+pc(plan.order_fast)+"</b> da referência no Cibcom e de <b>"+pc(firms.order_fast)+"</b> no mercado. Considerando os 69 bens, a produção ponderada pelo trabalho ficou em "+pc(plan.output)+" e "+pc(firms.output)+", respectivamente. A cesta atendida durante o corte ficou em "+pc(plan.service_60)+" e "+pc(firms.service_60)+".")
}
function adjustments(){
  const k=value("case"),sample=D.adjusted[k]
  const rows=Object.entries(D.variants).map(([v,label])=>{
    const x=sample[v]
    return [label,pc(x.d20_60),pc(x.service),fmt(x.labor_per_service,4)]
  })
  set("adjust-table",table(["Variante","Falta<em>60 d</em>","Cesta<em>360 d</em>","Trabalho<em>900 d</em>"],rows,D.cases[k],"four"))
  const orig=sample.current,fill=sample.fill
  $("adjust-note").textContent="Na revisão do dia 180, o Cibcom usou "+pc(orig.first_work)+" do trabalho disponível com a regra mensal e "+pc(fill.first_work)+" ao tentar a encomenda adicional. A última coluna mede o índice de trabalho por cesta atendida."
}
function overview(){
  const k=value("pair")
  const rows=Object.entries(D.cases).map(([c,label])=>{
    const s=D.stats[c][k]
    return [label,signed(s.d20_60[0],3),signed(s.service[0],3),signed(s.labor_per_service[0],4)]
  })
  set("overview",table(["Cenário","Falta<em>60 d</em>","Cesta<em>360 d</em>","Trabalho<em>900 d</em>"],rows,"Ganho da primeira regra em cada cenário","four"))
}
function init(){
  heading()
  options("case",D.cases,"supply_cut")
  options("pair",D.pairs,openingPairs[0][0],v=>v[2])
  options("good",Object.fromEntries(D.products.map((p,i)=>[i,p.name])),D.products.findIndex(p=>p.code==="01922"))
  options("response-type",D.diagnostics,"base")
  options("stress",D.stressNames,"severe")
  options("bound",D.bounds,"cibcom30",(_,k)=>D.labels[k])
  options("episode",D.episodes,"one")
  options("geo",D.geo,"a")
  options("local-pair",D.localPairs,"network",v=>v[2])
  listen("response-type",diagnostic)
  listen("timing",diagnostic)
  listen("case",main)
  listen("pair",main)
  listen("good",product)
  listen("stress",stress)
  listen("curve",plot)
  listen("span",plot)
  listen("probe",plot,"input")
  listen("bound",frontier)
  listen("side",()=>{phase();episodes()})
  listen("action",phase)
  listen("day",phase,"input")
  listen("episode",episodes)
  listen("geo",district)
  listen("local-pair",district)
  set("stale",compare("Informação na rota","Cibcom","Mercado com piso",[
     ["Boletim com sete dias de atraso","stale"],["Carga conferida, estoque antigo","confirmed"],
     ["Dados do próprio dia","current"]].map(([label,k])=>[label,pc(D.local[k].plan.d20_60),pc(D.local[k].protected.d20_60)]),
     "Falta no quinto de menor renda durante o corte"))
  main()
  diagnostic()
  frontier()
  stress()
  phase()
  episodes()
  district()
  let resize
  window.addEventListener("resize",()=>{
    clearTimeout(resize)
    resize=setTimeout(()=>{plot();phase()},75)
  })
}
init()
