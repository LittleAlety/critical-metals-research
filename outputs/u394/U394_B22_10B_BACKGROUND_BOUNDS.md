# U394 B22.10-B — partial identification of variable background water

Input: Baldwin Table S4 repository transcription, blob 3e4467d2a65399565965792a6635fbaf700669d3. No independent SI verification.

Let W=b+q_eff*x+g, 0<=q_eff<=q, g>=0. With independent rounding half-width h=0.0005 M for W,b,x, each row requires g >= max(0,W-b-q*x-h*(2+q)). This is a sharp row-wise lower bound under these assumptions (positive x); not a fitted mechanism. If g is bounded by G, feasibility requires G >= max of row bounds. The mean is a lower bound on average extra contribution, not a prediction error. Negative background shifts are not required by this upper-cap audit; full feasibility additionally requires W>=b within rounding. No acid or aggregation assignment follows.

Executed results (M):
```json
[
  {
    "b": 0.046,
    "q": 3,
    "max": 0.03749999999999999,
    "mean": 0.009120689655172416,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0.03749999999999999
      },
      {
        "e": "Gd",
        "max": 0.03450000000000002
      },
      {
        "e": "Dy",
        "max": 0.027500000000000014
      },
      {
        "e": "Tm",
        "max": 0.022499999999999996
      }
    ],
    "worst": "1114Sm027"
  },
  {
    "b": 0.046,
    "q": 4,
    "max": 0.016000000000000018,
    "mean": 0.001931034482758622,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0.012
      },
      {
        "e": "Gd",
        "max": 0.016000000000000018
      },
      {
        "e": "Dy",
        "max": 0.009000000000000011
      },
      {
        "e": "Tm",
        "max": 0.005999999999999994
      }
    ],
    "worst": "1114Gd019"
  },
  {
    "b": 0.046,
    "q": 5,
    "max": 0,
    "mean": 0,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0
      },
      {
        "e": "Gd",
        "max": 0
      },
      {
        "e": "Dy",
        "max": 0
      },
      {
        "e": "Tm",
        "max": 0
      }
    ],
    "worst": "1121La005"
  },
  {
    "b": 0.047,
    "q": 3,
    "max": 0.03649999999999999,
    "mean": 0.00853448275862069,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0.03649999999999999
      },
      {
        "e": "Gd",
        "max": 0.033500000000000016
      },
      {
        "e": "Dy",
        "max": 0.026500000000000013
      },
      {
        "e": "Tm",
        "max": 0.021499999999999995
      }
    ],
    "worst": "1114Sm027"
  },
  {
    "b": 0.047,
    "q": 4,
    "max": 0.015000000000000017,
    "mean": 0.0016551724137931043,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0.011
      },
      {
        "e": "Gd",
        "max": 0.015000000000000017
      },
      {
        "e": "Dy",
        "max": 0.00800000000000001
      },
      {
        "e": "Tm",
        "max": 0.004999999999999993
      }
    ],
    "worst": "1114Gd019"
  },
  {
    "b": 0.047,
    "q": 5,
    "max": 0,
    "mean": 0,
    "byElement": [
      {
        "e": "La",
        "max": 0
      },
      {
        "e": "Pr",
        "max": 0
      },
      {
        "e": "Sm",
        "max": 0
      },
      {
        "e": "Gd",
        "max": 0
      },
      {
        "e": "Dy",
        "max": 0
      },
      {
        "e": "Tm",
        "max": 0
      }
    ],
    "worst": "1121La005"
  }
]
```

Reproduction from repository root (Node):
```js
const run=csv=>{const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(",")).filter(a=>+a[3]>0).map(a=>({id:a[0],e:a[1],w:+a[2],x:+a[3]}));return [.046,.047].flatMap(b=>[3,4,5].map(q=>{const d=rows.map(r=>({...r,extra:Math.max(0,r.w-b-q*r.x-.0005*(2+q))}));return {b,q,max:Math.max(...d.map(r=>r.extra)),mean:d.reduce((s,r)=>s+r.extra,0)/d.length,byElement:[...new Set(d.map(r=>r.e))].map(e=>({e,max:Math.max(...d.filter(r=>r.e===e).map(r=>r.extra))})),worst:d.sort((a,b)=>b.extra-a.extra)[0].id}}))};
console.log(JSON.stringify(run(require('node:fs').readFileSync('data/transcribed/baldwin2018_table_s4_water_loading.csv','utf8')),null,2));
```

Next: recover independently measured acid loading and water activity; test whether their allowable contribution can meet these bounds. Do not infer missing phase volumes or feed totals. No CI or external validation performed.
