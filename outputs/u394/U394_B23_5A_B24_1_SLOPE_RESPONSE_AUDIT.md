# U394 B23.3B/B23.5A/B24.1: physical-state response and independent slope audit

## Source and scope
Nobley & Jensen (2025), DOI 10.1039/D5RA06417A, Tables 1–2, checked against the article HTML https://pmc.ncbi.nlm.nih.gov/articles/PMC12624398/ (Table 1 lines 147–152 and Table 2 lines 233–238 in the fetched rendering). Table 1 uses organic TODGA concentration; Table 2 uses estimated free TODGA. Do not pool them. The reported +/-2 sigma regression errors are used as interval endpoints, not simultaneous confidence regions. No independence assumption or kinetic-to-equilibrium slope subtraction. Unmodified controls originate in earlier work cited by Nobley, not new independent replicates. Inputs:
- data/transcribed/nobley2025_table1_slopes.csv blob ad6ef09f379785d838364ee3c053ab4bceae9623
- data/transcribed/nobley2025_table2_slopes.csv blob b925b0a42655f8724f857cb7bbe6cb63b8af66f5

## Results (executed)
```json
{
  "T1": [
    {
      "modifier": "unmodified",
      "overall": [
        3.2800000000000002,
        3.38
      ]
    },
    {
      "modifier": "0.25_M_DHOA",
      "overall": [
        3.14,
        3.32
      ]
    },
    {
      "modifier": "1.0_M_DHOA",
      "overall": [
        3.27,
        3.5500000000000003
      ]
    }
  ],
  "T2": [
    {
      "modifier": "unmodified",
      "overall": [
        3.2,
        3.3
      ],
      "low": [
        2.94,
        3.32
      ],
      "high": [
        3.18,
        3.32
      ],
      "highMinusLow": [
        -0.13999999999999968,
        0.3799999999999999
      ],
      "capacity23": [
        {
          "region": "overall",
          "compatible": false,
          "p3": null
        },
        {
          "region": "low",
          "compatible": true,
          "p3": [
            0.94,
            1
          ]
        },
        {
          "region": "high",
          "compatible": false,
          "p3": null
        }
      ]
    },
    {
      "modifier": "0.25_M_TBP",
      "overall": [
        2.81,
        2.9099999999999997
      ],
      "low": [
        2.3000000000000003,
        2.56
      ],
      "high": [
        2.84,
        2.96
      ],
      "highMinusLow": [
        0.2799999999999998,
        0.6599999999999997
      ],
      "capacity23": [
        {
          "region": "overall",
          "compatible": true,
          "p3": [
            0.81,
            0.9099999999999997
          ]
        },
        {
          "region": "low",
          "compatible": true,
          "p3": [
            0.30000000000000027,
            0.56
          ]
        },
        {
          "region": "high",
          "compatible": true,
          "p3": [
            0.8399999999999999,
            0.96
          ]
        }
      ]
    },
    {
      "modifier": "1.0_M_TBP",
      "overall": [
        2.4499999999999997,
        2.61
      ],
      "low": [
        1.88,
        2.12
      ],
      "high": [
        2.4299999999999997,
        2.71
      ],
      "highMinusLow": [
        0.3099999999999996,
        0.8300000000000001
      ],
      "capacity23": [
        {
          "region": "overall",
          "compatible": true,
          "p3": [
            0.44999999999999973,
            0.6099999999999999
          ]
        },
        {
          "region": "low",
          "compatible": true,
          "p3": [
            0,
            0.1200000000000001
          ]
        },
        {
          "region": "high",
          "compatible": true,
          "p3": [
            0.4299999999999997,
            0.71
          ]
        }
      ]
    }
  ],
  "commonDHOA": [
    3.2800000000000002,
    3.32
  ],
  "commonTBP": [
    3.2,
    2.61
  ],
  "contrasts": [
    {
      "modifier": "0.25_M_TBP",
      "minusUnmodified": [
        -0.48999999999999977,
        -0.2900000000000005
      ]
    },
    {
      "modifier": "1.0_M_TBP",
      "minusUnmodified": [
        -0.8500000000000001,
        -0.5900000000000003
      ]
    }
  ],
  "synthetic": {
    "states": [
      [
        0,
        0,
        2
      ],
      [
        1,
        0,
        3
      ],
      [
        0,
        1,
        3
      ],
      [
        1,
        1,
        3
      ]
    ],
    "weights": [
      0.3,
      0.2,
      0.2,
      0.3
    ],
    "base": {
      "m": [
        0.49999999999999994,
        0.49999999999999994,
        2.6999999999999997
      ],
      "C": [
        [
          0.24999999999999992,
          0.04999999999999995,
          0.14999999999999997
        ],
        [
          0.04999999999999995,
          0.24999999999999992,
          0.14999999999999994
        ],
        [
          0.14999999999999997,
          0.14999999999999997,
          0.21
        ]
      ]
    },
    "Rcrit": 0.24000000000000019,
    "cases": 54,
    "maxFD": 2.0132173705889045e-10,
    "maxClosure": 3.552713678800501e-15,
    "maxSym": 5.967448757360216e-11,
    "minDet": 0.005031713346267823,
    "flips": 30
  }
}
```

