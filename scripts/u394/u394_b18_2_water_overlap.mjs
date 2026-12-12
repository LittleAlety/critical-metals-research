export function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{const [id,e,w,x]=l.split(',');return {id,e,w:+w,x:+x}}).filter(r=>r.x>0);
const elements=['La','Pr','Sm','Gd','Dy','Tm'], Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
function fit(rs,b,model){let best=null;for(const k of model==='sat'?[0,...Array.from({length:401},(_,i)=>10**(-2+i/100))]:[0]){
const f=r=>model==='sat'?r.x/(1+k*r.x):r.x;
const u=rs.map(f),v=rs.map(r=>model==='trend'?r.x*(Z[r.e]-63):0),y=rs.map(r=>r.w-b);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const A=dot(u,u),B=dot(u,v),C=dot(v,v),D=dot(u,y),E=dot(v,y);
const slope=model==='trend'?(D*C-E*B)/(A*C-B*B):D/A, t=model==='trend'?(A*E-B*D)/(A*C-B*B):0;
const pred=r=>b+slope*f(r)+t*r.x*(Z[r.e]-63);
const sse=rs.reduce((s,r)=>s+(pred(r)-r.w)**2,0);
if(!best||sse<best.sse)best={k,slope,t,sse,pred};
}return best;}
const results=[];
for(const b of [.046,.047]){
const cap=rows.filter(r=>r.w-b-3*r.x>1e-12).length;
const overlap=rows.filter(r=>r.x>=.007&&r.x<=.016);
const local=elements.map(e=>{const rs=overlap.filter(r=>r.e===e);return {e,n:rs.length,ratio:mean(rs.map(r=>(r.w-b)/r.x))}});
for(const model of ['linear','sat','trend']){
const full=fit(rows,b,model), folds=elements.map(e=>{const test=rows.filter(r=>r.e===e),f=fit(rows.filter(r=>r.e!==e),b,model);return {e,n:test.length,mae:mean(test.map(r=>Math.abs(f.pred(r)-r.w))),k:f.k,slope:f.slope,t:f.t}});
results.push({b,cap,local,model,full:{k:full.k,slope:full.slope,t:full.t,sse:full.sse},mae:folds.reduce((s,f)=>s+f.n*f.mae,0)/rows.length,folds});
}}
return results;
}
import {readFileSync} from 'node:fs';
console.log(JSON.stringify(analyze(readFileSync('data/transcribed/baldwin2018_table_s4_water_loading.csv','utf8')),null,2));
