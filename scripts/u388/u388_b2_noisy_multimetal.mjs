// Exploratory synthetic error propagation; simple mean-u pooling, not an MLE.
function experiment(){
 const n=[2,3,4],K=[[2000,20000,100000],[4000,7000,40000],[800,30000,200000]],a=.8,L=.1,p=1;
 const beta=K.map(k=>k.map((v,i)=>v*a**n[i]));
 const state=(u,b)=>{const t=b.map((v,i)=>v*u**n[i]);return [t.reduce((s,v)=>s+v,0),t.reduce((s,v,i)=>s+n[i]*v,0)]};
 function root(hi,g){let lo=0;for(let i=0;i<64;i++){let m=(lo+hi)/2;if(g(m)>0)hi=m;else lo=m;}return (lo+hi)/2;}
 let seed=38810;function uniform(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return (seed+.5)/4294967296;}
 function normal(){return Math.sqrt(-2*Math.log(uniform()))*Math.cos(2*Math.PI*uniform());}
 function quant(x,q){if(!x.length)return null;let s=x.slice().sort((a,b)=>a-b);let i=(s.length-1)*q,j=Math.floor(i);return s[j]+(s[Math.min(j+1,s.length-1)]-s[j])*(i-j);}
 const out=[];
 for(const c of [.0002,.001,.005,.02])for(const sb of [0,.02]){
  const C=[c,c,c],B=(u,b)=>b.reduce((s,k,i)=>{let [D,N]=state(u,k);return s+C[i]*N/(1+p*D)},0);
  const u=root(L,u=>a*(u-L)+B(u,beta)),D=beta.map(b=>state(u,b)[0]);
  let fail=0,invalid=0,est=[],spread=[];
  for(let r=0;r<1000;r++){
   const b=beta.map(k=>{const e=sb*normal();return k.map(v=>v*Math.exp(e))});
   const d=D.map(v=>v*Math.exp(.02*normal()));
   // Domain gate: each observed ratio must lie below its perturbed tracer limit.
   if(d.some((v,i)=>v>=state(L,b[i])[0])){fail++;continue;}
   const us=d.map((v,i)=>root(L,u=>state(u,b[i])[0]-v));
   const avg=us.reduce((s,v)=>s+v,0)/us.length;
   const ah=B(avg,b)/(L-avg),fh=1-ah;
   spread.push(Math.max(...us)-Math.min(...us));
   if(!(ah>0&&ah<=1)){invalid++;continue;}
   est.push(fh);
  }
  if(fail+invalid+est.length!==1000)throw Error("denominator mismatch");
  out.push({C_each_mM:c*1000,sigma_beta_logscale_per_metal:sb,replicates:1000,tracer_domain_fail:fail,nonphysical_pooled:invalid,physical:est.length,conditional_median_f:quant(est,.5),conditional_q025_f:quant(est,.025),conditional_q975_f:quant(est,.975),median_u_spread_M:quant(spread,.5)});
 }
 return out;
}
console.log(JSON.stringify(experiment(),null,2));
