// U388-B2-I/J: synthetic rare-earth shared-ligand model; no empirical fit.
function benchmark(){
 const n=[2,3,4], K=[[2000,20000,100000],[4000,7000,40000],[800,30000,200000]];
 const state=(x,k)=>{const t=k.map((v,i)=>v*x**n[i]);return {D:t.reduce((s,v)=>s+v,0),N:t.reduce((s,v,i)=>s+n[i]*v,0),M:t.reduce((s,v,i)=>s+n[i]**2*v,0)}};
 function root(hi,g){let lo=0;for(let i=0;i<90;i++){let m=(lo+hi)/2;if(g(m)>0)hi=m;else lo=m;}return (lo+hi)/2;}
 function forward(L,C,p,a,gamma=0,ks=K){
  const mass=x=>ks.reduce((s,k,i)=>{let t=state(x,k);return s+C[i]*t.N/(1+p*t.D)},0);
  const x=root(a*L,x=>x+(1+gamma)*mass(x)-a*L);
  return {x,D:ks.map(k=>state(x,k).D),B:mass(x)};
 }
 function inverse(L,C,p,b,D){
  const u=D.map((d,i)=>{if(!(d>0&&d<state(L,b[i]).D))throw Error("outside finite-load domain");return root(L,v=>state(v,b[i]).D-d);});
  const B=u.reduce((s,v,i)=>s+C[i]*state(v,b[i]).N/(1+p*D[i]),0);
  return {u,ahat:B/(L-u[0]),spread:Math.max(...u)-Math.min(...u)};
 }
 let count=0,maxA=0,maxU=0,maxGauge=0,maxJac=0,maxDet=0,maxMass=0;
 for(const a of [.4,.6,.8,1])for(const L of [.06,.1,.24,.4])for(const p of [.5,1,2])for(const C of [[.0002,.001,.005],[.002,.004,.001],[.005,.01,.02],[.02,.001,.003]]){
  const b=K.map(k=>k.map((v,i)=>v*a**n[i]));
  const r=forward(L,C,p,a), inv=inverse(L,C,p,b,r.D);
  maxA=Math.max(maxA,Math.abs(inv.ahat-a));maxU=Math.max(maxU,inv.spread);maxMass=Math.max(maxMass,Math.abs(r.x+r.B-a*L));count++;
  const gamma=.25;
  const a2=a/(1+gamma),k2=b.map(k=>k.map((v,i)=>v/a2**n[i]));
  const r1=forward(L,C,p,a,gamma),r2=forward(L,C,p,a2,0,k2);
  maxGauge=Math.max(maxGauge,...r1.D.map((d,i)=>Math.abs(Math.log(d/r2.D[i]))));
  const s=K.map(k=>state(r.x,k));const fx=1+s.reduce((v,t,j)=>v+C[j]*(t.M*(1+p*t.D)-p*t.N**2)/(r.x*(1+p*t.D)**2),0);
  const J=s.map(t=>s.map(v=>-t.N/t.D*v.N/(1+p*v.D)/(r.x*fx)));
  const h=1e-7;const fd=C.map((_,j)=>{const cp=C.map((v,i)=>v+(i===j?h:0)),cm=C.map((v,i)=>v-(i===j?h:0));let dp=forward(L,cp,p,a).D,dm=forward(L,cm,p,a).D;return dp.map((d,i)=>(Math.log(d)-Math.log(dm[i]))/(2*h));});
  maxJac=Math.max(maxJac,...J.flatMap((row,i)=>row.map((v,j)=>Math.abs(fd[j][i]-v)/Math.max(1,Math.abs(v)))));
  for(let i=0;i<3;i++)for(let k=i+1;k<3;k++)for(let j=0;j<3;j++)for(let l=j+1;l<3;l++){let v=fd[j][i]*fd[l][k],w=fd[l][i]*fd[j][k];maxDet=Math.max(maxDet,Math.abs(v-w)/Math.max(1,Math.abs(v),Math.abs(w)));}
 }
 if(count!==192||maxA>1e-9||maxU>1e-10||maxGauge>1e-10||maxJac>1e-5||maxDet>1e-5||maxMass>1e-12)throw Error("benchmark failed "+JSON.stringify({count,maxA,maxU,maxGauge,maxJac,maxDet,maxMass}));
 const a=.8,L=.1,C=[.002,.004,.001],p=1,b=K.map(k=>k.map((v,i)=>v*a**n[i])),r=forward(L,C,p,a);
 const mismatch=inverse(L,C,p,b,r.D.map((d,i)=>d*(i===1?Math.exp(.02):1))).spread;
 if(mismatch<1e-5)throw Error("consistency screen failed");
 return {count,maxA,maxU,maxGauge,maxJac,maxDet,maxMass,mismatch_2pct_M:mismatch};
}
console.log(JSON.stringify(benchmark(),null,2));
