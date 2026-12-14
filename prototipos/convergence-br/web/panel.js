"use strict";
const model = JSON.parse(document.getElementById("model").textContent);
const el = id => document.getElementById(id);
const number = (x, digits = 2) => x.toLocaleString("pt-BR", { maximumFractionDigits: digits });
const pct = (x, digits = 3) => number(x * 100, digits) + "%";
const options = (node, pairs, value) => {
  node.replaceChildren(...pairs.map(([id, title]) => new Option(title, id)));
  node.value = value;
};
const colors = {
  project:"#174cc3", pilotComparison:"#a63258", band:"#006f60", hours:"#875000",
  limits:"#7441ac", transfer:"#b24d16", curves:"#147d98", root:"#4d657d"
};
function key(node, lines) {
  node.innerHTML = lines.map(line =>
    `<span><i class="sample ${line.dash ? "dash" : ""}" style="--line:${line.color}"></i>${line.label}</span>`
  ).join("");
}

// One SVG coordinate unit per CSS pixel, so axis labels remain legible on a phone.
function plot(node, lines, opts) {
  const width = Math.max(230, node.clientWidth);
  const height = width < 450 ? 236 : opts.height;
  const left = opts.left || 40, right = width - 18, top = 20, bottom = height - 40;
  const x = value => left + value / opts.xmax * (right - left);
  const y = value => bottom - (value - opts.lo) / (opts.hi - opts.lo) * (bottom - top);
  const parts = [`<svg viewBox="0 0 ${width} ${height}" aria-hidden="true">`];
  if (opts.shade) {
    parts.push(`<rect x="${x(180)}" y="${top}" width="${x(480)-x(180)}" height="${bottom-top}" fill="#e0e9f7"/>`);
  }
  for (let i = 0; i <= 4; ++i) {
    const tick = opts.lo + i / 4 * (opts.hi - opts.lo);
    parts.push(`<path class="grid" d="M ${left} ${y(tick)} H ${right}"/>`);
    parts.push(`<text x="${left-9}" y="${y(tick)+4}" text-anchor="end">${opts.format(tick)}</text>`);
  }
  // Keep ticks at actual, integer observation times even on truncated runs.
  let divs = opts.xmax <= 20 ? Math.min(opts.xmax,4) : width < 480 ? 3 : 6;
  while (divs > 1 && opts.xmax % divs !== 0) divs--;
  for (let i = 0; i <= divs; ++i) {
    const u = opts.xmax * i / divs;
    parts.push(`<text x="${x(u)}" y="${bottom+19}" text-anchor="middle">${number(u,0)}</text>`);
  }
  parts.push(`<text class="axis" x="${(left+right)/2}" y="${height-2}" text-anchor="middle">${opts.xname}</text>`);
  for (const line of lines) {
    const coords = line.data.map(([a, b]) => `${x(a).toFixed(2)},${y(b).toFixed(2)}`).join(" ");
    parts.push(`<polyline points="${coords}" fill="none" stroke="${line.color}" stroke-width="${line.width || 2.6}" stroke-dasharray="${line.dash || "none"}" stroke-linecap="round" stroke-linejoin="round"/>`);
    if (line.dots) for (const [a,b] of line.data) {
      parts.push(`<circle cx="${x(a)}" cy="${y(b)}" r="3.2" fill="${line.color}"><title>${line.label}, dia ${a}, ${opts.format(b)}</title></circle>`);
    }
  }
  if (opts.mark) {
    const [a,b] = opts.mark;
    parts.push(`<path d="M ${x(a)} ${top} V ${bottom}" stroke="${colors.project}" stroke-opacity=".55" stroke-dasharray="3 3"/><circle cx="${x(a)}" cy="${y(b)}" r="5.5" fill="${colors.project}" stroke="#fff" stroke-width="2"/>`);
  }
  parts.push("</svg>");
  node.innerHTML = parts.join("");
  return {left, right};
}

