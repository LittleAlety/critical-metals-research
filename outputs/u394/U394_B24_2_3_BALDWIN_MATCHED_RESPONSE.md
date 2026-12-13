# U394 B24.2–3: Baldwin matched water/loading response audit

Inputs (repository transcriptions, not independently re-digitized this run):
- baldwin2018_figure2b_distribution_digitized.csv: beb1c5964143330d44f8a99b21c3826ea9d69134
- baldwin2018_table_s4_water_loading.csv: 3e4467d2a65399565965792a6635fbaf700669d3

Exact element + organic metal concentration join, 20 rows, four elements. Natural log D. Element-centered regressions separate within-element trends from baseline selectivity. Compare metal-only, water-only, and joint models. Leave-one-element-out slope fitting uses only other elements; held-out first point anchors intercept, so this is conditional trajectory prediction, not blind absolute selectivity. Water and metal are measured equilibrium quantities, not prospective inputs. No causal inference; digitization uncertainty not propagated, no replicate covariance, small sample, no source independence. Dy/Tm lack matched D and are excluded. Joint coefficient instability is a diagnostic, not evidence of physical sign reversal. Overall PARTIALLY_SUPPORTED.

## Executed results
```json
{
  "per": [
    {
      "e": "La",
      "n": 6,
      "metal": {
        "b": [
          -30.51779231294606
        ],
        "intercept": 2.288591850676002,
        "corr": null
      },
      "water": {
        "b": [
          -18.356657993750744
        ],
        "intercept": 3.3774913905035597,
        "corr": null
      },
      "joint": {
        "b": [
          -18.151451807650247,
          -7.619365932478449
        ],
        "intercept": 2.7515443341301182,
        "corr": 0.9798348546512379
      }
    },
    {
      "e": "Pr",
      "n": 6,
      "metal": {
        "b": [
          -27.33566590893505
        ],
        "intercept": 2.950574402085666,
        "corr": null
      },
      "water": {
        "b": [
          -11.348725004018698
        ],
        "intercept": 3.5872035401537126,
        "corr": null
      },
      "joint": {
        "b": [
          -11.88193264505235,
          -6.4562744450005445
        ],
        "intercept": 3.3161477823604946,
        "corr": 0.9927625686303307
      }
    },
    {
      "e": "Sm",
      "n": 4,
      "metal": {
        "b": [
          -36.76814009980629
        ],
        "intercept": 3.7797488970494055,
        "corr": null
      },
      "water": {
        "b": [
          -7.610149977234052
        ],
        "intercept": 4.050144370278826,
        "corr": null
      },
      "joint": {
        "b": [
          61.34780422610011,
          -19.965133134332863
        ],
        "intercept": 4.461817409403812,
        "corr": 0.9948446210431089
      }
    },
    {
      "e": "Gd",
      "n": 4,
      "metal": {
        "b": [
          -53.58180789719126
        ],
        "intercept": 5.479814426345149,
        "corr": null
      },
      "water": {
        "b": [
          -9.886930573666762
        ],
        "intercept": 5.842827917449447,
        "corr": null
      },
      "joint": {
        "b": [
          -111.3515328827883,
          10.950547482763145
        ],
        "intercept": 5.058832919801163,
        "corr": 0.9935888550913786
      }
    }
  ],
  "pooled": [
    {
      "b": [
        -29.585130011365028
      ],
      "intercept": 1.2558108200153454e-16,
      "corr": null
    },
    {
      "b": [
        -12.861697645224929
      ],
      "intercept": 1.891660276006133e-16,
      "corr": null
    },
    {
      "b": [
        -23.52470624888848,
        -2.9084389594722495
      ],
      "intercept": 1.4050585167973493e-16,
      "corr": 0.9389491229823681
    }
  ],
  "cv": [
    {
      "folds": [
        {
          "e": "La",
          "b": [
            -28.53780076826278
          ],
          "n": 5,
          "mae": 0.17310387031341076,
          "sse": 0.17617608671503698
        },
        {
          "e": "Pr",
          "b": [
            -31.310867602710516
          ],
          "n": 5,
          "mae": 0.11615074275675855,
          "sse": 0.10077729320531917
        },
        {
          "e": "Sm",
          "b": [
            -29.408873764900047
          ],
          "n": 3,
          "mae": 0.07576649999468124,
          "sse": 0.031950566454919144
        },
        {
          "e": "Gd",
          "b": [
            -29.26986397783062
          ],
          "n": 3,
          "mae": 0.27906062304973345,
          "sse": 0.2393909761492315
        }
      ],
      "mae": 0.15692215215525568
    },
    {
      "folds": [
        {
          "e": "La",
          "b": [
            -10.565877402471894
          ],
          "n": 5,
          "mae": 0.4999768215317502,
          "sse": 1.7700985319495364
        },
        {
          "e": "Pr",
          "b": [
            -14.451746644430612
          ],
          "n": 5,
          "mae": 0.2983461540063234,
          "sse": 0.5873368800396167
        },
        {
          "e": "Sm",
          "b": [
            -13.568796079429337
          ],
          "n": 3,
          "mae": 0.3887144353127767,
          "sse": 0.504358193081604
        },
        {
          "e": "Gd",
          "b": [
            -13.100215141127684
          ],
          "n": 3,
          "mae": 0.10595678894234441,
          "sse": 0.052809689268879786
        }
      ],
      "mae": 0.3422267844034832
    },
    {
      "folds": [
        {
          "e": "La",
          "b": [
            -12.781160169250741,
            -6.0576720585038375
          ],
          "n": 5,
          "mae": 0.3369220525221948,
          "sse": 0.7340788274384252
        },
        {
          "e": "Pr",
          "b": [
            -23.522366288372,
            -4.219079849359507
          ],
          "n": 5,
          "mae": 0.20080848155380138,
          "sse": 0.2833689131560848
        },
        {
          "e": "Sm",
          "b": [
            -23.707256320116002,
            -2.8305983855078267
          ],
          "n": 3,
          "mae": 0.06913482331265074,
          "sse": 0.020946443346796524
        },
        {
          "e": "Gd",
          "b": [
            -25.86821659100699,
            -1.666000573899738
          ],
          "n": 3,
          "mae": 0.23361797206939947,
          "sse": 0.16553087955359314
        }
      ],
      "mae": 0.22480694103288323
    }
  ],
  "rows": [
    {
      "e": "La",
      "m": 0.004,
      "w": 0.058,
      "y": 2.2464241814831865
    },
    {
      "e": "La",
      "m": 0.011,
      "w": 0.079,
      "y": 1.9937011747963582
    },
    {
      "e": "La",
      "m": 0.025,
      "w": 0.104,
      "y": 1.4320967329464176
    },
    {
      "e": "La",
      "m": 0.044,
      "w": 0.143,
      "y": 0.84240734988279
    },
    {
      "e": "La",
      "m": 0.058,
      "w": 0.163,
      "y": 0.5054431642851145
    },
    {
      "e": "La",
      "m": 0.077,
      "w": 0.173,
      "y": 0.028081984126956082
    },
    {
      "e": "Pr",
      "m": 0.004,
      "w": 0.059,
      "y": 2.920351722784705
    },
    {
      "e": "Pr",
      "m": 0.013,
      "w": 0.087,
      "y": 2.6395486374752126
    },
    {
      "e": "Pr",
      "m": 0.024,
      "w": 0.118,
      "y": 2.134103717508491
    },
    {
      "e": "Pr",
      "m": 0.042,
      "w": 0.168,
      "y": 1.7690587465072225
    },
    {
      "e": "Pr",
      "m": 0.056,
      "w": 0.193,
      "y": 1.460176593510595
    },
    {
      "e": "Pr",
      "m": 0.07,
      "w": 0.215,
      "y": 1.0670528197603437
    },
    {
      "e": "Sm",
      "m": 0.007,
      "w": 0.071,
      "y": 3.4819579854327674
    },
    {
      "e": "Sm",
      "m": 0.014,
      "w": 0.101,
      "y": 3.285395881466993
    },
    {
      "e": "Sm",
      "m": 0.02,
      "w": 0.128,
      "y": 3.144994165565332
    },
    {
      "e": "Sm",
      "m": 0.025,
      "w": 0.161,
      "y": 2.779950309145314
    },
    {
      "e": "Gd",
      "m": 0.005,
      "w": 0.067,
      "y": 5.251017246710969
    },
    {
      "e": "Gd",
      "m": 0.01,
      "w": 0.089,
      "y": 4.885973252236789
    },
    {
      "e": "Gd",
      "m": 0.015,
      "w": 0.114,
      "y": 4.661330835560116
    },
    {
      "e": "Gd",
      "m": 0.018,
      "w": 0.137,
      "y": 4.549009591807545
    }
  ]
}
```

