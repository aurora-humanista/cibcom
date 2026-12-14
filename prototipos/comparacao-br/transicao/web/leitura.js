"use strict";

const $ = id => document.getElementById(id)
const data = JSON.parse($("dados").textContent)
const names = Object.keys(data.cases)
const count = data.counts
const fmt = (value,n=2) => Number(value).toLocaleString("pt-BR",{minimumFractionDigits:n,maximumFractionDigits:n})
const pct = (value,n=2) => fmt(value,n)+"%"
const pp = (value,n=2) => signed(value,n)+" p.p."
const tiny = v => Math.abs(v)<.0000001
const tone = v => tiny(v) ? "" : v>0 ? "good" : "bad"
function signed(value,n=2) {
  if(tiny(value)) return fmt(0,n)
  if(Math.abs(value)<.5*10**-n && n<5) return signed(value,n+1)
  return (value>0?"+":"−")+fmt(Math.abs(value),n)
}
const dcell = v => `<td class="${tone(v)}">${signed(v)}</td>`
const cell = (v,n=2) => `<td>${pct(v,n)}</td>`
const interval = (values,n=3) => `${signed(values[0],n)} a ${signed(values[1],n)}`
let zoom=900,period=60,series,site,capacity,start,stats,activeDay=0,layout
const choose = (caseId=site,cap=capacity,t=start) => data.main[`${caseId}|${cap}|${t}`]
const follow = (caseId=site) => data.extra[`${caseId}|${$("profile").value}|${start}`]
const daily = (arm,i=activeDay) => series.daily[arm][i]/1000
const month = () => stats.atual
const plan = () => stats.protegida
const gain = (key,reference=month(),sample=plan()) => sample[key]-reference[key]
const set = (id,content) => {$(id).textContent=content}
const put = (id,html) => {$(id).innerHTML=html}

for (const [slug,name] of Object.entries(data.cases)) {
  $("case").add(new Option(name,slug,slug==="supply_cut",slug==="supply_cut"))
}

function readout() {
  const t=activeDay
  const delta=daily("protegida")-daily("atual")
  const end=start+360
  set("date","Dia "+t)
  set("diff",pp(delta))
  $("diff").className="big "+tone(delta)
  const note=t<start ? "Até a mudança, as regras seguem a mesma trajetória."
    : t>=end ? "A parcela temporária já terminou. A loja continua a usar a reserva."
    : t>=start+240 ? "A fração igual diminui até o dia "+end+"."
    : "A parcela igual está em vigor."
  set("sentence",(tiny(delta)?"Mesma cobertura que no mensal.":delta>0?"Ganho de cobertura em relação ao mensal.":"Perda de cobertura em relação ao mensal.")+" "+note)
  const keys=[["atual","Cibcom mensal",""],["reserva","Só reserva","reserve"],["protegida","Com nova divisão","protected"]]
  if($("permanent").checked) keys.push(["continua","Divisão mantida","forever"])
  put("readings",keys.map(([k,title,cls])=>`<tr class="${cls}"><th scope="row">${title}</th>${cell(daily(k))}</tr>`).join(""))
  set("current",`O primeiro quinto recebe ${pct(daily("share1"))} dos vales livres. A parte que muda de grupo é ${pct(daily("moved"))}.`)
  $("day").setAttribute("aria-valuetext",`Dia ${t}. Diferença de ${pp(delta)} na cobertura da cesta.`)
}

