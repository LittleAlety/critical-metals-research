import fs from "node:fs";
function analyze(raw){
const sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>sum(a.map((v,i)=>v*b[i])),rmse=a=>Math.sqrt(sum(a.map(v=>v*v))/a.length);
const Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const W=JSON.parse(raw[0]).rows.map(r=>({el:r.el,z:Z[r.el],M:r.M,W:r.W}));
const E=Object.keys(Z);
function linear(rs,feature,base){const x=rs.map(r=>r.M),a=rs.map(r=>r.M*feature(r)),y=rs.map(r=>r.W-base(r)),xx=dot(x,x),aa=dot(a,a),xa=dot(x,a),xy=dot(x,y),ay=dot(a,y),det=xx*aa-xa*xa;if(det<1e-15)return null;return [(aa*xy-xa*ay)/det,(xx*ay-xa*xy)/det];}
const base=(r,b)=>b*(1-3*r.M/.25);
function hydrationFit(rs,model,b=.046){
 const target=r=>r.W-base(r,b),score=pred=>sum(rs.map(r=>(pred(r)-r.W)**2));
 if(model==="constant"){const x=rs.map(r=>r.M),h=dot(x,rs.map(target))/dot(x,x);return {p:{h},pred:r=>base(r,b)+r.M*h};}
 if(model==="linear_Z"||model==="plateau"){
 const ks=model==="linear_Z"?[100]:[60,62,64,66,68,70,72];const candidates=[];
 for(const k of ks){const f=r=>Math.min((r.z-57)/7,(k-57)/7),p=linear(rs,f,r=>base(r,b));if(!p)continue;const pred=r=>base(r,b)+r.M*(p[0]+p[1]*f(r));candidates.push({p:{k,beta:p},pred,sse:score(pred)});}
 return candidates.sort((a,b)=>a.sse-b.sse)[0];
 }
 const cap=Number(model.split("_")[1]);const caps=Number.isFinite(cap)?[cap]:[3,6,9,12,24];
 // Independent equivalent sites: logit occupancy = intercept + slope*(Z-64)/7. Grid and local deterministic refinement.
 let best=null;for(const N of caps){let p=[0,0],v=Infinity;const build=(a,c)=>r=>base(r,b)+r.M*N/(1+Math.exp(-(a+c*(r.z-64)/7)));for(let a=-5;a<=5;a+=.25)for(let c=0;c<=8;c+=.25){const s=score(build(a,c));if(s<v){v=s;p=[a,c];}}
 for(let step=.125;step>=.0009765625;step/=2){for(let it=0;it<100;it++){let q=p,sv=v;for(const da of [-step,0,step])for(const dc of [-step,0,step]){const a=p[0]+da,c=Math.max(0,p[1]+dc);const s=score(build(a,c));if(s<sv-1e-15){sv=s;q=[a,c];}}if(q===p)break;p=q;v=sv;}}
 const f={p:{N,intercept:p[0],slope:p[1]},pred:build(...p),sse:v};if(!best||v<best.sse)best=f;}
 return best;
}
const wm=["constant","linear_Z","plateau","site_3","site_6","site_9","site_12","site_24","site_auto"];
function waterScore(model,b=.046){const f=hydrationFit(W,model,b),folds=E.map(el=>{const a=hydrationFit(W.filter(r=>r.el!==el),model,b),te=W.filter(r=>r.el===el);return {el,p:a.p,n:te.length,sse:sum(te.map(r=>(a.pred(r)-r.W)**2))};});const hi=E.map(e=>W.filter(r=>r.el===e).sort((a,b)=>a.M-b.M).at(-1)),g=hydrationFit(W.filter(r=>!hi.includes(r)),model,b);return {model,p:f.p,train:rmse(W.map(r=>f.pred(r)-r.W)),loeo:Math.sqrt(sum(folds.map(r=>r.sse))/W.length),high:rmse(hi.map(r=>g.pred(r)-r.W)),folds,high_p:g.p};}
const water=wm.map(m=>waterScore(m));const baselines=[.045,.047].map(b=>({b,models:["plateau","site_6","site_auto"].map(m=>{const x=waterScore(m,b);return {model:m,loeo:x.loeo,high:x.high,p:x.p};})}));
const proxy=W.map(r=>(r.W-base(r,.046))/r.M);
const [head,...lines]=raw[1].trim().split(/\r?\n/),A=lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[head.split(",")[i],v]))).filter(r=>r.used_in_fitting==="true").map(r=>{const H=+r.hno3_aq_equilibrium_M,g=.108/(.5962+H)**2+.6100+.1131*H-.002716*H*H;return {series:r.series,H,q:(H*g)**2,T:+r.todga_M,A:+r.hno3_org_equilibrium_M};});
const models=[{name:"bound_1_2",terms:[[1,1],[2,1]],free:0},{name:"bound_1_2_plus_free_q",terms:[[1,1],[2,1]],free:1},{name:"bound_1_2_plus_free_sqrtq",terms:[[1,1],[2,1]],free:.5},{name:"bound_1_2_4",terms:[[1,1],[2,1],[4,1]],free:0},{name:"bound_1_2_4_plus_free_q",terms:[[1,1],[2,1],[4,1]],free:1},{name:"bound_full",terms:[[1,1],[2,1],[3,1],[4,1],[2,2]],free:0}];
function state(r,m,p){const c=m.terms.map(([i,j],k)=>Math.exp(p[k])*r.q**i),a=1+sum(c.map((v,k)=>m.terms[k][1]===1?v:0)),b=sum(c.map((v,k)=>m.terms[k][1]===2?2*v:0)),L=2*r.T/(a+Math.sqrt(a*a+4*b*r.T)),cs=c.map((v,k)=>v*L**m.terms[k][1]),P=m.free?Math.exp(p.at(-1))*r.q**m.free:0,Ac=sum(cs.map((v,k)=>v*m.terms[k][0])),A=Ac+P,J=L+sum(cs.map((v,k)=>v*m.terms[k][1]**2)),B=sum(cs.map((v,k)=>v*m.terms[k][0]*m.terms[k][1])),grad=cs.map((v,k)=>v*(m.terms[k][0]-B*m.terms[k][1]/J)/A);if(m.free)grad.push(P/A);return {A,L,P,grad};}
function solve(A,b){const a=A.map((r,i)=>[...r,b[i]]),n=b.length;for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(a[i][k])>Math.abs(a[p][k]))p=i;if(Math.abs(a[p][k])<1e-18)return null;[a[k],a[p]]=[a[p],a[k]];let d=a[k][k];for(let j=k;j<=n;j++)a[k][j]/=d;for(let i=0;i<n;i++)if(i!==k){d=a[i][k];for(let j=k;j<=n;j++)a[i][j]-=d*a[k][j];}}return a.map(r=>r[n]);}
function fit(rs,m,fixed=null){const n=m.terms.length+(m.free?1:0),active=Array.from({length:n},(_,i)=>i).filter(i=>!fixed||i!==n-1),evalp=p=>{const s=rs.map(r=>{const x=state(r,m,p);return {e:Math.log(x.A/r.A),g:x.grad};});return {s,sse:sum(s.map(r=>r.e*r.e))};};
const starts=[-3,-7,-11].map(seed=>{let p=m.terms.map(([i,j])=>seed-2*(i-1));if(m.free)p.push(fixed?fixed.value:seed-3);let o=evalp(p),lambda=.01;for(let it=0;it<220;it++){const J=active.map(i=>active.map(j=>sum(o.s.map(x=>x.g[i]*x.g[j])))),g=active.map(i=>sum(o.s.map(x=>x.g[i]*x.e)));for(let i=0;i<J.length;i++)J[i][i]+=lambda*(1+J[i][i]);const dx=solve(J,g.map(v=>-v));if(!dx)break;const q=p.slice();active.forEach((i,j)=>q[i]=Math.max(-30,Math.min(10,p[i]+dx[j])));const z=evalp(q);if(z.sse<o.sse){const imp=o.sse-z.sse;p=q;o=z;lambda=Math.max(1e-10,lambda/3);if(imp<1e-12*Math.max(1,o.sse))break;}else lambda=Math.min(1e12,lambda*5);}return {p,sse:o.sse};}).sort((a,b)=>a.sse-b.sse);return {...starts[0],start_sse:starts.map(s=>s.sse)};}
const series=[...new Set(A.map(r=>r.series))];
function acidScore(m){const f=fit(A,m),folds=series.map(s=>{const t=A.filter(r=>r.series===s),g=fit(A.filter(r=>r.series!==s),m);return {s,n:t.length,p:g.p,sse:sum(t.map(r=>Math.log(state(r,m,g.p).A/r.A)**2))};});const groups=[A.filter(r=>r.H<1.5),A.filter(r=>r.H>=1.5&&r.H<4),A.filter(r=>r.H>=4)];const block=groups.map(t=>{const g=fit(A.filter(r=>!t.includes(r)),m);return {n:t.length,sse:sum(t.map(r=>Math.log(state(r,m,g.p).A/r.A)**2))};});const frac=A.map(r=>{const a=state(r,m,f.p);return a.P/a.A;});return {name:m.name,params:f.p,start_sse:f.start_sse,train:Math.sqrt(f.sse/A.length),loso:Math.sqrt(sum(folds.map(r=>r.sse))/A.length),block:Math.sqrt(sum(block.map(r=>r.sse))/A.length),free_fraction_range:[Math.min(...frac),Math.max(...frac)],folds};}
const acid=models.map(acidScore),m=models[4],f=fit(A,m),profile=[-25,-15,-10,-8,-6,-5,-4].map(value=>{const x=fit(A,m,{value});return {lnP:value,sse:x.sse,delta_sse:x.sse-f.sse};});
let maxFD=0;for(const r of A){const s=state(r,m,f.p);for(let k=0;k<f.p.length;k++){let p=f.p.slice(),q=f.p.slice();p[k]+=1e-5;q[k]-=1e-5;maxFD=Math.max(maxFD,Math.abs(s.grad[k]-(Math.log(state(r,m,p).A)-Math.log(state(r,m,q).A))/2e-5));}}
if(W.length!==29||A.length!==58||maxFD>1e-7)throw Error("invariants");
return {hydration:{n:W.length,proxy_range:[Math.min(...proxy),Math.max(...proxy)],above_3:proxy.filter(x=>x>3).length,above_6:proxy.filter(x=>x>6).length,models:water,baseline_sensitivity:baselines,scope:"conditional W on measured M, fixed water activity or its changes absorbed in Z-dependent affinity; N hypothetical equivalent sites; cannot infer microscopic count; plateau breakpoint and site_auto capacity selected inside each fold; same source only"},acid:{n:A.length,models:acid,free_partition_profile:profile,max_analytic_gradient_error:maxFD,scope:"q=(gamma H)^2; free term P q or P sqrt(q) is phenomenological candidate, not a proven species; no ligand-free rows; positive coefficients; train-only bounded multi-start; no confidence intervals"},verdict:"TWO_RESTRICTED_MECHANISMS_TESTED_NO_UNIFIED_PARAMETER_CERTIFICATION"};
}
const paths=["outputs/u396/U396_LOOP01_10.json","data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv"];
console.log(JSON.stringify(analyze(paths.map(p=>fs.readFileSync(p,"utf8"))),null,2));
