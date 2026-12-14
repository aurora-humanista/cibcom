"use strict";
const el=id=>document.getElementById(id);
const model=JSON.parse(el("model").textContent);
const digits=(x,d=2)=>x.toLocaleString("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d});
const hours=x=>digits(x)+" h";
const pct=x=>digits(x*100,1)+"%";
const action={
  wait:"Manter",start:"Preparar o leito",protect:"Conservar a base",line:"Concluir a linha",
  remove:"Desmontar",spur:"Fazer o ramal","wait+dryer":"Construir o secador"
};
function name(key){
  if(action[key])return action[key];
  return action[key.split("+")[0]]+" e fazer o secador";
}
function rows(id,items,chosen=-1){
  el(id).tBodies[0].innerHTML=items.map((line,i)=>
    '<tr'+(chosen===i?' class="active"':'')+'><th scope="row">'+line[0]+'</th>'+
    line.slice(1).map(v=>"<td>"+v+"</td>").join("")+"</tr>").join("");
}
function metric(id,x,positive){
  el(id).textContent=hours(x);
  el(id).className=Math.abs(x)<.0001?"":(x>0)===positive?"good":"bad";
}
function draw(path){
  const width=Math.max(245,el("chart").clientWidth);
  const narrow=width<460, height=narrow?232:266;
  const x0=narrow?30:40, padding=4, bottom=height-29;
  const years=path.years;
  const dx=(width-x0-padding)/years.length, bw=dx*.54;
  const high=Math.max(...years.map(r=>Math.max(r[3]+r[4],r[1]*3+30)));
  const step=high<=300?75:100;
  const top=Math.ceil(high/step)*step;
  const y=v=>bottom-(bottom-24)*v/top;
  const out=['<svg aria-hidden="true" viewBox="0 0 '+width+' '+height+'" font-size="'+(narrow?11:13)+'">'];
  const labels=[];
  const base=[];
  for(let n=0;n<=top;n+=step){
    out.push(`<line x1="${x0}" y1="${y(n)}" x2="${width}" y2="${y(n)}" stroke="#d4dfed"/><text text-anchor="end" x="${x0-6}" y="${y(n)+4}">${n}</text>`);
  }
  years.forEach(([move,loads,train,work,use],k)=>{
    const x=x0+dx*k, mid=x+dx/2, start=mid-bw/2;
    const ref=3*loads+30;
    base.push((k===0?"M":"L")+x+" "+y(ref)+"H"+(x+dx));
    out.push(`<rect fill="#2054bc" x="${start}" y="${y(use)}" width="${bw}" height="${bottom-y(use)}"/>`);
    if(work)out.push(`<rect fill="#168579" x="${start}" y="${y(use+work)}" width="${bw}" height="${y(use)-y(use+work)}"/>`);
    let ly=y(use+work)-7;
    if(Math.abs(ly-y(ref))<12)ly=y(ref)-8;
    labels.push(`<text class="num" text-anchor="middle" x="${mid}" y="${ly}">${use+work}</text><text text-anchor="middle" x="${mid}" y="${bottom+21}">${narrow?"A":"Ano "}${k+1}</text>`);
  });
  out.push('<path d="'+base.join("")+'" fill="none" stroke="white" stroke-width="4"/>');
  out.push('<path d="'+base.join("")+'" fill="none" stroke="#8d4054" stroke-width="2.2" stroke-dasharray="6 4"/>');
  el("chart").innerHTML=out.concat(labels,"</svg>").join("");
  el("chart").setAttribute("aria-label",years.map((r,i)=>`Ano ${i+1}, ${r[3]+r[4]} horas, sem investir ${3*r[1]+30}.`).join(" "));
}

let selected;
function railway(resetMove=true){
  const initial=Number(el("prior").value);
  const low=el("low").value;
  const group=model.cases[[low,initial,Number(el("spur").checked)].join("-")];
  const signal=group.signals[Number(el("survey").value)];
  const blind=el("actual").value==="hidden";
  const h=blind?0:Number(el("actual").value);
  const menu=signal.menu;
  if(resetMove){
    el("action").replaceChildren(...menu.map((v,i)=>new Option(name(v.move),String(i))));
    el("action").value="0";
  }
  const idx=Number(el("action").value);
  const choice=menu[idx], rec=menu[0];
  const path=blind?{years:choice.paths[0].years.slice(0,2)}:choice.paths[h];
  selected=path;
  el("priorValue").textContent=initial+"%";
  el("recommend").textContent=name(rec.move);
  el("posterior").textContent=`Com a sondagem, a chance de carga alta passa de ${initial}% para ${pct(signal.prob)}.`;
  metric("gap",choice.gap,false);
  if(blind){el("saving").textContent="Em aberto";el("saving").className="";}
  else metric("saving",path.net,true);
  const line=menu.find(x=>x.move==="line");
  let lesson="A recomendação usa apenas o que se sabia no ano 2. Escolha outra ação para comparar.";
  if(blind){
    lesson="A sondagem já é conhecida. Escolha uma ação e mude a carga real para alta ou baixa para ver o desfecho.";
  }else if(idx!==0){
    const compare=path.net-rec.paths[h].net;
    lesson=Math.abs(compare)<.005?"As duas ações empataram neste desfecho.":`Com a carga que veio depois, essa decisão exigiu ${hours(Math.abs(compare))} ${compare<0?"a mais":"a menos"} que a recomendação.`;
  }else if(line&&rec!==line){
    lesson=`Concluir a linha naquele ano custaria mais ${hours(line.gap)} em expectativa. Experimente essa decisão.`;
  }else if(path.net<0){
    lesson="Mesmo a melhor opção na época pode exigir mais horas do que manter tudo como estava.";
  }
  el("lesson").textContent=lesson;
  const later=path.years.slice(2).map(([k],i)=>k==="wait"?null:`ano ${i+3} — ${name(k).toLowerCase()}`).filter(Boolean);
  el("timeline").textContent="Ano 1 — "+(group.initial==="wait"?"aguardar":name(group.initial).toLowerCase())+
    ". Ano 2 — "+name(choice.move).toLowerCase()+". "+(later.length?later.join(". ").replace(/^a/,"A").replaceAll(". ano",". Ano")+". ":"")+
    (blind?"A carga dos anos seguintes ainda é desconhecida.":"A partir do ano 3, "+path.years[2][1]+" lotes de carga por ano.");
  rows("first",group.choices.map(x=>[name(x.move),hours(x.cost)]),0);
  rows("second",menu.map(x=>[name(x.move),hours(x.cost)]),idx);
  rows("years",path.years.map((r,k)=>[k+1,name(r[0]),r[1]-r[2],r[2],r[4],r[3],r[5],r[6]]),1);
  const optimum=group.choices[0].cost;
  el("references").textContent=`Antes da sondagem, manter a estrada e o secador antigo custaria em média ${hours(group.baseline)}. Sem ferrovia, mas com liberdade de trocar o secador, o melhor plano custa ${hours(group.no_rail)}. Incluir a opção ferroviária economiza mais ${hours(group.no_rail-optimum)}.`;
  el("balance").textContent=blind?`Antes da sondagem, o plano previa uma economia média de ${hours(group.planned)}. O saldo depende das entregas futuras.`:`Economia prevista de ${hours(group.planned)}, menos ${hours(choice.gap)} pela escolha, ${path.news<0?"menos":"mais"} ${hours(Math.abs(path.news))} pelas novas informações. Saldo de ${hours(path.net)}.`;
  draw(path);
}
function packs(){
  const n=el("crews").value, v=model.packages[n], pretty=s=>s?s.split("").join(" + "):"Nenhuma";
  el("teams").textContent=n;
  el("portfolio").innerHTML=[["Começar por A se couber",v.first],["Melhor conjunto",v.best]].map(([title,item])=>
   `<div class="bar-label"><span>${title} · ${pretty(item.names)}</span><strong>${item.net} h</strong></div><div class="rail"><i style="width:${100*item.net/230}%"></i></div>`).join("");
  el("missed").textContent=v.loss?`A fila deixa de poupar ${v.loss} horas. O melhor conjunto usa ${v.best.used[0]} das ${n} equipes.`:"A fila e a melhor combinação empatam com esse limite.";
  rows("packs",v.options.map(x=>[pretty(x.names),x.used[0],x.net+" h"]),0);
}
function pilot(){
  const p=el("chance").value/100;
  el("chanceValue").textContent=el("chance").value+"%";
  rows("pilot",model.pilot.map(x=>[x.low+" ou 100 lotes",hours(x.option),hours(p*x.option-x.cost)]));
  const x=model.pilot[1];
  el("pilotText").textContent=`Com 20 ou 100 lotes, o ganho esperado cobre as ${x.cost} horas do teste quando a chance de sucesso chega a ${pct(x.cost/x.option)}. Com 8 ou 100, o plano encontra uma opção tão boa sem o ramal.`;
}

function incentives(){
  const benefit=Number(el("stake").value);
  el("stakeValue").textContent=digits(benefit);
  // Each rule has at most two relevant reports: the announced belief
  // (wait) or the least distortion that obtains approval (if possible).
  const responses=model.thresholds.map(v=>v.starts&&benefit>v.penalty?v:{
    rule:v.rule,report:v.belief,forecast:v.belief,penalty:0,excess:0,starts:false
  });
  rows("motive",responses.map(v=>[model.rules[v.rule],pct(v.report),pct(v.forecast),digits(v.penalty),hours(v.excess)]));
  const n=responses.filter(v=>v.starts).length;
  el("stakeNote").textContent=[
    "A vantagem não cobre a perda de nota. Mesmo se decidir sozinho, o autor prefere declarar 40%.",
    "Se decidir sozinho, o autor prefere exagerar. Com pesos iguais, ainda compensa declarar 40%.",
    "Mesmo na média dos três, compensa exagerar. Quando só os outros dois decidem, o autor já não ganha com o exagero."
  ][n];
}
function retention(){
  const index=Number(el("delay").value), r=model.delays[index];
  el("delayValue").textContent=index;
  const year=t=>t?"Ano "+t:"—";
  rows("holds",model.delays.map(v=>[v.delay,year(v.available),year(v.dryer_start),hours(v.loss)]),index);
  const release=r.available?(r.available>6?"O aço volta depois do horizonte de seis anos.":"Quatro lotes de aço voltam no ano "+r.available+"."):"O aço fica preso até o fim do plano.";
  const dryer=r.dryer_start?"Vale a pena começar o secador no ano "+r.dryer_start+".":"O secador já não compensa no prazo restante.";
  el("delayText").textContent=release+" "+dryer+" O atraso custa "+hours(r.loss)+" em relação à desmontagem no ano 3.";
}

const checks={
 surprise:["Previsão frustrada","A sondagem foi favorável. A linha foi concluída, mas chegaram apenas oito lotes por ano.","Publicar a perda e rever o uso","A escolha cabia nas informações disponíveis. A desmontagem libera aço. A estimativa recebe uma nota, sem dedução da renda."],
 lucky:["Escolha arriscada que deu certo","A sondagem foi desfavorável. O plano recomendou conservar a base. O responsável decidiu terminar a linha. Chegaram cem lotes.","Pedir a justificativa da decisão","O desfecho foi bom. Ainda cabe explicar por que se escolheu uma alternativa cujo custo esperado era maior na data da decisão."],
 overrun:["Horas extras na execução","Na conclusão da linha, a unidade registrou 18 horas de trabalho além da programação. A carga alta se confirmou.","Conferir a execução","Compare a ordem, as horas e a entrega com os registros da unidade. A diferença pede uma explicação e pode exigir revisão técnica."],
 conflict:["Registros de carga em conflito","A expedição registrou oito lotes e o destino contou cem.","Suspender a avaliação","Conferir os registros com os dois responsáveis. A previsão fica sem nota enquanto a divergência estiver aberta."],
 repeated:["Duas ocorrências confirmadas","Após ouvir a unidade e examinar os registros, a instância responsável confirmou duas ocorrências independentes de descumprimento.","Abrir revisão do mandato","O limiar ilustrativo foi alcançado. A esfera competente decide após direito de resposta. Um desvio de previsão sozinho jamais conta como infração."]
};
function audit(){
  const a=model.audit[Number(el("review").value)];
  const [,facts,title,why]=checks[a.key];
  el("facts").textContent=facts;
  el("verdict").textContent=title;
  el("why").textContent=why;
  el("details").textContent=a.net===null?"Saldo e nota pendentes de conferência.":
    `Saldo de ${hours(a.net)}. Custo da escolha de ${hours(a.gap)} e trabalho além do previsto de ${hours(a.extra)}, com desconto.`;
}
for(const [i,a] of model.audit.entries())el("review").add(new Option(checks[a.key][0],String(i)));
for(const id of ["prior","survey","low","spur"])el(id).addEventListener("input",()=>railway());
for(const id of ["actual","action"])el(id).addEventListener("input",()=>railway(false));
el("crews").addEventListener("input",packs);
el("chance").addEventListener("input",pilot);
el("review").addEventListener("change",audit);
el("stake").addEventListener("input",incentives);
el("delay").addEventListener("input",retention);
el("reset").addEventListener("click",()=>{
  for(const [k,v] of Object.entries({prior:"65",low:"8",survey:"0",actual:"1"}))el(k).value=v;
  el("spur").checked=true;
  railway();
});
const g=model.grid;
el("scope").textContent=`Na grade de ${digits(g.count,0)} cenários, mudar o sinal da sondagem altera a segunda decisão em ${g.switch} casos. Em ${g.risk}, o plano tem economia esperada positiva e perde horas em pelo menos um desfecho. Os dados são ilustrativos.`;
el("forecastNote").textContent=`Os mesmos ${model.summaries[0].count} casos são repetidos com seis formas de prever a carga. Nas quatro primeiras, o proponente tende a exagerar a procura. As duas últimas mudam essa hipótese.`;
rows("arms", model.summaries.map(r=>[model.rules[r.rule],r.starts,digits(r.brier,4),hours(r.excess)]));
window.addEventListener("resize",()=>draw(selected));
railway();
packs();
pilot();
incentives();
retention();
audit();
