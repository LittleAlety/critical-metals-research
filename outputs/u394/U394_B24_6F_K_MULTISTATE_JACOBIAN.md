# U394 B24.6F–K: multistate competition response audit

Baseline: d9dcf7b74a80f7bff8a6340f4c9263f20c56bb70. Synthetic validation, not experimental evidence.

For phi=Vorg/Vaq, t per aqueous volume, Z_i=sum K_in x^n, u_i=E[n], f_i=Z_i/(1+phi Z_i), m_i=t_i f_i. Closure L=x+sum m_i u_i. H=dL/dln x=x+sum m_i(Var(n)+u_i^2/(1+phi Z_i))>0. For positive integer n and positive L, unique root in (0,L]. J_ij=d ln D_i/dt_j=-u_i u_j f_j/H, rank <=1, nonpositive entries. Selection derivative J_ik-J_jk. General q-reservoir implicit closure F(z,t)=0 with invertible F_z and D depending on t only via z: J=-D_z F_z^{-1} F_t, rank <=q (D here denotes log distribution vector). Direct dependence on t invalidates bound; observed rank is local, not rank of pooled finite differences. Rank <=q does not identify q. Noise and coordinate uncertainty must be assessed independently.

Executed deterministic results:
```json
{
  "cases": 1000,
  "checks": 29692,
  "maxClosure": 1.6653345369377348e-16,
  "maxFD": 6.693713812739792e-7,
  "maxMinor": 6.897463908678024e-16,
  "maxPositive": 0,
  "maxSelect": 2.970170122291343e-7
}
```

Finite difference error normalized by 1+abs(analytic); minor error normalized by 1+abs(first product). Gates closure <1e-12, FD <1e-4. No CI. No experimental validation. Next: obtain independent mixed-metal perturbation data with matched operating point and phase ratio.

```js
function audit(){
let seed=394;function r(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
let maxClosure=0,maxFD=0,maxMinor=0,maxPositive=0,maxSelect=0,checks=0;
for(let k=0;k<1000;k++){
let q=2+Math.floor(r()*7),phi=10**(2*r()-1),L=.03+.47*r(),t=Array.from({length:q},()=>.001+.08*r()),K=t.map(()=>Array.from({length:3},()=>10**(6*r()-1)));
function state(x,T){let z=K.map(a=>a.reduce((s,v,j)=>s+v*x**(j+1),0)),u=K.map((a,i)=>a.reduce((s,v,j)=>s+(j+1)*v*x**(j+1),0)/z[i]),v=K.map((a,i)=>a.reduce((s,b,j)=>s+((j+1)-u[i])**2*b*x**(j+1),0)/z[i]),f=z.map(d=>d/(1+phi*d)),m=f.map((d,i)=>d*T[i]);return {z,u,f,g:x+m.reduce((s,b,i)=>s+b*u[i],0),H:x+m.reduce((s,b,i)=>s+b*(v[i]+u[i]**2/(1+phi*z[i])),0)}}
function solve(T){let a=0,b=L;for(let j=0;j<80;j++){let x=(a+b)/2;if(state(x,T).g>L)b=x;else a=x}return state((a+b)/2,T)}
let s=solve(t);maxClosure=Math.max(maxClosure,Math.abs(s.g-L));let J=s.u.map(u=>s.u.map((v,j)=>-u*v*s.f[j]/s.H));
for(let j=0;j<q;j++){let h=1e-6*t[j],a=t.slice(),b=t.slice();a[j]+=h;b[j]-=h;let A=solve(a),B=solve(b);for(let i=0;i<q;i++){let fd=(Math.log(A.z[i])-Math.log(B.z[i]))/(2*h);maxFD=Math.max(maxFD,Math.abs(fd-J[i][j])/(1+Math.abs(J[i][j])));maxPositive=Math.max(maxPositive,J[i][j]);checks++;}maxSelect=Math.max(maxSelect,Math.abs((Math.log(A.z[0]/A.z[1])-Math.log(B.z[0]/B.z[1]))/(2*h)-(J[0][j]-J[1][j]))/(1+Math.abs(J[0][j]-J[1][j])))}
for(let i=1;i<q;i++)for(let j=1;j<q;j++)maxMinor=Math.max(maxMinor,Math.abs(J[0][0]*J[i][j]-J[i][0]*J[0][j])/(1+Math.abs(J[0][0]*J[i][j])));
}
return {cases:1000,checks,maxClosure,maxFD,maxMinor,maxPositive,maxSelect}}
console.log(audit());
```