const pilot = model.pilot;
const fixed = pilot.find(r => r.method === "fixed");
const reference = pilot[0].reference_p;
const pilotName = row => row.method === "fixed" ? "Passo fixo de 4 unidades" : "Proporcional, ganho " + row.gain;
options(el("gain"), pilot.map((r,i) => [i,pilotName(r)]), pilot.findIndex(r => r.gain === 4 && r.method === "proportional"));
el("threshold").textContent = `O equilíbrio independente fica em P = ${number(reference,4)}. Perto desse ponto, o limite local do ganho proporcional é cerca de ${number(model.threshold,3)}. Abaixo dele os desvios pequenos diminuem no longo prazo. Acima dele aumentam, pelo menos no início. O limite depende destas hipóteses.`;

function drawPilot() {
  const row = pilot[+el("gain").value];
  const other = row.method === "fixed" ? pilot.find(r => r.gain === 4 && r.method === "proportional") : fixed;
  el("compare").parentNode.lastChild.textContent = row.method === "fixed" ? " Comparar com ganho 4" : " Comparar com passo fixo";
  const full = el("expand").getAttribute("aria-pressed")==="true";
  el("expand").disabled = row.points.length <= 21;
  el("expand").textContent = el("expand").disabled ? `${row.points.length - 1} revisões válidas` : full ? "Ver o início" : "Ver 60 revisões";
  const end = Math.min(row.points.length - 1, full ? 60 : 20);
  el("step").max = end;
  el("last").textContent = end;
  const current = +el("step").value;
  const state = row.points[current];
  const [p,q,r,ep,eq] = state;
  const points = data => data.points.slice(0,end+1).map((s,i) => [i,s[0]]);
  const lines = [{label:"Equilíbrio em " + number(reference,2),color:colors.root,dash:"3 4",width:1.6,data:[[0,reference],[end,reference]]}];
  if (el("compare").checked) {
    lines.push({label:pilotName(other),color:colors.pilotComparison,dash:"5 4",width:1.8,data:points(other)});
  }
  lines.push({label:pilotName(row),color:colors.project,data:points(row)});
  const values = lines.flatMap(l => l.data.map(d => d[1]));
  const lo = Math.min(94,Math.floor(Math.min(...values)-.4));
  const hi = Math.max(102,Math.ceil(Math.max(...values)+.4));
  const chart = el("pilotChart");
  const scale = plot(chart, lines, {xmax:end,lo,hi,format:x=>number(x,2),height:260,
    xname:"Revisões do plano",mark:[current,p]});
  chart.onclick = e => {
    const x = e.clientX - chart.getBoundingClientRect().left;
    el("step").value = Math.round((x - scale.left)/(scale.right-scale.left)*end);
    drawPilot();
  };
  key(el("pilotKey"), lines.slice().reverse());
  el("at").textContent = current;
  el("step").setAttribute("aria-valuetext", `Revisão ${current} de ${end}, P = ${number(p,3)}`);
  el("oreA").style.width = 2*p/4 + "%";
  el("left").textContent = number(2*p,1)+" para P";
  el("right").textContent = number(q,1)+" para Q";
  el("qP").textContent = number(p,3);
  el("qQ").textContent = number(q,3);
  el("qR").textContent = number(r,2);
  el("verdict").textContent = ({
    settled:`Estável a partir da revisão ${row.settled_at}. P se aproxima de ${number(reference,3)}.`,
    cycle:"O plano repete o ciclo de 100 para 96 e de volta a 100.",
    outside_domain:`Depois da revisão ${end}, o cálculo não admite a hipótese de um custo marginal não negativo para o minério.`,
    unsettled:"A trajetória não passou no teste de estabilidade em 60 revisões."
  })[row.status];
  el("next").textContent = Math.abs(ep-eq)<1e-6
    ? "Os dois usos do minério têm o mesmo excedente dentro da tolerância."
    : `Nesta revisão, ${ep > eq ? "P" : "Q"} tem prioridade. Por unidade de minério, sobram ${number(ep,3)} h em P e ${number(eq,3)} h em Q.`;
}

