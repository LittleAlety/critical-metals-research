import assert from "node:assert/strict";

// U394-A04: charge-balanced aqueous nitrate/metal speciation with a
// self-consistent Davies ionic-strength outer iteration.
// All formation constants and totals are synthetic.
const components=["L","H","W","La","Pr","NO3","Na"];
const charges=[0,1,0,3,3,-1,1];
const totals=[0.12,0.06,0.10,0.02,0.02,0.20,0.08];
const species=[
 {name:"H_L",beta:3.0,nu:[1,1,0,0,0,0,0]},
 {name:"HNO3",beta:8.0,nu:[0,1,0,0,0,1,0]},
 {name:"NaNO3",beta:1.5,nu:[0,0,0,0,0,1,1]},
 {name:"La_NO3",beta:12,nu:[0,0,0,1,0,1,0]},
 {name:"La_NO3_2",beta:35,nu:[0,0,0,1,0,2,0]},
 {name:"La_NO3_3",beta:50,nu:[0,0,0,1,0,3,0]},
 {name:"Pr_NO3",beta:14,nu:[0,0,0,0,1,1,0]},
 {name:"Pr_NO3_2",beta:42,nu:[0,0,0,0,1,2,0]},
 {name:"Pr_NO3_3",beta:58,nu:[0,0,0,0,1,3,0]},
 {name:"La_L3_W1",beta:20,nu:[3,0,1,1,0,0,0]},
 {name:"Pr_L3_W2",beta:24,nu:[3,0,2,0,1,0,0]},
 {name:"L_W",beta:0.8,nu:[1,0,1,0,0,0,0]}
];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const normInf=a=>Math.max(...a.map(Math.abs));
function gammaDavies(z,I){
 if(!(I>=0&&I<=0.5))throw new Error("Davies model outside configured 0<=I<=0.5 M range");
 const root=Math.sqrt(I),term=I===0?0:root/(1+root)-0.3*I;
 return 10**(-0.509*z*z*term);
}
const speciesCharges=species.map(s=>dot(s.nu,charges));
function gammas(I){return {
 components:charges.map(z=>gammaDavies(z,I)),
 species:speciesCharges.map(z=>gammaDavies(z,I))
};}
function solveLinear(A,b){
 const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
 for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];
  if(Math.abs(M[k][k])<1e-22)throw new Error("singular speciation Jacobian");
  const d=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=d;
  for(let i=0;i<n;i++)if(i!==k){const q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}}
 return M.map(r=>r[n]);
}
function evaluate(x,I){
 const g=gammas(I),a=x.map(Math.exp),free=a.map((v,i)=>v/g.components[i]);
 const c=species.map((s,k)=>s.beta*Math.exp(dot(s.nu,x))/g.species[k]);
 const calc=free.slice(),J=free.map((v,i)=>free.map((_,j)=>i===j?v:0));
 for(let s=0;s<species.length;s++)for(let i=0;i<components.length;i++){
  calc[i]+=species[s].nu[i]*c[s];
  for(let j=0;j<components.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
 }
 return {g,a,free,c,calc,F:calc.map((v,i)=>v-totals[i]),J};
}
function solveAtI(I,start){
 let x=start||totals.map((v,i)=>Math.log(v*gammas(I).components[i])),ev=evaluate(x,I),iterations=0;
 for(;iterations<150;iterations++){
  const nrm=normInf(ev.F);if(nrm<2e-13)break;
  const dx=solveLinear(ev.J,ev.F.map(v=>-v));
  let step=1,ok=false;
  for(let ls=0;ls<70;ls++){
   const xt=x.map((v,i)=>v+step*dx[i]);
   if(xt.every(Number.isFinite)){const next=evaluate(xt,I);if(normInf(next.F)<nrm){x=xt;ev=next;ok=true;break;}}
   step*=0.5;
  }
  if(!ok)throw new Error("aqueous speciation Newton line search failed");
 }
 if(normInf(ev.F)>1e-11)throw new Error("aqueous component balances failed");
 return {...ev,x,iterations};
}
function ionicStrength(state){
 let I=0;
 for(let i=0;i<components.length;i++)I+=charges[i]**2*state.free[i];
 for(let s=0;s<species.length;s++)I+=speciesCharges[s]**2*state.c[s];
 return 0.5*I;
}
let I=0.15,state=null,outer=0,outerError=Infinity;
for(;outer<200;outer++){
 state=solveAtI(I,state?.x);
 const Icalc=ionicStrength(state);
 outerError=Math.abs(Icalc-I);
 if(outerError<1e-11){I=Icalc;state=solveAtI(I,state.x);break;}
 I=0.5*I+0.5*Icalc;
}
if(outerError>1e-9)throw new Error("self-consistent ionic-strength iteration failed");
const Icheck=ionicStrength(state);
const totalCharge=totals.reduce((s,v,i)=>s+v*charges[i],0);
const speciesCharge=species.reduce((s,sp,k)=>s+state.c[k]*speciesCharges[k],0);
const freeCharge=state.free.reduce((s,v,i)=>s+v*charges[i],0);
const reconstructedCharge=freeCharge+speciesCharge;
const h=1e-6,FD=state.J.map(()=>Array(components.length).fill(0));
for(let k=0;k<components.length;k++){
 const xp=state.x.slice(),xm=state.x.slice();xp[k]+=h;xm[k]-=h;
 const p=evaluate(xp,I).calc,m=evaluate(xm,I).calc;
 for(let i=0;i<components.length;i++)FD[i][k]=(p[i]-m[i])/(2*h);
}
const fdError=Math.max(...state.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-FD[i][j]))));
const asymmetry=Math.max(...state.J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-state.J[j][i]))));
const output={
 status:"SYNTHETIC_CHARGE_BALANCED_AQUEOUS_SPECIATION",
 components:components.map((name,i)=>({name,charge:charges[i],total_M:totals[i],free_M:state.free[i],gamma:state.g.components[i]})),
 species:species.map((sp,i)=>({name:sp.name,charge:speciesCharges[i],concentration_M:state.c[i],gamma:state.g.species[i]})),
 ionic_strength:{self_consistent_M:Icheck,outer_iterations:outer+1,final_absolute_fixed_point_error:Math.abs(Icheck-I)},
 charge_balance:{input_total_charge_equivalents_per_L:totalCharge,reconstructed_free_plus_complex_charge_equivalents_per_L:reconstructedCharge,absolute_error:Math.abs(totalCharge-reconstructedCharge)},
 mass_balance:{max_absolute_residual_M:normInf(state.F),residuals_M:state.F},
 response_at_fixed_final_I:{jacobian_fd_max_abs_error:fdError,jacobian_asymmetry:asymmetry},
 limitations:[
  "All totals and formation constants are synthetic; no experiment fitted.",
  "Davies is used as an aqueous approximation with I<=0.5 M; high-charge complexes remain a model limitation.",
  "The outer fixed-point loop updates ionic strength, but the reported Jacobian is conditional at fixed final I; it is not the full derivative including dgamma/dI.",
  "No phase transfer, organic phase, solvent-specific activity model, hydrolysis or competing anions beyond nitrate.",
  "This validates charge bookkeeping and an aqueous speciation solver, not a TODGA extraction mechanism."
 ]
};
assert(Math.abs(totalCharge)<1e-12,"input inventory electroneutrality");
assert(normInf(state.F)<1e-10,"aqueous component balances");
assert(Math.abs(Icheck-I)<1e-9,"self-consistent ionic strength");
assert(Math.abs(totalCharge-reconstructedCharge)<1e-10,"charge reconstructed from free and complexes");
assert(fdError<1e-6,"fixed-I analytic Jacobian");
assert(asymmetry<1e-12,"fixed-I reciprocal response");
console.log(JSON.stringify(output,null,2));
