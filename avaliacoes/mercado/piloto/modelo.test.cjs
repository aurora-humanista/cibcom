"use strict";
const assert = require("node:assert/strict");
const test = require("node:test");
const c = require("./modelo.js");
const near = (a,b,tol=1e-7) => assert.ok(Math.abs(a-b)<tol, `${a} vs ${b}`);

test("O quinto inicial tem 40 famílias, a composição de cada bairro fica equilibrada.",()=>{
  for(let poorA=0;poorA<=100;poorA+=5) {
    const p=c.parameters({poorA,stale:35,rebate:55});
    const city=c.population(p);
    const sum=(fn)=>city.people.reduce((total,h)=>total+h.n*fn(h),0);
    near(sum(h=>h.quintile===1),40);
    near(sum(h=>h.quintile===1 && h.side===0),40*poorA/100);
    near(sum(h=>h.money),200);
    near(sum(h=>h.adjusted),200);
    for(const j of [0,1]) {
      near(sum(h=>h.side===j),100);
      near(sum(h=>(h.side===j)*h.need),100);
      near(sum(h=>(h.side===j)*h.claim),100);
    }
  }
  assert.throws(()=>c.day({poorA:11}),RangeError);
  assert.throws(()=>c.day({cap:-1}),RangeError);
  assert.throws(()=>c.day({loss:NaN}),RangeError);
});

test("Cenário de referência e choque espelhado. A localização muda o sinal.",()=>{
  const x=c.day(), z=c.day({a:100,b:40});
  for (const [k,d] of Object.entries({market:58,cash:30,local:45,flat:45,bid:30,plan:30})) {
    near(x[k].d20,d);
    near(x[k].all,30);
  }
  near(x.plan.flow,30);
  near(z.plan.flow,-30);
  near(x.flat.incidence,50);
  near(x.plan.incidence,100);
  near(x.flat.severe,50);
  near(x.plan.severe,0);
  near(z.flat.d20,15);
  near(z.plan.d20,30);
  near(c.day({rebate:50}).cash.d20,44);
});

test("A transferência só redistribui o orçamento existente.",()=>{
  for(const opts of [{},{a:0,b:100},{a:42,b:76,loss:15},{a:119,b:139,stale:60}]){
    const city=c.day({...opts,rebate:0});
    for(const k in city.market) near(city.cash[k],city.market[k]);
  }
});

test("Perda física e capacidade limitada impõem custos à equalização.",()=>{
  const x=c.day({loss:10});
  near(x.plan.moved,60/1.9);
  near(x.plan.lost,6/1.9);
  near(x.plan.all,60/1.9);
  near(x.flat.all,30);
  assert.ok(x.bid.all<x.plan.all && x.bid.worst>x.plan.worst);
  near(c.day({cap:10}).plan.d20,40);
  near(c.day({a:20,b:120}).flat.moved,20);
});

test("Um cadastro ruim pode melhorar a média por família e piorar a falta por pessoa.",()=>{
  const x=c.day(c.examples.registry.p);
  near(x.plan.dSmall,0);
  near(x.plan.dLarge,100*8/15);
  near(x.plan.all,100*4/15);
  near(x.plan.volume,40);
  near(x.plan.extra,20);
});

test("Sem transporte as regras de piso coincidem. Com estoque zero ou abundante os limites continuam válidos.",()=>{
  const r=c.day({a:17,b:123,cap:0,stale:70});
  for (const k of ["flat","bid","plan"]) for(const f in r.local) near(r.local[f],r[k][f]);
  for(const k of c.keys){
    near(c.day({a:0,b:0})[k].d20,100);
    near(c.day({a:0,b:0})[k].moved,0);
  }
  for(const k of ["flat","bid","plan","cash"]) near(c.day({a:100,b:100})[k].all,0);
});

