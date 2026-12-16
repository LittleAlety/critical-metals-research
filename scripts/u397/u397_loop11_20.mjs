import fs from "node:fs";
function block2(raw){
const rows=JSON.parse(raw).rows.filter(r=>["La","Pr"].includes(r.el)),E=["La","Pr"],sum=a=>a.reduce((s,v)=>s+v,0),rmse=a=>Math.sqrt(sum(a.map(v=>v*v))/a.length),range=a=>[Math.min(...a),Math.max(...a)],loops=[],add=(name,result,decision)=>loops.push({loop:11+loops.length,name,result,decision});
const hi=E.map(e=>rows.filter(r=>r.el===e).sort((a,b)=>a.M-b.M).at(-1)),train=rows.filter(r=>!hi.includes(r));
function predict(r,k,n,p,phi=1,dimer=0,stoich=3,feed=1){
 let lo=0,up=Math.min(r.C*feed/phi,.25/stoich);
 for(let i=0;i<48;i++){const m=(lo+up)/2,aq=r.C*feed-phi*m,t=1-stoich*m/.25,l=dimer===0?t:2*(1+dimer)*t/(1+Math.sqrt(1+4*dimer*(1+dimer)*t)),N=(r.N+3*aq+r.H)/.5,D=Math.exp(k)*Math.max(l,1e-30)**n*N**p;if(m>aq*D)up=m;else lo=m;}
 return (lo+up)/2;
}
function one(rs,n,p,phi,dimer,stoich,feed,weighted){
 const loss=k=>sum(rs.map(r=>((predict(r,k,n,p,phi,dimer,stoich,feed)-r.M)/(weighted?(.02*r.M+.0005):1))**2));let l=-12,h=24;
 for(let j=0;j<40;j++){const a=(2*l+h)/3,b=(l+2*h)/3;if(loss(a)<loss(b))h=b;else l=a;}const k=(l+h)/2;return {k,sse:loss(k)};
}
function fit(rs,opts={}){
 const {ns=[1,1.5,2,3],ps=[0,3],phi=1,dimer=0,stoich=3,feed=1,weighted=true}=opts,grid=[];
 for(const n of ns)for(const p of ps){const q=E.map(e=>one(rs.filter(r=>r.el===e),n,p,phi,dimer,stoich,feed,weighted));grid.push({n,p,k:Object.fromEntries(E.map((e,i)=>[e,q[i].k])),sse:sum(q.map(r=>r.sse))});}
 grid.sort((a,b)=>a.sse-b.sse);return {...grid[0],grid};
}
function score(opts){const a=fit(rows,opts),b=fit(train,opts);const pred=(r,f)=>predict(r,f.k[r.el],f.n,f.p,opts.phi??1,opts.dimer??0,opts.stoich??3,opts.feed??1);return {n:a.n,p:a.p,sse:a.sse,train_rmse:rmse(rows.map(r=>pred(r,a)-r.M)),held_n:b.n,held_p:b.p,held_rmse:rmse(hi.map(r=>pred(r,b)-r.M)),held:hi.map(r=>({id:r.id,observed:r.M,predicted:pred(r,b)}))};}
const ns=Array.from({length:16},(_,i)=>.5+.2*i),ps=[0,1,2,3,4,5,6];
const A=fit(rows,{ns,ps});add("joint exponent and nitrate profile",{best:{n:A.n,p:A.p,sse:A.sse},near_best:A.grid.filter(r=>r.sse<=A.sse+2).map(r=>({n:r.n,p:r.p,sse:r.sse})),p_grid:ps.map(p=>{const r=A.grid.filter(r=>r.p===p)[0];return {p,n:r.n,sse:r.sse};})},"test whether a mechanistic exponent survives nitrate uncertainty");
const fixed=[1,1.5,2,3].map(n=>({n,...score({ns:[n],ps})}));add("fixed exponent competing models",fixed,"test association as alternative to small empirical exponent");
const assoc=[0,.3,1,3,10,100].map(dimer=>({dimer,...score({ns:[3],ps:[0,3,6],dimer})}));add("monomer-dimer depletion bridge",assoc,"screen consumption stoichiometry separately from response exponent");
const sto=[2,2.5,3].map(stoich=>({stoich,...score({ns:[2,3],ps:[0,3,6],stoich})}));add("ligand inventory stoichiometry sensitivity",sto,"separate physical inventory coefficient from effective response");
const phase=[.95,1,1.05].map(phi=>({phi,...score({ns,ps:[0,3,6],phi})}));add("phase ratio sensitivity of direct M model",phase,"vary nominal feed scale");
const feeds=[.95,1,1.05].map(feed=>({feed,...score({ns,ps:[0,3,6],feed})}));add("nominal feed concentration sensitivity",feeds,"check loss dependence");
const loss=[true,false].map(weighted=>({weighted,...score({ns,ps:[0,3,6],weighted})}));add("weighted vs unweighted concentration fit",loss,"test generalization across loading rather than only terminal points");
const foldOpts={ns:[.7,1.1,1.5,2,3],ps:[0,3,6]},folds=rows.map(r=>{const f=fit(rows.filter(s=>s!==r),foldOpts),p=predict(r,f.k[r.el],f.n,f.p);return {id:r.id,el:r.el,n:f.n,p:f.p,predicted:p,observed:r.M,error:p-r.M};});add("leave-one-concentration-out",{rmse:rmse(folds.map(r=>r.error)),n_range:range(folds.map(r=>r.n)),p_range:range(folds.map(r=>r.p)),folds},"audit local response parameter collinearity");
const z=fit(rows,{ns,ps}),grad=rows.map(r=>{const h=1e-4,k=z.k[r.el],f=(n,p)=>predict(r,k,n,p);return [(f(z.n+h,z.p)-f(z.n-h,z.p))/(2*h)/(.02*r.M+.0005),(f(z.n,z.p+h)-f(z.n,z.p-h))/(2*h)/(.02*r.M+.0005)];});const aa=sum(grad.map(r=>r[0]**2)),bb=sum(grad.map(r=>r[1]**2)),ab=sum(grad.map(r=>r[0]*r[1]));add("conditional local exponent sensitivity",{correlation:ab/Math.sqrt(aa*bb),two_parameter_gram_determinant:aa*bb-ab*ab,scope:"k fixed; not profiled covariance or confidence interval"},"retain predictive response, not microscopic stoichiometry");
const bestHeld=score({ns,ps});add("forward model evidence decision",{joint_grid:bestHeld,association_best:assoc.slice().sort((a,b)=>a.held_rmse-b.held_rmse)[0],fixed_best:fixed.slice().sort((a,b)=>a.held_rmse-b.held_rmse)[0],status:"EXPLORATORY_SOURCE_INTERNAL",nuisance_n_range:range([...phase,...feeds,...loss].map(r=>r.n)),nuisance_p_range:range([...phase,...feeds,...loss].map(r=>r.p))},"use direct W data to examine whether hydration is separable from loading/element");
if(loops.length!==10)throw Error("count");return {loops,rows:rows.length};
}
console.log(JSON.stringify(block2(fs.readFileSync("outputs/u396/U396_LOOP01_10.json","utf8")),null,2));
