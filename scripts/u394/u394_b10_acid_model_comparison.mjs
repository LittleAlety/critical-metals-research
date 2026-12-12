function analyze(csv){
const [h,...ls]=csv.trim().split(/\r?\n/);const rows=ls.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v]))).filter(r=>r.used_in_fitting==='true').map(r=>({s:r.series,t:+r.todga_M,a:+r.hno3_aq_equilibrium_M,y:+r.hno3_org_equilibrium_M,e:+r.estimated_error_pct/100*+r.hno3_org_equilibrium_M}));
const models=[
['single',2,(a,t,p)=>t*a*p[0]/(1+a*p[0])],
['single_background',2,(a,t,p)=>t*a*p[0]/(1+a*p[0])+p[1]*a],
['two_acid',2,(a,t,p)=>{let u=p[0]*a,v=p[1]*a*a;return t*(u+2*v)/(1+u+v)}],
['three_acid',3,(a,t,p)=>{let u=p[0]*a,v=p[1]*a*a,w=p[2]*a*a*a;return t*(u+2*v+3*w)/(1+u+v+w)}],
['two_acid_background',3,(a,t,p)=>{let u=p[0]*a,v=p[1]*a*a;return t*(u+2*v)/(1+u+v)+p[2]*a}]
];models[0][1]=1;
function fit(m,rs,weighted){let best;const loss=x=>rs.reduce((s,r)=>s+((m[2](r.a,r.t,x.map(Math.exp))-r.y)/(weighted?r.e:1))**2,0);
for(let j=0;j<9;j++){let x=Array.from({length:m[1]},(_,i)=>-6+((j*7+i*5)%9)*1.5),v=loss(x);for(let step=2;step>1e-5;step*=.5){for(let iter=0;iter<200;iter++){let improved=false;for(let i=0;i<x.length;i++)for(const d of [-1,1]){let z=x.slice();z[i]=Math.max(-24,Math.min(16,z[i]+d*step));let q=loss(z);if(q<v-1e-12){x=z;v=q;improved=true}}if(!improved)break}}if(!best||v<best.loss)best={p:x.map(Math.exp),loss:v};}return best;}
const score=(m,p,rs)=>({n:rs.length,mae:rs.reduce((s,r)=>s+Math.abs(m[2](r.a,r.t,p)-r.y),0)/rs.length,rmse:Math.sqrt(rs.reduce((s,r)=>s+(m[2](r.a,r.t,p)-r.y)**2,0)/rs.length)});
return {n:rows.length,results:[true,false].flatMap(weighted=>models.map(m=>{let f=fit(m,rows,weighted);return {model:m[0],weighted,parameters:f.p,loss:f.loss,train:score(m,f.p,rows),held:[...new Set(rows.map(r=>r.s))].map(s=>{let f=fit(m,rows.filter(r=>r.s!==s),weighted);return {series:s,...score(m,f.p,rows.filter(r=>r.s===s))}})}}))};}
import fs from 'node:fs';
const result=analyze(fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8')); if(result.n!==58)throw Error('Unexpected denominator'); console.log(JSON.stringify(result,null,2));
