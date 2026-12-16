import fs from "node:fs";
function analyze(raw){
 const csv=s=>{const [h,...ls]=s.trim().split(/\r?\n/);const names=h.split(",");return ls.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[names[i],v])));};
 const [w,d,a,n1,n2]=raw.map(csv);
 const rows=d.map(r=>{const M=+r.organic_lanthanide_conc_M_from_TableS4;const match=w.filter(t=>t.element===r.element&&+t.organic_lanthanide_conc_M===M);if(match.length!==1)throw Error("pair count");return {el:r.element,M,W:+match[0].water_conc_M,y:Math.log(+r.D_digitized_Fig2b),sigma:+r.estimated_relative_D_uncertainty_pct/100};});
 if(rows.length!==20||rows.some(r=>!Number.isFinite(r.y)||!Number.isFinite(r.W)||r.M>=.25/3))throw Error("bad inputs");
 const els=[...new Set(rows.map(r=>r.el))];
 const models={intercept:r=>[],linear_loading:r=>[r.M/.01],depletion_proxy:r=>[Math.log1p(-3*r.M/.25)],water_only:r=>[r.W/.01],linear_loading_water:r=>[r.M/.01,r.W/.01],depletion_proxy_water:r=>[Math.log1p(-3*r.M/.25),r.W/.01]};
 const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 function fit(rs,fn){
  const X=rs.map(r=>[...els.map(e=>+(r.el===e)),...fn(r)]),y=rs.map(r=>r.y),p=X[0].length;
  const Q=[],R=Array.from({length:p},()=>Array(p).fill(0));
  for(let j=0;j<p;j++){let v=X.map(r=>r[j]);for(let k=0;k<j;k++){R[k][j]=dot(Q[k],v);v=v.map((x,i)=>x-R[k][j]*Q[k][i]);}R[j][j]=Math.sqrt(dot(v,v));if(R[j][j]<1e-10)throw Error("rank deficient");Q.push(v.map(x=>x/R[j][j]));}
  const b=Q.map(q=>dot(q,y)),beta=Array(p).fill(0);for(let j=p-1;j>=0;j--)beta[j]=(b[j]-R[j].slice(j+1).reduce((s,v,k)=>s+v*beta[j+1+k],0))/R[j][j];
  const predict=r=>dot([...els.map(e=>+(r.el===e)),...fn(r)],beta);
  const sse=rs.reduce((s,r)=>s+(r.y-predict(r))**2,0);
  return {beta,predict,sse,p,R};
 }
 const fits=Object.entries(models).map(([name,fn])=>{
  const f=fit(rows,fn);
  const loo=rows.map((r,i)=>r.y-fit(rows.filter((_,j)=>j!==i),fn).predict(r));
  const low=els.map(e=>rows.filter(r=>r.el===e).sort((a,b)=>a.M-b.M)[0]);
  const high=els.map(e=>rows.filter(r=>r.el===e).sort((a,b)=>b.M-a.M)[0]);
  const extreme=[low,high].map(test=>{const g=fit(rows.filter(r=>!test.includes(r)),fn);return Math.sqrt(mean(test.map(r=>(r.y-g.predict(r))**2)));});
  return {name,p:f.p,beta:f.beta,sse:f.sse,rmse_log:Math.sqrt(f.sse/rows.length),loo_rmse_log:Math.sqrt(mean(loo.map(x=>x*x))),hold_lowest_each_rmse_log:extreme[0],hold_highest_each_rmse_log:extreme[1]};
 });
 const profile=["linear_loading_water","depletion_proxy_water"].map(name=>{
  const f=fit(rows,models[name]),baseName=name.replace("_water",""),g=fit(rows,models[baseName]),i=f.p-1;
  const center=f.beta[i],curvature=f.R[i][i]**2,df=rows.length-f.p,s2=f.sse/df;
  // t_0.975,14=2.144787; conditional iid Gaussian residual interval, not experimental CI.
  const half=2.144787*Math.sqrt(s2/curvature);
  const fixedSigma=.058,noiseHalf=1.959964*fixedSigma/Math.sqrt(curvature);
  return {name,water_coefficient_per_0_01M:center,profile_SSE_formula:"SSE_min + curvature*(water_coefficient-center)^2",curvature,SSE_at_zero:g.sse,SSE_min:f.sse,df,conditional_iid_95_interval:[center-half,center+half],illustrative_digitization_only_95_interval:[center-noiseHalf,center+noiseHalf],variance_inflation:rows.reduce((s,r)=>s+(r.W/.01-mean(rows.filter(t=>t.el===r.el).map(t=>t.W/.01)))**2,0)/curvature};
 });
 const fitA=a.filter(r=>r.used_in_fitting==="true");
 const range=(rs,k)=>[Math.min(...rs.map(r=>+r[k])),Math.max(...rs.map(r=>+r[k]))];
 const out={scope:"repository transcriptions; no new SI values; conditional descriptive regression not physical parameterization",counts:{woodhead_all:a.length,woodhead_fit:fitA.length,baldwin_water:w.filter(r=>!r.element.startsWith("baseline")).length,baldwin_D_pairs:rows.length,nobley_table1:n1.length,nobley_table2:n2.length},woodhead_fit_acid_M:range(fitA,"hno3_aq_equilibrium_M"),woodhead_fit_TODGA_M:range(fitA,"todga_M"),models:fits,water_profiles:profile,structural_alias:{baldwin:"acid is constant, so beta_acid * acid is exactly absorbed into each element intercept; profile flat over the real line",woodhead:"acid-only observations do not identify metal response without a separately justified transfer relation",nobley:"summary ligand slopes lack independent water perturbation and raw D; no valid shared water coefficient",joint:"a sum of likelihoods on different observables does not itself supply a cross-source parameter map; no joint physical Fisher matrix or blind prediction claimed"},limitations:["D is digitized, not raw; pairing inherits digitization and transcription uncertainty","M and water are equilibrium outputs, hence predictors are endogenous","depletion proxy 0.25-3M ignores acid and other complexes; not measured free ligand","LOO and extreme loading holdouts are within-source only","conditional iid intervals ignore source, systematic and predictor errors; not mechanistic confidence intervals","no direct causal interpretation"]};
 if(rows.length!==20||fitA.length!==58)throw Error("source counts");return out;
}
const paths=["data/transcribed/baldwin2018_table_s4_water_loading.csv","data/transcribed/baldwin2018_figure2b_distribution_digitized.csv","data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv","data/transcribed/nobley2025_table1_slopes.csv","data/transcribed/nobley2025_table2_slopes.csv"];
const result=analyze(paths.map(p=>fs.readFileSync(p,"utf8")));
console.log(JSON.stringify(result,null,2));
