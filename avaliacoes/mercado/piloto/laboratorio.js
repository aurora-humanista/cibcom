"use strict";
(() => {
  const c=Cesta, $=id=>document.getElementById(id);
  const defs={
    market:"Cada família gasta seu orçamento desse bem ao preço do bairro. O vendedor envia a carga até que a diferença de preços deixe de pagar a perda no trajeto ou a rota se esgote.",
    cash:"A mesma compra a preços locais, com uma transferência entre as famílias. O total de dinheiro para esse bem permanece igual. A parcela redistribuída acompanha o tamanho registrado das famílias.",
    local:"O piso registrado vem primeiro. Cada bairro divide o que recebeu conforme os direitos locais, sem trocar carga com o outro. É um controle para isolar o efeito da rota.",
    flat:"O contrato paga o mesmo por unidade entregue dentro do piso. Só vale enviar o que excede a cota local para cobrir uma falta em outro lugar. Em caso de empate, evita a viagem.",
    bid:"Uma unidade recebida vale mais para o contrato onde a falta proporcional é maior. A carga circula enquanto o ganho no destino supera o que se perde na origem e no caminho.",
    plan:"Uma hipótese para o Cibcom. A rede busca a maior cobertura possível no bairro menos atendido. Se os dois pisos registrados couberem, cumpre ambos com o menor deslocamento.",
  };
  const fmt=(x,n=1)=>(Math.abs(x)<.5*10**(-n)?0:x).toLocaleString("pt-BR",{maximumFractionDigits:n});
  const pct=x=>fmt(x)+"%";
  const units=x=>fmt(x)+(Math.abs(x-1)<1e-9?" unidade":" unidades");
  const family=n=>n===1?"1 família":n+" famílias";
  const sign=(n)=>n>1e-7?1:n< -1e-7?-1:0;
  const metricNames={
    d20:"Falta do quinto de menor renda",all:"Falta média",volume:"Falta por morador",
    worst:"Falta no pior bairro",incidence:"Parcela de famílias abaixo do piso"
  };
  const controls=Object.keys(c.initial);
  let options, current, runs, refresh;
  function label(k,n) {
    return ["loss","poorA","rebate","stale","spread"].includes(k)?pct(n):fmt(n);
  }
  function grid(side,x) {
    const cells=$("grid"+side).children;
    for(let i=0;i<100;i++) {
      const value=Math.min(1,Math.max(0,x-i));
      const cell=cells[99-i];
      cell.className=value>=1-1e-8?"ativo":"";
      cell.style.background=value>1e-8 && value<1-1e-8?
        `linear-gradient(to left,var(--azul) ${value*100}%,var(--claro) ${value*100}%)`:"";
    }
    $("end"+side).textContent=units(x);
  }
  function diagram(){
    const mode=$("mode").value,m=current[mode];
    grid("A",m.finalA);grid("B",m.finalB);
    $("total").textContent=fmt(options.a+options.b)+" de 200 unidades";
    const poor=40*options.poorA/100;
    $("poorAInfo").textContent=family(poor)+" do quinto mais pobre";
    $("poorBInfo").textContent=family(40-poor)+" do quinto mais pobre";
    const dir=sign(m.flow);
    $("envio").textContent=dir===0?"Sem envio":units(m.moved);
    $("flecha").style.transform=dir===1?"scaleX(-1)":"none";
    $("flecha").style.visibility=dir===0?"hidden":"visible";
    $("perdas").textContent=dir? (dir===1?"De B para A":"De A para B")+(m.lost<1e-7?" · sem perda":" · perda de "+fmt(m.lost,2)):"A carga fica na origem";
    $("explicacao").textContent=defs[mode];
    $("dia").textContent=`A falta média é de ${pct(m.d20)} do mínimo no quinto de menor renda e de ${pct(m.all)} no conjunto das famílias.`;
    for(const k of c.keys){
      $("linha-"+k).classList.toggle("escolhida",k===mode);
      $("botao-"+k).setAttribute("aria-pressed",String(k===mode));
    }
  }
  function conclusion(diff,positive,negative,tie) {
    if(Math.abs(diff)<.005) return tie;
    return (diff>0?positive:negative)+" "+fmt(Math.abs(diff),2)+" pontos percentuais.";
  }
  function summary(){
    const v=current;
    $("config").textContent=`A recebeu ${units(options.a)} e B, ${units(options.b)}. Rota de até ${units(options.cap)}, com perda de ${pct(options.loss)}. O orçamento inicial por pessoa do quinto de menor renda corresponde a ${pct(100-options.spread)} da média. Redistribuição de ${pct(options.rebate)} no teste de transferência. Erro cadastral de ${pct(options.stale)}.`;
    for (const k of c.keys) {
      const r=v[k];
      const cells=$("linha-"+k).cells;
      cells[1].querySelector("i").style.width=Math.min(100,r.d20)+"%";
      cells[1].querySelector("b").textContent=pct(r.d20);
      cells[2].textContent=pct(r.all);
      cells[3].textContent=pct(r.worst);
      cells[4].textContent=pct(r.incidence);
      cells[5].textContent=fmt(r.lost,2);
      const detail=$("det-"+k).cells;
      ["dSmall","dLarge","volume","severe"].forEach((f,i)=>{detail[i+1].textContent=pct(r[f])});
    }
    $("renda").textContent=`Com as mesmas entregas iniciais, a falta no quinto de menor renda é de ${pct(v.market.d20)} no mercado e ${pct(v.cash.d20)} com a transferência. ${conclusion(v.cash.d20-v.plan.d20,"Com o piso por cobertura, essa falta é menor em","Com o piso por cobertura, essa falta é maior em","A transferência e o piso por cobertura empatam nessa medida.")}`;
    $("coordena").textContent=`O contrato por unidade envia ${units(v.flat.moved)} e o piso por cobertura envia ${units(v.plan.moved)}. A falta no pior bairro é de ${pct(v.flat.worst)} e ${pct(v.plan.worst)}, respectivamente. ${conclusion(v.flat.all-v.plan.all,"Com o piso por cobertura, a falta média por família é menor em","Com o piso por cobertura, a falta média por família é maior em","A falta média por família é igual nos dois casos.")}`;
  }
  function matched(){
    const other=$("comp").value, metric=$("metric").value;
    const x=c.compare(runs,other,metric);
    const message=Math.abs(x.mean)<.005?
      "A diferença média é menor que 0,005 ponto percentual.":
      `Com o piso por cobertura, o indicador fica ${fmt(Math.abs(x.mean),2)} pontos percentuais ${x.mean>0?"abaixo":"acima"} da alternativa, em média.`;
    $("dif").textContent=message;
    $("sinal").textContent=`${metricNames[metric]} com o piso por cobertura em relação à alternativa. Menor em ${x.better}, igual em ${x.tied} e maior em ${x.worse} das 30 sequências.`;
    $("intervalo").textContent=`O resultado da alternativa menos o do piso por cobertura variou de ${fmt(x.min,3)} a ${fmt(x.max,3)} pontos percentuais. Azul indica menos falta com o piso por cobertura, vinho indica mais e cinza indica empate.`;
    const dots=$("faixa").children;
    runs.forEach(({values:v},i)=>{
      const d=sign(v[other][metric]-v.plan[metric]);
      dots[i].className=d>0?"ganho":d<0?"custo":"";
    });
  }
  function recalc(){
    cancelAnimationFrame(refresh);
    options=Object.fromEntries(controls.map(k=>[k,Number($(k).value)]));
    for (const k of controls) {
      $(k+"Val").textContent=label(k,options[k]);
      $(k).setAttribute("aria-valuetext",label(k,options[k]));
    }
    for (const [id,data] of Object.entries(c.examples)){
      const p=c.parameters(data.p);
      $("ex-"+id).setAttribute("aria-pressed",String(controls.every(k=>p[k]===options[k])));
    }
    current=c.day(options);
    diagram();
    summary();
    runs=c.repeat(options);
    matched();
  }
  function setState(p,reset=false) {
    const settings=c.parameters(p);
    for (const k of controls) $(k).value=settings[k];
    if(reset){
      $("mode").value="plan";$("comp").value="flat";$("metric").value="d20";
    }
    recalc();
  }
  for(const side of ["A","B"]) $("grid"+side).innerHTML="<span></span>".repeat(100);
  $("faixa").innerHTML="<i></i>".repeat(30);
  for(const [k,name] of Object.entries(c.modes)){
    $("mode").add(new Option(name,k));
    if(k!=="plan") $("comp").add(new Option(name,k));
    $("definicoes").insertAdjacentHTML("beforeend",`<dt>${name}</dt><dd>${defs[k]}</dd>`);
    $("linhas").insertAdjacentHTML("beforeend",`<tr id="linha-${k}">
      <th scope="row"><button type="button" id="botao-${k}">${name}</button></th>
      <td><div class="celula"><span class="barra" aria-hidden="true"><i></i></span><b></b></div></td>
      <td></td><td></td><td></td><td></td></tr>`);
    $("tamanhos").insertAdjacentHTML("beforeend",`<tr id="det-${k}"><th scope="row">${name}</th>
      <td></td><td></td><td></td><td></td></tr>`);
    $("botao-"+k).addEventListener("click",()=>{
      $("mode").value=k;
      diagram();
      $("mode").focus({preventScroll:true});
      $("mesaTitulo").scrollIntoView({block:"start"});
    });
  }
  for(const [id,example] of Object.entries(c.examples)){
    const button=document.createElement("button");
    button.type="button";
    button.id="ex-"+id;
    button.textContent=example.name;
    button.addEventListener("click",()=>{
      setState(example.p);
      $("porTamanho").open=id==="registry";
    });
    $("exemplos").append(button);
  }
  for(const k of controls) $(k).addEventListener("input",()=>{
    cancelAnimationFrame(refresh);
    refresh=requestAnimationFrame(recalc);
  });
  $("inverter").addEventListener("click",()=>setState({...options,a:options.b,b:options.a}));
  $("reset").addEventListener("click",()=>{setState({},true);$("porTamanho").open=false});
  $("mode").addEventListener("change",diagram);
  $("comp").addEventListener("change",matched);
  $("metric").addEventListener("change",matched);
  $("baixar").addEventListener("click",()=>{
    recalc();
    const url=URL.createObjectURL(new Blob([c.csv(options,runs)],{type:"text/csv;charset=utf-8"}));
    const a=document.createElement("a");
    a.href=url;
    a.download="cibcom-dois-bairros.csv";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  setState({},true);
})();
