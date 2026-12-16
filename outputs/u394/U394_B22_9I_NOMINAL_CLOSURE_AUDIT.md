# U394 B22.9I — nominal equal-volume closure audit

Input blob: `ccfaa69c3a8c23dc787334b3d1960ad4b743d916`. Fixed T2-R parameters from preceding reported pilot (rounded; not independently refitted). Equal phase volumes and no initial organic acid are assumptions, not verified experimental facts. This is an in-sample closure diagnostic for fit rows, not independent prediction. Series 3 uses excluded rows only. All values M except mb_discrepancy (percentage points). The mass-balance column is compared to nominal equal-volume closure, not used as a correction. Root solved by bisection on [0, initial aqueous acid]; monotonicity follows from positive model parameters. No source SI verification.

```json
[
  {
    "g": 1,
    "n": 30,
    "fit": 19,
    "scope": "fit",
    "closure_mean": 0.09178947368421067,
    "closure_mae": 0.09178947368421067,
    "closure_max": 0.21999999999999975,
    "conditional_mae": 0.019126133765581164,
    "blind_mae": 0.017365535584304623,
    "aq_mae": 0.08858022732501622,
    "mb_discrepancy": 0.004579314438331039
  },
  {
    "g": 2,
    "n": 13,
    "fit": 12,
    "scope": "fit",
    "closure_mean": 0.09610833333333342,
    "closure_mae": 0.10889166666666679,
    "closure_max": 0.29100000000000037,
    "conditional_mae": 0.03786103429635957,
    "blind_mae": 0.03919988996175656,
    "aq_mae": 0.09397703257754801,
    "mb_discrepancy": 0.016190476190473646
  },
  {
    "g": 3,
    "n": 4,
    "fit": 0,
    "scope": "excluded",
    "closure_mean": 0.07025000000000009,
    "closure_mae": 0.07025000000000009,
    "closure_max": 0.11600000000000055,
    "conditional_mae": 0.03723043571833008,
    "blind_mae": 0.03922290195808977,
    "aq_mae": 0.033514078474529085,
    "mb_discrepancy": 0.027542315504405224
  },
  {
    "g": 4,
    "n": 27,
    "fit": 27,
    "scope": "fit",
    "closure_mean": 0.08870370370370367,
    "closure_mae": 0.08870370370370367,
    "closure_max": 0.17900000000000027,
    "conditional_mae": 0.009360694503526555,
    "blind_mae": 0.008889319295872972,
    "aq_mae": 0.088158278221076,
    "mb_discrepancy": 0.004767801857582299
  }
]
```

Reproduction (JavaScript):
```js
function audit(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map((s,i)=>{const a=s.split(',');return {id:i+2,g:+a[0],L:+a[1],z:+a[2],x:+a[3],y:+a[4],mb:+a[5],fit:a[7]==='true'}});
const pred=(x,L)=>Math.exp(-10.474040)*x**4.109961+2*L*Math.exp(-1.957947)*x*x/(1+Math.exp(-1.957947)*x*x);
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
return [1,2,3,4].map(g=>{const a=rows.filter(r=>r.g===g), b=a.filter(r=>r.fit);const c=b.length?b:a;const out=c.map(r=>{let lo=0,hi=r.z;for(let i=0;i<70;i++){let m=(lo+hi)/2;if(m+pred(m,r.L)>r.z)hi=m;else lo=m;}let x=(lo+hi)/2;return {...r,closure:r.x+r.y-r.z,conditional:pred(r.x,r.L)-r.y,blind:pred(x,r.L)-r.y,aq:x-r.x}});return {g,n:a.length,fit:b.length,scope:b.length?'fit':'excluded',closure_mean:mean(out.map(r=>r.closure)),closure_mae:mean(out.map(r=>Math.abs(r.closure))),closure_max:Math.max(...out.map(r=>Math.abs(r.closure))),conditional_mae:mean(out.map(r=>Math.abs(r.conditional))),blind_mae:mean(out.map(r=>Math.abs(r.blind))),aq_mae:mean(out.map(r=>Math.abs(r.aq))),mb_discrepancy:Math.max(...out.map(r=>Math.abs(100*(r.x+r.y)/r.z-r.mb)))};});}
// audit(csvText)
```