## Interpretation
A log-sum of positive activity monomials has logarithmic derivative equal to the mean stoichiometry at fixed other activities. For states with 2 or 3 TODGA, the conditional slope is in [2,3]; fraction of 3-ligand states is slope minus 2 under this restricted interpretation. Regression slopes in concentration are NOT directly measured local partial derivatives in activity; the capacity test is conditional on proportional activity and fixed other factors. TBP-modified intervals are compatible with [2,3]; unmodified overall and high slopes exceed 3 even at lower endpoints. A common fixed slope across the three Table 2 modifier conditions is infeasible at the reported intervals. DHOA Table 1 intervals overlap. Low/high TBP slope intervals separate without assuming independent estimates. These are range compatibility tests, not formal hypothesis tests. Spectroscopy in the source supports substitution by TBP; no claim of unique speciation from slopes alone. No cross-source selection or finite-reservoir explanation of actual sign reversals established.

## Synthetic nonlinear equilibrium response
States are hypothetical neutral Nd complexes with fixed one metal, H/W counts and TODGA count L as listed; nitrate = 3+H. Weights arbitrary. A free ligand reservoir R exp(u_L) is coupled to mean L; total ligand held fixed during perturbations. Exact local cross derivative equals C_HW-C_HL C_LW/(C_LL+R). At baseline Rcrit=C_HL C_LW/C_HW-C_LL, positive intrinsic response reverses for 0<=R<Rcrit. Finite difference solves the actual nonlinear constraint, rather than sampling arbitrary PSD matrices. Units normalized per metal site. This does not establish actual chemical species or calibrated reservoir capacity. Fixed total ligand here differs from finite phase volume ratio. Overall PARTIALLY_SUPPORTED.

## Reproduction
Run audit with text contents of the two pinned CSVs in Node or any standard JS environment. Executed directly as a JS function; standalone CLI and CI not run.
```js
function audit(t1,t2){
const parse=s=>s.trim().split(/\r?\n/).slice(1).map(l=>l.split(","));
const interval=(v,e)=>[+v-+e,+v+ +e];
const intersect=a=>[Math.max(...a.map(r=>r[0])),Math.min(...a.map(r=>r[1]))];
const T1=parse(t1).map(r=>({modifier:r[0],overall:interval(r[1],r[2])}));
const T2=parse(t2).map(r=>{const overall=interval(r[1],r[2]),low=interval(r[3],r[4]),high=interval(r[5],r[6]);return {modifier:r[0],overall,low,high,highMinusLow:[high[0]-low[1],high[1]-low[0]],capacity23:["overall","low","high"].map((k,i)=>{const a=[overall,low,high][i],j=intersect([a,[2,3]]);return {region:k,compatible:j[0]<=j[1],p3:j[0]<=j[1]?j.map(x=>x-2):null}})}});
const commonDHOA=intersect(T1.map(r=>r.overall)),commonTBP=intersect(T2.map(r=>r.overall));
const contrasts=T2.slice(1).map(r=>({modifier:r.modifier,minusUnmodified:[r.overall[0]-T2[0].overall[1],r.overall[1]-T2[0].overall[0]]}));
const states=[[0,0,2],[1,0,3],[0,1,3],[1,1,3]],weights=[.3,.2,.2,.3];
function stats(u){let a=states.map((s,i)=>Math.log(weights[i])+s.reduce((v,x,j)=>v+x*u[j],0));let max=Math.max(...a);let p=a.map(x=>Math.exp(x-max));let sum=p.reduce((a,b)=>a+b);p=p.map(x=>x/sum);let m=states[0].map((_,j)=>states.reduce((v,s,i)=>v+p[i]*s[j],0));let C=m.map((x,j)=>m.map((y,k)=>states.reduce((v,s,i)=>v+p[i]*(s[j]-x)*(s[k]-y),0)));return {m,C};}
let base=stats([0,0,0]);let Rcrit=base.C[0][2]*base.C[1][2]/base.C[0][1]-base.C[2][2];
let cases=0,maxFD=0,maxClosure=0,maxSym=0,minDet=Infinity,flips=0;
for(let R of [.001,.01,.1,.24,1,10])for(let h of [-1,0,1])for(let w of [-1,0,1]){
let s=stats([h,w,0]),T=s.m[2]+R;
function solve(hh,ww){let lo=-40,hi=40;for(let i=0;i<100;i++){let z=(lo+hi)/2;if(stats([hh,ww,z]).m[2]+R*Math.exp(z)>T)hi=z;else lo=z;}let z=(lo+hi)/2,ss=stats([hh,ww,z]);maxClosure=Math.max(maxClosure,Math.abs(ss.m[2]+R*Math.exp(z)-T));return ss.m;}
let A=s.C.slice(0,2).map((row,i)=>row.slice(0,2).map((v,j)=>v-s.C[i][2]*s.C[2][j]/(s.C[2][2]+R)));
let F=[0,1].map(i=>[0,1].map(j=>{let a=solve(h+(j===0?1e-4:0),w+(j===1?1e-4:0)),b=solve(h-(j===0?1e-4:0),w-(j===1?1e-4:0));return (a[i]-b[i])/2e-4;}));
maxFD=Math.max(maxFD,...A.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-F[i][j]))));maxSym=Math.max(maxSym,Math.abs(F[0][1]-F[1][0]));minDet=Math.min(minDet,A[0][0]*A[1][1]-A[0][1]**2);if(s.C[0][1]*A[0][1]<0)flips++;cases++;
}
if(maxFD>1e-7||maxClosure>1e-10||minDet<-1e-12)throw Error("response invariant");
return {T1,T2,commonDHOA,commonTBP,contrasts,synthetic:{states,weights,base,Rcrit,cases,maxFD,maxClosure,maxSym,minDet,flips}};
}
```
