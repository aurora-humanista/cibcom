"use strict";
// node rodar.cjs [pasta-de-saida]
// Sem pasta de saída, apenas mostra os resultados. Não substitui arquivos existentes.
const fs = require("node:fs");
const path = require("node:path");
const c = require("./modelo.js");
const folder = process.argv[2];
const daily = [], paired = [];
const fmt = n => Number(n.toFixed(8));
function store(name,text) {
  if (!folder) return;
  fs.mkdirSync(folder,{recursive:true});
  fs.writeFileSync(path.join(folder,name),text,{flag:"wx"});
}
for(const [id,example] of Object.entries(c.examples)){
  const p=c.parameters(example.p);
  const fixed=c.day(p);
  const sims=c.repeat(p);
  for(const rule of c.keys){
    daily.push({case:id, ...p, rule,...fixed[rule]});
    if(rule==="plan") continue;
    for(const metric of ["d20","all","volume","incidence","worst","lost","moved"]){
      paired.push({case:id,rule,metric,...c.compare(sims,rule,metric)});
    }
  }
  const flat=c.compare(sims,"flat");
  console.log(`${example.name}: Δ de falta do quinto mais pobre, contrato por unidade menos cobertura = ${fmt(flat.mean)} p.p.`);
}
for(const [name,rows] of [["dia.csv",daily],["pares.csv",paired]]) {
  const keys=Object.keys(rows[0]);
  const body=rows.map(row=>keys.map(k=>typeof row[k]==="number"?fmt(row[k]):row[k]).join(","));
  store(name,keys.join(",")+"\n"+body.join("\n")+"\n");
}
