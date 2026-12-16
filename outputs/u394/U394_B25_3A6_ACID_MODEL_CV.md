# U394 B25.3A6 — acid-only candidate calibration

Input blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916; 58 author-included rows. Conditional on measured equilibrium aqueous acid, ideal h^2 proxy for H+ nitrate product. Single-ligand states with p=1..n acid molecules; optional ligand-independent background proportional to h^2. No metal or water. Weighted squared residual uses reported relative error as scale, not established Gaussian SD. Five deterministic coordinate-search starts; no global optimum guarantee. Leave entire series 1,2,4 out, no test fitting. Series 3 excluded as author excluded. Replicates retained; not independent confidence intervals.

Results (RMSE in M):
```json
[
  {
    "n": 1,
    "bg": false,
    "p": [
      -0.476318359375
    ],
    "v": 8782.559059587233,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.14694695881512895
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.26335339988334855
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.11366345433314509
      }
    ]
  },
  {
    "n": 1,
    "bg": true,
    "p": [
      -0.8328857421875,
      -5.455078125
    ],
    "v": 1974.4953093923095,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.06398909054691077
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.11393905641946345
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.06266778320844064
      }
    ]
  },
  {
    "n": 2,
    "bg": false,
    "p": [
      -1.777587890625,
      -3.73193359375
    ],
    "v": 1310.335771318506,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.04940316529289267
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.126147193328631
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.030048347761114903
      }
    ]
  },
  {
    "n": 2,
    "bg": true,
    "p": [
      -1.34228515625,
      -4.1844482421875,
      -6.313720703125
    ],
    "v": 473.52846034787194,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.029963633625856242
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.08458007621270922
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.020724347649827946
      }
    ]
  },
  {
    "n": 3,
    "bg": false,
    "p": [
      -0.939453125,
      -5.1885986328125,
      -7.947021484375
    ],
    "v": 188.3454962602337,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.018155980424375228
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.05310697272944786
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.026363700453599124
      }
    ]
  },
  {
    "n": 3,
    "bg": true,
    "p": [
      -0.990966796875,
      -4.938720703125,
      -8.26806640625,
      -7.541748046875
    ],
    "v": 153.44871090692948,
    "cv": [
      {
        "s": 1,
        "n": 19,
        "rmse": 0.019834525759408035
      },
      {
        "s": 2,
        "n": 12,
        "rmse": 0.04998225709265905
      },
      {
        "s": 4,
        "n": 27,
        "rmse": 0.021714215250921747
      }
    ]
  }
]
```

