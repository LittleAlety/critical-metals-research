import assert from "node:assert/strict";

const components=["L","H","W","La","Pr","NO3","Na"];
const charges=[0,1,0,3,3,-1,1];
const baseTotals=[0.12,0.06,0.10,0.02,0.02,0.26,0.08];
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
const speciesCharges=species.map(s=>s.nu.reduce((v,x,i)=>v+x*charges[i],0));
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),normInf=a=>Math.max(...a.map(Math.abs));
const A_DAVIES=0.509;
function lnGamma(z,I){
 const root=Math.sqrt(I),f=root/(1+root)-0.3*I;
 return -A_DAVIES*z*z*Math.LN10*f;
}
function dLnGamma_dI(z,I){
 const root=Math.sqrt(I),df=1/(2*root*(1+root)**2)-0.3;
 return -A_DAVIES*z*z*Math.LN10*df;
}
function gamma(z,I){return Math.exp(lnGamma(z,I));}
function evaluate(x,I,T=baseTotals){
 const gc=charges.map(z=>gamma(z,I)),gs=speciesCharges.map(z=>gamma(z,I));
 const dgc=charges.map(z=>dLnGamma_dI(z,I)),dgs=speciesCharges.map(z=>dLnGamma_dI(z,I));
 const a=x.map(Math.exp),free=a.map((v,i)=>v/gc[i]);
 const c=species.map((s,k)=>s.beta*Math.exp(dot(s.nu,x))/gs[k]);
 const calc=free.slice(),J=free.map((v,i)=>free.map((_,j)=>i===j?v:0));
 for(let s=0;s<species.length;s++)for(let i=0;i<components.length;i++){
  calc[i]+=species[s].nu[i]*c[s];
  for(let j=0;j<components.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
 }
 const F=calc.map((v,i)=>v-T[i]);
 let Icalc=0;
 for(let i=0;i<components.length;i++)Icalc+=0.5*charges[i]**2*free[i];
 for(let s=0;s<species.length;s++)Icalc+=0.5*speciesCharges[s]**2*c[s];
 const b=free.map((v,i)=>-v*dgc[i]);
 for(let s=0;s<species.length;s++)for(let i=0;i<components.length;i++)b[i]-=species[s].nu[i]*c[s]*dgs[s];
 const crow=components.map((_,k)=>{
  let v=0.5*charges[k]**2*free[k];
  for(let s=0;s<species.length;s++)v+=0.5*speciesCharges[s]**2*species[s].nu[k]*c[s];
  return v;
 });
 let d=-1;
 for(let i=0;i<components.length;i++)d-=0.5*charges[i]**2*free[i]*dgc[i];
 for(let s=0;s<species.length;s++)d-=0.5*speciesCharges[s]**2*c[s]*dgs[s];
 const augmented=J.map((row,i)=>[...row,b[i]]);
 augmented.push([...crow,d]);
 return {gc,gs,a,free,c,calc,F,Icalc,G:Icalc-I,J,b,crow,d,augmented};
}
function solveLinear(A,b){
 const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
 for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];
  if(Math.abs(M[k][k])<1e-22)throw new Error("singular augmented response system");
  const q=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=q;
  for(let i=0;i<n;i++)if(i!==k){const z=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=z*M[k][j];}}
 return M.map(r=>r[n]);
}
function solveAtI(T,I,start){
 let x=start||T.map((v,i)=>Math.log(v*charges.map(z=>gamma(z,I))[i])),ev=evaluate(x,I,T),it=0;
 for(;it<150;it++){const n=normInf(ev.F);if(n<2e-13)break;const dx=solveLinear(ev.J,ev.F.map(v=>-v));let step=1,ok=false;
  for(let ls=0;ls<70;ls++){const xt=x.map((v,i)=>v+step*dx[i]);if(xt.every(Number.isFinite)){const e=evaluate(xt,I,T);if(normInf(e.F)<n){x=xt;ev=e;ok=true;break;}}step*=0.5;}
  if(!ok)throw new Error("inner Newton line search failed");
 }
 if(normInf(ev.F)>1e-10)throw new Error("inner balances failed");
 return {...ev,x,innerIterations:it};
}
function solveSelf(T=baseTotals,startI=0.15){
 let I=startI,state=null,it=0;
 for(;it<300;it++){state=solveAtI(T,I,state?.x);const err=state.Icalc-I;if(Math.abs(err)<2e-13)break;I=0.5*I+0.5*state.Icalc;}
 if(Math.abs(state.Icalc-I)>1e-10)throw new Error("outer ionic-strength closure failed");
 I=state.Icalc;state=solveAtI(T,I,state.x);return {...state,I,outerIterations:it+1};
}
const state=solveSelf();
const n=components.length;
const augFD=Array.from({length:n+1},()=>Array(n+1).fill(0)),h=1e-6;
const baseResidual=[...state.F,state.G];
for(let k=0;k<n+1;k++){
 const xp=state.x.slice(),xm=state.x.slice(),Ip=state.I,Im=state.I;
 if(k<n){xp[k]+=h;xm[k]-=h;} 
 const ep=evaluate(xp,Ip+(k===n?h:0)),em=evaluate(xm,Im-(k===n?h:0));
 const rp=[...ep.F,ep.G],rm=[...em.F,em.G];
 for(let i=0;i<n+1;i++)augFD[i][k]=(rp[i]-rm[i])/(2*h);
}
const augError=Math.max(...state.augmented.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-augFD[i][j]))));
const response=[];
for(let k=0;k<n;k++){
 const rhs=Array(n+1).fill(0);rhs[k]=1;
 const dx=solveLinear(state.augmented,rhs);
 response.push({perturbed_total:components[k],dln_activity_dT:dx.slice(0,n),dI_dT:dx[n]});
}
function solveForT(T){return solveSelf(T,state.I);}
const fdResponse=[];
for(let k=0;k<n;k++){
 const Tp=baseTotals.slice(),Tm=baseTotals.slice(),dt=1e-6;
 Tp[k]+=dt;Tm[k]-=dt;
 const p=solveForT(Tp),m=solveForT(Tm);
 fdResponse.push({perturbed_total:components[k],dln_activity_dT:p.x.map((v,i)=>(v-m.x[i])/(2*dt)),dI_dT:(p.I-m.I)/(2*dt)});
}
let responseError=0;
for(let k=0;k<n;k++){
 for(let i=0;i<n;i++)responseError=Math.max(responseError,Math.abs(response[k].dln_activity_dT[i]-fdResponse[k].dln_activity_dT[i]));
 responseError=Math.max(responseError,Math.abs(response[k].dI_dT-fdResponse[k].dI_dT));
}
const output={
 status:"SYNTHETIC_FULL_IMPLICIT_ACTIVITY_RESPONSE_VALIDATION",
 equilibrium:{ionic_strength_M:state.I,outer_iterations:state.outerIterations,inner_newton_iterations:state.innerIterations,mass_balance_residual_max_abs:normInf(state.F),ionic_strength_residual:state.G},
 full_augmented_jacobian:{definition:"d(F_1..F_n,G_I)/d(ln a_1..ln a_n,I)",matrix:state.augmented,max_analytic_vs_central_FD_error:augError},
 inventory_sensitivity:{definition:"d(ln activities,I)/d(analytical component totals)",analytic_response:response,max_analytic_vs_full_resolve_FD_error:responseError},
 charge_balance:{total_charge:baseTotals.reduce((s,v,i)=>s+v*charges[i],0),species_charge_reconstruction:state.free.reduce((s,v,i)=>s+v*charges[i],0)+state.c.reduce((s,v,i)=>s+v*speciesCharges[i],0)},
 limitations:["Synthetic species, constants and inventories only.","Davies aqueous activity model; no organic phase or solvent-specific nonideality.","The augmented derivative includes dgamma/dI and the ionic-strength closure but does not establish that Davies is accurate for concentrated nitrate/lanthanide solutions.","No experimental fitting, uncertainty propagation or cross-source validation."]
};
assert(normInf(state.F)<1e-10,"mass balance");
assert(Math.abs(state.G)<1e-10,"ionic strength closure");
assert(augError<2e-6,"augmented analytic Jacobian");
assert(responseError<2e-4,"full implicit sensitivity vs re-solved perturbations");
assert(Math.abs(output.charge_balance.total_charge-output.charge_balance.species_charge_reconstruction)<1e-10,"charge conservation");
console.log(JSON.stringify(output,null,2));
