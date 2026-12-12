import fs from "node:fs";
const readCSV=p=>{const a=fs.readFileSync(p,"utf8").trim().split(/\r?\n/),h=a.shift().split(",");return a.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[h[i],v])));};
const rows=readCSV("data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv").filter(r=>r.used_in_fitting==="true");
const species=[{i:4,j:1},{i:3,j:1},{i:2,j:1},{i:1,j:1},{i:2,j:2}];
const published=[9.056e-7,9.009e-5,0.02193,0.4482,0.4987];
const gamma=H=>0.108/(0.5962+H)**2+0.6100+0.1131*H-0.002716*H*H;
function predict(r,logBeta){
 const H=Number(r.hno3_aq_equilibrium_M),T=Number(r.todga_M),g=gamma(H);
 const c=species.map((s,k)=>Math.exp(logBeta[k])*g**(2*s.i)*H**(2*s.i));
 let lo=0,hi=T;
 for(let it=0;it<120;it++){const m=(lo+hi)/2,u=m+c.reduce((z,x,k)=>z+species[k].j*x*m**species[k].j,0);if(u>T)hi=m;else lo=m;}
 const free=(lo+hi)/2;
 return c.reduce((z,x,k)=>z+species[k].i*x*free**species[k].j,0);
}
const residuals=(rs,x)=>rs.map(r=>Math.log(predict(r,x)/Number(r.hno3_org_equilibrium_M))/(Number(r.estimated_error_pct)/100));
const objective=(rs,x)=>residuals(rs,x).reduce((s,v)=>s+v*v,0);
function linearSolve(A,b){
 const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
 for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];
  if(Math.abs(M[k][k])<1e-18)throw new Error("singular normal equations");
  const d=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=d;
  for(let i=0;i<n;i++)if(i!==k){const q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}
 }
 return M.map(r=>r[n]);
}
function fit(rs){
 let x=published.map(Math.log),lambda=1e-3,best=objective(rs,x),iteration=0;
 for(;iteration<300;iteration++){
  const r=residuals(rs,x),J=rs.map(()=>[]);
  for(let k=0;k<5;k++){const xp=x.slice();xp[k]+=1e-5;const rp=residuals(rs,xp);for(let i=0;i<r.length;i++)J[i][k]=(rp[i]-r[i])/1e-5;}
  const A=Array.from({length:5},(_,k)=>Array.from({length:5},(_,j)=>J.reduce((s,row)=>s+row[k]*row[j],0)));
  const g=Array.from({length:5},(_,k)=>-J.reduce((s,row,i)=>s+row[k]*r[i],0));
  for(let k=0;k<5;k++)A[k][k]+=lambda*Math.max(1,A[k][k]);
  let dx;try{dx=linearSolve(A,g);}catch{break;}
  const xn=x.map((v,k)=>Math.max(-35,Math.min(20,v+dx[k]))),next=objective(rs,xn);
  if(next<best){const rel=(best-next)/Math.max(1,best);x=xn;best=next;lambda=Math.max(1e-9,lambda/3);if(rel<1e-11&&Math.max(...dx.map(Math.abs))<1e-7)break;}
  else{lambda*=10;if(lambda>1e10)break;}
 }
 return {beta:x.map(Math.exp),weighted_SSE:best,iterations:iteration};
}
const metrics=(rs,beta)=>{
 const e=rs.map(r=>Math.log(predict(r,beta.map(Math.log))/Number(r.hno3_org_equilibrium_M)));
 return {n:rs.length,RMSE_log:Math.sqrt(e.reduce((s,x)=>s+x*x,0)/e.length),RMSE_relative:Math.sqrt(e.reduce((s,x)=>s+(Math.exp(x)-1)**2,0)/e.length)};
};
const folds=[{holdout:1,train:[2,4]},{holdout:2,train:[1,4]},{holdout:4,train:[1,2]}];
const result={
 source:"Woodhead et al. 2019, DOI 10.1080/07366299.2019.1625201, Table SI2",
 objective:"Weighted least squares on log(organic acid prediction / observation), divided by the paper-reported rowwise estimated relative standard deviation; positive beta constants optimized in log space; published gamma_s fixed.",
 rows:rows.length,
 folds:folds.map(f=>{
  const train=rows.filter(r=>f.train.includes(Number(r.series))),test=rows.filter(r=>Number(r.series)===f.holdout),fitResult=fit(train);
  return {heldout_series:f.holdout,training_series:f.train,train_n:train.length,test_n:test.length,
   published_train:metrics(train,published),refit_train:metrics(train,fitResult.beta),
   published_test:metrics(test,published),refit_test:metrics(test,fitResult.beta),
   published_weighted_SSE:objective(train,published.map(Math.log)),refit_weighted_SSE:fitResult.weighted_SSE,
   fitted_beta:fitResult.beta,iterations:fitResult.iterations};
 })
};
if(rows.length!==58||result.folds.some(f=>f.test_n===0))throw new Error("Woodhead series fold audit failed");
console.log(JSON.stringify(result,null,2));
