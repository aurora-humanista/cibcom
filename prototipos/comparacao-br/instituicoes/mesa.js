"use strict"
const data=JSON.parse(document.getElementById("dados").textContent)
const $=id=>document.getElementById(id)
const put=(id,value)=>{$(id).textContent=value}
const val=id=>$(id).value
const on=(ids,fn)=>{for(const id of ids.split(" "))$(id).addEventListener("change",fn)}
const num=(x,n=2)=>Number(x).toLocaleString("pt-BR",{minimumFractionDigits:n,maximumFractionDigits:n})
const pct=(x,n=2)=>num(x,n)+"%"
const signed=(x,n=2)=>(Math.abs(x)<.5*10**-n?num(0,n):(x>0?"+":"−")+num(Math.abs(x),n))
const range=(a,b)=>signed(a)+" a "+signed(b)+" p.p."
const delta=(a,b)=>signed(a-b)
const mean=(k,block="principal",s="media",level=90)=>data.values[[block,level,s,k].join("/")]
const options=(id,pairs,initial)=>{
 const obj=$(id)
 obj.replaceChildren()
 for(const [key,label] of pairs)obj.add(new Option(label,key))
 if(initial!==undefined)obj.value=initial
}
function table(id,title,columns,rows){
 const region=$(id)
 region.setAttribute("role","region")
 region.setAttribute("aria-label",title)
 const t=document.createElement("table")
 t.setAttribute("aria-label",title)
 const head=t.createTHead().insertRow()
 columns.forEach(c=>{
   const th=document.createElement("th")
   th.scope="col"
   th.textContent=c
   head.appendChild(th)
 })
 const body=t.createTBody()
 for(const row of rows){
   const line=body.insertRow()
   if(row.kind)line.className=row.kind
   for(const [i,item] of row.cells.entries()){
     const cell=document.createElement(i===0?"th":"td")
     if(!i)cell.scope="row"
     if(item instanceof HTMLElement)cell.appendChild(item)
     else cell.textContent=item
     if(row.empty&&i===1){cell.colSpan=columns.length-1;cell.className="empty"}
     line.appendChild(cell)
   }
 }
 region.replaceChildren(t)
 scrollHint(region)
}
function scrollHint(node){
 if(node.scrollWidth>node.clientWidth+1)node.tabIndex=0
 else node.removeAttribute("tabindex")
}
function sub(name,info){
 const s=document.createElement("span")
 const note=document.createElement("small")
 note.textContent=info
 s.append(name,note)
 return s
}
function bars(id,rows){
 const parent=$(id)
 parent.replaceChildren()
 for(const [name,...values] of rows){
   const strip=document.createElement("div")
   strip.className="bar"
   const label=document.createElement("span")
   label.className="name"
   label.textContent=name
   strip.appendChild(label)
   values.forEach((v,i)=>{
     const bg=document.createElement("span")
     bg.className="trackline"
     const ink=document.createElement("i")
     ink.style.width=Math.max(0,Math.min(v,100))+"%"
     if(i)ink.className="other"
     bg.append(ink)
     const b=document.createElement("b")
     b.textContent=pct(v)
     if(i)b.className="second"
     strip.append(bg,b)
   })
   parent.appendChild(strip)
 }
}
const codes=["cibcom","leilao","firmas","precos_piso","precos","hibrido"]
const rivals=codes.slice(1).concat(["base_l","base_f","base_h"])
const labels={...data.names,firmas:"Venda voluntária",precos:"Só preços · voluntário",precos_piso:"Só preços · protegido",hibrido:"Mercado em rede"}
options("area",Object.entries(data.cases),"media")
options("against",rivals.map(k=>[k,labels[k]]),"leilao")
function comparison(){
 const k=val("against"),fixed=k.startsWith("base_")
 const ref=fixed?"base_c":"cibcom",level=parseInt(val("cap")),s=val("area")
 const sample=key=>mean(key,"principal",s,level)
 const a=sample(ref),b=sample(k)
 const pair=data.pairs[[level,s,ref+"-"+k,"service"].join("/")]
 const names=[labels[ref],labels[k]]
 $("key").replaceChildren(...names.map(n=>{const z=document.createElement("span");z.textContent=n;return z}))
 const items=[["Cesta geral","service"],["Primeiro quinto","service20"],["Quinto superior","group5"],["Horas usadas","effort"]]
 bars("mainBars",items.map(([title,metric])=>[title,a[metric],b[metric]]))
 put("definition","Escala de 0 a 100%. As horas usadas incluem gestão, produção, pesquisa, qualificação e investimentos. A procura por bens em falta é contabilizada em separado.")
 put("difference",signed(pair.difference)+" p.p.")
 $("difference").classList.toggle("minus",pair.difference<0)
 put("read","Cibcom menos "+labels[k].toLocaleLowerCase("pt-BR")+". No primeiro quinto, a diferença é de "+delta(a.service20,b.service20)+" p.p. A capacidade final é de "+num(a.capacity,3)+" e "+num(b.capacity,3)+" cesta por dia, respectivamente.")
 put("interval","Intervalo de 95% para a diferença de cobertura geral de "+range(pair.low,pair.high)+"."+
    ("joint_low" in pair?" Faixa simultânea para o conjunto de 120 comparações principais de "+range(pair.joint_low,pair.joint_high)+".":""))
 if(fixed){
   put("guarantee","O limite de gasto foi anunciado por grupo no início. O garantidor do mercado termina com saldo de "+signed(b.treasury_days)+" dias de dotação monetária de referência."+(b.treasury_days<-.001?" Esse controle requer financiamento.":""))
 }else{
   put("guarantee","Do dia 180 ao 239, a falta dos mínimos no primeiro quinto é de "+pct(a.d20_60)+" no Cibcom e de "+pct(b.d20_60)+" no arranjo selecionado. A cobertura da cesta considera os 900 dias.")
 }
 table("scoreboard","Comparação dos arranjos",["Arranjo","Cesta geral","Primeiro quinto","58 bens · p.p.","Falta dos mínimos ↓","Horas usadas","Trabalho por cesta ↓"],
 (fixed?["base_c","base_l","base_f","base_h"]:codes).map(key=>{
    const r=sample(key)
    return {kind:key===ref?"selected":key===k?"rival":"",cells:[labels[key],pct(r.service),pct(r.service20),num(r.nonfood20),pct(r.d20_60),pct(r.effort),num(r.full_cost,3)]}
 }))
}
on("area against cap",comparison)
comparison()