test("O transporte bate uma enumeração independente das rotas viáveis nos quatro objetivos.",()=>{
  let audited=0;
  for(const a of [4,40,79,100,120]) for(const b of [10,41,70,103,125])
  for(const cap of [0,10,40,100]) for(const loss of [0,10,35]) for(const poorA of [0,75,100]){
    const p=c.parameters({a,b,cap,loss,poorA});
    const r=c.day(p);
    const y=1-loss/100, city=c.population(p);
    const score={
      flat:(x,z)=>Math.min(x,100)+Math.min(z,100),
      plan:(x,z)=>Math.min(x,z,100),
      bid:(x,z)=>-(Math.max(0,100-x)**2+Math.max(0,100-z)**2),
      market:(x,z)=>city.money[0]*Math.log(x)+city.money[1]*Math.log(z),
      cash:(x,z)=>100*Math.log(x)+100*Math.log(z),
    };
    for(const [mode,objective] of Object.entries(score)){
      const m=r[mode];
      const best=objective(m.finalA,m.finalB);
      assert.ok(Number.isFinite(best));
      near(m.finalA+m.finalB+m.lost,a+b);
      assert.ok(m.moved<=cap+1e-8);
      for(let t=-Math.min(a,cap);t<=Math.min(b,cap);t+=.25){
        const alt=objective(a+(t>0?y*t:t),b-(t<0?y*t:t));
        if(alt>best+1e-6) assert.fail(`${mode}: rota melhor ${t} em ${JSON.stringify(p)}`);
      }
      audited++;
    }
  }
  assert.equal(audited,4500);
});

test("As datas dos choques espelhados são pareadas, sem alteração da quantidade.",()=>{
  const p=c.parameters(), z=c.parameters(c.examples.other.p);
  for(const seed of c.seeds) {
    const original=c.shocks(p,seed), mirror=c.shocks(z,seed);
    assert.equal(original.length,60);
    for (let t=0;t<60;t++){
      near(original[t][0]+original[t][1],140);
      near(original[t][0],mirror[t][1]);
      near(original[t][1],mirror[t][0]);
    }
  }
  assert.deepEqual(c.shocks(p,1001),c.shocks(p,1001));
  assert.notDeepEqual(c.shocks(p,1001),c.shocks(p,1002));
  const left=c.repeat(p),right=c.repeat(z);
  for(const r of [left,right]) {
    assert.equal(c.compare(r,"cash").tied,30);
    assert.equal(c.compare(r,"bid").tied,30);
  }
  const l=c.compare(left,"flat"),r=c.compare(right,"flat");
  assert.equal(l.better,30);
  assert.equal(r.worse,30);
  near(l.mean,13.757655064);
  near(l.mean,-r.mean);
});

test("O efeito distributivo da verba desigual é conhecido quando há acesso livre à rota.",()=>{
  for(const spread of [0,10,20,40,60,80]){
    const x=c.day({spread,cap:100});
    near(x.market.d20,30+0.7*spread);
    near(x.cash.d20,30);
    near(x.plan.d20,30);
    near(x.bid.d20,30);
    if(spread===0) near(x.market.all,x.plan.all);
  }
});

test("O CSV tem uma observação por regra e semente e guarda os parâmetros.",()=>{
  const p=c.parameters({rebate:70,loss:10,spread:20,cap:5,stale:35});
  const runs=c.repeat(p);
  const lines=c.csv(p,runs).trim().split("\n");
  assert.equal(lines.length,181);
  const header=lines.shift().split(",");
  const pairs=new Set();
  for(const line of lines){
    const values=line.split(",");
    assert.equal(values.length,header.length);
    const row=Object.fromEntries(header.map((k,i)=>[k,values[i]]));
    pairs.add(row.seed+"-"+row.rule);
    for(const [k,n] of Object.entries(p)) near(Number(row[k]),n);
    near(Number(row.d20),runs.find(r=>r.seed===Number(row.seed)).values[row.rule].d20);
  }
  assert.equal(pairs.size,180);
});
