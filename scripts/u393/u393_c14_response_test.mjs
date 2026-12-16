import {solve} from './u393_c12_stable_solver.mjs';
import assert from 'node:assert/strict';
function check(solve){
 let seed=43192;const u=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 let maxJ=0,maxAlpha=0,maxLoad=0;
 for(let i=0;i<1000;i++){
 const LT=.02+.5*u(),phi=.2+3*u(), metals=Array.from({length:3},()=>({total:.001+.1*u(),states:[1,2,3].map(n=>({n,k:10**(6*u()-2)}))})),acid=[{n:1,k:2*u(),h:1}];
 const a=solve(LT,phi,metals,acid),h=1e-5;
 const p=solve(LT*Math.exp(h),phi,metals,acid),m=solve(LT*Math.exp(-h),phi,metals,acid);
 const dt=(p.logL-m.logL)/(2*h),expected=LT/a.der;
 maxJ=Math.max(maxJ,Math.abs(dt/expected-1));
 const mu=j=>{const z=a.metals[j].probabilities.slice(1),sum=z.reduce((x,y)=>x+y,0);return z.reduce((x,y,k)=>x+y*metals[j].states[k].n,0)/sum};
 const alpha=x=>x.metals[0].logD-x.metals[1].logD;
 maxAlpha=Math.max(maxAlpha,Math.abs((alpha(p)-alpha(m))/(p.logL-m.logL)-(mu(0)-mu(1))));
 const mp=JSON.parse(JSON.stringify(metals)),mm=JSON.parse(JSON.stringify(metals));mp[0].total*=Math.exp(h);mm[0].total*=Math.exp(-h);
 const load=(solve(LT,phi,mp,acid).logL-solve(LT,phi,mm,acid).logL)/(2*h);
 const N=a.metals[0].xs.reduce((v,x,k)=>v+x*metals[0].states[k].n,0);
 maxLoad=Math.max(maxLoad,Math.abs(load+N/a.der));
 }
 return {cases:1000,maxJ,maxAlpha,maxLoad};
}
const result=check(solve);
assert.ok(result.maxJ<1e-6 && result.maxAlpha<1e-6 && result.maxLoad<1e-6);
console.log(JSON.stringify(result));