const clockMethods=["cibcom","hibrido","leilao","firmas","precos_piso","precos"]
function drawClock(){
 const rows=clockMethods.map(k=>{
   const r=data.timeline[k]
   const span=document.createElement("span")
   span.className="linebox"
   span.setAttribute("aria-hidden","true")
   for(const [start,end,name] of [[r.shock,r.message,"wait"],[r.message,r.changed,"act"],[r.changed,r.arrival,"make"]]){
     if(end<=start)continue
     const s=document.createElement("i")
     s.className=name
     s.style.left=(100*(start-180)/50)+"%"
     s.style.width=(100*(end-start)/50)+"%"
     span.append(s)
   }
   return {cells:[labels[k],r.message,r.review,r.changed,r.arrival,span]}
 })
 table("clock","Cronologia da primeira reação",["Arranjo","Aviso","Revisão","Mudou o pedido","Entrega prevista","Dias 180 a 230"],rows)
 $("clock").querySelector("thead th:last-child").className="lines"
}
drawClock()
options("timer",clockMethods.map(k=>[k,labels[k]]))
function pulse(){
 const r=data.diary[val("timer")][Number(val("day"))-165]
 put("stamp",r.day)
 table("pulse","Diferenças em relação à trajetória sem choque",["Fechamento do dia "+r.day,"Valor"],[
  {cells:["Último dia informado",r.known]},
  {cells:["Variação das encomendas",signed(r.issued_change)]},
  {cells:["Mudança do volume previsto para hoje",signed(r.due_change)]},
  {cells:["Variação da chegada efetiva",signed(r.received_change)]},
  {cells:["Falta dos mínimos",pct(r.floor_gap)]}])
}
on("timer day",pulse)
$("day").addEventListener("input",pulse)
pulse()
options("phase",Array.from({length:10},(_,i)=>[180+i,180+i]),181)
function calendar(){
 const t=Number(val("phase"))
 const channels=[["Rede do dia",0],["Registros locais",5],["Só preços",15]]
 table("calendar","Primeira revisão possível",["Canal","Aviso","Revisão","Espera","Entrega mais cedo"],channels.map(([name,d])=>{
   const eligible=Math.ceil((t+d)/10)*10
   return {cells:[name,t+d,eligible,num(eligible-t,0)+" dias",eligible+30]}
 }))
}
on("phase",calendar)
calendar()
const delays=[["c","Cibcom · rede do dia"],["c_rede5","Cibcom · rede após 5 dias"],["c_rede15","Cibcom · rede após 15 dias"],["c_preco","Cibcom · só preços após 15 dias"],["m010","Protegido · registro local do dia"],["m000","Protegido · registro local após 5 dias"],["l_preco15","Protegido · só preços após 15 dias"]]
table("delays","Efeito do atraso na interrupção logística",["Sinal usado na previsão","Falta dos mínimos em 60 dias ↓","Cesta do primeiro quinto em 60 dias","Cesta geral em 900 dias"],delays.map(([key,name])=>{
 const r=mean(key,"mecanismos","supply_cut")
 return {cells:[name,pct(r.d20_60),pct(r.shock20),pct(r.service)]}
}))
put("delayNote","Os 60 dias começam na interrupção. No plano, a perda observada pode aumentar a encomenda necessária para cobrir o mínimo. Para a firma, a perda também reduz a receita prevista de uma venda adicional. A rapidez do aviso pode ter efeitos diferentes.")
options("mscene",[["media","Média dos quatro ambientes"],...data.focus.map(k=>[k,data.cases[k]])])
function mechanism(){
 const s=val("mscene")
 const k="m"+["net","now","open"].map(id=>Number($(id).checked)).join("")
 const a=mean("m000","mecanismos",s),b=mean(k,"mecanismos",s)
 const items=[["Cesta geral","service"],["Primeiro quinto","service20"],["Falta dos mínimos ↓","d20_60"],
 ["Bens do grupo de 1%","physical_passive"],["Uso em 180 dias","diffusion180"],["Trabalho poupado","tech"]]
 table("combo","A combinação escolhida e a situação inicial",["Indicador","Inicial","Escolha","Δ p.p."],items.map(([name,m])=>({cells:[name,pct(a[m]),pct(b[m]),delta(b[m],a[m])]})))
 const factors=[["rede","Consolidar os registros"],["imediato","Eliminar a espera de cinco dias"],["aberto","Abrir as técnicas"]]
 table("effects","Efeito médio de cada mudança",["Mudança","Cesta geral","Faixa de 95%","Primeiro quinto","Falta dos mínimos ↓","Trabalho poupado"],factors.map(([key,name])=>{
    const r=m=>data.effects[[s,key,m].join("/")]
    return {cells:[name,signed(r("service").difference,3),signed(r("service").low,3)+" a "+signed(r("service").high,3),...["service20","d20_60","tech"].map(metric=>signed(r(metric).difference,3))]}
 }))
}
on("mscene net now open",mechanism)
mechanism()