function plot() {
  const w=Math.max(250,Math.floor($("plot").getBoundingClientRect().width))
  const h=$("chart").clientHeight||278
  const mobile=w<500
  const l=42,r=w-11,top=32,base=h-25
  const lo=zoom===60 ? start : 0
  const hi=zoom===60 ? start+59 : 899
  activeDay=Math.min(hi,Math.max(lo,activeDay))
  $("day").min=lo
  $("day").max=hi
  $("day").value=activeDay
  const permanent=$("permanent").checked
  $("parallel").hidden=!permanent
  const lineSet=[["reserva","#882a43","7 4",1.6],["protegida","#144b9a","",2.2]]
  if(permanent)lineSet.push(["continua","#316651","2 4",1.8])
  const diff=(arm,i)=>daily(arm,i)-daily("atual",i)
  const values=lineSet.flatMap(([arm])=>Array.from({length:hi-lo+1},(_,i)=>diff(arm,lo+i)))
  const inc=Math.max(1,Math.ceil((Math.max(0,...values)-Math.min(0,...values))/6))
  const ymin=Math.min(-inc,Math.floor((Math.min(...values)-.15)/inc)*inc)
  const ymax=Math.max(inc,Math.ceil((Math.max(...values)+.15)/inc)*inc)
  const x=t=>l+(r-l)*(t-lo)/(hi-lo)
  const y=v=>base-(base-top)*(v-ymin)/(ymax-ymin)
  layout={x,y,l,r,lo,hi,base,top,lineSet,diff,w,h}
  let svg=`<title id="plotTitle">Variação diária da cobertura em relação ao Cibcom mensal</title>
    <desc id="plotDesc">${data.cases[site]}, ${capacity}% das horas, mudança no dia ${start}. Dias ${lo} a ${hi}. A linha contínua inclui a parcela igual. A tracejada mostra a reserva com a divisão inicial. No primeiro dia da troca, a diferença com a parcela foi de ${pp(gain("day1"))} Consulte os valores na leitura do dia e na tabela de prazos.</desc>
    <text x="0" y="16">p.p.</text>`
  const duringCut=["supply_cut","combined","forecast","repeated"].includes(site)
  if(zoom===900) {
    svg+=`<rect x="${x(start)}" y="${top}" width="${x(start+240)-x(start)}" height="${base-top}" fill="#e3ecf3"/>
     <rect x="${x(start+240)}" y="${top}" width="${x(start+360)-x(start+240)}" height="${base-top}" fill="#eff1ee"/>
     <text class="when" x="${x(start+120)}" y="16" text-anchor="middle">${mobile?"Parcela":"Parcela em vigor"}</text>
     <text class="when" x="${x(start+360)+5}" y="16">${mobile?"Sem parcela":"Após a retirada"}</text>`
    for(const t of [start,start+240,start+360]) {
      svg+=`<path d="M${x(t)} ${top}V${base}" stroke="#81919e" stroke-dasharray="3 4"/>`
    }
    if(duringCut)for(const t of (site==="repeated"?[180,360,540]:[180])) {
      svg+=`<rect x="${x(t)}" y="${top}" width="${x(t+60)-x(t)}" height="${base-top}" fill="#882a43" opacity=".09"><title>Corte nas entregas, dias ${t} a ${t+59}</title></rect>
      <path d="M${x(t)} ${top}H${x(t+60)}" stroke="#882a43" stroke-width="3"/>`
    }
  } else {
    svg+=`<text class="when" x="${l}" y="16">Primeiros 60 dias da mudança</text>`
  }
  for(let v=ymin;v<=ymax;v+=inc){
    svg+=`<path d="M${l} ${y(v)}H${r}" stroke="${v?"#b6c0c5":"#162435"}" stroke-width="${v?.7:1.3}"/>
      <text x="${l-10}" y="${y(v)+4}" class="${v?"":"zero"}" text-anchor="end">${v>0?"+":""}${String(v).replace("-","−")}</text>`
  }
  const ticks=zoom===60 ? (mobile?[0,20,40,59]:[0,10,20,30,40,50,59]).map(i=>lo+i)
    : (mobile?[0,180,360,540,720,899]:[0,90,180,270,360,450,540,630,720,810,899])
  for(const t of ticks) svg+=`<text x="${x(t)}" y="${h-4}" text-anchor="${t===hi?"end":"middle"}">${t}</text>`
  svg+=`<text x="0" y="${h-4}">Dia</text>`
  for(const [k,color,dash,size] of lineSet) {
    if(k==="continua" && hi<=start+240)continue
    const begin=k==="continua"?start+240:lo
    const path=Array.from({length:hi-begin+1},(_,idx)=>{
      const i=idx+begin
      return (idx?"L":"M")+x(i).toFixed(2)+" "+y(diff(k,i)).toFixed(2)
    }).join("")
    svg+=`<path d="${path}" stroke="${color}" fill="none" stroke-width="${size}" stroke-dasharray="${dash||"none"}" stroke-linejoin="round" stroke-linecap="round"/>`
  }
  $("chart").setAttribute("viewBox",`0 0 ${w} ${h}`)
  put("chart",svg+'<g id="marker"></g>')
  cursor()
}

