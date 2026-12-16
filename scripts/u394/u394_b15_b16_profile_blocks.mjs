function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).filter(r=>r[7]==='true').map(r=>({t:+r[1],h:+r[3],y:+r[4],e:+r[8]/100*+r[4]}));
if(rows.length!==58||rows.some(r=>!(r.t>0&&r.h>0&&r.e>0)))throw Error('invalid rows');
const pred=(r,x,eta)=>{let a=Math.exp(x[0])*r.h**eta,b=Math.exp(x[1])*r.h**(3*eta);return r.t*(a+3*b)/(1+a+b)};
function fit(rs,w,eta){let best;const loss=x=>rs.reduce((s,r)=>s+((pred(r,x,eta)-r.y)/(w?r.e:1))**2,0);
for(const start of [[-2,-4],[-12,-2],[2,-12],[-20,-20]]){let x=start.slice(),v=loss(x);for(let step=4;step>1e-5;step/=2){for(let j=0;j<300;j++){let changed=false;for(let i=0;i<2;i++)for(const d of [-1,1]){let z=x.slice();z[i]=Math.max(-32,Math.min(16,z[i]+d*step));let q=loss(z);if(q<v-1e-12){x=z;v=q;changed=true}}if(!changed)break}}if(!best||v<best.loss)best={x,loss:v}}return best}
const bands=[0,2,4,6,Infinity],grid=Array.from({length:31},(_,i)=>.5+i*.05);
return [true,false].map(w=>{const profile=grid.map(eta=>({eta,...fit(rows,w,eta)}));const folds=bands.slice(0,-1).map((lo,i)=>{const hi=bands[i+1],test=rows.filter(r=>r.h>=lo&&r.h<hi),train=rows.filter(r=>!(r.h>=lo&&r.h<hi));if(!test.length||!train.length)throw Error('empty fold');const base=fit(train,w,1),opt=grid.map(eta=>({eta,...fit(train,w,eta)})).reduce((a,b)=>a.loss<b.loss?a:b);const mae=(f,eta)=>test.reduce((s,r)=>s+Math.abs(pred(r,f.x,eta)-r.y),0)/test.length;return {lo,hi:hi===Infinity?null:hi,n:test.length,base:mae(base,1),adaptive:mae(opt,opt.eta),eta:opt.eta}});return {weighted:w,profile,folds,pooledBase:folds.reduce((s,r)=>s+r.n*r.base,0)/58,pooledAdaptive:folds.reduce((s,r)=>s+r.n*r.adaptive,0)/58}})}

import fs from 'node:fs';
console.log(JSON.stringify(analyze(fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8')),null,2));
