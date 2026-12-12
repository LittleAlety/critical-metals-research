export function audit(csv){
const Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{const [id,e,w,x]=l.split(',');return {id,e,w:+w,x:+x,z:Z[e]}}).filter(r=>r.z);
if(rows.length!==29||new Set(rows.map(r=>r.id)).size!==29)throw Error('unexpected input');
const block=r=>r.x<=.01?0:r.x<=.025?1:2;
const models=['constant','linear','saturation','adaptive_hinge','smooth'];
function fit(train,b,m){
let best={s:Infinity};
function trial(f,g=null,params={}){
let aa=0,ab=0,bb=0,ay=0,by=0;
for(const r of train){const a=f(r),v=g?g(r):0,y=r.w-b;aa+=a*a;ab+=a*v;bb+=v*v;ay+=a*y;by+=v*y;}
const det=aa*bb-ab*ab;if(g&&det<=1e-18)return;
const p=g?(ay*bb-by*ab)/det:ay/aa,q=g?(by*aa-ay*ab)/det:0;
const pred=r=>b+p*f(r)+(g?q*g(r):0);
const s=train.reduce((t,r)=>t+(pred(r)-r.w)**2,0);
if(s<best.s)best={s,p,q,pred,params};
}
if(m==='constant')trial(r=>r.x);
if(m==='linear')trial(r=>r.x,r=>r.x*(r.z-63));
if(m==='saturation')for(let i=0;i<=200;i++){const k=i===0?0:Math.exp(-5+(i-1)*12/199);trial(r=>r.x/(1+k*r.x),null,{k});}
if(m==='adaptive_hinge'||m==='smooth')for(let c=59;c<=67;c++)for(let i=0;i<=200;i++){const a=i*.0025;trial(r=>r.x*Math.exp(a*(m==='smooth'?-1.5*Math.log1p(Math.exp((c-r.z)/1.5)):Math.min(r.z-c,0))),null,{c,a});}
return best;
}
const results=[];
for(const b of [.046,.047])for(const mode of ['element','block','double'])for(const m of models){
const predictions=[],folds=[];
const groups=[...new Set(rows.map(r=>mode==='element'?r.e:mode==='block'?String(block(r)):r.e+':'+block(r)))];
for(const key of groups){
const [e,k]=key.split(':');
const test=rows.filter(r=>mode==='element'?r.e===key:mode==='block'?block(r)===+key:r.e===e&&block(r)===+k);
const train=rows.filter(r=>mode==='element'?r.e!==key:mode==='block'?block(r)!==+key:r.e!==e&&block(r)!==+k);
if(!train.length||!test.length)throw Error('empty fold');
const f=fit(train,b,m);
for(const r of test)predictions.push({id:r.id,element:r.e,block:block(r),observed:r.w,predicted:f.pred(r)});
folds.push({key,nTrain:train.length,nTest:test.length,params:f.params,p:f.p,q:f.q});
}
if(predictions.length!==29||new Set(predictions.map(r=>r.id)).size!==29)throw Error('coverage');
const mae=predictions.reduce((s,r)=>s+Math.abs(r.predicted-r.observed),0)/29;
results.push({b,mode,m,mae,folds,predictions});
}
return results;
}

import {readFileSync} from 'node:fs';
if(process.argv[2]) console.log(JSON.stringify(audit(readFileSync(process.argv[2],'utf8')),null,2));
