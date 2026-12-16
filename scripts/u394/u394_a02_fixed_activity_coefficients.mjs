import assert from "node:assert/strict";

// U394-A02: conditional activity-coefficient extension.
// Activity coefficients are held fixed during each equilibrium solve.
// This is deliberate: composition-dependent gamma requires derivatives of
// the excess-Gibbs model and must not be silently treated as constant.
const components=["L","H","W","La","Pr"];
const charges=[0,1,0,3,3];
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
function daviesGamma(z,I,A=0.509){
  if(!(I>=0&&I<=0.5))throw new Error("Davies model used outside documented 0<=I<=0.5 M range");
  const root=Math.sqrt(I),term=I===0?0:root/(1+root)-0.3*I;
  return 10**(-A*z*z*term);
}
function activitySet(I){
  const componentGamma=charges.map(z=>daviesGamma(z,I));
  const speciesCharges=species.map(s=>dot(s.nu,charges));
  const speciesGamma=speciesCharges.map(z=>daviesGamma(z,I));
  return {I,componentGamma,speciesGamma,speciesCharges};
}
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
function makeEvaluator(gamma){
  return x=>{
    const a=x.map(Math.exp);
    const free=a.map((v,i)=>v/gamma.componentGamma[i]);
    const c=species.map((s,k)=>s.beta*Math.exp(dot(s.nu,x))/gamma.speciesGamma[k]);
    const calculated=free.slice(),J=free.map((v,i)=>free.map((_,j)=>i===j?v:0));
    for(let s=0;s<species.length;s++)for(let i=0;i<free.length;i++){
      calculated[i]+=species[s].nu[i]*c[s];
      for(let j=0;j<free.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
    }
    return {a,free,c,calculated,F:calculated.map((v,i)=>v-totals[i]),J};
  };
}
function solve(gamma){
  const evaluate=makeEvaluator(gamma);
  let x=totals.map((v,i)=>Math.log(v*gamma.componentGamma[i])),ev=evaluate(x),iterations=0;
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
  return {...ev,x,iterations,evaluate};
}
function maxAbsMatrixDiff(A,B){return Math.max(...A.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-B[i][j]))));}
function choleskyPositive(A){
  const n=A.length,L=Array.from({length:n},()=>Array(n).fill(0));
  for(let i=0;i<n;i++)for(let j=0;j<=i;j++){
    let s=A[i][j];for(let k=0;k<j;k++)s-=L[i][k]*L[j][k];
    if(i===j){if(!(s>0))return false;L[i][j]=Math.sqrt(s);}else L[i][j]=s/L[j][j];
  }
  return true;
}
const idealGamma={I:0,componentGamma:components.map(()=>1),speciesGamma:species.map(()=>1),speciesCharges:species.map(s=>dot(s.nu,charges))};
const ideal=solve(idealGamma),zeroI=solve(activitySet(0)),davies=activitySet(0.15),nonideal=solve(davies);
const h=1e-6,FD=nonideal.J.map(()=>Array(components.length).fill(0));
for(let k=0;k<components.length;k++){
  const xp=nonideal.x.slice(),xm=nonideal.x.slice();xp[k]+=h;xm[k]-=h;
  const p=nonideal.evaluate(xp).calculated,m=nonideal.evaluate(xm).calculated;
  for(let i=0;i<components.length;i++)FD[i][k]=(p[i]-m[i])/(2*h);
}
const fdError=maxAbsMatrixDiff(nonideal.J,FD);
const asymmetry=maxAbsMatrixDiff(nonideal.J,nonideal.J[0].map((_,j)=>nonideal.J.map(r=>r[j])));
const output={
 status:"SYNTHETIC_FIXED_ACTIVITY_COEFFICIENT_VALIDATION",
 activity_model:"Davies equation, log10(gamma_i)=-0.509 z_i^2(sqrt(I)/(1+sqrt(I))-0.3I), I fixed externally during each solve",
 ionic_strength_M:0.15,
 components:components.map((name,i)=>({name,charge:charges[i],gamma:davies.componentGamma[i]})),
 species:species.map((s,i)=>({name:s.name,charge:davies.speciesCharges[i],gamma:davies.speciesGamma[i]})),
 ideal_limit:{max_free_activity_difference:Math.max(...ideal.a.map((v,i)=>Math.abs(v-zeroI.a[i]))),max_species_concentration_difference:Math.max(...ideal.c.map((v,i)=>Math.abs(v-zeroI.c[i])))},
 ideal:{iterations:ideal.iterations,mass_balance_residual_max_abs:normInf(ideal.F)},
 fixed_gamma_nonideal:{iterations:nonideal.iterations,mass_balance_residual_max_abs:normInf(nonideal.F),free_concentrations:nonideal.free,species_concentrations:nonideal.c,jacobian_fd_max_abs_error:fdError,jacobian_asymmetry:asymmetry,jacobian_positive_definite:choleskyPositive(nonideal.J)},
 limitations:[
  "Synthetic totals and formation coefficients; no experimental fit.",
  "Davies gamma values use externally fixed I=0.15 M and are held constant during equilibrium solving.",
  "This is not a self-consistent ionic-strength solve: species contributions to I are not fed back into gamma.",
  "Composition-dependent activity coefficients require derivatives from a consistent excess-Gibbs model; the fixed-gamma Jacobian must not be reused for that case.",
  "Davies is an approximate aqueous electrolyte model and is not automatically appropriate for concentrated organic extraction phases."
 ]
};
assert(normInf(ideal.F)<1e-11&&normInf(zeroI.F)<1e-11,"ideal mass balance");
assert(output.ideal_limit.max_free_activity_difference<1e-12,"Davies I=0 ideal limit");
assert(normInf(nonideal.F)<1e-11,"fixed-gamma mass balance");
assert(fdError<1e-6,"fixed-gamma analytic Jacobian");
assert(asymmetry<1e-12,"fixed-gamma reciprocity");
assert(choleskyPositive(nonideal.J),"fixed-gamma positive definiteness");
console.log(JSON.stringify(output,null,2));
