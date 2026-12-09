// Node >=18; run from repository root. Exploratory only.
const fs=require('node:fs');
function audit(csv){
const parse=l=>Array.from(l.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g),m=>(m[1]??m[2]).replace(/""/g,'"'));
const ls=csv.trim().split(/\r?\n/),h=parse(ls.shift()),all=ls.map(l=>{const v=parse(l);if(v.length!==h.length)throw Error("CSV width");return Object.fromEntries(v.map((x,i)=>[h[i],x]))}),r=all.filter(x=>x.response_type==="ligand_order"&&!x.primary_use.startsWith("QUARANTINE"));
const unique=a=>[...new Set(a)].sort(),mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function rank(a){a=a.map(x=>x.slice());let k=0;for(let j=0;j<a[0].length&&k<a.length;j++){let p=k;for(let i=k+1;i<a.length;i++)if(Math.abs(a[i][j])>Math.abs(a[p][j]))p=i;if(Math.abs(a[p][j])<1e-9)continue;[a[k],a[p]]=[a[p],a[k]];let d=a[k][j];a[k]=a[k].map(x=>x/d);for(let i=k+1;i<a.length;i++){let t=a[i][j];a[i]=a[i].map((x,z)=>x-t*a[k][z])}k++}return k}
const keys=["doi","metal","ligand","acid","acid_M","diluent"],design=[];for(let i=1;i<=keys.length;i++){let cols=keys.slice(0,i).flatMap(k=>unique(r.map(x=>x[k])).slice(1).map(v=>[k,v]));let p=1+cols.length,q=rank(r.map(x=>[1,...cols.map(([k,v])=>+(x[k]===v))]));design.push({added:keys[i-1],p,rank:q,nullity:p-q})}
const k=r.filter(x=>x.doi==="10.1039/D1RA07534A"),pairs=unique(k.map(x=>x.diluent)).map(d=>{let a=k.find(x=>x.diluent===d&&x.metal==="Eu"),b=k.find(x=>x.diluent===d&&x.metal==="Am");return {d,delta:+a.response_value-+b.response_value,verified:[a,b].every(x=>x.evidence_grade.startsWith("L2")),window:a.ligand_conc_range_M}});
const matched=Array.from({length:6},(_,i)=>{let n=["Pent","Hex","Hept","Oct","Non","Dec"][i];let a=pairs.find(x=>x.d===`1-${n}anol`),b=pairs.find(x=>x.d===`2-${n}anone`);if(!a.verified||!b.verified||a.window!==b.window)throw Error("pair gate");return b.delta-a.delta});
const loso=unique(r.map(x=>x.doi)).map(d=>{let tr=r.filter(x=>x.doi!==d),te=r.filter(x=>x.doi===d);return {doi:d,n:te.length,seenLigand:te.filter(x=>tr.some(y=>y.ligand===x.ligand)).length,exact:te.filter(x=>x.acid_M&&tr.some(y=>["metal","ligand","acid","acid_M","diluent"].every(k=>x[k]===y[k]))).length}});
const x=[-2,-1,0,1,2],one=x.map(t=>Math.exp(t)+2*Math.exp(3*t)),split=x.map(t=>Math.exp(t)+.5*Math.exp(3*t)+1.5*Math.exp(3*t));const error=Math.max(...one.map((v,i)=>Math.abs(v-split[i])));const curvature=x.map(t=>{let p=2*Math.exp(3*t)/(Math.exp(t)+2*Math.exp(3*t));return 4*p*(1-p)});const counterexample=x.map(t=>-2/(1+Math.exp(t))**2*Math.exp(t));if(r.length!==74||pairs.length!==23||design[5].rank!==49||error>1e-10||curvature.some(v=>v<0)||counterexample.some(v=>v>=0))throw Error("test failed");
return {n:all.length,eligible:r.length,design,matched,matchedMean:mean(matched),loso,synthetic:{x,duplicateStateMaxError:error,curvature,counterexample},tests:"PASS"};
}
console.log(JSON.stringify(audit(fs.readFileSync('outputs/u32_p0p1/slope_response_dataset.csv','utf8')),null,2));
