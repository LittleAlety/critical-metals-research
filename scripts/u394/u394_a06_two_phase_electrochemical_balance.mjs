import assert from "node:assert/strict";

const components=["L","H","W","La","Pr","NO3","Na"];
const charges=[0,1,0,3,3,-1,1];
const totals=[0.12,0.06,0.10,0.02,0.02,0.26,0.08];
const Va=0.70,Vo=0.30;
const K={L:100,H:0.05,W:0.02,La:0.002,Pr:0.0015,NO3:0.01,Na:0.01};
const lnK=components.map(k=>Math.log(K[k]));
const aqSpecies=[
 {name:"H_L",beta:3,nu:[1,1,0,0,0,0,0]},
 {name:"HNO3",beta:8,nu:[0,1,0,0,0,1,0]},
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
const orgSpecies=[
 {name:"H_L_org",beta:3,nu:[1,1,0,0,0,0,0]},
 {name:"H2_L2_org",beta:0.5,nu:[2,2,0,0,0,0,0]},
 {name:"HNO3_org",beta:0.2,nu:[0,1,0,0,0,1,0]},
 {name:"NaNO3_org",beta:0.01,nu:[0,0,0,0,0,1,1]},
 {name:"La_L3_NO3_3_org",beta:2e4,nu:[3,0,0,1,0,3,0]},
 {name:"Pr_L3_NO3_3_org",beta:2.4e4,nu:[3,0,0,0,1,3,0]},
 {name:"La_L3_W1_org",beta:200,nu:[3,0,1,1,0,0,0]},
 {name:"Pr_L3_W2_org",beta:250,nu:[3,0,2,0,1,0,0]},
 {name:"L_W_org",beta:0.8,nu:[1,0,1,0,0,0,0]}
];
const allSpecies=[...aqSpecies,...orgSpecies];
const speciesCharge=s=>s.nu.reduce((v,x,i)=>v+x*charges[i],0);
const zSpeciesAq=aqSpecies.map(speciesCharge),zSpeciesOrg=orgSpecies.map(speciesCharge);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),normInf=a=>Math.max(...a.map(Math.abs));
function gamma(z,I){const r=Math.sqrt(I),f=r/(1+r)-0.3*I;return 10**(-0.509*z*z*f);}
const gammaComponents=I=>charges.map(z=>gamma(z,I));
const gammaSpeciesAq=I=>zSpeciesAq.map(z=>gamma(z,I));
function phase(x,I,species,gc,gs){
 const a=x.map(Math.exp),free=a.map((v,i)=>v/gc[i]),c=species.map((s,k)=>s.beta*Math.exp(dot(s.nu,x))/gs[k]);
 const totalsP=free.slice(),J=free.map((v,i)=>free.map((_,j)=>i===j?v:0));
 for(let s=0;s<species.length;s++)for(let i=0;i<components.length;i++){
  totalsP[i]+=species[s].nu[i]*c[s];
  for(let j=0;j<components.length;j++)J[i][j]+=species[s].nu[i]*species[s].nu[j]*c[s];
 }
 const charge=free.reduce((v,c,i)=>v+charges[i]*c,0)+c.reduce((v,cs,i)=>v+zSpeciesFor(species,i)*cs,0);
 return {a,free,c,totals:totalsP,J,charge};
}
function zSpeciesFor(species,i){return species[i]._charge??speciesCharge(species[i]);}
function evaluate(y,I){
 const n=components.length,x=y.slice(0,n),psi=y[n],xo=x.map((v,i)=>v+lnK[i]-charges[i]*psi);
 const aq=phase(x,I,aqSpecies,gammaComponents(I),gammaSpeciesAq(I));
 const org=phase(xo,I,orgSpecies,components.map(()=>1),orgSpecies.map(()=>1));
 const inventory=aq.totals.map((v,i)=>Va*v+Vo*org.totals[i]);
 const Jx=aq.J.map((r,i)=>r.map((v,j)=>Va*v+Vo*org.J[i][j]));
 const Jpsi=org.J.map(r=>-Vo*dot(r,charges));
 const chargeRow=charges.map((z,j)=>dot(charges,aq.J.map(r=>r[j])));
 const matrix=Jx.map((r,i)=>[...r,Jpsi[i]]);
 matrix.push([...chargeRow,0]);
 const residual=[...inventory.map((v,i)=>v-totals[i]),aq.charge];
 return {x,psi,xo,aq,org,inventory,residual,matrix};
}
function solveLinear(A,b){
 const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
 for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];
  if(Math.abs(M[k][k])<1e-20)throw new Error("singular electrochemical Newton matrix");
  const d=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=d;
  for(let i=0;i<n;i++)if(i!==k){const q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}}
 return M.map(r=>r[n]);
}
function solveAtI(I,start){
 let y=start||[...totals.map((v,i)=>Math.log(v*0.5*gamma(charges[i],I))),0],ev=evaluate(y,I),it=0;
 for(;it<200;it++){
  const nrm=normInf(ev.residual);if(nrm<1e-11)break;
  const dy=solveLinear(ev.matrix,ev.residual.map(v=>-v));
  let step=1,ok=false;
  for(let ls=0;ls<70;ls++){const yt=y.map((v,i)=>v+step*dy[i]);if(yt.every(Number.isFinite)){const e=evaluate(yt,I);if(normInf(e.residual)<nrm){y=yt;ev=e;ok=true;break;}}step*=0.5;}
  if(!ok)throw new Error("electrochemical Newton line search failed");
 }
 if(normInf(ev.residual)>1e-8)throw new Error("two-phase mass/charge balance did not converge");
 return {...ev,y,iterations:it};
}
function ionicStrength(aq){let I=0;for(let i=0;i<components.length;i++)I+=0.5*charges[i]**2*aq.free[i];for(let s=0;s<aqSpecies.length;s++)I+=0.5*zSpeciesAq[s]**2*aq.c[s];return I;}
let I=0.30,state=null,outer=0;
for(;outer<300;outer++){state=solveAtI(I,state?.y);const next=ionicStrength(state.aq);if(Math.abs(next-I)<2e-11){I=next;state=solveAtI(I,state.y);break;}I=0.5*I+0.5*next;}
if(outer>=300)throw new Error("two-phase ionic-strength iteration did not converge");
const Icheck=ionicStrength(state.aq);
const aqCharge=state.aq.charge,orgCharge=state.org.charge;
const totalCharge=totals.reduce((v,c,i)=>v+c*charges[i],0);
const D={La:state.org.totals[3]/state.aq.totals[3],Pr:state.org.totals[4]/state.aq.totals[4]};
const alpha=D.La/D.Pr;
const h=1e-6,FD=state.matrix.map(()=>Array(components.length+1).fill(0));
for(let k=0;k<components.length+1;k++){
 const yp=state.y.slice(),ym=state.y.slice();yp[k]+=h;ym[k]-=h;
 const p=evaluate(yp,I).residual,m=evaluate(ym,I).residual;
 for(let i=0;i<components.length+1;i++)FD[i][k]=(p[i]-m[i])/(2*h);
}
const fdError=Math.max(...state.matrix.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-FD[i][j]))));
const output={
 status:"SYNTHETIC_TWO_PHASE_ELECTROCHEMICAL_CHARGE_BALANCE",
phases:{aqueous_volume_L:Va,organic_volume_L:Vo,phase_ratio_organic_to_aqueous:Vo/Va},
partition_standard_state_coefficients:K,
donnan_dimensionless_potential:state.psi,
ionic_strength_aqueous_M:Icheck,ionic_strength_outer_iterations:outer+1,
charge_balance:{global_inventory_charge:totalCharge,aqueous_phase_charge:aqCharge,organic_phase_charge:orgCharge,volume_weighted_charge:Va*aqCharge+Vo*orgCharge},
global_mass_balance_max_abs_residual:normInf(state.inventory.map((v,i)=>v-totals[i])),
distribution_ratios:D,separation_factor_La_over_Pr:alpha,
electrochemical_partition_residual_max_abs:Math.max(...state.xo.map((v,i)=>Math.abs(v-state.x[i]-lnK[i]+charges[i]*state.psi))),
analytic_augmented_jacobian_fd_max_abs_error:fdError,
iterations:state.iterations,
limitations:[
 "Synthetic inventories, partition standard-state coefficients and formation constants only.",
 "Aqueous Davies coefficients use self-consistent aqueous ionic strength; organic activity coefficients are set to unity.",
 "The Donnan potential is a simplified electrochemical partition term; interfacial Galvani potentials and phase-specific standard chemical potentials are not experimentally calibrated.",
 "Aqueous hydrolysis and competing anions beyond nitrate are omitted.",
 "No fit to Baldwin or another experimental source; D and alpha are software-validation observables only."
]};
assert(Math.abs(totalCharge)<1e-12,"global inventory must be electroneutral");
assert(normInf(state.residual)<1e-8,"global mass and aqueous charge balance");
assert(Math.abs(aqCharge)<1e-8&&Math.abs(orgCharge)<1e-8,"both phases electroneutral");
assert(Math.abs(Va*aqCharge+Vo*orgCharge)<1e-8,"global phase charge conservation");
assert(Math.abs(Icheck-I)<1e-9,"aqueous ionic strength closure");
assert(fdError<2e-5,"electrochemical augmented Jacobian");
assert(Number.isFinite(alpha)&&alpha>0,"separation factor");
console.log(JSON.stringify(output,null,2));
