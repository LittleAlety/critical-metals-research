# U394 B25.3C2: global finite-change selectivity constraints
Baseline C1 blob 9176f0840d343e9af54fefdb965aa93e19fa109b. Synthetic only.

For positive A_i=K_i2, B_i=K_i3 and common nitrate exponent, alpha_ij(x)=(A_i+B_i x)/(A_j+B_j x). Its derivative is (B_i A_j-A_i B_j)/(A_j+B_j x)^2. Hence each pair is monotone or constant over all positive x, irrespective of how nitrate or acid changes x. Each pair can cross alpha=1 at most once (unless identically one). The log selectivity derivative with respect to log x is n_i-n_j in [-1,1], so |Delta ln alpha| <= |Delta ln x|. For any common sequence of states, all nonconstant pair selectivities must share the same ordering of states up to reversal. A reproducible interior reversal in a pair along a sequence with independently verified monotonic free ligand rejects this class; inconsistent state rankings between pairs also reject it without measuring x. This is a global constraint, not a claim that finite differences have rank one. With varying nitrate exponents or aqueous complexes the invariant need not hold.

Executed JS:
```js
let seed=396;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let max=0,viol=0,checks=0;
for(let k=0;k<1000;k++){
 const K=Array.from({length:6},()=>[10**(6*rnd()-3),10**(6*rnd()-3)]);
 const x1=10**(-4+4*rnd()),x2=10**(-4+4*rnd()),r1=.1+5*rnd(),r2=.1+5*rnd();
 const D=(i,x,r)=>r**3*x*x*(K[i][0]+K[i][1]*x);
 for(let i=1;i<6;i++)for(let j=0;j<i;j++){
 const a=D(i,x1,r1)/D(j,x1,r1),b=D(i,x2,r2)/D(j,x2,r2);
 const det=K[i][1]*K[j][0]-K[i][0]*K[j][1];
 if(Math.sign(b-a)!==Math.sign(det*(x2-x1)))viol++;
 const bound=Math.abs(Math.log(x2/x1));max=Math.max(max,Math.abs(Math.log(b/a))-bound);checks++;
 }
}
console.log({cases:1000,checks,viol,maxExcess:max});
```
Result: 1000 cases, 15000 pair checks, zero sign violations, zero positive bound excess. These are arbitrary positive states, not solved equilibria or independent experimental validation.

Experimental admission: >=3 shared states with simultaneous metal distribution measurements, same ligand/solvent/temperature and transferable coefficients; propagate correlated measurement errors before asserting incompatible rankings. Qiu single-metal endpoints do not satisfy shared-state requirement. No new data, no remote CI. PARTIALLY_SUPPORTED.