const hypotheses={
 base:["Concentração inicial de 60%","O grupo sem salário recebe 60% da renda de propriedade antes dos descontos e da redistribuição. A participação permanece fixa."],
 zero:["Sem participação inicial","As famílias que participam do trabalho ficam com todas as participações privadas."],
 um:["1% das participações","A conta sem salário começa com 1% das participações. O restante segue a distribuição concentrada entre os cinco grupos ativos."],
 quarto:["25% das participações","O quarto das participações destinado à conta sem salário permanece fixo durante o teste."],
 total:["100% das participações","Toda a renda de propriedade privada vai para a conta sem salário antes de impostos e redistribuição."],
 sem_poupanca:["Sem poupança desejada sobre a renda corrente","O grupo mantém 60% das participações e tenta consumir toda a renda recebida, com correção pelo saldo de caixa."],
 poupa:["Poupança desejada de 75%","O grupo mantém 60% das participações e tenta reter 75% da renda corrente, com correção pelo saldo de caixa."],
 retem:["Firmas retêm mais caixa","Em cada dia, 5% do caixa que excede o saldo inicial viram dividendos. A fração de partida é de 40%."],
 distribui:["Todo o excedente de caixa vira dividendo","Cada firma paga aos proprietários todo o caixa acima do saldo inicial, depois das despesas do dia."],
 compra:["Negociação de participações · início em 60%","Todos os grupos podem vender para recompor a reserva de dinheiro. Quem tem excedente pode aplicar até 80% dele na compra."],
 compra_quarto:["Negociação de participações · início em 25%","Todos os grupos podem vender ou comprar. O grupo sem salário parte com um quarto das participações."],
 compra_um:["Negociação de participações · início em 1%","Todos os grupos podem vender ou comprar. O grupo sem salário parte com 1% das participações."],
 sem_parcela:["Sem a parcela igual da renda adicional","O mínimo permanece. O restante segue a renda depois dos descontos, sem parcela igual por pessoa."],
 renda_alta:["Concentração e remuneração altas · teste extremo","Um único grupo detém todas as participações. A remuneração básica do trabalho cai para 0,45, o aluguel sobe para 0,30 e 80% do excedente de caixa viram dividendos. A parcela igual é zero."],
 igual:["Toda a renda disponível repartida por pessoa","A propriedade começa concentrada, mas toda a renda disponível depois do piso e da gestão é repartida por pessoa."]
}
options("own",Object.entries(hypotheses).map(([k,v])=>[k,v[0]]))
function owner(){
 const option=val("own")
 const r=mean(val("market")+"_"+option,"propriedade")
 put("hypothesis",hypotheses[option][1])
 const parts=[["Renda bruta","gross_passive"],["Renda disponível","net_passive"],["Gasto privado","spending_passive"],["Bens retirados","physical_passive"],["Depósitos finais","cash_passive"]]
 bars("shares",parts.map(([name,key])=>[name,r[key]]))
 table("wealth","Posição patrimonial do grupo sem salário",["Parcela","Início","Fim"],[
   {cells:["Participações privadas",pct(r.equity_begin),pct(r.equity_end)]},
   {cells:["Patrimônio parcial",pct(r.wealth_begin),pct(r.partial_wealth)]}])
 const story=r.wealth_begin>50 ?(r.partial_wealth>50?"O grupo já detinha a maioria do patrimônio parcial na partida.":"O grupo tinha a maioria do patrimônio parcial na partida e terminou abaixo de 50%."):(r.partial_wealth>50?"A parcela média passou de metade do patrimônio parcial durante o teste.":"A parcela média ficou abaixo de metade do patrimônio parcial no início e no fim.")
 put("wealthNote",story+" A variação média foi de "+delta(r.partial_wealth,r.wealth_begin)+" p.p. O saldo real do patrimônio do grupo mudou em "+signed(r.wealth_growth)+" dias de cesta de referência.")
 put("assets","Aluguéis, juros e dividendos somaram "+pct(r.property_share)+" da renda monetária bruta. Do volume total de bens retirados, ponderado pelo trabalho de referência, o grupo sem salário ficou com "+pct(r.physical_passive)+" e os grupos ativos com "+pct(100-r.physical_passive)+". Em relação à produção iniciada no período, as retiradas do grupo sem salário equivaleram a "+pct(r.gross_output_passive)+". Estoque, perdas e encomendas em trânsito explicam por que os denominadores diferem.")
}
on("market own",owner)
owner()

