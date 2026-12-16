# U394 B23.1–B23.5: weighted conservation and finite-reservoir response pilot

## Theorems and scope
For compatible affine constraints Az=b and positive definite W, the weighted projection is z*=z-W^-1 A^T (AW^-1 A^T)^+ (Az-b). For any feasible h, ||h-z||_W² = ||h-z*||_W² + r^T (AW^-1 A^T)^+ r. Proof: the correction is W-orthogonal to ker A. Redundant rows are allowed mathematically; the numerical pilot below tests only full row rank and diagonal W. Nonnegativity constraints require a separate quadratic program; equality becomes an inequality for a general convex projection.

For a finite state binding polynomial Z=sum_s exp(log K_s + n_s^T u), the gradient of log Z is E[n], Hessian C=Cov(n) is PSD, and rank(C) <= min(d,m-1, affine dimension of stoichiometric vectors). A conserved linear combination of n is a null direction. Individual off-diagonal entries need not be positive.

For a locally stable finite reservoir with positive stiffness/compliance block R in the same susceptibility units, eliminating a constrained variable gives C_eff=C_aa-C_ab(C_bb+R)^-1 C_ba. This is the Schur complement of the augmented PSD block, not a universal formula for arbitrary experimental paths. It remains PSD but off-diagonal signs may reverse. Scalar example C=[[2,0.5,1],[0.5,2,1],[1,1,1]], R=0.1: C_eff12=0.5-1/1.1=-0.40909. C is positive definite (leading minors 2,3.75,0.75). This is a mathematical counterexample, not experimental evidence.

## Executed deterministic synthetic pilot
{
  "cases": 2000,
  "maxClosure": 5.329070518200751e-15,
  "maxIdentity": 2.9531932455029164e-14,
  "maxNull": 4.263256414560601e-14,
  "flips": 377,
  "maxMinimumFlipMagnitude": 0.30030931280075274
}
Flip counts are properties of this arbitrary synthetic generator, not physical probabilities. No new experimental data or cross-source validation. Next: redundant rows, dense W, active inequalities, finite-difference binding-polynomial tests, and independent acid/water/metal response measurements. Prior report: U394_B22_9I45_HELD_SERIES_JOINT_PREDICTION.md. Overall PARTIALLY_SUPPORTED.

## Reproduction
```js
function audit(){
let seed=12345;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let maxClosure=0,maxIdentity=0,maxNull=0,minFlip=0,flips=0;
for(let i=0;i<2000;i++){
// A rows [1,0,a,b], [0,1,c,d]; diagonal positive W.
const a=rand(),b=rand(),c=rand(),d=rand(),A=[[1,0,a,b],[0,1,c,d]],v=Array.from({length:4},()=>.1+rand()*3),z=Array.from({length:4},()=>rand()*4),h=Array.from({length:4},()=>rand()*4);
const dot=(x,y)=>x.reduce((s,t,j)=>s+t*y[j],0),r=A.map(row=>dot(row,z)-dot(row,h));
const G=A.map(row=>A.map(col=>dot(row,col.map((x,j)=>x*v[j])))),det=G[0][0]*G[1][1]-G[0][1]**2;
const u=[(G[1][1]*r[0]-G[0][1]*r[1])/det,(G[0][0]*r[1]-G[0][1]*r[0])/det];
const p=z.map((x,j)=>x-v[j]*(A[0][j]*u[0]+A[1][j]*u[1]));
const norm=(x,y)=>x.reduce((s,t,j)=>s+(t-y[j])**2/v[j],0);
maxClosure=Math.max(maxClosure,...A.map(row=>Math.abs(dot(row,p)-dot(row,h))));
maxIdentity=Math.max(maxIdentity,Math.abs(norm(z,h)-dot(r,u)-norm(p,h)));
maxNull=Math.max(maxNull,Math.abs(dot(r,u)-norm(z,p)));
// covariance PSD example C = I + vv^T; finite reservoir conditioning on third component
const x=rand()*2-1,y=rand()*2-1,w=rand()*2-1;
// general Gram covariance from two latent variables
const l=Array.from({length:3},()=>[rand()*2-1,rand()*2-1]);
const C=l.map(row=>l.map(col=>dot(row,col)));const R=C[0][1]-C[0][2]*C[1][2]/(C[2][2]+.05);
if(C[0][1]*R<0){flips++;minFlip=Math.max(minFlip,Math.min(Math.abs(C[0][1]),Math.abs(R)));}
}
if(Math.max(maxClosure,maxIdentity,maxNull)>1e-10)throw Error("projection invariant");
return {cases:2000,maxClosure,maxIdentity,maxNull,flips,maxMinimumFlipMagnitude:minFlip};
}
console.log(audit());
```
