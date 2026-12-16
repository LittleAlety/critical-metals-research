# B21 identifiability audit

Input: `data/transcribed/baldwin2018_table_s4_water_loading.csv` blob `3e4467d2a65399565965792a6635fbaf700669d3`.

Conditional linear model W-W0=qM*x+qN*n. Near stoichiometry, nitrate residual after projection on metal determines information for qN. The exact stoichiometric limit has rank one. The rounding envelope is 0.002 M if both columns are rounded to nearest 0.001 M; observed deviations cannot establish independent nitrate variation. Synthetic paired designs are algebraic illustrations, not established chemically feasible conditions. No independent source validation.

```json
{
  "observed": {
    "n": 29,
    "projection": 3.0031753407682764,
    "singular_values": [
      0.5086694690242651,
      0.0011710177505738957
    ],
    "condition": 434.3823727479579,
    "nitrate_residual_norm": 0.0037066996178542915,
    "qN_se_at_sigma_0_001": 0.269781774380432,
    "qN_se_at_sigma_0_005": 1.34890887190216
  },
  "designs": [
    {
      "delta": 0.005,
      "n": 31,
      "projection": 3.003079927884614,
      "singular_values": [
        0.5165168326285395,
        0.0025222234994846642
      ],
      "condition": 204.78630570767152,
      "nitrate_residual_norm": 0.007984199766630432,
      "qN_se_at_sigma_0_001": 0.12524736720384308,
      "qN_se_at_sigma_0_005": 0.6262368360192154
    },
    {
      "delta": 0.01,
      "n": 31,
      "projection": 3.003079927884614,
      "singular_values": [
        0.5166475395113116,
        0.004617349554425428
      ],
      "condition": 111.89266340386524,
      "nitrate_residual_norm": 0.014620104169035917,
      "qN_se_at_sigma_0_001": 0.06839896545456299,
      "qN_se_at_sigma_0_005": 0.34199482727281494
    },
    {
      "delta": 0.02,
      "n": 31,
      "projection": 3.003079927884614,
      "singular_values": [
        0.5171701827776356,
        0.009000113651891095
      ],
      "condition": 57.4626280045884,
      "nitrate_residual_norm": 0.02852625888393818,
      "qN_se_at_sigma_0_001": 0.03505542048358307,
      "qN_se_at_sigma_0_005": 0.17527710241791536
    },
    {
      "delta": 0.04,
      "n": 31,
      "projection": 3.003079927884614,
      "singular_values": [
        0.5192578013461899,
        0.0178139198696073
      ],
      "condition": 29.148991639515934,
      "nitrate_residual_norm": 0.05668992367179076,
      "qN_se_at_sigma_0_001": 0.017639819128872913,
      "qN_se_at_sigma_0_005": 0.08819909564436457
    }
  ],
  "rounding_bound_M": 0.002,
  "max_delta": 0.0010000000000000148,
  "note": "Designs synthetic; fixed predictors, independent homoscedastic water error, known baseline. Rounding bound assumes nearest 0.001 M for both predictors."
}
```

Reproduction (JavaScript, pass CSV text to audit):
```js
function audit(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(",")).filter(r=>!r[1].startsWith("baseline")).map(r=>({id:r[0],x:+r[3],n:+r[4],w:+r[2]}));
if(rows.length!==29||rows.some(r=>!Number.isFinite(r.x+r.n+r.w)))throw Error("input");
function calc(rows){let a=0,b=0,c=0;for(const r of rows){a+=r.x*r.x;b+=r.x*r.n;c+=r.n*r.n}const k=b/a;const residual=rows.reduce((s,r)=>s+(r.n-k*r.x)**2,0);const det=a*residual;const hi=(a+c+Math.hypot(a-c,2*b))/2;const lo=det/hi;return {n:rows.length,projection:k,singular_values:[Math.sqrt(hi),Math.sqrt(lo)],condition:Math.sqrt(hi/lo),nitrate_residual_norm:Math.sqrt(residual),qN_se_at_sigma_0_001:0.001/Math.sqrt(residual),qN_se_at_sigma_0_005:0.005/Math.sqrt(residual)}}
const observed=calc(rows);const designs=[0.005,0.01,0.02,0.04].map(d=>({delta:d,...calc([...rows,{x:.02,n:.06+d},{x:.02,n:.06-d}])}));return {observed,designs,rounding_bound_M:.002,max_delta:Math.max(...rows.map(r=>Math.abs(r.n-3*r.x))),note:"Designs synthetic; fixed predictors, independent homoscedastic water error, known baseline. Rounding bound assumes nearest 0.001 M for both predictors."}}
```