options(el("case"), Object.entries(model.cases), "combined");
const selected = new Set(["project","band","limits"]);
const order = ["project","curves","band","hours","limits","transfer"];
const title = id => id === "project" ? "Cibcom (90 dias)" : model.rules[id] + (id === "curves" ? " (30 dias)" : "");
function drawBasket() {
  const scenario = el("case").value, metric = +el("metric").value;
  const rows = Object.fromEntries(model.ref.filter(r=>r.scenario===scenario).map(r=>[r.rule,r]));
  rows.project = model.project.find(r=>r.scenario===scenario);
  const lines = order.filter(id=>selected.has(id)).reverse().map(id => ({
    label:title(id),color:colors[id],dots:true,width:id==="project"?3.2:2.2,
    data:rows[id].points.map(p=>[p[0]+p[1],p[metric]])
  }));
  const peak = Math.max(...lines.flatMap(line=>line.data.map(d=>d[1])));
  const hi = metric === 5 ? 12 : metric === 2
    ? [.005,.01,.02,.05,.1,.2,.4,.6,.8,1].find(x=>x>=peak) || 1
    : Math.max(1.1,Math.ceil(peak*10)/10);
  const format = metric === 5 ? x=>number(x) : x=>pct(x,2);
  plot(el("basketChart"),lines,{xmax:3600,lo:0,hi,format,height:310,xname:"Dias simulados",left:63,shade:scenario==="combined"});
  key(el("basketKey"),lines.slice().reverse());
  const desc = {
    2:"Com os pedidos em VT por unidade mantidos fixos, quanto falta para atingir o valor da melhor cesta viável, em proporção desse valor. Quanto menor, melhor. A medida não expressa bem-estar.",
    3:"Retiradas médias de cada período, ponderadas pelas horas da cesta de 2015. A referência é 100%.",
    4:"Trabalho da cesta em relação ao teto disponível para esses bens, incluindo as técnicas alternativas.",
    5:"Estoque de minério em dias de uso da cesta de referência. O piso preserva dois dos dez dias iniciais."
  };
  el("meaning").textContent = desc[metric] + (scenario==="combined" ? " A faixa sombreada vai do choque ao fim da recomposição prevista da reserva." : "");
  const tbody = document.querySelector("#basketTable tbody");
  if (!tbody.children.length) {
    tbody.innerHTML = order.map(id => `<tr><th scope="row"><label style="--line:${colors[id]}"><input type="checkbox" value="${id}">${title(id)}</label></th><td></td><td></td><td></td><td></td></tr>`).join("");
    tbody.addEventListener("change", e=>{
      const id = e.target.value;
      if (e.target.checked) selected.add(id); else selected.delete(id);
      drawBasket();
    });
  }
  labelCells(el("basketTable"));
  order.forEach((id,i)=>{
    const r=rows[id], tr=tbody.rows[i], input=tr.querySelector("input");
    input.checked=selected.has(id);
    input.disabled=selected.size===1 && input.checked;
    tr.classList.toggle("active",id==="project");
    tr.cells[1].textContent=model.status[r.status];
    tr.cells[1].className=r.status==="settled"?"good":"";
    tr.cells[2].textContent=pct(r.end_gap);
    tr.cells[3].textContent=pct(r.consumed);
    tr.cells[4].textContent=r.settled_day ? number(r.settled_day) : "—";
  });
}

