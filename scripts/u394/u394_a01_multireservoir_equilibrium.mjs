import assert from "node:assert/strict";

// Ideal conditional multi-reservoir equilibrium in log-activity coordinates.
// Component order: free ligand L, acid H, water W, metal La, metal Pr.
const components=["L","H","W","La","Pr"];
const totals=[0.12,0.06,0.10,0.02,0.02];
const species=[
  {name:"H_L",beta:3.0,nu:[1,1,0,0,0]},
  {name:"H2_L2",beta:0.5,nu:[2,2,0,0,0]},
  {name:"La_L3_W1",beta:200,nu:[3,0,1,1,0]},
  {name:"La_L3_W3",beta:50,nu:[3,0,3,1,0]},
  {name:"Pr_L3_W2",beta:250,nu:[3,0,2,0,1]},
  {name:"Pr_L2_H1_W1",beta:20,nu:[2,1,1,0,1]},
  {name:"L_W",beta:0.8,nu:[1,0,1,0,0]}
];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const normInf=a=>Math.max(...a.map(Math.abs));
function solveLinear(A,b){
  const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
  for(let k=0;k<n;k++){
    let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;
    [M[k],M[p]]=[M[p],M[k]];
    if(Math.abs(M[k][k])<1e-18)throw new Error("singular Newton Jacobian");
    const d=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=d;
    for(let i=0;i<n;i++)if(i!==k){const q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}
  }
  return M.map(r=>r[n]);
}
function evaluate(x){
  const a=x.map(Math.exp),c=species.map(s=>s.beta*Math.exp(dot(s.nu,x)));
  const calculated=a.slice(),J=a.map((v,i)=>a.map((_,j)=>i===j?v:0));
  for(let s=0;s<species.length;s++)for(let i=0;i<a.length;i++){
    calculated[i]+=species[s].nu[i]*c[s];
    for(let j=0;j<a.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
  }
  return {a,c,calculated,F:calculated.map((v,i)=>v-totals[i]),J};
}
function solveEquilibrium(){
  let x=totals.map(Math.log),ev=evaluate(x),iterations=0;
  for(;iterations<100;iterations++){
    const nrm=normInf(ev.F);if(nrm<1e-13)break;
    const dx=solveLinear(ev.J,ev.F.map(v=>-v));
    let step=1,accepted=false;
    for(let ls=0;ls<60;ls++){
      const trial=x.map((v,i)=>v+step*dx[i]);
      if(trial.every(Number.isFinite)){
        const next=evaluate(trial);
        if(normInf(next.F)<nrm){x=trial;ev=next;accepted=true;break;}
      }
      step*=0.5;
    }
    if(!accepted)throw new Error("damped Newton line search failed");
  }
  if(normInf(ev.F)>=1e-11)throw new Error("equilibrium did not converge");
  return {...ev,x,iterations};
}
function choleskyPositive(A){
  const n=A.length,L=Array.from({length:n},()=>Array(n).fill(0));
  for(let i=0;i<n;i++)for(let j=0;j<=i;j++){
    let s=A[i][j];for(let k=0;k<j;k++)s-=L[i][k]*L[j][k];
    if(i===j){if(!(s>0))return false;L[i][j]=Math.sqrt(s);}else L[i][j]=s/L[j][j];
  }
  return true;
}
const result=solveEquilibrium(),h=1e-6,FD=result.J.map(()=>Array(components.length).fill(0));
for(let k=0;k<components.length;k++){
  const xp=result.x.slice(),xm=result.x.slice();xp[k]+=h;xm[k]-=h;
  const p=evaluate(xp).calculated,m=evaluate(xm).calculated;
  for(let i=0;i<components.length;i++)FD[i][k]=(p[i]-m[i])/(2*h);
}
const maxJacobianError=Math.max(...result.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-FD[i][j]))));
const maxAsymmetry=Math.max(...result.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-result.J[j][i]))));
const psd=choleskyPositive(result.J);
const output={
  status:"SYNTHETIC_IDEAL_MULTIRESERVOIR_MODEL_VALIDATION",
  components,totals,species,
  equilibrium:{free_activities:Object.fromEntries(components.map((k,i)=>[k,result.a[i]])),species_concentrations:Object.fromEntries(species.map((s,i)=>[s.name,result.c[i]])),calculated_totals:result.calculated,mass_balance_residual:result.F,iterations:result.iterations},
  susceptibility:{definition:"J_ij = d(total_i)/d(ln activity_j)",matrix:result.J,max_asymmetry:maxAsymmetry,max_analytic_vs_central_FD_error:maxJacobianError,positive_definite_by_Cholesky:psd},
  interpretation:"For an ideal conditional species model with positive formation constants and nonnegative stoichiometric vectors, the component-loading susceptibility is a symmetric positive-definite Gram-plus-diagonal matrix. Cross-responses are reciprocal when the same thermodynamic potential and fixed-condition assumptions apply.",
  limitations:["Synthetic coefficients and totals only; no real experimental fit.","Free component concentration is identified with activity (ideal solution approximation).","No aqueous speciation, ionic-strength activity model, phase-volume correction, or third-phase separation is included.","The model is a numerical framework for U394, not a validated TODGA parameterization."]
};
assert(normInf(result.F)<1e-11,"mass balance");
assert(maxJacobianError<1e-6,"analytic Jacobian vs finite difference");
assert(maxAsymmetry<1e-12,"reciprocity symmetry");
assert(psd,"positive definiteness");
console.log(JSON.stringify(output,null,2));