function cursor() {
  const {x,y,top,base,lineSet,diff}=layout
  const px=x(activeDay)
  let markup=`<path d="M${px} ${top}V${base}" stroke="#162435" stroke-width="1.2"/>`
  for(const [k,clr] of lineSet) {
    if(k==="continua" && activeDay<=start+240)continue
    markup+=`<circle cx="${px}" cy="${y(diff(k,activeDay))}" r="4.6" stroke="#fffefa" stroke-width="1.8" fill="${clr}"/>`
  }
  put("marker",markup)
  readout()
}

function families() {
  const short=period===60
  const field=short?"early":"group"
  const raw=short?"raw60_":"volume"
  const moved=plan()[short?"moved60":"moved"]
  const shifts=[1,2,3,4,5].map(i=>gain(field+i))
  const max=Math.max(.001,...shifts.map(Math.abs))
  put("familyRows",shifts.map((v,j)=>{
    const label=j===0?"1º · Menos vales":j===4?"5º · Mais vales":(j+1)+"º quinto"
    const original=12+4*j
    const current=original+(2-j)*moved/3
    const length=49*Math.abs(v)/max
    return `<tr><th scope="row">${label}</th>${cell(original,0)}${cell(current)}${dcell(gain(raw+(j+1)))}
     <td class="${tone(v)}"><div class="barcell"><span class="band" aria-hidden="true"><i style="left:${v<0?50-length:50}%;width:${length}%"></i></span><span class="value">${signed(v)}</span></div></td></tr>`
  }).join(""))
  const f=short?"nos 60 primeiros dias":"nos 900 dias"
  set("groupTitle","Distribuição e acesso "+f)
  set("costText",`${f[0].toUpperCase()+f.slice(1)}, em média, ${pct(moved)} da verba livre muda de grupo. No primeiro quinto, a cobertura passa de ${pct(month()[field+"1"])} no mensal para ${pct(stats.reserva[field+"1"])} com a reserva. Com os mesmos bens e a nova divisão, chega a ${pct(plan()[field+"1"])}.`)
}

