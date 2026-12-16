export function run(csv){
const Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{const [id,e,w,x]=l.split(',');return {id,e,z:Z[e],w:+w,x:+x}}).filter(r=>r.z);
if(rows.length!==29||new Set(rows.map(r=>r.id)).size!==29)throw Error('input contract');
const es=Object.keys(Z), mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function fit(rs,b,c,kind){let best;
for(let j=0;j<=200;j++){const a=j*.0025;const f=r=>r.x*Math.exp(a*(kind==='smooth'?-Math.log1p(Math.exp((c-r.z)/1.5))*1.5:Math.min(r.z-c,0)));
const v=rs.reduce((s,r)=>s+f(r)*(r.w-b),0)/rs.reduce((s,r)=>s+f(r)**2,0);
const pred=r=>b+v*f(r),loss=mean(rs.map(r=>(pred(r)-r.w)**2));
if(!best||loss<best.loss)best={a,v,c,kind,loss,pred};}return best;}
function choose(rs,b,kind){let best;for(let c=59;c<=67;c++){const m=fit(rs,b,c,kind);if(!best||m.loss<best.loss)best=m;}return best;}
const out=[];
for(const b of [.046,.047])for(const mode of ['fixed','selected','smooth']){const folds=[];
for(const e of es){const train=rows.filter(r=>r.e!==e),test=rows.filter(r=>r.e===e);const m=mode==='fixed'?fit(train,b,63,'hard'):choose(train,b,mode==='smooth'?'smooth':'hard');const {pred,...params}=m;folds.push({e,params,errors:test.map(r=>Math.abs(pred(r)-r.w))});}
out.push({b,mode,mae:mean(folds.flatMap(f=>f.errors)),macro:mean(folds.map(f=>mean(f.errors))),folds});}
return out;}

// CLI: node script.mjs input.csv
import {readFileSync} from 'node:fs';
if(process.argv[2]) console.log(JSON.stringify(run(readFileSync(process.argv[2],'utf8')),null,2));