const majority=data.majority
put("majority","Nas "+num(majority.physical_passive.n,0)+" trajetórias do teste de propriedade, o grupo sem salário retirou mais de metade dos bens em "+majority.physical_passive.over+" casos. Sua maior parcela foi de "+pct(majority.physical_passive.peak)+". Em "+majority.cash_passive.over+" casos, ele terminou com mais de metade dos depósitos. Sobre o patrimônio parcial, começou com até metade e terminou com mais de metade em "+majority.partial_wealth.crossed+" casos.")
options("assetMarket",["leilao","firmas","precos_piso","precos","hibrido"].map(k=>[k,labels[k]]))
function assetSeries(){
 const series=data.series[val("assetMarket")], i=Number(val("month"))-1
 const svg=$("curve")
 svg.replaceChildren()
 const add=(tag,attrs,value)=>{
    const obj=document.createElementNS("http://www.w3.org/2000/svg",tag)
    for(const [k,v] of Object.entries(attrs))obj.setAttribute(k,v)
    if(value!==undefined)obj.textContent=value
    svg.append(obj)
 }
 const x=j=>60+555*j/29,y=v=>234-2.15*v
 const keys=[["stock","Patrimônio parcial","#104984",""],["deposit","Depósitos","#963e1d","9 4"],["goods","Bens retirados","#14625e","3 3"]]
 for(const v of [0,25,50,75,100]){
    add("line",{x1:x(0),y1:y(v),x2:x(29),y2:y(v),stroke:v===50?"#718083":"#c4cbc9"})
    add("text",{x:52,y:y(v)+6,"text-anchor":"end"},pct(v,0))
 }
 for(const n of [1,6,12,18,24,30])add("text",{x:x(n-1),y:261,"text-anchor":"middle"},n)
 add("line",{x1:x(i),x2:x(i),y1:y(100),y2:y(0),stroke:"#172834","stroke-width":1.4})
 put("monthTag",i+1)
 const labels=$("balances")
 labels.replaceChildren()
 for(const [key,name,color,style] of keys){
    const valid=series.map((row,j)=>[j,row[key]]).filter(([j,v])=>v!=null)
    const attrs={points:valid.map(([j,v])=>x(j)+","+y(v)).join(" "),stroke:color,"stroke-width":3.6,fill:"none"}
    if(style)attrs["stroke-dasharray"]=style
    add("polyline",attrs)
    const value=series[i][key]
    if(value!==null)add("circle",{cx:x(i),cy:y(value),r:6,fill:color,stroke:"#f8f7ef","stroke-width":2})
    const item=document.createElement("div")
    item.style.color=color
    const a=document.createElement("span"),b=document.createElement("b")
    a.textContent=name
    b.textContent=value==null?"Sem saldo":pct(value)
    item.append(a,b)
    labels.append(item)
 }
}
on("assetMarket month",assetSeries)
$("month").addEventListener("input",assetSeries)
assetSeries()

