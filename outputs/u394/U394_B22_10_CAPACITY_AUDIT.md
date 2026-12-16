# U394 B22.10 — conditional water capacity falsification

Input: data/transcribed/baldwin2018_table_s4_water_loading.csv, blob 3e4467d2a65399565965792a6635fbaf700669d3. Actual repository transcription, not independent SI verification.

For a model with constant background b and metal-associated states containing at most c water molecules per metal, W <= b+c*x. This is a conditional bound, not a universal hydration limit. The B22.6-8 synthetic species have maximum c=4, but its acid-associated water and variable free water mean the full solver is NOT subject to this bound without additional restrictions. No feed totals or phase volumes are inferred from equilibrium organic concentrations.

Assuming each recorded W, b and x is independently rounded to 0.001 M, robust violation requires W-b-c*x > 0.0005*(2+c). MAE lower bound applies to predictions at recorded x with fixed b and cap.

Executed results:

```json
[
  {
    "baseline": 0.046,
    "cap": 3,
    "n": 29,
    "violations": 19,
    "robust_rounding": 17,
    "max_excess": 0.039999999999999994,
    "mae_lower_bound": 0.010689655172413794
  },
  {
    "baseline": 0.046,
    "cap": 4,
    "n": 29,
    "violations": 15,
    "robust_rounding": 8,
    "max_excess": 0.019000000000000017,
    "mae_lower_bound": 0.0032758620689655195
  },
  {
    "baseline": 0.046,
    "cap": 5,
    "n": 29,
    "violations": 1,
    "robust_rounding": 0,
    "max_excess": 0.0010000000000000148,
    "mae_lower_bound": 0.000034482758620690165
  },
  {
    "baseline": 0.047,
    "cap": 3,
    "n": 29,
    "violations": 18,
    "robust_rounding": 17,
    "max_excess": 0.03899999999999999,
    "mae_lower_bound": 0.010034482758620691
  },
  {
    "baseline": 0.047,
    "cap": 4,
    "n": 29,
    "violations": 13,
    "robust_rounding": 8,
    "max_excess": 0.018000000000000016,
    "mae_lower_bound": 0.0027586206896551744
  },
  {
    "baseline": 0.047,
    "cap": 5,
    "n": 29,
    "violations": 0,
    "robust_rounding": 0,
    "max_excess": 1.3877787807814457e-17,
    "mae_lower_bound": 4.785444071660157e-19
  }
]
```

Reproduction (Node, from repository root):
```js
function audit(csv){const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(",")).filter(a=>+a[3]>0).map(a=>({e:a[1],w:+a[2],x:+a[3]}));const out=[];for(const b of [.046,.047]){for(const cap of [3,4,5]){const excess=rows.map(r=>r.w-b-cap*r.x);out.push({baseline:b,cap,n:rows.length,violations:excess.filter(x=>x>1e-12).length,robust_rounding:excess.filter(x=>x>.0005*(2+cap)+1e-12).length,max_excess:Math.max(...excess),mae_lower_bound:excess.reduce((s,x)=>s+Math.max(0,x),0)/rows.length});}}return out}
const fs = require('node:fs');
console.log(JSON.stringify(audit(fs.readFileSync('data/transcribed/baldwin2018_table_s4_water_loading.csv','utf8')),null,2));
```

Status: conditional model falsification only; no microscopic assignment, no joint fit, no external validation. Next: recover paired feed/phase ratio/acid measurements and allow background response; compare constrained model against unconstrained baseline on source-held-out data.
