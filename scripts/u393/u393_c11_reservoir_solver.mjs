function solve(LT,phi,metals,acid){
 const evalAt=l=>{let used=l,der=l,water=0,acidLoad=0;const out=[];
 for(const s of acid){const x=s.k*l**s.n;used+=s.n*x;der+=s.n*s.n*x;water+=s.w*x;acidLoad+=s.h*x;}
 for(const m of metals){const a=m.states.map(s=>s.k*l**s.n),D=a.reduce((x,y)=>x+y,0),aq=m.total/(1+phi*D),xs=a.map(v=>v*aq),N=xs.reduce((v,x,i)=>v+x*m.states[i].n,0),N2=xs.reduce((v,x,i)=>v+x*m.states[i].n**2,0);used+=N;der+=N2-phi*N*N/m.total||0;water+=xs.reduce((v,x,i)=>v+x*m.states[i].w,0);out.push({D,aq,org:aq*D});}
 return {l,used,der,water,acidLoad,metals:out};};
 let lo=0,hi=LT;for(let i=0;i<180;i++){const mid=(lo+hi)/2;if(evalAt(mid).used>LT)hi=mid;else lo=mid;}return evalAt((lo+hi)/2);
}
export {solve};