function narrative(){
  put("leadResult",`No dia da mudança, a reserva reduz de <strong>${pct(month().day1)}</strong> para <strong class="reserve">${pct(stats.reserva.day1)}</strong> a parte da cesta atendida para as famílias com menos vales. Com a nova divisão, elas alcançam <strong>${pct(plan().day1)}</strong>.`)
  set("explainChart",`Arraste a marca ou use as setas na barra. As linhas da reserva e da nova divisão coincidem a partir do dia ${start+360}, quando termina a parcela temporária.`)
  const ci=series.ci.service20_60
  const d=gain("after")
  const n=series.checks
  put("openingText",`A cobertura do primeiro quinto vai de ${pct(month().service20_60)} para ${pct(plan().service20_60)}. A diferença é <strong>${pp(gain("service20_60"))}</strong> O intervalo de 95% vai de ${interval(ci)} p.p.`)
  put("expiryText",`Do dia ${start+360} ao 899, a diferença média é <strong class="${tone(d)}">${pp(d,3)}</strong> Em ${n.n-n.late_daily} das ${n.n} sequências houve ao menos um dia de perda nesse período.`)
  set("trajectoryText",`A regra passou no teste inicial em ${count.transition} de 48 combinações. O primeiro quinto ganhou cobertura nos primeiros 60 dias sem aumento da falta média do básico. Depois da retirada, a cobertura média ficou abaixo do mensal em ${count.below} combinações.`)
  const cutoff=["supply_cut","combined","forecast","repeated"].includes(site)
  const desc=cutoff?"Na visão de 900 dias, as faixas cor de vinho marcam cortes de 30% nas entregas de sete alimentos.":"A coluna dos dias 180 a 239 usa a mesma janela dos cenários com corte logístico."
  set("timeText",`${desc} No cenário selecionado, a menor diferença diária nos primeiros 240 dias foi de ${pp(n.worst_day240)} entre as ${n.n} sequências. A pior média de 60 dias seguidos desde a troca foi de ${pp(n.worst_rolling)}`)
  set("alwaysText",`Manter a divisão até o fim leva a verba média redistribuída de ${pct(plan().moved)} para ${pct(stats.continua.moved)}. Com essa opção, ${series.continuous.all_daily} das 30 sequências atravessam todos os dias desde a mudança sem perda frente ao mensal.`)
  const a=choose(site,95,start).stats
  put("hoursText",`<p>Com o teto de horas do mensal, a proposta cobre ${pct(a.mesmas_horas.service20_60)} da cesta do primeiro quinto nos 60 primeiros dias. O mensal cobre ${pct(a.atual.service20_60)}. No ensaio de produção rápida, o valor é ${pct(a.rapida.service20_60)} e, na formação gradual, ${pct(a.gradual.service20_60)}.</p>`)
  set("otherResults",`A regra de 10% a 20% passou no teste inicial em ${count.datas} de ${count.datas_total} combinações de datas adicionais, ${count.resistencia} de ${count.resistencia_total} em condições adversas ou de renda igual e ${count.preferencias} de ${count.preferencias_total} com preferências diferentes. A segunda rodada usa novas sequências.`)
  put("caseRows",names.map(slug=>{
    const s=choose(slug).stats
    const current=site===slug
    const fields=["day1","service20_60","shock20","after","service20"]
    return `<tr class="${current?"hi":""}"><th scope="row"><button type="button" class="link" data-case="${slug}" aria-pressed="${current}">${data.cases[slug]}</button></th>${fields.map(k=>dcell(s.protegida[k]-s.atual[k])).join("")}</tr>`
  }).join(""))
}

function stress(){
  const arms=follow()
  const labels={atual:"Cibcom mensal",protegida:"Parcela de até 20%",ritmo:"Formação gradual",parcela25:"Parcela de até 25%",balcao:"25% e oferta no balcão",reforco:"Reforço de até 35%",mensal_reforco:"Mensal com reforço"}
  const same=$("profile").value==="iguais"
  const sample=arms.reforco.n
  set("stressIntro",same
    ?"Os cinco grupos já recebem parcelas iguais. O primeiro quinto serve de referência contábil. Nenhuma divisão da verba muda seus direitos neste caso."
    :`Cada linha acompanha ${sample} novas sequências. As colunas do primeiro dia e dos primeiros 60 dias mostram a parte atendida da cesta do primeiro quinto. A falta inicial do básico também usa os primeiros 60 dias. A coluna seguinte usa a janela fixa do corte.`)
  put("stressRows",Object.entries(labels).map(([key,label])=>{
    const a=arms[key]
    const status=key==="atual"?"Base":a.daily60+" de "+sample
    return `<tr class="${key==="reforco"?"hi":""}"><th scope="row">${label}</th>${cell(a.day1)}${cell(a.service20_60)}<td>${status}</td>${cell(a.food_open)}${cell(a.d20_60)}${cell(a.moved60)}</tr>`
  }).join(""))
  const hits=arm=>names.reduce((n,id)=>n+follow(id)[arm].transition,0)
  const change=arms.reforco.day1-arms.atual.day1
  const which=arms.reforco.transition?"passou":"não passou"
  set("stressResult",`Para o perfil e a data selecionados, a regra original passou no teste inicial em ${hits("protegida")} de 8 cenários. O reforço passou em ${hits("reforco")}. Neste cenário, o reforço ${which}. A mudança no primeiro dia foi de ${pp(change)}`)
  set("stressCost",same
    ?`Com a formação gradual, a diferença no primeiro dia é de ${pp(arms.ritmo.day1-arms.atual.day1)} A diferença média nos primeiros 60 dias é de ${pp(arms.ritmo.service20_60-arms.atual.service20_60)} Os valores são comparações com o mensal.`
    :`Com o reforço, a cobertura nos 60 primeiros dias muda ${pp(arms.reforco.early4-arms.atual.early4)} no quarto quinto e ${pp(arms.reforco.early5-arms.atual.early5)} no quinto mais alto. A média dos maiores valores diários redistribuídos é ${pct(arms.reforco.peak)} da verba livre.`)
}

