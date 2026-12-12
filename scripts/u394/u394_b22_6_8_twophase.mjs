// U394 B22.6-8: synthetic ideal neutral two-phase model; no experimental calibration.
// Amounts in mol, volumes in L, concentrations relative to 1 M.
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const logsum=a=>{const m=Math.max(...a);return m+Math.log(a.reduce((s,x)=>s+Math.exp(x-m),0))};
function solve(T,va,vo,k){
 const n=T.length, active=T.map((x,i)=>x>0?i:-1).filter(i=>i>=0);
 const rows=[];
 for(let i=0;i<n;i++)for(const [phase,v,p] of [['aq',va,i===3?.01:1],['org',vo,i===3?1:.01]])rows.push({phase,v,logk:Math.log(p),s:T.map((_,j)=>+(i===j))});
 for(let i=0;i<2;i++)for(const [l,w,h,f] of [[3,0,0,1],[3,2,0,.7],[2,1,0,.1],[3,4,1,.2]]){let s=[0,0,h,l,w];s[i]=1;rows.push({phase:'org',v:vo,logk:Math.log(k*f*(i+1)),s})}
 rows.push({phase:'org',v:vo,logk:Math.log(2),s:[0,0,1,1,1]});
 const live=rows.filter(r=>r.s.every((x,i)=>!x||T[i]>0));
 let u=T.map(x=>x>0?Math.log(x/(va+vo)):0);
 const logs=()=>live.map(r=>Math.log(r.v)+r.logk+dot(r.s,u));
 // Exact coordinate minimization by monotone scalar bisection, no dynamic import.
 let err=0,iter=0;
 for(;iter<30000;iter++){
 for(const i of active){
 const a=logs(), idx=live.map((r,j)=>r.s[i]?j:-1).filter(j=>j>=0);
 const F=d=>logsum(idx.map(j=>a[j]+Math.log(live[j].s[i])+live[j].s[i]*d))-Math.log(T[i]);
 let lo=-1,hi=1;while(F(lo)>0)lo*=2;while(F(hi)<0)hi*=2;
 for(let b=0;b<45;b++){let m=(lo+hi)/2;if(F(m)>0)hi=m;else lo=m}u[i]+=(lo+hi)/2;
 }
 const a=logs();err=Math.max(0,...active.map(i=>Math.abs(Math.expm1(logsum(live.flatMap((r,j)=>r.s[i]?[a[j]+Math.log(r.s[i])]:[]))-Math.log(T[i])))));
 if(err<1e-9)break;
 }
 const amounts=live.map((r,j)=>Math.exp(logs()[j]));
 const phase=p=>T.map((_,i)=>live.reduce((s,r,j)=>s+(r.phase===p?r.s[i]*amounts[j]:0),0));
 return {err,iter,aq:phase('aq'),org:phase('org')};
}
function run(){let count=0,fail=0,maxErr=0,maxIter=0,worst=null;
 for(const a of [0,.02,.2])for(const b of [0,.03])for(const l of [0,.1,.5])for(const w of [0,.1])for(const v of [.2,1,5])for(const k of [1e-8,1,1e8]){
 const T=[a,b,.03,l,w],r=solve(T,1,v,k);count++;maxErr=Math.max(maxErr,r.err);maxIter=Math.max(maxIter,r.iter);
 if(r.err>=1e-9||!T.every((x,i)=>Math.abs(r.aq[i]+r.org[i]-x)<=1e-9*Math.max(x,1e-12))){fail++;worst={T,v,k,r}}
 }return {count,fail,maxErr,maxIter,worst}}

// Executed synthetic regression result: {"count":324,"fail":0,"maxErr":9.97165904905938e-10,"maxIter":481,"worst":null}
const result=run();console.log(JSON.stringify(result));if(result.fail)throw Error('regression failure');
