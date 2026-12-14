"use strict";
const $ = id => document.getElementById(id);
const D = JSON.parse($("dados").textContent);
const fmt = (number,places=2) => {
 const value = Math.abs(number) < .5*10**(-places) ? 0 : number;
 return value.toLocaleString("pt-BR",{minimumFractionDigits:places,maximumFractionDigits:places});
};
const pct = (v,p=2) => fmt(v,p)+"%";
const sign = (v,p=2) => (v>=.5*10**(-p)?"+":"")+fmt(v,p);
const nameOf = r => D.labels[r];
const get = (rule,c="supply_cut",cap=95,block="principal",fee=0) =>
 D.rows.find(r=>r.block===block && r.case===c && r.rule===rule && r.cap===cap && r.fee===fee);
const base = get("atual"), proposed = get("proposta");
const note = (id,txt) => { $(id).textContent=txt; };
function table(id,caption,cols,rows){
 $(id).innerHTML = `<table>${caption?`<caption>${caption}</caption>`:""}<thead><tr>${cols.map(c=>`<th scope="col">${c}</th>`).join("")}</tr></thead><tbody>${rows.map(([title,values,style=""])=>`<tr class="${style}"><th scope="row">${title}</th>${values.map((v,i)=>`<td data-title="${cols[i+1]}">${v}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
}
const delta = (x,p=2) => {
 const value=sign(x,p);
 const tag=Math.abs(x)<.5*10**(-p)?"":x>0?"good":"bad";
 return `<span class="${tag}">${value}</span>`;
};
const options = (id,items,selected) => {
 for(const [k,v] of Object.entries(items))$(id).add(new Option(v,k));
 $(id).value=selected;
};
const at = (code,rule,t)=>{
 const a=D.watch[code][rule][t-150];
 return Object.fromEntries(D.daily.map((k,i)=>[k,a[i]]));
};
const names = {atual:"Mensal",proposta:"Proposta",leilao_reserva:"Leilão",voluntario:"Voluntária",saldo:"Saldo"};
function plot(){
 const code=$("food").value, t=Number($("day").value), lag=code==="01922"?120:30;
 const labels=["proposta","atual"];
 const dayList=Array.from({length:211},(_,i)=>i+150);
 const first=rule=>dayList.find(day=>day>=180&&at(code,rule,day).shortage>1e-5);
 const hi=Math.max(5,Math.ceil(Math.max(...labels.flatMap(k=>dayList.map(i=>at(code,k,i).stock)))));
 const W=Math.max(305,Math.round($("plot").getBoundingClientRect().width)), H=196;
 const X=i=>25+(i-150)*(W-45)/210, Y=q=>H-28-(H-48)*q/hi;
 const ticks=W<400?[150,180,240,300,360]:[150,180,210,240,270,300,330,360];
 const caption=`Na sequência 86201, a primeira falta deste item ocorreu no dia ${first("proposta")} com a proposta e no dia ${first("atual")} com o Cibcom mensal.`;
 let s=`<svg aria-label="${caption}" role="img" viewBox="0 0 ${W} ${H}"><rect x="${X(180)}" y="10" width="${X(240)-X(180)}" height="${H-38}" fill="#ead8ce"/>`;
 for(let i=0;i<=hi;i+=hi>6?2:1) s+=`<path d="M25 ${Y(i)}H${W-20}" stroke="#bac3c9"/><text text-anchor="end" x="16" y="${Y(i)+5}">${i}</text>`;
 for(const i of ticks)s+=`<text text-anchor="middle" x="${X(i)}" y="${H-8}">${i}</text>`;
 s+=`<path d="M${X(t)} 9V${Y(0)+3}" stroke="#162435" stroke-opacity=".8"/>`;
 for(const rule of [...labels].reverse()){
  const style=rule==="proposta"?'stroke="var(--blue)" stroke-width="3"':'stroke="var(--wine)" stroke-width="2" stroke-dasharray="6 4"';
  const d=dayList.map(i=>X(i).toFixed(2)+","+Y(at(code,rule,i).stock).toFixed(2)).join(" ");
  s+=`<polyline points="${d}" fill="none" stroke-linejoin="round" ${style}/><circle cx="${X(t)}" cy="${Y(at(code,rule,t).stock)}" r="4.5" fill="var(--paper)" stroke="${rule==="proposta"?"var(--blue)":"var(--wine)"}" stroke-width="2.5"/>`;
 }
 $("plot").innerHTML=s+"</svg>";
 note("lag","Prazo de "+lag+" dias");
 note("daynum",t);
 table("ledger","",["Regra","Chegou","Básico","Saldo","Reserva"],labels.map(rule=>{
  const row=at(code,rule,t);
  return [names[rule],["received","floor","stock","held"].map(k=>fmt(row[k])),rule==="proposta"?"proposal":""];
 }));
 note("stocknote",caption+` A reserva faz parte do saldo. O mínimo diário é de 0,80 unidade. O primeiro pedido corrigido pela perda sai no dia 210 e chega no dia ${210+lag}.`);
}
const descriptions={
 atual:"O Cibcom mensal usa as vendas recentes para rever a produção. A proposta soma previsão por saldo, realocação acima do piso, reserva na loja e reposição das perdas observadas.",
 saldo:"A previsão por saldo simples desconta estoque e lotes em trânsito. A proposta acrescenta realocação entre produtos, reserva e reposição. Assim medimos o custo de proteger o mínimo.",
 leilao_reserva:"O leilão usa a mesma previsão, a mesma reserva, o mesmo mínimo contratado e o mesmo valor da hora. As firmas disputam os recursos com seus lances e pagam crédito.",
 voluntario:"Três empresas por produto escolhem preços e quantidades pelo lucro esperado. Podem recusar a compra pública. Essa comparação também muda a formação dos preços, a gestão dos estoques e o crédito."
};
const metricNames=[
 ["d20_60","Falta do mínimo · 60 dias"],["service20","Cesta do primeiro quinto · 900 dias"],
 ["service","Cesta dos cinco grupos · 900 dias"],["labor_per_service","Trabalho por cesta · 900 dias"],
 ["service20_60","Cesta do primeiro quinto · 60 dias"],["service_60","Cesta dos cinco grupos · 60 dias"],
 ["effort","Horas usadas · 900 dias"]
];
const test = (row,ref)=>row.d20_60<=ref.d20_60+1e-7 && row.service20>=ref.service20-1e-7 &&
 row.service>ref.service+1e-7 && row.labor_per_service<ref.labor_per_service-1e-7;
function comparison(){
 const c=$("case").value, cap=Number($("cap").value), rival=$("rival").value;
 const a=get("proposta",c,cap), b=get(rival,c,cap);
 const scores=D.scores.filter(r=>r.cap===cap);
 const score=scores.find(r=>r.case===c)[rival];
 const n=scores.filter(r=>r[rival].passed).length, strict=scores.filter(r=>r[rival].strict).length;
 const arr=D.pairs.filter(x=>x[0]===c&&x[1]===cap&&x[2]===rival);
 const detail=m=>arr.find(x=>x[3]===m);
 note("definition",descriptions[rival]);
 $("verdict").innerHTML=`<strong>${n} de 8</strong><div>cenários atendem aos quatro critérios. Comparação com <b>${nameOf(rival)}</b>. Com os limites inferiores dos intervalos, são ${strict} de 8.<br><b>${D.cases[c]}</b> · ${score.passed?"Os quatro critérios foram atendidos":"Algum critério ficou de fora"} na média. ${score.sequences} de 30 pares passam individualmente.</div>`;
 table("table","",["Indicador","Proposta",names[rival],"Ganho","Intervalo de 95%","Pior em"],metricNames.map(([k,label],i)=>{
  const [,,,,g,lo,hi,worse]=detail(k),index=k==="labor_per_service",p=index?5:3;
  const value=x=>index?fmt(x,5):pct(x,2);
  return [label,[value(a[k]),value(b[k]),delta(g,p),fmt(lo,p)+" a "+fmt(hi,p),worse+"/30"],i===4?"band":""];
 }));
 const d=detail("service20_60")[4], labor=detail("labor_per_service")[4],effort=detail("effort")[4];
 const initial= Math.abs(d)<=1e-7?"a cesta do primeiro quinto ficou igual":`a cobertura da cesta do primeiro quinto ${d>0?"subiu":"caiu"} ${fmt(Math.abs(d),3)} p.p.`;
 note("short",`Nos 60 dias iniciais, ${initial.endsWith(".")?initial:initial+"."} Em 900 dias, a proposta usou ${Math.abs(effort)<1e-7?"a mesma quantidade de horas":effort>0?"menos horas no total":"mais horas no total"} e ${Math.abs(labor)<1e-7?"o mesmo trabalho":labor>0?"menos trabalho":"mais trabalho"} por cesta atendida.${d<-1e-7?" A perda inicial pesa contra uma troca automática de regra.":""}`);
 $("short").classList.toggle("warn",d<-1e-7);
 table("allcases","Ganhos contra "+nameOf(rival)+" · "+cap+"% das horas",["Cenário","Menos falta","1º quinto · 60 d","1º quinto · 900 d","Geral · 900 d","Menos trabalho","Passa?"],scores.map(s=>{
  const v=get("proposta",s.case,cap),w=get(rival,s.case,cap);
  return [D.cases[s.case],[delta(w.d20_60-v.d20_60,3),delta(v.service20_60-w.service20_60,3),delta(v.service20-w.service20,3),delta(v.service-w.service,3),delta(w.labor_per_service-v.labor_per_service,5),s[rival].passed?"Sim":"Não"],s.case===c?"hi":""];
 }));
 table("groups","Cesta em 900 dias",["Renda inicial","Proposta",names[rival],"Ganho"],[1,2,3,4,5].map(i=>{
  const k="group"+i;
  return [i+"º quinto",[pct(a[k]),pct(b[k]),delta(a[k]-b[k],3)]];
 }));
 const metrics=[["spoil","Vencimento · 900 d"],["lost","Transporte · 900 d"],["worst_food","Pior alimento · 60 d"],["first_deficit","Dias até faltar¹"],["deficit_days","Dias com falta¹"]];
 table("losses","Perdas e duração",["Indicador","Proposta",names[rival]],metrics.map(([k,l],i)=>[l,[a,b].map(v=>i>2?fmt(v[k],1):pct(v[k],3))]));
 $("losses").insertAdjacentHTML("beforeend",'<p class="note">¹ Nos 60 dias iniciais. Contamos 60 dias até faltar quando o mínimo dura a janela inteira.</p>');
 diagnosis(c,cap);
}
function diagnosis(c,cap){
 const r=D.windows.find(x=>x.case===c&&x.cap===cap);
 const terms={production:"Produção",transit:"Mercadoria em trânsito",stock:"Estoque na loja",loss:"Transporte",waste:"Vencimento",floor:"Parte igual do básico",extra:"Acima da procura",short:"Diferença total"};
 table("terms","Contribuições para a cesta do primeiro quinto",["Componente","Pontos percentuais"],Object.entries(terms).map(([k,v])=>[v,[delta(r[k],3)],k==="short"?"hi":""]));
 note("account",`${D.cases[c]}, ${cap}% das horas. A diferença inicial foi de ${sign(r.short,3)} p.p. Os 11 alimentos contribuíram com ${sign(r.food,3)} e os demais bens com ${sign(r.other,3)}. Nos 60 dias seguintes, a diferença total foi de ${sign(r.after,3)} p.p.`);
 note("recovery",`A partir do dia 180, somamos os ganhos e as perdas diárias. Em ${r.recovered} das 30 sequências o saldo deixou de ficar negativo até o fim da simulação. O prazo mediano foi de ${r.median===null?"mais de 720":fmt(r.median,1)} dias. Em média, o primeiro quinto recebeu menos em ${fmt(r.below,1)} das 661 janelas móveis de 60 dias.`);
}
function timing(){
 const day=Number($("date").value), row=D.timing.find(x=>x.day===day);
 note("datenum",day);
 const rules=["atual","flexivel","loja","proposta","leilao_reserva"];
 $("bars").innerHTML='<p class="note">Falta do mínimo nos 60 dias do corte</p>'+rules.map(k=>
  `<div class="bar ${k==="proposta"?"highlight":""}"><div>${nameOf(k)}<b>${pct(row[k])}</b></div><span style="width:${Math.min(100,100*row[k]/8)}%"></span></div>`).join("");
 const arrived=day===180?240:210;
 note("when",`Para um produto de prazo curto, o primeiro pedido que considera a perda chega no dia ${arrived}. Ele pode afetar ${Math.max(0,day+60-arrived)} dos 60 dias do corte. Para o leite com prazo de 120 dias, chega no dia ${arrived+90}.`);
}
function mechanisms(){
 const labels={flexivel:"Sem as duas medidas",loja:"Só reserva",pedido:"Só reposição",proposta:"As duas medidas"};
 table("pieces","",["Regra","Falta · 60 d","Cesta¹","Trabalho¹"],Object.entries(labels).map(([k,label])=>{
  const x=get(k);
  return [label,[pct(x.d20_60),pct(x.service),fmt(x.labor_per_service,4)],k==="proposta"?"hi":""];
 }));
 $("pieces").insertAdjacentHTML("beforeend",'<p class="note">¹ Cobertura geral e trabalho por cesta em 900 dias.</p>');
 const avg=k=>get(k,"corte",95,"calendario").d20_60;
 note("datesummary",`Na média das 30 datas, a falta caiu de ${pct(avg("atual"))} no Cibcom mensal para ${pct(avg("proposta"))} na proposta. O leilão protegido chegou a ${pct(avg("leilao_reserva"))}. Cada data repetiu os mesmos 30 sorteios, diferentes dos usados no teste principal.`);
 table("products","Corte logístico · 95% das horas",["Alimento","Prazo","Alvo","Reserva na véspera","Falta no mensal","Falta na proposta","Falta no leilão"],Object.entries(D.goods).map(([code,name])=>{
  const item=k=>D.products.find(x=>x.case==="supply_cut"&&x.code===code&&x.rule===k);
  const x=item("proposta");
  return [name,[x.lag+" d",fmt(.8*Math.min(x.lag*.15,x.life-1),1),fmt(x.held),pct(item("atual").d20_60),pct(x.d20_60),pct(item("leilao_reserva").d20_60)]];
 }));
 table("stress","Falta em 60 dias · 95% das horas",["Corte","Mensal","Só reserva","Proposta","Leilão protegido","Cesta do 1º quinto¹"],Object.entries({breve:"Um dia",leve:"Perda de 10%",grave:"Perda de 70%"}).map(([k,label])=>{
  const pick=r=>get(r,k,95,"duracao");
  return [label,[...["atual","loja","proposta","leilao_reserva"].map(r=>pct(pick(r).d20_60)),delta(pick("proposta").service20_60-pick("atual").service20_60,3)]];
 }));
 $("stress").insertAdjacentHTML("beforeend",'<p class="note">¹ Ganho da proposta em pontos percentuais da cesta em 60 dias, contra o Cibcom mensal.</p>');
}
function markets(){
 const caps=[90,95,100];
 const wins=(cap,rule)=>D.scores.filter(x=>x.cap===cap&&x[rule].passed).length;
 table("versus","Cenários em que a proposta atende aos quatro critérios",["Comparação","90% das horas","95% das horas","100% das horas"],D.compare.map(k=>[nameOf(k),caps.map(c=>wins(c,k)+" de 8"),k==="leilao_reserva"?"hi":""]));
 const market=get("leilao_reserva");
 note("takeaway",`No corte com 95% das horas, a falta foi de ${pct(proposed.d20_60)} na proposta e ${pct(market.d20_60)} no leilão protegido. O índice de trabalho por cesta ficou em ${fmt(proposed.labor_per_service,5)} e ${fmt(market.labor_per_service,5)}, respectivamente. A melhora sobre o Cibcom mensal deixa em aberto qual instituição coordena melhor a produção.`);
 const costRows=[[0,0],[1,0],[0,1],[1,1],[5,0],[0,5],[5,5]];
 const cost=(c,k,f)=>get(k,c,95,f?"custos":"principal",f);
 table("fees","Horas adicionais por mil · teto de 95%",["Proposta","Leilão","Menos trabalho¹","Passa nos quatro¹"],costRows.map(([a,b])=>{
  const scenarios=Object.keys(D.cases).map(c=>[cost(c,"proposta",a),cost(c,"leilao_reserva",b)]);
  const count=fn=>scenarios.filter(([x,y])=>fn(x,y)).length+" de 8";
  return [a,[b,count((x,y)=>x.labor_per_service<y.labor_per_service-1e-7),count(test)],a===0&&b===0?"hi":""];
 }));
 note("feesnote","¹ Cada coluna conta os cenários favoráveis à proposta contra o leilão com a mesma proteção. Uma hora por mil reduz o teto físico de 95% para 94,9% antes da produção.");
 const all=["atual","atual_reserva","saldo","saldo_reserva","flexivel","loja","pedido","proposta","plano_75","leilao","leilao_reserva","leilao_75","voluntario"];
 table("rules","Corte logístico com 95% das horas. Cestas e trabalho em 900 dias.",["Regra","Falta · 60 d","1º quinto","Cesta geral","Trabalho por cesta","Vencimento"],all.map(k=>{
  const x=get(k);
  return [nameOf(k),[pct(x.d20_60),pct(x.service20),pct(x.service),fmt(x.labor_per_service,5),pct(x.spoil,3)],k==="proposta"?"hi":""];
 }));
}
function hours(){
 const ref=$("source").value;
 const data=D.hours.filter(x=>x.source===ref).map(x=>[x,get(ref,x.case)]);
 const wins=data.filter(([x,y])=>test(x,y)).length;
 const families=data.filter(([x,y])=>x.service20>y.service20+1e-7).length;
 const short=data.filter(([x,y])=>x.service20_60<y.service20_60-1e-7).length;
 note("hourSummary",`A proposta atende aos quatro critérios em ${wins} de 8 cenários. O primeiro quinto recebe mais da cesta em 900 dias em ${families} deles. Nos 60 dias iniciais, perde em ${short} de 8.`);
 table("hourTable","Horas efetivas de referência · "+nameOf(ref),["Cenário","Referência","Proposta","Menos falta","1º quinto · 60 d","1º quinto · 900 d","Geral · 900 d","Menos trabalho"],data.map(([x,y])=>[D.cases[x.case],[pct(y.effort,2),pct(x.effort,2),delta(y.d20_60-x.d20_60,3),delta(x.service20_60-y.service20_60,3),delta(x.service20-y.service20,3),delta(x.service-y.service,3),delta(y.labor_per_service-x.labor_per_service,5)]]));
}
options("source",Object.fromEntries(D.compare.filter(k=>k!=="saldo").map(k=>[k,nameOf(k)])),"atual");
$("source").addEventListener("change",hours);
hours();
options("case",D.cases,"supply_cut");
options("rival",Object.fromEntries(D.compare.map(k=>[k,nameOf(k)])),"atual");
note("delay",fmt(proposed.first_deficit-base.first_deficit,1)+" dias a mais");
for(const id of ["case","cap","rival"])$(id).addEventListener("change",comparison);
$("food").addEventListener("change",plot);
$("day").addEventListener("input",plot);
$("date").addEventListener("input",timing);
document.querySelectorAll("button[data-start]").forEach(b=>b.addEventListener("click",()=>{$("date").value=b.dataset.start;timing();}));
window.addEventListener("resize",plot);
plot();
comparison();
timing();
mechanisms();
markets();
