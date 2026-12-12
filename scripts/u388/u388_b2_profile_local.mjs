// U388-B2: local sensitivity of acid fraction after profiling log coefficients.
// Synthetic only. phi = organic/aqueous volume ratio.
const ns=[2,3,4], ks=[2000,20000,100000], f=.2;
function pred(L,C,phi,k=ks,a=f){
 let lo=0,hi=L*(1-a);
 for(let i=0;i<80;i++){let x=(lo+hi)/2,t=k.map((v,j)=>v*x**ns[j]),D=t.reduce((s,v)=>s+v,0),N=t.reduce((s,v,j)=>s+v*ns[j],0);
 if(x+C*N/(1+phi*D)>L*(1-a))hi=x;else lo=x;}
 return Math.log(k.reduce((s,v,j)=>s+v*((lo+hi)/2)**ns[j],0));
}
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
function run(Cs){
 let rows=[];for(let L of [.06,.1,.16,.24,.32,.4])for(let C of Cs)for(let p of [.5,1,2])rows.push([L,C,p]);
 let h=1e-5;
 let cols=ns.map((n,j)=>rows.map(r=>(pred(...r,ks.map((v,i)=>v*Math.exp(i===j?h:0)))-pred(...r,ks.map((v,i)=>v*Math.exp(i===j?-h:0))))/(2*h)));
 let g=rows.map(r=>(pred(...r,ks,f+h)-pred(...r,ks,f-h))/(2*h));
 let Q=[];for(let c of cols){let v=c.slice();for(let q of Q){let a=dot(v,q);v=v.map((x,i)=>x-a*q[i]);}let norm=Math.sqrt(dot(v,v));if(norm<1e-9)throw Error("rank deficient");Q.push(v.map(x=>x/norm));}
 let residual=g.slice();for(let q of Q){let a=dot(residual,q);residual=residual.map((x,i)=>x-a*q[i]);}
 let norm=Math.sqrt(dot(residual,residual));
 return {C0_mM:Cs.map(c=>c*1000),N:rows.length,profile_sensitivity:norm,local_sd_f:norm<1e-7?null:.02/norm};
}
const results=[[0],[.0002,.0005,.001,.002],[.0002,.001,.005,.02]].map(run);
console.log(JSON.stringify(results,null,2));