function markets(){
  const a=choose(site,capacity,0).stats
  const [current,reserve,suffix]={
    adaptive:["mensal_comum","protegida","_comum"],
    fixed:["mensal15","quinze","15"],
    original:["atual","reserva",""]
  }[$("policy").value]
  const names={[current]:"Cibcom mensal",[reserve]:"Cibcom com reserva",["leilao"+suffix]:"Leilão protegido",["voluntario"+suffix]:"Compra voluntária"}
  put("marketRows",Object.entries(names).map(([k,label])=>{
    const v=a[k]
    return `<tr class="${k===reserve?"hi":""}"><th scope="row">${label}</th>${cell(v.service20_60)}${cell(v.d20_60)}${cell(v.service20)}${cell(v.service)}<td>${fmt(v.labor_per_service,5)}</td></tr>`
  }).join(""))
  const labor=100*(a[reserve].labor_per_service/a[current].labor_per_service-1)
  set("marketText",`Nesta comparação, trocar a regra mensal pela reserva altera a cobertura do primeiro quinto em ${pp(a[reserve].service20-a[current].service20,3)} e o trabalho por cesta em ${signed(labor,3)}% ao longo de 900 dias. O trabalho efetivo passa de ${pct(a[current].effort)} para ${pct(a[reserve].effort)} das horas da base.`)
  const equality=suffix==="_comum"?"Uma fórmula igual pode dar parcelas diferentes porque as ofertas variam.":"A parcela é idêntica entre os quatro arranjos."
  set("marketNote",`${equality} Nos oito cenários e três tetos, o Cibcom com reserva melhora as duas coberturas em 900 dias e reduz o trabalho por cesta sem aumentar a falta nos dias 180 a 239 em ${count["leilao"+suffix]} de 24 comparações com o leilão e ${count["voluntario"+suffix]} de 24 com compra voluntária.`)
}

function checkMarket(){
  const [left,suffix]={
    strong:["reforco","_reforco"],moderate:["protegida","_comum"],equal:["plano35","35"]
  }[$("matched").value]
  const a=data.contest[site]
  const auction="leilao"+suffix, firms="voluntario"+suffix
  const labels={[left]:"Cibcom com reserva",[auction]:"Leilão protegido",[firms]:"Compra voluntária"}
  put("contestRows",Object.entries(labels).map(([key,label])=>{
    const v=a[key]
    return `<tr class="${key===left?"hi":""}"><th scope="row">${label}</th>${cell(v.moved60)}${cell(v.service20_60)}${cell(v.d20_60)}${cell(v.service20)}${cell(v.service)}<td>${fmt(v.labor_per_service,5)}</td></tr>`
  }).join(""))
  set("contestText",`Com esta divisão, o Cibcom cumpre os quatro critérios em ${count["food_"+auction]} de 8 cenários frente ao leilão e em ${count["food_"+firms]} de 8 frente à compra voluntária.`)
  const diff=a[left].service20_60-a[firms].service20_60
  const gap=a[left].d20_60-a[firms].d20_60
  set("contestNote",`Neste cenário, frente à compra voluntária, a diferença nos 60 primeiros dias é de ${pp(diff)} para a cobertura do primeiro quinto. Nos dias 180 a 239, a diferença na falta de alimentos é de ${pp(gap)} Um valor negativo indica que o Cibcom cobriu uma parcela maior do mínimo.`)
}

