# U394 B25.3C3: interval-certified global rank falsification
Baseline C2 blob b6fbd2b4fd45bea450ec949c0d9897e395f06224.

For shared states D_is=c_s(A_i+B_i x_s), rank(D)<=2, hence every 3x3 minor vanishes. Normalizing each column by a positive reference D preserves rank; centered reference-normalized selectivity has rank <=1. Test raw D rather than ratios to avoid shared-denominator covariance. For a 3x3 minor with entrywise interval bounds, determinant is multi-affine in nine entries; its exact extrema over the rectangular box occur at its 512 vertices. If zero is outside the resulting interval, no rank-two matrix can satisfy those measurement bounds. If zero is inside every minor interval, global feasibility is NOT established (different minors may require incompatible entries). Rectangular bounds are conservative for correlated errors provided the joint uncertainty set is contained in the box. No probabilistic confidence claim without simultaneous coverage. Positive common column or row scaling cannot alter rank. Missing entries are not imputed.

Synthetic adversarial example rows [1,1,1], [1,2,3], [1,2,4]: both nonconstant reference ratios have identical state ordering, yet determinant=1. Thus ordering alone is insufficient. Relative error boxes are defined around observed values, not around truth.

Executed JavaScript:
```js
function det(a){return a[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*a[7]-a[4]*a[6]);}
function bounds(a,h){let lo=Infinity,hi=-Infinity;for(let mask=0;mask<512;mask++){const d=det(a.map((v,i)=>v*(1+((mask>>i&1)?h:-h))));lo=Math.min(lo,d);hi=Math.max(hi,d);}return [lo,hi];}
let seed=397;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
let falseReject=0,checks=0;
for(let k=0;k<1000;k++){const A=Array.from({length:3},()=>.1+10*rnd()),B=Array.from({length:3},()=>.1+10*rnd()),x=Array.from({length:3},()=>.01+rnd()),c=Array.from({length:3},()=>.1+10*rnd());const d=A.flatMap((v,i)=>x.map((w,j)=>c[j]*(v+B[i]*w)));const obs=d.map(v=>v/(1+.05*(2*rnd()-1)));const [lo,hi]=bounds(obs,.05);if(lo>0||hi<0)falseReject++;checks++;}
const example=[1,1,1,1,2,3,1,2,4];let l=0,u=.5;for(let k=0;k<50;k++){let m=(l+u)/2;const [lo,hi]=bounds(example,m);if(lo>0||hi<0)l=m;else u=m;}
const result={checks,falseReject,exampleDet:det(example),bounds1pct:bounds(example,.01),bounds5pct:bounds(example,.05),criticalRelativeError:u};
console.log(result);
```
Results: {"checks":1000,"falseReject":0,"exampleDet":1,"bounds1pct":[0.7722989999999995,1.2339010000000004],"bounds5pct":[-0.09262500000000096,2.247625000000001],"criticalRelativeError":0.04554884989667807}. Synthetic tests only; no experimental rejection. Floating point extrema are not outward-rounded interval arithmetic; near-zero bounds require higher precision or tolerance before certification. Default-branch Woodhead code search returned no results; research branch data still unlocated. No remote CI, no main changes. PARTIALLY_SUPPORTED.
