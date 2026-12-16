# U394 B25.3A4: charge-balanced ideal solver
Baseline blob 416b05848cdc47fd1ea2a61543d275ac7e2fe86e. Synthetic only. Neutral organic Ln(NO3)3 L_n (n=2,3), HNO3 L_n (n=1,2); aqueous free ions only. H is proton inventory, nitrate inventory N=H+3 sum(t). At fixed x, h=H/(1+phi*r*(B1*x+B2*x^2)); aqueous metal a_i=t_i/(1+phi*r^3*(K2*x^2+K3*x^3)). Charge residual r-h-3 sum(a_i) strictly increases in r, bracket [0,N]. Outer ligand balance solved by bisection. Global uniqueness follows from strict convexity of ideal log-concentration potential: sum of positive exponential species terms weighted by phase volumes minus inventory dot log activities; free species terms give positive definite Hessian. Eliminating metal, proton and nitrate log activities gives positive Schur complement for ligand response. Nitrate balance follows from charge and metal/proton balances; not an independent extra equation. No aqueous complexes or activity corrections. No empirical calibration.

Executed reproducible JS:
```js
function test(){
let seed=394;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let max=0,charge=0,iter=0;
for(let k=0;k<1000;k++){
const phi=10**(2*rnd()-1), L=.03+.47*rnd(), H=.1+5*rnd(), t=Array.from({length:2+Math.floor(5*rnd())},()=>.001+.08*rnd()), K=t.map(()=>[10**(6*rnd()-3),10**(6*rnd()-3)]), B=[10**(4*rnd()-2),10**(4*rnd()-2)];
// at fixed x solve nitrate using h=H/(1+phi*r*(B1*x+B2*x*x))
function state(x){let lo=0,hi=H+3*t.reduce((a,b)=>a+b,0);let r,h,m,c;
for(let j=0;j<65;j++){r=(lo+hi)/2;h=H/(1+phi*r*(B[0]*x+B[1]*x*x));m=K.map(([a,b],i)=>{let d2=r**3*a*x*x,d3=r**3*b*x**3;return [t[i]/(1+phi*(d2+d3)),d2,d3]});let g=r-h-3*m.reduce((s,v)=>s+v[0],0);if(g>0)hi=r;else lo=r;}
c=B.map((b,i)=>b*h*r*x**(i+1));let used=x+c[0]+2*c[1]+m.reduce((s,[a,d2,d3])=>s+a*(2*d2+3*d3),0);return {r,h,m,c,used};}
let lo=0,hi=L;for(let j=0;j<65;j++){let x=(lo+hi)/2;if(state(x).used>L)hi=x;else lo=x;}let s=state((lo+hi)/2);
let acid=s.h+phi*(s.c[0]+s.c[1]);let nitrate=s.r+phi*(s.c[0]+s.c[1]+3*s.m.reduce((a,[v,d2,d3])=>a+v*(d2+d3),0));max=Math.max(max,Math.abs(s.used-L),Math.abs(acid-H),Math.abs(nitrate-H-3*t.reduce((a,b)=>a+b,0)),...s.m.map(([a,b,c],i)=>Math.abs(a*(1+phi*(b+c))-t[i])));charge=Math.max(charge,Math.abs(s.r-s.h-3*s.m.reduce((a,v)=>a+v[0],0)));iter++;
}return {iter,max,charge};}
console.log(test());
```
Result: {"iter":1000,"max":1.887379141862766e-15,"charge":2.1094237467877974e-15}
Gate: maximum absolute residual <1e-10 M. PASS. No remote CI or independent data. PARTIALLY_SUPPORTED.