Reproduction JS (rows embedded for audit):
```js
const rows=[{"s":1,"L":0.1,"h":0.985,"y":0.021,"e":0.27},{"s":1,"L":0.1,"h":1.962,"y":0.053,"e":0.14},{"s":1,"L":0.1,"h":2.881,"y":0.095,"e":0.09},{"s":1,"L":0.1,"h":4.746,"y":0.155,"e":0.063},{"s":1,"L":0.1,"h":6.736,"y":0.223,"e":0.048},{"s":1,"L":0.1,"h":6.923,"y":0.227,"e":0.047},{"s":1,"L":0.1,"h":6.94,"y":0.229,"e":0.047},{"s":1,"L":0.1,"h":6.919,"y":0.232,"e":0.047},{"s":1,"L":0.2,"h":0.932,"y":0.056,"e":0.13},{"s":1,"L":0.2,"h":1.841,"y":0.129,"e":0.07200000000000001},{"s":1,"L":0.2,"h":2.758,"y":0.197,"e":0.053},{"s":1,"L":0.2,"h":4.586,"y":0.304,"e":0.038},{"s":1,"L":0.2,"h":6.451,"y":0.408,"e":0.031},{"s":1,"L":0.2,"h":8.291,"y":0.503,"e":0.027000000000000003},{"s":1,"L":0.3,"h":0.962,"y":0.104,"e":0.084},{"s":1,"L":0.3,"h":1.878,"y":0.222,"e":0.048},{"s":1,"L":0.3,"h":2.75,"y":0.32,"e":0.037000000000000005},{"s":1,"L":0.3,"h":4.523,"y":0.458,"e":0.027999999999999997},{"s":1,"L":0.3,"h":6.632,"y":0.663,"e":0.022000000000000002},{"s":4,"L":0.05,"h":0.994,"y":0.01,"e":0.46},{"s":4,"L":0.075,"h":0.986,"y":0.016,"e":0.33},{"s":4,"L":0.1,"h":0.979,"y":0.019,"e":0.29},{"s":4,"L":0.15,"h":0.972,"y":0.024,"e":0.24},{"s":4,"L":0.2,"h":0.961,"y":0.047,"e":0.15},{"s":4,"L":0.25,"h":0.954,"y":0.06,"e":0.13},{"s":4,"L":0.3,"h":0.943,"y":0.076,"e":0.11},{"s":4,"L":0.35,"h":0.93,"y":0.069,"e":0.11},{"s":4,"L":0.4,"h":0.919,"y":0.082,"e":0.1},{"s":4,"L":0.05,"h":2.876,"y":0.048,"e":0.15},{"s":4,"L":0.075,"h":2.825,"y":0.078,"e":0.1},{"s":4,"L":0.1,"h":2.823,"y":0.1,"e":0.086},{"s":4,"L":0.15,"h":2.786,"y":0.154,"e":0.063},{"s":4,"L":0.2,"h":2.756,"y":0.194,"e":0.053},{"s":4,"L":0.25,"h":2.707,"y":0.255,"e":0.044000000000000004},{"s":4,"L":0.3,"h":2.667,"y":0.28,"e":0.040999999999999995},{"s":4,"L":0.35,"h":2.652,"y":0.344,"e":0.035},{"s":4,"L":0.4,"h":2.662,"y":0.371,"e":0.033},{"s":4,"L":0.05,"h":5.846,"y":0.091,"e":0.09300000000000001},{"s":4,"L":0.075,"h":5.821,"y":0.142,"e":0.067},{"s":4,"L":0.1,"h":5.805,"y":0.185,"e":0.055},{"s":4,"L":0.15,"h":5.708,"y":0.281,"e":0.040999999999999995},{"s":4,"L":0.2,"h":5.659,"y":0.365,"e":0.034},{"s":4,"L":0.25,"h":5.577,"y":0.449,"e":0.028999999999999998},{"s":4,"L":0.3,"h":5.519,"y":0.527,"e":0.026000000000000002},{"s":4,"L":0.35,"h":5.442,"y":0.609,"e":0.023},{"s":4,"L":0.4,"h":5.369,"y":0.672,"e":0.022000000000000002},{"s":2,"L":0.2,"h":0.677,"y":0.022,"e":0.26},{"s":2,"L":0.2,"h":0.951,"y":0.0458,"e":0.15},{"s":2,"L":0.2,"h":1.385,"y":0.0885,"e":0.094},{"s":2,"L":0.2,"h":1.875,"y":0.128,"e":0.07200000000000001},{"s":2,"L":0.2,"h":2.763,"y":0.191,"e":0.054000000000000006},{"s":2,"L":0.2,"h":4.765,"y":0.304,"e":0.038},{"s":2,"L":0.1,"h":8.41,"y":0.282,"e":0.040999999999999995},{"s":2,"L":0.1,"h":8.402,"y":0.281,"e":0.040999999999999995},{"s":2,"L":0.2,"h":8.202,"y":0.54,"e":0.025},{"s":2,"L":0.2,"h":8.225,"y":0.542,"e":0.025},{"s":2,"L":0.3,"h":8.027,"y":0.796,"e":0.019},{"s":2,"L":0.3,"h":8.06,"y":0.799,"e":0.019}];
const calc=(p,extra,h,L)=>{let w=p.map((v,i)=>Math.exp(v)*h**(2*(i+1)));return L*w.reduce((a,b,i)=>a+b*(i+1),0)/(1+w.reduce((a,b)=>a+b,0))+(extra===null?0:Math.exp(extra)*h*h)};
const fit=(train,n,bg)=>{let best;for(let seed=0;seed<5;seed++){let p=Array.from({length:n+Number(bg)},(_,i)=>-3-i*2+seed);const loss=q=>train.reduce((a,r)=>a+((calc(q.slice(0,n),bg?q[n]:null,r.h,r.L)-r.y)/(r.y*r.e))**2,0);let v=loss(p);for(let step=2;step>0.0001;step*=.5){for(let it=0;it<300;it++){let changed=false;for(let j=0;j<p.length;j++)for(let d of [-1,1]){let q=p.slice();q[j]+=d*step;let z=loss(q);if(z<v){p=q;v=z;changed=true}}if(!changed)break}}if(!best||v<best.v)best={p,v}}return best};
for(let n of [1,2,3])for(let bg of [false,true]){let all=fit(rows,n,bg);let cv=[1,2,4].map(s=>{let test=rows.filter(r=>r.s===s),q=fit(rows.filter(r=>r.s!==s),n,bg).p;return {s,n:test.length,rmse:Math.sqrt(test.reduce((a,r)=>a+(calc(q.slice(0,n),bg?q[n]:null,r.h,r.L)-r.y)**2,0)/test.length)}});console.log({n,bg,...all,cv})}
```

Interpretation: conditional prediction only, not full inventory solver. Background is a competing phenomenological mechanism, not established species. No transfer to Qiu, no SI re-audit, no CI. Compare held-series errors before selecting any mechanism; activity and water omitted. No claim of unique microscopic occupancy.
