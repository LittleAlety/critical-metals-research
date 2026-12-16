# U394-B21.4/5 — unknown background and rounding audit

Input blob: 3e4467d2a65399565965792a6635fbaf700669d3

Unknown intercept: center all three columns before projecting nitrate onto metal. Under iid water error and exact predictors, SE(qN)=sigma/||r||. OLS coefficients are diagnostics, not physical estimates; omitted element effects can bias them.

Rounding feasibility: each printed metal/nitrate pair admits exact N=3M if |N-3M| <= 0.002 M for independent rounding to 0.001 M. Thus exact rank deficiency remains compatible with all observations. No independent mechanism identification is certified.

Designs use only nonnegative excess nitrate, with two hypothetical points at M=0.020 M, N=0.060 and 0.060+delta M. These require independent acid/counterion accounting and matched water activity; feasibility is not established. No new experimental observations.

## Executed results

```json
{
  "n": 29,
  "base": {
    "k": 3.0109707924347617,
    "rn": 0.003532026257049677,
    "qN": 4.132010431989251,
    "qM": -10.599541441537756,
    "b": 0.07408015705555387,
    "sse": 0.009380492230701261,
    "seN_5mM": 1.4156180153022222,
    "ciHalf_5mM": 2.7746113099923555
  },
  "designs": [
    {
      "extraNitrate": 0.005,
      "rn": 0.006127537421735124,
      "seN_5mM": 0.8159884886650205
    },
    {
      "extraNitrate": 0.01,
      "rn": 0.01053425868328452,
      "seN_5mM": 0.47464184716992625
    },
    {
      "extraNitrate": 0.02,
      "rn": 0.020072972824581342,
      "seN_5mM": 0.24909115573937335
    },
    {
      "extraNitrate": 0.04,
      "rn": 0.03958857033114236,
      "seN_5mM": 0.12629907971358967
    }
  ],
  "rounding": true,
  "exactStoichiometryCompatible": true
}
```

## Reproduction (JavaScript)

```js
function audit(csv){const rows=csv.trim().split(/\r?\n/).slice(1).map(s=>s.split(",")).filter(r=>r[4]!=="NA");const x=rows.map(r=>+r[3]),n=rows.map(r=>+r[4]),w=rows.map(r=>+r[2]);const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),mean=a=>a.reduce((s,v)=>s+v,0)/a.length,center=a=>a.map(v=>v-mean(a));function calc(x,n,w){const X=center(x),N=center(n),W=center(w),k=dot(X,N)/dot(X,X),r=N.map((v,i)=>v-k*X[i]),rn=Math.sqrt(dot(r,r)),qN=dot(r,W)/dot(r,r),qM=dot(X,W)/dot(X,X)-k*qN,b=mean(w)-qM*mean(x)-qN*mean(n),sse=w.reduce((s,v,i)=>s+(v-b-qM*x[i]-qN*n[i])**2,0);return {k,rn,qN,qM,b,sse,seN_5mM:.005/rn,ciHalf_5mM:1.96*.005/rn};}const base=calc(x,n,w);const designs=[.005,.01,.02,.04].map(d=>{const X=[...x,.02,.02],N=[...n,.06,.06+d];const a=center(X),b=center(N),k=dot(a,b)/dot(a,a),rn=Math.sqrt(dot(b.map((v,i)=>v-k*a[i]),b.map((v,i)=>v-k*a[i])));return {extraNitrate:d,rn,seN_5mM:.005/rn}});const rounding=rows.every(r=>Math.abs(+r[4]-3*+r[3])<=.002+1e-12);return {n:rows.length,base,designs,rounding,exactStoichiometryCompatible:rounding};}
```

Next: charge-balanced acid/water/metal binding polynomial and constrained response Jacobian. Do not interpret nitrate excess as a freely controllable organic concentration.
