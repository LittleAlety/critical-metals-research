# U36 smooth-response falsification pilot

Input: [U36 derived isomer contrasts](u36_isomer_external_check_result.json), blob 419895663ef3b5afa42680751fef114d992c1880. This is a secondary derived table, not a fresh primary transcription. Fit ordinary least squares to the 14 contrasts using atomic number Z (Pm absent), holding out one metal at a time. Compare constant, linear and quadratic models in Z-64. No uncertainty weights.

| degree | LO-metal MAE | RMSE | held-out Gd residual |
|---|---:|---:|---:|
|0|0.374594|0.440039|0.531646|
|1|0.204616|0.260776|0.549719|
|2|0.142257|0.170193|0.365062|

Quadratic smooth response improves prediction within this source, but Gd remains above its held-out prediction. This is not a test of Shannon radius specifically, nor a source-independent mechanism test. Gd was selected post hoc; no p-value or mechanism attribution. A two-ligand matrix has centered rank at most one, so it cannot validate three modes.

## Third-source screening
- https://doi.org/10.1039/D5RA00815H (2025): seven DGA extractants including TODGA; extraction Fig. 5 reports severe detection-limit censoring for heavier lanthanides; only La/Ce/Pr measurable in some cases. Do not use censored values as exact D, or treat stripping as extraction. Not eligible for full Gd response matrix under this condition.
- https://doi.org/10.1016/j.net.2024.103379 (2025): branched DGA study, candidate; primary numeric matrix not yet verified.
- https://doi.org/10.1039/D5RA03801D (2025): aggregation/speciation candidate; numerical eligibility not yet established.

Decision: DESCRIPTIVE_SMOOTH_BASELINE_IMPROVEMENT; EXTERNAL_RANK_VALIDATION_BLOCKED. No raw third-party data redistributed. No full repository tests run.

Reproduction (Node.js, from repository root):
```js
const j=require('./outputs/u33/u36_isomer_external_check_result.json');
const x=j.rows.map(r=>r.delta_log10D), z=[57,58,59,60,62,63,64,65,66,67,68,69,70,71];
const ids=x.map((_,i)=>i);
for(const k of [0,1,2]){
 const f=i=>Array.from({length:k+1},(_,p)=>(z[i]-64)**p);
 const e=ids.map(i=>{
 const t=ids.filter(v=>v!==i), p=k+1;
 const a=Array.from({length:p},(_,m)=>[...Array.from({length:p},(_,n)=>t.reduce((s,v)=>s+f(v)[m]*f(v)[n],0)),t.reduce((s,v)=>s+f(v)[m]*x[v],0)]);
 for(let m=0;m<p;m++){const d=a[m][m];a[m]=a[m].map(v=>v/d);for(let n=0;n<p;n++)if(n!==m){const q=a[n][m];a[n]=a[n].map((v,l)=>v-q*a[m][l]);}}
 return x[i]-f(i).reduce((s,v,m)=>s+v*a[m][p],0);
 });
 console.log(k,e.reduce((s,v)=>s+Math.abs(v),0)/14,Math.sqrt(e.reduce((s,v)=>s+v*v,0)/14),e[6]);
}
```