const techRows=[["m001","Leilão · acesso aberto"],["l_livre_hoje","Leilão · licença imediata"],["m000","Leilão · licença após 180 dias"],["l_segredo","Leilão · segredo e imitação"],["c","Cibcom · acesso aberto"],["c_licenca","Cibcom · licença após 180 dias"],["c_segredo","Cibcom · segredo e imitação"]]
table("access","Difusão da técnica entre as três linhas",["Regra","Uso em 180 dias","Uso em 360 dias","Dias até o uso¹","Trabalho poupado","Qualificação"],techRows.map(([key,title])=>{
 const v=mean(key,"mecanismos")
 return {cells:[title,pct(v.diffusion180),pct(v.diffusion360),num(v.days_to_use,1),pct(v.tech),pct(v.training,3)]}
}))
options("lab",[["fixa","Mesmos ensaios, com recursos reservados"],["decide","Decisão por retorno · custo de 1,5 dia"],["medio","Decisão por retorno · custo de 2,5 dias"],["alto","Decisão por retorno · custo de 3,5 dias"],["veloz","Mesmos ensaios e preços com ajuste mais rápido"]])
const institutions={c:"Cibcom",l:"Mercado protegido",h:"Mercado em rede",p:"Só preços · protegido",f:"Venda voluntária"}
function research(){
 table("long","Decisões de pesquisa em dez anos de 360 dias",["Arranjo","Ensaios","Descobertas","Adoções","Trabalho poupado","Capacidade final","Cesta geral"],Object.entries(institutions).map(([id,name])=>{
    const v=mean(id+"_"+val("lab"),"longo")
    return {cells:[name,num(v.attempts,1),num(v.discoveries,1),num(v.adoptions,1),pct(v.tech),num(v.capacity,3),pct(v.service)]}
 }))
}
on("lab",research)
research()
options("goal",[80,82,84,86,88,90].map(x=>[x,x+"%"]),86)
options("deficit",[1,3,5].map(x=>[x,x+"%"]),3)
options("future",[[0,"Sem mínimo"],[1.05,"1,05 cesta por dia"],[1.15,"1,15 cesta por dia"]],1.05)
function hours(){
 table("front","Opções que cumprem todas as metas",["Arranjo","Teto","Esforço com busca","Cesta geral","Primeiro quinto","Falta dos mínimos","Capacidade final"],codes.map(k=>{
  const v=data.limits[[val("goal"),val("deficit"),val("future"),k].join("/")]
  if(!v.limit)return {cells:[labels[k],"Fora da grade"],empty:true}
  return {cells:[labels[k],pct(v.limit,0),pct(v.hours_search),pct(v.service),pct(v.service20),pct(v.d20_60),num(v.capacity,3)]}
 }))
}
on("goal deficit future",hours)
hours()
table("equalHours","Cesta a igual esforço estimado",["Comparação","Esforço comum","Menor Δ cesta","Maior Δ cesta"],codes.slice(1).map(key=>{
 const series=data.matches["cibcom-"+key]
 if(!series?.length)return {cells:[labels[key],"Sem sobreposição"],empty:true}
 const gaps=series.map(v=>v.gap_service)
 return {cells:[labels[key],pct(series[0].hours,0)+" a "+pct(series.at(-1).hours,0),signed(Math.min(...gaps))+" p.p.",signed(Math.max(...gaps))+" p.p."]}
}))
const stressOptions={
 custos:[
 ["base","Regras de referência"],["barato","Gestão usa 0,2% do trabalho"],["caro","Gestão usa 2,5% do trabalho"],["alto","Gestão usa 5% do trabalho"],
 ["subregistro","Pouco registro e subestimação"],["exagero","Pedidos superestimados em 20%"],["sem_pesquisa","Sem pesquisa de técnicas"],["suave","Ajuste de quantidade lento"],["reativo","Ajuste de quantidade rápido"],["intermedio","Preço com ajuste de 0,003"],["rapido","Preço com ajuste de 0,012"],["muito_rapido","Preço com ajuste de 0,028"],["fila","Política de fila e custo de gestão de 1,2%"]],
 direitos:[["comum","Mesma composição de preferências"],["pof","Quatro grupos de alimentos da POF"],["alimentos","Maior peso dos alimentos na base"],["fixa","Verba comum com parcela igual de 35%"],["trinta","Verba comum e retirada gradual dos 35%"],["quinze","Verba comum e retirada gradual dos 15%"],["zero","Verba comum sem parcela igual"],["igual","Verba comum repartida por pessoa"],["igual_renda","Toda a renda própria repartida por pessoa"]],
 calendario:[["1","Revisar todos os dias"],["10","Revisar a cada 10 dias"],["30","Revisar a cada 30 dias"]]
}
options("stress",Object.entries(stressOptions).flatMap(([block,items])=>items.map(([k,title])=>[block+"/"+k,title])))
function sensitivity(){
 const [block,k]=val("stress").split("/")
 const last=block==="direitos"
 const suffix=last?"Saldo do garantidor":"Capacidade final"
 const opts=Object.entries(institutions).filter(([p])=>p!=="p"||block==="calendario")
 table("robust","Efeitos das hipóteses alternativas",["Arranjo","Cesta geral","Primeiro quinto","Falta dos mínimos","Trabalho por cesta",suffix],opts.map(([p,name])=>{
    const v=mean(p+"_"+k,block)
    return {cells:[name,pct(v.service),pct(v.service20),pct(v.d20_60),num(v.full_cost,3),last?signed(v.treasury_days)+" dias":num(v.capacity,3)]}
 }))
 let note=block==="calendario"?"450 dias, oito sequências. A revisão diária não reduz o tempo de fabricação.":last?"900 dias, doze sequências. Saldo em dias de dotação nominal. Valores negativos exigem financiamento.":"900 dias, dez sequências. O custo de gestão sai da dotação de horas."
 if(block==="custos"&&k==="fila")note+=" Apenas as redes têm o registro das faltas do primeiro quinto. A reserva pode diminuir com a fila. O Cibcom também pode rever prioridades de produção."
 put("stressNote","Teto de 90% das horas sob interrupção logística e choques combinados. "+note)
}
on("stress",sensitivity)
sensitivity()
table("tune","Teste independente das políticas escolhidas",["Arranjo e parâmetros","Cesta inicial¹","Cesta após ajuste","Mudança · p.p.","Faixa de 95%","Primeiro quinto","Falta dos mínimos","Capacidade final"],Object.entries(data.chosen).map(([k,v])=>{
 const a=v.ajuste
 const desc=pct(v.public_rate*100,0)+" por pessoa · ganho "+num(v.learning)+" · preço "+num(v.speed,3)
 const name=sub(labels[k],desc+(v.ok?"":" · fora dos limites no treino"))
 return {cells:[name,pct(v.partida.service),pct(a.service),signed(v.gain.difference),range(v.gain.low,v.gain.high),pct(a.service20),pct(a.d20_60),num(a.capacity,3)]}
}))
const challengeRows=Object.entries(data.challenge).filter(([key])=>key!=="media")
const won=challengeRows.filter(([,v])=>v.service.difference>0).length
const lost=challengeRows.filter(([,v])=>v.service.difference<0).length
put("split","Depois do ajuste, o Cibcom cobre mais da cesta em "+won+" ambientes. O mercado protegido cobre mais em "+lost+". A diferença média é de "+signed(data.challenge.media.service.difference)+" p.p.")
table("tuneCases","Diferença entre as duas regras ajustadas por ambiente",["Ambiente","Cesta geral","Faixa de 95%","Primeiro quinto","Falta dos mínimos ↓","Capacidade final"],[...challengeRows,["media",data.challenge.media]].map(([name,r])=>({
 kind:name==="media"?"selected":"",
 cells:[data.cases[name],signed(r.service.difference),range(r.service.low,r.service.high),signed(r.service20.difference),signed(r.d20_60.difference),signed(r.capacity.difference,3)]
})))
function capital(){
 const code=val("period")+"/"
 const take=(k,mode=val("renew"))=>data.renewal[code+k+"-"+mode]
 table("capital","Efeito da manutenção e do investimento",["Arranjo","Cesta geral","Mudança · p.p.","Primeiro quinto","Falta dos mínimos ↓","Investimento","Capacidade final","Trabalho por cesta"],["cibcom","leilao","firmas"].map(k=>{
    const a=take(k),b=take(k,"livre")
    return {cells:[labels[k],pct(a.service),delta(a.service,b.service),pct(a.service20),pct(a.d20_60),pct(a.projects,3),num(a.capacity,3),num(a.full_cost,3)]}
 }))
 const a=take("cibcom"),b=take("leilao")
 table("basketParts","Composição da cesta no primeiro quinto",["Arranjo","Alimentos · p.p.","Demais bens · p.p.","Cesta do grupo","Falta no período ↓","Piores 60 dias"],["cibcom","leilao","firmas"].map(k=>{
    const v=take(k)
    return {cells:[labels[k],num(v.food20),num(v.nonfood20),pct(v.service20),pct(v.d20_full),pct(v.worst60)]}
 }))
 const ci=data.bands[code+"leilao-"+val("renew")]
 put("capitalResult","Cibcom menos mercado protegido. A diferença de cobertura é de "+delta(a.service,b.service)+" p.p. no período inteiro e de "+delta(a.end_service,b.end_service)+" p.p. nos últimos 180 dias."+
     " O intervalo pontual de 95% para a média do período vai de "+range(ci.low,ci.high)+"."+
     (ci.low<=0&&ci.high>=0?" Inclui zero. Os dados não permitem concluir qual arranjo cobre mais da cesta nesse cenário.":""))
}
on("renew period",capital)
capital()
function resize(){document.querySelectorAll(".scroller").forEach(scrollHint)}
window.addEventListener("resize",resize)
document.querySelectorAll("details").forEach(item=>item.addEventListener("toggle",resize))
resize()
