# U394-B22.9: Woodhead acid capacity audit

Input: data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv; blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916.

For a model with no unbound organic acid and at most q acid equivalents per ligand (including all bound states), H_org <= q L_total. This is a necessary condition, not a species assignment. Assumes tabulated TODGA is total equilibrium organic ligand concentration or an adequate proxy; phase volume changes and ligand loss not verified. The estimated error column is used only as a hypothetical relative downward sensitivity on H, not a confidence interval. No water column is present; no acid-water coefficient can be inferred. Series are kept separate, and author fitting flags retained. No cross-source parameter transfer.

## Executed results

```json
[
  {
    "n": 74,
    "groups": [
      {
        "series": 1,
        "n": 30,
        "capacity": [
          {
            "q": 1,
            "violations": 13,
            "excessMax": 0.40199999999999997,
            "conservativeViolations": 11
          },
          {
            "q": 2,
            "violations": 9,
            "excessMax": 0.10299999999999998,
            "conservativeViolations": 6
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 2.5149999999999997
      },
      {
        "series": 2,
        "n": 13,
        "capacity": [
          {
            "q": 1,
            "violations": 7,
            "excessMax": 0.49900000000000005,
            "conservativeViolations": 7
          },
          {
            "q": 2,
            "violations": 6,
            "excessMax": 0.19900000000000007,
            "conservativeViolations": 6
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 2.8199999999999994
      },
      {
        "series": 3,
        "n": 4,
        "capacity": [
          {
            "q": 1,
            "violations": 2,
            "excessMax": 0.173,
            "conservativeViolations": 0
          },
          {
            "q": 2,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 1.865
      },
      {
        "series": 4,
        "n": 27,
        "capacity": [
          {
            "q": 1,
            "violations": 12,
            "excessMax": 0.272,
            "conservativeViolations": 9
          },
          {
            "q": 2,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 1.8933333333333333
      }
    ],
    "maxRatio": 2.8199999999999994,
    "balanceRange": [
      90.88,
      117.71
    ],
    "capacity": [
      {
        "q": 1,
        "violations": 34,
        "conservativeViolations": 27,
        "maeFloor": 0.08217567567567569
      },
      {
        "q": 2,
        "violations": 15,
        "conservativeViolations": 12,
        "maeFloor": 0.01718918918918919
      },
      {
        "q": 3,
        "violations": 0,
        "conservativeViolations": 0,
        "maeFloor": 0
      }
    ]
  },
  {
    "n": 58,
    "groups": [
      {
        "series": 1,
        "n": 19,
        "capacity": [
          {
            "q": 1,
            "violations": 11,
            "excessMax": 0.36300000000000004,
            "conservativeViolations": 11
          },
          {
            "q": 2,
            "violations": 7,
            "excessMax": 0.10299999999999998,
            "conservativeViolations": 6
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 2.5149999999999997
      },
      {
        "series": 2,
        "n": 12,
        "capacity": [
          {
            "q": 1,
            "violations": 7,
            "excessMax": 0.49900000000000005,
            "conservativeViolations": 7
          },
          {
            "q": 2,
            "violations": 6,
            "excessMax": 0.19900000000000007,
            "conservativeViolations": 6
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 2.8199999999999994
      },
      {
        "series": 3,
        "n": 0,
        "capacity": [
          {
            "q": 1,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          },
          {
            "q": 2,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": null
      },
      {
        "series": 4,
        "n": 27,
        "capacity": [
          {
            "q": 1,
            "violations": 12,
            "excessMax": 0.272,
            "conservativeViolations": 9
          },
          {
            "q": 2,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          },
          {
            "q": 3,
            "violations": 0,
            "excessMax": 0,
            "conservativeViolations": 0
          }
        ],
        "maxRatio": 1.8933333333333333
      }
    ],
    "maxRatio": 2.8199999999999994,
    "balanceRange": [
      98.23,
      106.12
    ],
    "capacity": [
      {
        "q": 1,
        "violations": 30,
        "conservativeViolations": 27,
        "maeFloor": 0.09179310344827586
      },
      {
        "q": 2,
        "violations": 13,
        "conservativeViolations": 12,
        "maeFloor": 0.01939655172413793
      },
      {
        "q": 3,
        "violations": 0,
        "conservativeViolations": 0,
        "maeFloor": 0
      }
    ]
  }
]
```

## Reproduction (JavaScript)

```js
function audit(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{const a=l.split(',');return {series:+a[0],L:+a[1],initial:+a[2],aq:+a[3],H:+a[4],balance:+a[5],D:+a[6],fit:a[7]==='true',err:Number(a[8])}});
return [rows,rows.filter(r=>r.fit)].map(rs=>({n:rs.length,groups:[1,2,3,4].map(s=>{const g=rs.filter(r=>r.series===s);return {series:s,n:g.length,capacity:[1,2,3].map(q=>({q,violations:g.filter(r=>r.H>q*r.L+1e-12).length,excessMax:Math.max(0,...g.map(r=>r.H-q*r.L)),conservativeViolations:g.filter(r=>Number.isFinite(r.err)&&r.H*(1-r.err/100)>q*r.L+1e-12).length})),maxRatio:g.length?Math.max(...g.map(r=>r.H/r.L)):null}}),maxRatio:Math.max(...rs.map(r=>r.H/r.L)),balanceRange:[Math.min(...rs.map(r=>r.balance)),Math.max(...rs.map(r=>r.balance))],capacity:[1,2,3].map(q=>({q,violations:rs.filter(r=>r.H>q*r.L+1e-12).length,conservativeViolations:rs.filter(r=>Number.isFinite(r.err)&&r.H*(1-r.err/100)>q*r.L+1e-12).length,maeFloor:rs.reduce((a,r)=>a+Math.max(0,r.H-q*r.L),0)/rs.length}))}))}
// audit(csvText)
```

Interpretation: capacity violations reject only the restricted zero-free-acid model, not general extraction thermodynamics. Additional free acid or acid-rich states may explain violations; their contributions remain unidentified. Original SI and error definition not independently verified. No remote CI run.
