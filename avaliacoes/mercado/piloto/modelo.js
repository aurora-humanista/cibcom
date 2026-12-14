/* Laboratório de distribuição. As decisões recebem sinais agregados, sem acesso
   às necessidades reais individuais que o avaliador usa no fim do dia. */
"use strict";

const Cesta = (() => {
  const EPS = 1e-9;
  const modes = Object.freeze({
    market: "Mercado",
    cash: "Mercado com transferência",
    local: "Piso sem remanejamento",
    flat: "Contrato por unidade",
    bid: "Contrato por gravidade",
    plan: "Piso por cobertura",
  });
  const keys = Object.keys(modes);
  const initial = Object.freeze({
    a: 40, b: 100, cap: 40, loss: 0, poorA: 75, stale: 0, rebate: 100, spread: 40,
  });
  const bounds = {a:[0,150], b:[0,150], cap:[0,100], loss:[0,50], poorA:[0,100], stale:[0,100], rebate:[0,100], spread:[0,80]};
  function parameters(options = {}) {
    const p = { ...initial, ...options };
    for (const [k, n] of Object.entries(p)) {
      if (!Object.hasOwn(bounds,k) || !Number.isFinite(n) || n < bounds[k][0] || n > bounds[k][1])
        throw new RangeError("Valor inválido para " + k);
    }
    if (p.poorA % 5 !== 0) throw new RangeError("Escolha múltiplos de cinco para a localização do primeiro quinto.");
    return p;
  }
  function close(a,b,name) {
    if (!Number.isFinite(a) || Math.abs(a-b)>1e-7) throw new Error("Falha no balanço de " + name);
  }

  // 200 domicílios em 20 perfis. A posição de renda é anterior a qualquer transferência.
  function population(p) {
    const people = [];
    const bottom = 40 * p.poorA / 100;
    for (const side of [0,1]) {
      const first = side === 0 ? bottom : 40-bottom;
      const count = [first,20,20,20,40-first];
      count.forEach((n, i) => {
        for (const size of [1,3]) {
          const need = size/2;
          const claim = need+(1-need)*p.stale/100;
          const money = need*(1+(i-2)*p.spread/200);
          const adjusted = money+(claim-money)*p.rebate/100;
          if (n) people.push({side, n:n/2, quintile:i+1, size, need, claim, money, adjusted});
        }
      });
    }
    const sum = field => [0,1].map(side => people.reduce((s,h) => s+(h.side===side?h.n*h[field]:0),0));
    const claims=sum("claim"), money=sum("money");
    close(money[0]+money[1],200,"orçamentos");
    close(claims[0]+claims[1],200,"direitos");
    return {people, claims, money, adjusted:sum('adjusted')};
  }

  // Fluxo com sinal positivo de B para A. y é a fração da carga que chega.
  function trade(mode, stock, weight, cap, y) {
    if (mode==="local" || !cap) return 0;
    const target = stock[0]/weight[0] <= stock[1]/weight[1] ? 0 : 1;
    const to = stock[target], from = stock[1-target];
    const wt = weight[target], wf = weight[1-target];
    const limit = Math.min(cap,from);
    let x;
    if (mode==="market" || mode==="cash") {
      // O vendedor aceita a rota enquanto y * preço no destino > preço na origem.
      // Cada mercado local liquida a quantidade disponível a p = orçamento / oferta.
      x=(y*wt*from-wf*to)/(y*(wt+wf));
    } else if (mode==="flat") {
      // Máximo de entregas dentro do piso. Entre empates transportar o mínimo.
      x=Math.min(Math.max(0,from-wf),Math.max(0,wt-to)/y);
    } else if (mode==="bid") {
      // Oferta marginal do comprador público = fração ainda descoberta do piso.
      // Buscar a menor carga após a qual não há ganho em enviar mais uma unidade.
      let lo=0, hi=limit;
      const gain = v => y*Math.max(0,1-(to+y*v)/wt)-Math.max(0,1-(from-v)/wf);
      if (gain(0)<=EPS) return 0;
      for(let k=0;k<45;k++) {
        const mid=(lo+hi)/2;
        if(gain(mid)>0) lo=mid;
        else hi=mid;
      }
      x=hi;
    } else if (mode==="plan") {
      // Maximizar a menor cobertura registrada dos dois bairros, limitada a 100%.
      x=Math.min((wt*from-wf*to)/(wf*y+wt),Math.max(0,wt-to)/y);
    } else {
      throw new RangeError("Regra desconhecida.");
    }
    return (target===0?1:-1)*Math.max(0,Math.min(limit,x));
  }

  function evaluate(mode, city, stock, cap, y) {
    const {people, claims, money} = city;
    const original = mode==="market";
    const prices = original || mode==="cash";
    const weight = original ? money : mode==='cash' ? city.adjusted : claims;
    const flow = trade(mode, stock, weight, cap, y);
    const moved = Math.abs(flow);
    const lost = (1-y)*moved;
    const available = [stock[0]+flow-(flow>0?lost:0),stock[1]-flow-(flow<0?lost:0)];
    if (moved>cap+EPS || available.some(q=>q< -EPS)) throw new Error("Rota inviável.");
    const used = [0,0], d = [0,0];
    let d20=0, count=0, severe=0, missing=0, extra=0, transferred=0, refused=0, dLarge=0, dSmall=0;
    for (const h of people) {
      const j=h.side, q=available[j], floor=claims[j];
      const income = original?h.money:h.adjusted;
      // Ao redistribuir todo o orçamento deste bem, uma unidade registrada vale uma unidade de orçamento.
      // O que sobra além do piso físico segue a mesma ponderação original em todas as regras de piso.
      const amount = prices
        ? q*income/weight[j]
        : h.claim*Math.min(1,q/floor)+Math.max(0,q-floor)*h.money/money[j];
      if(mode==="cash") transferred+=h.n*(income-h.money);
      if(prices && q<=EPS) refused+=h.n*income;
      if(amount< -EPS) throw new Error("Retirada negativa.");
      used[j]+=h.n*amount;
      const deficit=Math.max(0,h.need-amount);
      const gap=deficit/h.need;
      missing+=h.n*deficit;
      extra+=h.n*Math.max(0,amount-h.need);
      d[j]+=h.n*gap;
      if(h.quintile===1) d20+=h.n*gap;
      if(h.size===3) dLarge+=h.n*gap;
      else dSmall+=h.n*gap;
      if(gap>EPS) count+=h.n;
      if(gap>.5+EPS) severe+=h.n;
    }
    close(used[0],available[0],"A");
    close(used[1],available[1],"B");
    close(used[0]+used[1]+lost,stock[0]+stock[1],"carga");
    close(transferred,0,"transferências");
    close(200-missing+extra+lost,stock[0]+stock[1],"faltas e adicionais");
    // Há 100 famílias em cada bairro e 40 no quinto de menor renda.
    return {d20:d20*100/40, all:(d[0]+d[1])/2, volume:missing/2, incidence:count/2,
      severe:severe/2, worst:Math.max(...d), gapA:d[0], gapB:d[1], moved, lost, flow,
      finalA:available[0], finalB:available[1], extra, refused, dSmall, dLarge};
  }

  function run(city,p,a,b) {
    const result={};
    for (const mode of keys) result[mode]=evaluate(mode,city,[a,b],p.cap,1-p.loss/100);
    return result;
  }
  function day(options={}) {
    const p=parameters(options);
    return run(population(p),p,p.a,p.b);
  }

  // Mesmas 60 entregas por par. Um desvio de até 10 unidades para A corresponde
  // ao desvio oposto para B. Nenhuma decisão observa os sorteios futuros.
  function shocks(p,seed) {
    let state=seed>>>0;
    const amplitude=Math.min(10,p.a,p.b);
    return Array.from({length:60},()=>{
      state=(Math.imul(1664525,state)+1013904223)>>>0;
      // Ao espelhar o choque, o bairro inicialmente mais atingido recebe o mesmo desvio.
      const u=(p.a>p.b?-1:1)*amplitude*(2*state/4294967296-1);
      return [p.a+u,p.b-u];
    });
  }
  function series(options={},seed=1001) {
    const p=parameters(options);
    const city=population(p);
    const rows=shocks(p,seed);
    const sums={};
    for (const [a,b] of rows) {
      const row=run(city,p,a,b);
      for (const k of keys) {
        const s=sums[k] ||= {};
        for(const f in row[k]) s[f]=(s[f]??0)+row[k][f];
      }
    }
    for(const v of Object.values(sums)) for(const f in v) v[f]/=rows.length;
    return sums;
  }
  const seeds=Array.from({length:30},(_,i)=>1001+i);
  function repeat(options={}) {
    return seeds.map(seed=>({seed,values:series(options,seed)}));
  }
  function compare(runs,other,measure="d20",target="plan") {
    const changes=runs.map(r=>r.values[other][measure]-r.values[target][measure]);
    return {
      mean:changes.reduce((x,y)=>x+y,0)/changes.length, min:Math.min(...changes),
      max:Math.max(...changes), better:changes.filter(x=>x>EPS).length,
      tied:changes.filter(x=>Math.abs(x)<=EPS).length, worse:changes.filter(x=>x< -EPS).length
    };
  }
  const examples = Object.freeze({
    asymmetric:{name:"Falta em A",p:{}},
    other:{name:"Falta em B",p:{a:100,b:40}},
    even:{name:"Corte uniforme",p:{a:70,b:70}},
    loss:{name:"Perda de 10%",p:{loss:10}},
    surplus:{name:"Sobra em B",p:{a:20,b:120}},
    registry:{name:"Cadastro errado",p:{a:70,b:70,stale:100}},
    partial:{name:"Transferência parcial",p:{rebate:50}},
    equal:{name:"Verbas iguais por pessoa",p:{spread:0}},
    route:{name:"Ponte limitada",p:{cap:10}},
  });
  function csv(options, runs) {
    const p=parameters(options);
    const fields=Object.keys(runs[0].values.plan);
    const header=[...Object.keys(p),"seed","rule",...fields];
    const lines=[header.join(",")];
    for(const {seed,values} of runs) for(const mode of keys) {
      const numbers=fields.map(k=>Number(values[mode][k].toFixed(8)));
      lines.push([...Object.values(p),seed,mode,...numbers].join(","));
    }
    return lines.join("\n")+"\n";
  }
  return Object.freeze({csv,modes,keys,initial,parameters,population,day,series,repeat,compare,examples,shocks,seeds});
})();
if(typeof module!=="undefined" && module.exports) module.exports=Cesta;
