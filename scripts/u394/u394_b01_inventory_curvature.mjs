import assert from 'node:assert/strict';
// Independent activity coordinates x; analytical inventory T = sum nu*c.
// Synthetic positive ideal species only.
const nu=[[1,0],[0,1],[1,1],[2,1],[1,2]], b=[0,0,-1,-2,-2];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const sum=a=>a.reduce((s,v)=>s+v,0);
const solve=(A,v)=>{const d=A[0][0]*A[1][1]-A[0][1]*A[1][0];assert(d>0);return [(A[1][1]*v[0]-A[0][1]*v[1])/d,(-A[1][0]*v[0]+A[0][0]*v[1])/d]};
function state(x){const c=nu.map((n,i)=>Math.exp(b[i]+dot(n,x)));return {c,T:[0,1].map(i=>sum(c.map((v,k)=>v*nu[k][i]))),J:[0,1].map(i=>[0,1].map(j=>sum(c.map((v,k)=>v*nu[k][i]*nu[k][j]))))}}
function invert(T,x){x=x.slice();for(let i=0;i<60;i++){const s=state(x),r=T.map((v,k)=>v-s.T[k]);if(Math.max(...r.map(Math.abs))<1e-13)return x;const d=solve(s.J,r);x=x.map((v,k)=>v+d[k]);}throw Error('closure failed')}
const org=[[2,0],[3,1]],aq=[[0,0],[0,1]];
function moments(n,x){const w=n.map(v=>Math.exp(dot(v,x))),z=sum(w),p=w.map(v=>v/z),m=[0,1].map(i=>sum(p.map((v,k)=>v*n[k][i])));return {f:Math.log(z),m,C:[0,1].map(i=>[0,1].map(j=>sum(p.map((v,k)=>v*(n[k][i]-m[i])*(n[k][j]-m[j])))))}}
function f(x){return moments(org,x).f-moments(aq,x).f}
let maxError=0,negative=0;
for(let k=0;k<100;k++){const x=[-3+2*(k%10)/9,-3+2*Math.floor(k/10)/9],s=state(x),o=moments(org,x),a=moments(aq,x),g=o.m.map((v,i)=>v-a.m[i]),H=o.C.map((r,i)=>r.map((v,j)=>v-a.C[i][j]));
for(const v of [[1,0],[0,1],[1,1],[1,-1]]){const t=s.T.map((z,i)=>z*v[i]),u=solve(s.J,t),r=s.T.map((z,i)=>z*v[i]**2-sum(s.c.map((c,j)=>c*nu[j][i]*dot(nu[j],u)**2))),acc=solve(s.J,r),pred=dot(u,H.map(row=>dot(row,u)))+dot(g,acc);
const h=0.001,fp=f(invert(s.T.map((z,i)=>z*Math.exp(h*v[i])),x)),fm=f(invert(s.T.map((z,i)=>z*Math.exp(-h*v[i])),x)),fd=(fp-2*f(x)+fm)/h**2;maxError=Math.max(maxError,Math.abs(fd-pred));if(pred< -1e-6)negative++;}}
assert(maxError<1e-5);assert(negative>0);
console.log(JSON.stringify({status:'SYNTHETIC_ONLY',directions:400,maxError,negative},null,2));
