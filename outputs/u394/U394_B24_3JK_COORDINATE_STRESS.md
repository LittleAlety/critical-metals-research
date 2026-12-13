# U394 B24.3J/K: element slope heterogeneity and concentration-coordinate sensitivity

Input: data/transcribed/baldwin2018_figure2b_distribution_digitized.csv blob beb1c5964143330d44f8a99b21c3826ea9d69134

Executed results:
```json
{
  "results": {
    "La": {
      "slope": -30.517792312946064,
      "bounds": [
        -32.53681882451849,
        -28.498765801373636
      ]
    },
    "Pr": {
      "slope": -27.33566590893505,
      "bounds": [
        -29.58334986716502,
        -25.08798195070508
      ]
    },
    "Sm": {
      "slope": -36.768140099806345,
      "bounds": [
        -44.46738901750016,
        -29.06889118211253
      ]
    },
    "Gd": {
      "slope": -53.581807897191425,
      "bounds": [
        -64.24683892348668,
        -42.916776870896165
      ]
    }
  },
  "sensitivity": [
    {
      "h": 0,
      "interval": [
        0.007,
        0.018
      ],
      "cornerEnvelope": [
        -0.4980874848972998,
        -0.03356613352977278
      ],
      "percent": [
        -39.23082312750715,
        -3.300904140863071
      ]
    },
    {
      "h": 0.0001,
      "interval": [
        0.0071,
        0.0179
      ],
      "cornerEnvelope": [
        -0.505001757819686,
        -0.011476290833968728
      ],
      "percent": [
        -39.64954854260082,
        -1.1410689401838239
      ]
    },
    {
      "h": 0.00025,
      "interval": [
        0.00725,
        0.01775
      ],
      "cornerEnvelope": [
        -0.5151497456306979,
        0.02165847320974046
      ],
      "percent": [
        -40.25888717863773,
        2.1894720442616706
      ]
    },
    {
      "h": 0.0005,
      "interval": [
        0.0075,
        0.017499999999999998
      ],
      "cornerEnvelope": [
        -0.5315417416463969,
        0.0768830799492537
      ],
      "percent": [
        -41.230180792865866,
        7.991580520018131
      ]
    },
    {
      "h": 0.001,
      "interval": [
        0.008,
        0.016999999999999998
      ],
      "cornerEnvelope": [
        -0.5627617826698297,
        0.1873322934282786
      ],
      "percent": [
        -43.03663150162059,
        20.60279736431064
      ]
    }
  ]
}
```

Element-specific OLS slopes and exact conditional y-only bounds use independent multiplicative D errors within 5.8%. For x sensitivity, enumerate all endpoint corners of independent concentration shifts, shrink common comparison interval by h at both ends to avoid extrapolation. For each corner compute exact y-only bounds on interpolated log-selectivity change. This is a corner stress test, NOT a certified global x-error bound: interpolation bracket switches and shared endpoint weights can create interior extrema. h is hypothetical, not reported measurement uncertainty. Single-metal ratios are not competitive separation factors. Different element load ranges confound full-range slope comparisons. No new data or causal identification. Next: certify x bounds by interval arithmetic and test matched range slopes; independent mixed-metal data required. Overall PARTIALLY_SUPPORTED.

Reproduction (executed JS function):
```js
function audit(csv){
const rows=csv.trim().split("\n").slice(1).map(l=>{let [e,m,d]=l.split(",");return {e,m:+m,y:Math.log(+d)}});
const groups=Object.groupBy(rows,r=>r.e);
const avg=a=>a.reduce((s,x)=>s+x,0)/a.length;
const results={};
for(const [e,g] of Object.entries(groups)){
let x=avg(g.map(r=>r.m)),y=avg(g.map(r=>r.y)),ss=g.reduce((s,r)=>s+(r.m-x)**2,0),c=g.map(r=>(r.m-x)/ss),b=c.reduce((s,v,i)=>s+v*g[i].y,0),lo=Math.log(.942),hi=Math.log(1.058);
results[e]={slope:b,bounds:[b+c.reduce((s,v)=>s+Math.min(v*lo,v*hi),0),b+c.reduce((s,v)=>s+Math.max(v*lo,v*hi),0)]};
}
// Exact interval bound for interpolated endpoint values under independent x shifts.
// Each interpolation weight is monotone in each bracketing x; enumerate all corners per element.
function range(e,h){
const g=groups[e], vals=[];
for(let mask=0;mask<2**g.length;mask++){
let a=g.map((r,i)=>({...r,m:r.m+h*((mask>>i&1)?1:-1)}));
if(a.some((r,i)=>i&&r.m<=a[i-1].m))throw Error("ordering");
const x1=.007+h,x2=.018-h;
function weights(x){let j=a.findIndex(r=>r.m>=x);if(j===0)return a.map((_,i)=>+(i===0));if(j<0)throw Error("outside");let t=(x-a[j-1].m)/(a[j].m-a[j-1].m);return a.map((_,i)=>i===j?t:i===j-1?1-t:0)}
let c=weights(x2).map((v,i)=>v-weights(x1)[i]),v=c.reduce((s,z,i)=>s+z*a[i].y,0),lo=Math.log(.942),hi=Math.log(1.058);
vals.push([v+c.reduce((s,z)=>s+Math.min(z*lo,z*hi),0),v+c.reduce((s,z)=>s+Math.max(z*lo,z*hi),0)]);
}
return [Math.min(...vals.map(v=>v[0])),Math.max(...vals.map(v=>v[1]))];
}
const sensitivity=[0,.0001,.00025,.0005,.001].map(h=>{let a=range("Gd",h),b=range("Sm",h);return {h,interval:[.007+h,.018-h],cornerEnvelope:[a[0]-b[1],a[1]-b[0]],percent:[100*Math.expm1(a[0]-b[1]),100*Math.expm1(a[1]-b[0])]};});
return {results,sensitivity};
}
```
