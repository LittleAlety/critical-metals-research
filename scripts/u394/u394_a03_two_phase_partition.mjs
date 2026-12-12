import assert from "node:assert/strict";

// U394-A03: two-phase component balances with fixed free-component partition
// coefficients. Concentrations are dimensionless relative to 1 M standard state.
const components=["L","H","W","La","Pr"];
const totals=[0.12,0.06,0.10,0.02,0.02]; // overall molar inventory, total phase volume = 1 L
const Va=0.70,Vo=0.30,Vt=Va+Vo;
const partition={L:100,H:0.05,W:0.02,La:0.002,Pr:0.0015};
const lnK=components.map(k=>Math.log(partition[k]));
const charges=[0,1,0,3,3];
const aqGamma=charges.map(z=>z===0?1:10**(-0.509*z*z*(Math.sqrt(0.15)/(1+Math.sqrt(0.15))-0.3*0.15)));
const orgGamma=components.map(()=>1);
const species=[
 {name:"H_L",nu:[1,1,0,0,0],beta_aq:0.10,beta_org:3.0},
 {name:"H2_L2",nu:[2,2,0,0,0],beta_aq:0.01,beta_org:0.5},
 {name:"La_L3_W1",nu:[3,0,1,1,0],beta_aq:0.10,beta_org:200},
 {name:"La_L3_W3",nu:[3,0,3,1,0],beta_aq:0.01,beta_org:50},
 {name:"Pr_L3_W2",nu:[3,0,2,0,1],beta_aq:0.10,beta_org:250},
 {name:"Pr_L2_H1_W1",nu:[2,1,1,0,1],beta_aq:0.01,beta_org:20},
 {name:"L_W",nu:[1,0,1,0,0],beta_aq:0.01,beta_org:0.8}
];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),normInf=a=>Math.max(...a.map(Math.abs));
function solveLinear(A,b){
 const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
 for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];
  if(Math.abs(M[k][k])<1e-22)throw new Error("singular two-phase Newton Jacobian");
  const d=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=d;
  for(let i=0;i<n;i++)if(i!==k){const q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}}
 return M.map(r=>r[n]);
}
function phase(x,gamma,betaKey){
 const a=x.map(Math.exp),free=a.map((v,i)=>v/gamma[i]),c=species.map(s=>s[betaKey]*Math.exp(dot(s.nu,x)));
 const totalsP=free.slice(),J=free.map((v,i)=>free.map((_,j)=>i===j?v:0));
 for(let s=0;s<species.length;s++)for(let i=0;i<components.length;i++){
  totalsP[i]+=species[s].nu[i]*c[s];
  for(let j=0;j<components.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
 }
 return {a,free,c,totals:totalsP,J};
}
function evaluate(x){
 const xa=x,xo=x.map((v,i)=>v+lnK[i]);
 const aq=phase(xa,aqGamma,"beta_aq"),org=phase(xo,orgGamma,"beta_org");
 const inventory=aq.totals.map((v,i)=>Va*v+Vo*org.totals[i]);
 const J=aq.J.map((r,i)=>r.map((v,j)=>Va*v+Vo*org.J[i][j]));
 return {aq,org,inventory,F:inventory.map((v,i)=>v-totals[i]),J,xa,xo};
}
function solve(){
 let x=totals.map((v,i)=>Math.log(v*0.5*aqGamma[i])),ev=evaluate(x),iterations=0;
 for(;iterations<200;iterations++){
  const nrm=normInf(ev.F);if(nrm<1e-12)break;
  const dx=solveLinear(ev.J,ev.F.map(v=>-v));
  let step=1,accepted=false;
  for(let ls=0;ls<70;ls++){
   const trial=x.map((v,i)=>v+step*dx[i]);
   if(trial.every(Number.isFinite)){const next=evaluate(trial);if(normInf(next.F)<nrm){x=trial;ev=next;accepted=true;break;}}
   step*=0.5;
  }
  if(!accepted)throw new Error("two-phase damped Newton line search failed");
 }
 if(normInf(ev.F)>=1e-10)throw new Error("two-phase mass balance did not converge");
 return {...ev,x,iterations};
}
const result=solve();
const metalD={};
for(const metal of ["La","Pr"]){const i=components.indexOf(metal);metalD[metal]=result.org.totals[i]/result.aq.totals[i];}
const alphaLaPr=metalD.La/metalD.Pr;
const h=1e-6,FD=result.J.map(()=>Array(components.length).fill(0));
for(let k=0;k<components.length;k++){const xp=result.x.slice(),xm=result.x.slice();xp[k]+=h;xm[k]-=h;const p=evaluate(xp).inventory,m=evaluate(xm).inventory;for(let i=0;i<components.length;i++)FD[i][k]=(p[i]-m[i])/(2*h);}
const fdError=Math.max(...result.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-FD[i][j]))));
const asymmetry=Math.max(...result.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-result.J[j][i]))));
const output={
 status:"SYNTHETIC_TWO_PHASE_PARTITION_VALIDATION",
 phases:{aqueous_volume_L:Va,organic_volume_L:Vo,phase_ratio_organic_to_aqueous:Vo/Va},
 free_component_partition_coefficients:partition,
 activity_coefficients:{aqueous:aqGamma,organic:orgGamma,aqueous_ionic_strength_fixed_M:0.15},
 equilibrium:{
  aqueous_component_concentrations:result.aq.totals,
  organic_component_concentrations:result.org.totals,
  global_component_inventory:result.inventory,
  global_mass_balance_residual:result.F,
  iterations:result.iterations
 },
 distribution_ratios:metalD,separation_factor_La_over_Pr:alphaLaPr,
 response:{jacobian_fd_max_abs_error:fdError,jacobian_asymmetry:asymmetry},
 limitations:[
  "Synthetic partition coefficients, formation constants and inventories; no fit to experimental data.",
  "Free-component partition coefficients are imposed as fixed conditional inputs; they are not predicted by molecular thermodynamics.",
  "The aqueous Davies coefficients use fixed I=0.15 M; organic activity coefficients are set to unity.",
  "No electroneutrality/counterion balances, nitrate speciation, aqueous hydrolysis, or self-consistent ionic strength.",
  "The computed D and separation factor are solver observables for software validation, not predictions for TODGA systems."
 ]
};
assert(normInf(result.F)<1e-10,"global mass balance");
assert(fdError<1e-6,"two-phase analytic Jacobian");
assert(asymmetry<1e-12,"two-phase response reciprocity");
assert(Object.values(metalD).every(v=>Number.isFinite(v)&&v>0),"positive D");
assert(Number.isFinite(alphaLaPr)&&alphaLaPr>0,"positive separation factor");
console.log(JSON.stringify(output,null,2));
