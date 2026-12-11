import { solve } from "./u393_c12_stable_solver.mjs";

const seed0 = 4172026;
let seed = seed0;
const rand = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
const metals0 = Array.from({ length: 4 }, (_, i) => ({
  total: 0.008 + 0.012 * (i + 1),
  states: [
    { n: 1, k: 0.8 + 0.2 * (i + 1) },
    { n: 2, k: 0.12 + 0.035 * (i + 1) },
    { n: 3, k: 0.015 + 0.004 * (i + 1) }
  ]
}));
const LT = 0.18, phi = 1.0, acid = [{ k: 0.35, n: 1 }];
const perturb = (base, k, d) => base.map((m, i) => ({
  ...m, total: m.total * Math.exp(i === k ? d : 0)
}));
const evaluate = (h) => {
  const plus = [], minus = [];
  for (let k = 0; k < metals0.length; k++) {
    plus.push(solve(LT, phi, perturb(metals0, k, h), acid).metals.map(x => x.logD));
    minus.push(solve(LT, phi, perturb(metals0, k, -h), acid).metals.map(x => x.logD));
  }
  return metals0.map((_, i) => metals0.map((__, k) => (plus[k][i] - minus[k][i]) / (2 * h)));
};
const maxAbs = a => Math.max(0, ...a.flat().map(Math.abs));
const subtract = (a,b) => a.map((r,i)=>r.map((v,j)=>v-b[i][j]));
const scaleAdd = (a,sa,b,sb) => a.map((r,i)=>r.map((v,j)=>sa*v+sb*b[i][j]));

// One-sided Jacobi SVD. Avoid forming A^T A: squaring the condition number
// creates a sqrt(machine-epsilon) floor in tiny singular values.
function singularValues(A) {
  const B=A.map(row=>row.slice()), m=B.length, n=B[0].length;
  for(let sweep=0;sweep<100*n*n;sweep++){
    let changed=false;
    for(let p=0;p<n;p++)for(let q=p+1;q<n;q++){
      let alpha=0,beta=0,gamma=0;
      for(let i=0;i<m;i++){alpha+=B[i][p]*B[i][p];beta+=B[i][q]*B[i][q];gamma+=B[i][p]*B[i][q];}
      if(alpha===0||beta===0||Math.abs(gamma)<=1e-14*Math.sqrt(alpha*beta))continue;
      const zeta=(beta-alpha)/(2*gamma);
      const t=(zeta===0?1:Math.sign(zeta))/(Math.abs(zeta)+Math.sqrt(1+zeta*zeta));
      const c=1/Math.sqrt(1+t*t),s=c*t;
      for(let i=0;i<m;i++){const x=B[i][p],y=B[i][q];B[i][p]=c*x-s*y;B[i][q]=s*x+c*y;}
      changed=true;
    }
    if(!changed)break;
  }
  return Array.from({length:n},(_,j)=>Math.sqrt(B.reduce((s,row)=>s+row[j]*row[j],0))).sort((a,b)=>b-a);
}
const rankAt = (s,tol=1e-8) => s.filter(x=>x>(s[0]||1)*tol).length;

// Multi-scale central differences and Richardson extrapolation.
const h=0.08, R_h=evaluate(h), R_h2=evaluate(h/2);
const R_ext=scaleAdd(R_h2,4/3,R_h,-1/3);
const sH=singularValues(R_h),sH2=singularValues(R_h2),sExt=singularValues(R_ext);
const relativeSecond = s => (s[1]||0)/(s[0]||1);

// Analytic rank-one derivative from the shared free-ligand balance.
const base=solve(LT,phi,metals0,acid);
const mu=metals0.map(m=>{
  const w=m.states.map(s=>Math.exp(Math.log(s.k)+s.n*base.logL));
  return w.reduce((v,x,i)=>v+x*m.states[i].n,0)/w.reduce((v,x)=>v+x,0);
});
const N=base.metals.map((m,i)=>m.xs.reduce((v,x,j)=>v+x*metals0[i].states[j].n,0));
const R_analytic=mu.map(x=>N.map(y=>-x*y/base.der));
const analyticFD=maxAbs(subtract(R_ext,R_analytic));

// Explicit two-state response construction.
const U=[[1,0],[0,1],[1,1],[2,-1]], V=[[1,2,0,1],[0,1,2,-1]];
const R2=U.map(row=>V[0].map((_,j)=>row[0]*V[0][j]+row[1]*V[1][j]));
const s2=singularValues(R2);

// Seeded Gaussian-noise sensitivity demonstration; 2% cutoff is illustrative only.
function gaussian(){const u=Math.max(rand(),1e-12),v=rand();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v);}
function noisyRankOne(sigma){const A=R_analytic.map(r=>r.map(x=>x+sigma*gaussian()));return rankAt(singularValues(A),0.02);}
const noiseLevels=[0,1e-5,1e-4,1e-3].map(sigma=>{
  let falseRank2=0,reps=500;
  for(let i=0;i<reps;i++)if(noisyRankOne(sigma)>1)falseRank2++;
  return {sigma,repetitions:reps,rank2_fraction:falseRank2/reps};
});

const result={
  status:"SYNTHETIC_METHOD_VALIDATION_ONLY",
  seed:seed0,
  setup:{metals:4,states_per_metal:3,acid_states:1,LT,phi,central_step:h},
  singular_values:{
    finite_h:sH,finite_h_over_2:sH2,richardson_extrapolated:sExt,
    relative_second:{finite_h:relativeSecond(sH),finite_h_over_2:relativeSecond(sH2),richardson:relativeSecond(sExt)},
    apparent_rank:{finite_h:rankAt(sH),finite_h_over_2:rankAt(sH2),richardson:rankAt(sExt)}
  },
  analytic_vs_richardson_max_abs_error:analyticFD,
  explicit_two_state:{singular_values:s2,rank:rankAt(s2)},
  noise_sensitivity_500_replicates:noiseLevels,
  caveats:[
    "Synthetic model only; no experimental data are fitted.",
    "Finite-amplitude secants are not local Jacobians and may appear higher rank.",
    "The noise experiment uses a 2% relative singular-value cutoff and is a method demonstration, not a calibrated hypothesis test.",
    "The current solver's acid and water activities remain fixed conditional reservoirs."
  ]
};
const ratio=relativeSecond(sH2)/relativeSecond(sH);
if(!(Number.isFinite(analyticFD)&&analyticFD<5e-3))throw new Error("Richardson/analytic consistency check failed");
if(!(ratio>0.20&&ratio<0.30))throw new Error("second singular value does not show expected O(h^2) convergence");
if(!(relativeSecond(sExt)<relativeSecond(sH2)*2e-3))throw new Error("Richardson extrapolation did not remove leading finite-step component");
if(rankAt(s2)!==2)throw new Error("two-state rank construction failed");
console.log(JSON.stringify(result,null,2));
