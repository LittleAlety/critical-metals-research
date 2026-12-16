import {solve} from "./u393_c12_stable_solver.mjs";
function validate(solve){
let seed=93217; const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let maxD=0,maxA=0,maxMinor=0,maxFDMinor=0;
const h=1e-5;
for(let t=0;t<1000;t++){
 const LT=.02+.3*rand(),phi=.2+2*rand(),acid=[{k:10**(4*rand()-2),n:1}];
 const metals=Array.from({length:4},()=>({total:.001+.08*rand(),states:Array.from({length:3},(_,i)=>({n:i+1,k:10**(8*rand()-2)}))}));
 const b=solve(LT,phi,metals,acid);
 const mu=metals.map(m=>{const a=m.states.map(s=>Math.log(s.k)+s.n*b.logL),v=a.map(x=>Math.exp(x-Math.max(...a)));return v.reduce((s,x,i)=>s+x*m.states[i].n,0)/v.reduce((s,x)=>s+x,0)});
 const N=b.metals.map((m,i)=>m.xs.reduce((s,x,j)=>s+x*metals[i].states[j].n,0));
 const R=mu.map(x=>N.map(y=>-x*y/b.der));
 const FD=R.map(()=>Array(4).fill(0));
 for(let k=0;k<4;k++){
 const perturb=d=>metals.map((m,i)=>({...m,total:m.total*Math.exp(i===k?d:0)}));
 const p=solve(LT,phi,perturb(h),acid),m=solve(LT,phi,perturb(-h),acid);
 for(let i=0;i<4;i++){FD[i][k]=(p.metals[i].logD-m.metals[i].logD)/(2*h);maxD=Math.max(maxD,Math.abs(FD[i][k]-R[i][k]));if(R[i][k]>0)throw Error("sign");}
 for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)maxA=Math.max(maxA,Math.abs(FD[i][k]-FD[j][k]-R[i][k]+R[j][k]));
 }
 for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)for(let k=0;k<4;k++)for(let l=k+1;l<4;l++){
 maxMinor=Math.max(maxMinor,Math.abs(R[i][k]*R[j][l]-R[i][l]*R[j][k]));
 maxFDMinor=Math.max(maxFDMinor,Math.abs(FD[i][k]*FD[j][l]-FD[i][l]*FD[j][k]));
 }
}
if(!(maxD<1e-6&&maxA<1e-6&&maxMinor<1e-10&&maxFDMinor<1e-5))throw Error("response validation failed");
return {cases:1000,maxD,maxA,maxMinor,maxFDMinor};
}
console.log(JSON.stringify(validate(solve),null,2));
