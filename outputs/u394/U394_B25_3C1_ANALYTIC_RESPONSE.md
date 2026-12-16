# U394 B25.3C1: charge-balanced analytical response
Baseline solver blob de16d424e9b6b31a5bada8a561d7ee340b73c7b5. Synthetic only.
For reduced residuals F=ligand balance and G=charge balance, use z=(ln x,ln r). h is eliminated via proton balance. J=-g_z (F,G)_z^{-1}(F,G)_t, where row g_z=(nbar_i,3). Hence rank(J)<=2. For log selectivity relative to any reference metal, the nitrate term cancels exactly; the centered response has rank <=1 even though the distribution response can have rank 2. This is conditional on common nitrate exponent 3, no aqueous complexes, ideal activities and fixed feed H,L,phi. The perturbation adds metal nitrate, not metal alone. Derivatives below include the derivative of mean ligand stoichiometry (variance of n). No claim of empirical validation.

Executed JS:
```js
function run(){
let seed=395;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let maxErr=0,maxSelect=0,maxRank=0,maxCharge=0,count=0;
for(let k=0;k<250;k++){
const phi=10**(2*rnd()-1),L=.03+.47*rnd(),H=.1+5*rnd(),t=Array.from({length:3+Math.floor(4*rnd())},()=>.001+.08*rnd()),K=t.map(()=>[10**(6*rnd()-3),10**(6*rnd()-3)]),B=[10**(4*rnd()-2),10**(4*rnd()-2)];
function state(x,r,T){let h=H/(1+phi*r*(B[0]*x+B[1]*x*x)),c=B.map((b,i)=>b*h*r*x**(i+1)),m=K.map(([a,b],i)=>{let d2=r**3*a*x*x,d3=r**3*b*x**3,D=d2+d3,n=(2*d2+3*d3)/D,f=phi*D/(1+phi*D);return {D,n,f,a:T[i]*(1-f),v:d2*d3/D**2}});return {x,r,h,c,m,F:x+c[0]+2*c[1]+m.reduce((s,v,i)=>s+T[i]*v.f*v.n/phi,0)-L,G:r-h-3*m.reduce((s,v)=>s+v.a,0)}}
function solve(T){function inner(x){let lo=0,hi=H+3*T.reduce((a,b)=>a+b,0);for(let j=0;j<55;j++){let r=(lo+hi)/2;if(state(x,r,T).G>0)hi=r;else lo=r;}return state(x,(lo+hi)/2,T)}let lo=0,hi=L;for(let j=0;j<55;j++){let x=(lo+hi)/2;if(inner(x).F>0)hi=x;else lo=x;}return inner((lo+hi)/2)}
let s=solve(t),{x,r,h,c,m}=s;let hx=-phi*(c[0]+2*c[1])*h/H,hr=-phi*(c[0]+c[1])*h/H;
let A=x+c[0]+4*c[1]+(c[0]+2*c[1])*hx/h,Bb=(c[0]+2*c[1])*(1+hr/h),C=-hx,E=r-hr;
for(let i=0;i<t.length;i++){let {n,f,v}=m[i],w=t[i]*f*(1-f);A+=(w*n*n+t[i]*f*v)/phi;Bb+=3*w*n/phi;C+=3*w*n;E+=9*w;}
let det=A*E-Bb*C,J=m.map(()=>[]);for(let j=0;j<t.length;j++){let u=m[j].f*m[j].n/phi,v=-3*(1-m[j].f),dx=(-E*u+Bb*v)/det,dr=(C*u-A*v)/det;let step=t[j]*1e-4,T=t.slice();T[j]+=step;let plus=solve(T);T[j]-=2*step;let minus=solve(T);for(let i=0;i<t.length;i++){let a=m[i].n*dx+3*dr,b=(Math.log(plus.m[i].D)-Math.log(minus.m[i].D))/(2*step);J[i][j]=a;maxErr=Math.max(maxErr,Math.abs(a-b)/(1+Math.abs(a)));count++;if(i>0){let aa=(m[i].n-m[0].n)*dx,bb=(Math.log(plus.m[i].D/plus.m[0].D)-Math.log(minus.m[i].D/minus.m[0].D))/(2*step);maxSelect=Math.max(maxSelect,Math.abs(aa-bb)/(1+Math.abs(aa)));}}}
for(let i=1;i<t.length;i++)for(let j=1;j<t.length;j++){let a=J[i][j]-J[0][j],b=J[i][0]-J[0][0];for(let l=1;l<t.length;l++){let c=J[l][j]-J[0][j],d=J[l][0]-J[0][0];maxRank=Math.max(maxRank,Math.abs(a*d-b*c)/(1+Math.abs(a*d)+Math.abs(b*c)));}}maxCharge=Math.max(maxCharge,Math.abs(s.G));
}return {cases:250,count,maxErr,maxSelect,maxRank,maxCharge};}
console.log(run());
```
Result: {"cases":250,"count":5395,"maxErr":2.286106048524782e-7,"maxSelect":4.724755964695561e-8,"maxRank":1.8539213022637098e-14,"maxCharge":9.71445146547012e-16}
Gates: normalized derivative and selectivity errors <1e-5, centered minors <1e-10, charge <1e-10. PASS. No remote CI, no new experimental data. PARTIALLY_SUPPORTED.
