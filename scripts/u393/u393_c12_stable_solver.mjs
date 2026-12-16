function solve(LT,phi,metals,acid){
 const valid=(v)=>Number.isFinite(v)&&v>=0;
 if(!valid(LT)||!Number.isFinite(phi)||phi<=0)throw Error("invalid inventory or phase ratio");
 for(const m of metals)if(!valid(m.total))throw Error("invalid metal total");
 for(const s of [...acid,...metals.flatMap(m=>m.states)])if(!valid(s.k)||!Number.isSafeInteger(s.n)||s.n<1||!valid(s.w??0)||!valid(s.h??0))throw Error("invalid state");
 const lp=Math.log(phi), logLT=Math.log(LT);
 const evaluate=t=>{
 let l=Math.exp(t),used=l,der=l,water=0,acidLoad=0;
 for(const s of acid){const x=Math.exp(Math.log(s.k)+s.n*t);used+=s.n*x;der+=s.n*s.n*x;water+=(s.w??0)?s.w*x:0;acidLoad+=(s.h??0)?s.h*x:0;}
 const out=metals.map(m=>{
 const logs=m.states.map(s=>Math.log(s.k)+s.n*t), a=[0,...logs.map(v=>v+lp)],max=Math.max(...a),z=a.map(v=>Math.exp(v-max)),sum=z.reduce((a,b)=>a+b,0),p=z.map(v=>v/sum),n=[0,...m.states.map(s=>s.n)],mu=p.reduce((v,x,i)=>v+x*n[i],0),variance=p.reduce((v,x,i)=>v+x*(n[i]-mu)**2,0);
 const xs=p.slice(1).map(v=>m.total===0?0:Math.exp(Math.log(m.total)-lp+Math.log(v)));
 const N=xs.reduce((v,x,i)=>v+x*n[i+1],0);used+=N;der+=m.total===0?0:Math.exp(Math.log(m.total)-lp+Math.log(variance));water+=xs.reduce((v,x,i)=>v+((m.states[i].w??0)?x*m.states[i].w:0),0);
 const dmax=Math.max(...logs),logD=dmax===-Infinity?-Infinity:dmax+Math.log(logs.reduce((v,x)=>v+Math.exp(x-dmax),0));
 return {D:Math.exp(logD),logD,aq:m.total*p[0],org:xs.reduce((a,b)=>a+b,0),xs,probabilities:p};
 });
 return {l,logL:t,used,der,water,acidLoad,metals:out};
 };
 if(LT===0)return evaluate(-Infinity);
 let hi=logLT,lo=hi-1;
 while(evaluate(lo).used>LT){lo=hi-2*(hi-lo);if(!Number.isFinite(lo))throw Error("bracket failed");}
 for(let i=0;i<256;i++){const mid=lo+(hi-lo)/2;if(mid===lo||mid===hi)break;if(evaluate(mid).used>LT)hi=mid;else lo=mid;}
 const candidates=[evaluate(lo),evaluate(hi)].filter(x=>Number.isFinite(x.used));const result=candidates.reduce((a,b)=>Math.abs(a.used-LT)<=Math.abs(b.used-LT)?a:b);
 if(Math.abs(result.used/LT-1)>1e-10||!Number.isFinite(result.der)||!Number.isFinite(result.water)||!Number.isFinite(result.acidLoad))throw Error("nonfinite or unconverged equilibrium");
 return result;
}
export {solve};