## Reproduction
```js
function audit(d,w){
const parse=s=>s.trim().split(/\r?\n/).slice(1).map(x=>x.split(","));
const W=parse(w), D=parse(d), rows=D.map(r=>{const m=W.filter(s=>s[1]===r[0]&&+s[3]===+r[1]);if(m.length!==1)throw Error("join");return {e:r[0],m:+r[1],w:+m[0][2],y:Math.log(+r[2])}});
const groups=[...new Set(rows.map(r=>r.e))];const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function fit(rs,features){let a=features.map(f=>rs.map(f)), y=rs.map(r=>r.y);let X=a.map(v=>v.map(x=>x-mean(v)));let Y=y.map(x=>x-mean(y));let dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);let b;if(a.length===1)b=[dot(X[0],Y)/dot(X[0],X[0])];else{let p=dot(X[0],X[0]),q=dot(X[0],X[1]),r=dot(X[1],X[1]),s=dot(X[0],Y),t=dot(X[1],Y);b=[(r*s-q*t)/(p*r-q*q),(p*t-q*s)/(p*r-q*q)]}return {b,intercept:mean(y)-b.reduce((s,x,i)=>s+x*mean(a[i]),0),corr:a.length===2?dot(X[0],X[1])/Math.sqrt(dot(X[0],X[0])*dot(X[1],X[1])):null}}
const per=groups.map(e=>{let r=rows.filter(x=>x.e===e);return {e,n:r.length,metal:fit(r,[x=>x.m]),water:fit(r,[x=>x.w]),joint:fit(r,[x=>x.m,x=>x.w])}});
const centered=rows.map(r=>{let g=rows.filter(x=>x.e===r.e);return {...r,m:r.m-mean(g.map(x=>x.m)),w:r.w-mean(g.map(x=>x.w)),y:r.y-mean(g.map(x=>x.y))}});
const models=[[x=>x.m],[x=>x.w],[x=>x.m,x=>x.w]];
const cv=models.map(f=>{let folds=groups.map(e=>{let tr=centered.filter(x=>x.e!==e),te=rows.filter(x=>x.e===e),b=fit(tr,f).b,anchor=te[0];let err=te.slice(1).map(r=>b.reduce((s,v,i)=>s+v*(f[i](r)-f[i](anchor)),0)-(r.y-anchor.y));return {e,b,n:err.length,mae:mean(err.map(Math.abs)),sse:err.reduce((s,x)=>s+x*x,0)}});return {folds,mae:folds.reduce((s,x)=>s+x.n*x.mae,0)/16}});
return {per,pooled:models.map(f=>fit(centered,f)),cv,rows};
}
```
