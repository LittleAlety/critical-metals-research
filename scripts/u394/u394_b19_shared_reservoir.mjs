import fs from 'node:fs';
function analyze(csv){
const Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const d=csv.trim().split(/\r?\n/).slice(1).map(l=>{const [id,e,w,x]=l.split(",");return {id,e,w:+w,x:+x,z:Z[e]-63}}).filter(r=>r.x>0);
const models=["linear","element","sat","shared","plateau","combined"];
function fit(t,b,m){
let best={s:Infinity};
const ks=["sat","shared","combined"].includes(m)?Array.from({length:121},(_,i)=>Math.exp(-5+i*.1)).concat(0):[0];
const as=["shared","plateau","combined"].includes(m)?Array.from({length:81},(_,i)=>-.4+i*.01):[0];
for(const k of ks)for(const a of as){
const f=r=>{const z=m==="plateau"?Math.min(r.z,0):r.z;const v=Math.exp(a*z);return m==="shared"?r.x*v/(1+k*r.x*v):r.x*v/(1+k*r.x)};
let u=0,v=0,q=0,h=0,j=0;
for(const r of t){const g=f(r),y=r.w-b;u+=g*g;v+=g*y;q+=g*g*r.z;h+=g*g*r.z*r.z;j+=g*r.z*y}
let n=v/u,p=0;if(m==="element"){p=(u*j-q*v)/(u*h-q*q);n=(v-q*p)/u}
if(n<=0|| (m==="element"&&[ -6,6].some(z=>n+p*z<=0)))continue;
const s=t.reduce((s,r)=>s+(b+f(r)*(n+p*r.z)-r.w)**2,0);
if(s<best.s)best={s,k,a,n,p};
}
return best;
}
function pred(r,b,m,p){const v=Math.exp(p.a*(m==="plateau"?Math.min(r.z,0):r.z));return b+r.x*v*(p.n+p.p*r.z)/(1+p.k*r.x*(m==="shared"?v:1))}
const out=[];
for(const b of [.046,.047])for(const m of models){
const full=fit(d,b,m);
const groups=[...new Set(d.map(r=>r.e))];
const folds=groups.map(e=>{const t=d.filter(r=>r.e!==e),p=fit(t,b,m);const rows=d.filter(r=>r.e===e).map(r=>({id:r.id,error:pred(r,b,m,p)-r.w}));return {e,p,rows}});
const rows=folds.flatMap(f=>f.rows);
out.push({b,m,full,trainMAE:d.reduce((s,r)=>s+Math.abs(pred(r,b,m,full)-r.w),0)/d.length,looMAE:rows.reduce((s,r)=>s+Math.abs(r.error),0)/rows.length,folds});
}return out;
}
console.log(JSON.stringify(analyze(fs.readFileSync(process.argv[2] || 'data/transcribed/baldwin2018_table_s4_water_loading.csv','utf8')),null,2));