function update(reset=true){
  site=$("case").value
  capacity=Number($("cap").value)
  start=Number($("start").value)
  series=choose()
  stats=series.stats
  if(reset)activeDay=start
  for(const el of document.querySelectorAll(".context")){
    const special=el.classList.contains("special"), market=el.classList.contains("market")
    const contest=el.classList.contains("contest")
    const cap=(special||contest)?90:capacity
    const when=(market||contest)?0:start
    const suffix=contest?" · prioridade alimentar":market?" · mercados comparados desde a abertura":special?" · teste adicional com teto fixo":""
    el.innerHTML=`<span>${data.cases[site]} · ${cap}% das horas · início no dia ${when}${suffix}</span><a href="#recorte">Alterar recorte ↑</a>`
  }
  plot()
  narrative()
  families()
  stress()
  markets()
  checkMarket()
}

function zoomTo(value){
  zoom=value
  for (const button of document.querySelectorAll("[data-zoom]")){
    button.setAttribute("aria-pressed",String(Number(button.dataset.zoom)===zoom))
  }
  if(zoom===60&&(activeDay>=start+60||activeDay<start))activeDay=start
  plot()
}

function save(){
  const fields=["atual","reserva","protegida","continua","food_atual","food_protegida","fraction","moved","share1"]
  const head="cenario;horas_pct;inicio;dia;cesta_mensal;cesta_reserva;cesta_protegida;cesta_permanente;falta_mensal;falta_protegida;fracao_igual;verba_deslocada;parcela_primeiro_quinto"
  const list=Array.from({length:900},(_,i)=>[site,capacity,start,i,...fields.map(k=>daily(k,i).toFixed(3).replace(".",","))].join(";"))
  const url=URL.createObjectURL(new Blob(["\ufeff",[head,...list].join("\r\n"),"\r\n"],{type:"text/csv;charset=utf-8"}))
  const link=document.createElement("a")
  link.href=url
  link.download=`cibcom-${site}-${capacity}-dia-${start}.csv`
  link.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}

for(const k of ["case","cap","start"]) $(k).addEventListener("change",()=>update())
$("recorte").addEventListener("submit",e=>e.preventDefault())
$("recorte").addEventListener("reset",()=>{
  $("permanent").checked=false
  $("profile").value="alimentos"
  $("policy").value="adaptive"
  $("matched").value="strong"
  setTimeout(()=>{
    zoom=900
    period=60
    update()
    for(const b of document.querySelectorAll("[data-period],[data-zoom]")){
      b.setAttribute("aria-pressed",String(b.dataset.period==="60"||b.dataset.zoom==="900"))
    }
  },0)
})
$("profile").addEventListener("change",stress)
$("policy").addEventListener("change",markets)
$("matched").addEventListener("change",checkMarket)
$("day").addEventListener("input",e=>{activeDay=Number(e.target.value);cursor()})
$("permanent").addEventListener("change",plot)
$("jump").addEventListener("click",()=>{
  activeDay=start+360
  zoomTo(900)
  $("day").focus({preventScroll:true})
})
$("csv").addEventListener("click",save)
for(const b of document.querySelectorAll("[data-zoom]")){
  b.addEventListener("click",()=>zoomTo(Number(b.dataset.zoom)))
}
for(const b of document.querySelectorAll("[data-period]")){
  b.addEventListener("click",()=>{
    period=Number(b.dataset.period)
    for(const other of document.querySelectorAll("[data-period]"))other.setAttribute("aria-pressed",String(b===other))
    families()
  })
}
$("caseRows").addEventListener("click",e=>{
  const target=e.target.closest("[data-case]")
  if(!target)return
  $("case").value=target.dataset.case
  update()
  document.querySelector("#caseRows [aria-pressed=true]").focus({preventScroll:true})
})
function fromPointer(e){
  const {lo,hi,l,r} = layout
  const offset=e.clientX-$("chart").getBoundingClientRect().left
  activeDay=Math.round(lo+(hi-lo)*Math.min(1,Math.max(0,(offset-l)/(r-l))))
  $("day").value=activeDay
  cursor()
}
$("plot").addEventListener("pointerdown",e=>{
  $("plot").setPointerCapture(e.pointerId)
  fromPointer(e)
})
$("plot").addEventListener("pointermove",e=>{if($("plot").hasPointerCapture(e.pointerId))fromPointer(e)})
window.addEventListener("resize",plot)
window.addEventListener("beforeprint",plot)
window.addEventListener("afterprint",plot)
update()