function labelCells(table){
  const headers=Array.from(table.tHead.rows[0].cells).map(c=>c.textContent);
  table.querySelectorAll("td").forEach(cell=>cell.dataset.label=headers[cell.cellIndex]);
}
function drawCross(){
  const kind=el("comparison").value;
  const table=el("crossTable");
  const headers = {
    holdout:["Loja","Produção","Casos estáveis","Distância final","Consumo médio"],
    cross:["Loja",...Object.values(model.methods)],
    shortage:["Loja","VT sem uso","Retiradas frente a 2015"]
  };
  el("crossText").textContent = {
    holdout:"Cada combinação enfrenta os mesmos 20 caminhos de procura, com as elasticidades corretas, os prazos de referência e ganho de 0,5. O histórico tem 90 dias. As duas últimas colunas mostram medianas.",
    cross:"Cada célula conta trajetórias que se estabilizaram. São 45 casos por combinação, com elasticidade correta, 30 dias de histórico e diferentes ganhos, prazos e sementes.",
    shortage:"Só 30% das entregas afetadas chegam por 60 dias. Mantemos as trocas simultâneas e mudamos a regra da loja. As medianas cobrem toda a cesta nos dias de corte."
  }[kind];
  let rows=[];
  if(kind==="cross") {
    for (const [shop, name] of Object.entries(model.shops)) {
      const cells=model.cross.filter(r=>r.shop===shop);
      rows.push([shop==="timed",name,...cells.map(r=>`${r.passes} de ${r.n}`)]);
    }
  } else {
    rows=model[kind].map(r=>kind==="shortage"
      ? [r.shop==="timed",model.shops[r.shop],pct(r.unspent),pct(r.cut_consumed)]
      : [r.shop==="timed" && r.rule==="curves",model.shops[r.shop],model.methods[r.rule],`${r.passes} de ${r.n}`,pct(r.gap),pct(r.consumed)]);
  }
  table.tHead.innerHTML = "<tr>"+headers[kind].map(x=>`<th scope="col">${x}</th>`).join("")+"</tr>";
  table.tBodies[0].innerHTML = rows.map(([active,first,...rest])=>
    `<tr class="${active ? "approved":""}"><th scope="row">${first}</th>${rest.map(v=>`<td>${v}</td>`).join("")}</tr>`
  ).join("");
  labelCells(table);
}

function drawStress(){
  const rule=el("rule").value, windowDays=+el("window").value;
  const gain=+el("factor").value, threshold=+el("cut").value;
  const all=model.stress.filter(r=>r.rule===rule && r.window===windowDays);
  const cases=all.filter(r=>r.gain===gain);
  const pass=r=>["settled","quiet_gap"].includes(r.status) && r.late_gap<=threshold;
  const tones=["#f0f3f9","#dce9f5","#afd3e3","#65b7ba","#097e78","#005a57"];
  const output=["Imediata","Prazo usual","Prazo duplo"].map((name,lag)=>{
    const cells=[.5,1,2].map(eps=>{
      const n=cases.filter(r=>r.lag_scale===lag && r.elasticity_error===eps && pass(r)).length;
      return `<td style="background:${tones[n]};color:${n>3?"white":"#13284c"}">${n} de 5</td>`;
    });
    return `<tr><th scope="row">${name}</th>${cells.join("")}</tr>`;
  });
  el("heat").tBodies[0].innerHTML=output.join("");
  const service = el("serviceTable");
  const passed = all.filter(pass), outside = all.filter(r=>!pass(r));
  el("serviceNote").textContent = `Os ${all.length} casos abaixo incluem os três ganhos de produção. A janela é de ${windowDays} dias e a tolerância é de ${pct(threshold)}.`;
  service.tBodies[0].innerHTML = [["Estabilizou",passed], ["Fora do critério", outside]].map(([text,rows])=>{
    const values = rows.map(r=>r.consumed).sort((a,b)=>a-b);
    const n = values.length;
    const middle = n ? pct((values[Math.floor((n-1)/2)] + values[Math.floor(n/2)]) / 2, 2) : "—";
    return `<tr><th scope="row">${text}</th><td>${n}</td><td>${middle}</td></tr>`;
  }).join("");
  labelCells(service);
  el("score").textContent=`${cases.filter(pass).length} de ${cases.length}`;
  el("stressText").textContent=`Casos estáveis com ganho ${number(gain)}. Contando os três ganhos, ${all.filter(pass).length} de ${all.length} passaram com este histórico e esta tolerância.`;
}

el("total").textContent=number(model.size)+" simulações de 69 bens";
for(const id of ["gain","compare"]) el(id).addEventListener("change",drawPilot);
el("expand").addEventListener("click",()=>{
  el("expand").setAttribute("aria-pressed",String(el("expand").getAttribute("aria-pressed")!=="true"));
  drawPilot();
});
el("step").addEventListener("input",drawPilot);
for(const id of ["case","metric"]) el(id).addEventListener("change",drawBasket);
el("comparison").addEventListener("change",drawCross);
for(const id of ["rule","window","factor","cut"]) el(id).addEventListener("change",drawStress);
window.addEventListener("resize",()=>{drawPilot();drawBasket();});
drawPilot();
drawBasket();
drawCross();
drawStress();
