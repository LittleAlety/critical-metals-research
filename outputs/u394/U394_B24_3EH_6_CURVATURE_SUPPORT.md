# U394 B24.3E/H and B24.6: curvature, support and matched-loading selectivity

Input data/transcribed/baldwin2018_figure2b_distribution_digitized.csv blob beb1c5964143330d44f8a99b21c3826ea9d69134. Element-centered OLS, first-point anchored leave-one-element-out evaluation, no tuning. Quadratic and depletion-plus-linear are descriptive alternatives; coefficients not physical activity parameters. Extrapolation means test load above maximum training load (no claim of full multivariate support). Matched-loading selectivity is ratio of interpolated single-metal D, not competitive separation factor. No original figure re-digitization or independent source validation.

```json
{
  "out": {
    "linear": {
      "full": [
        -29.585130011365028
      ],
      "mae": 0.1569221521552557,
      "interpolationMAE": 0.15837811288073625,
      "extrapolationMAE": 0.13508274127304754,
      "nExtrap": 1,
      "folds": [
        {
          "k": "La",
          "beta": [
            -28.537800768262777
          ],
          "mae": 0.17310387031341085
        },
        {
          "k": "Pr",
          "beta": [
            -31.310867602710516
          ],
          "mae": 0.11615074275675855
        },
        {
          "k": "Sm",
          "beta": [
            -29.408873764900047
          ],
          "mae": 0.07576649999468124
        },
        {
          "k": "Gd",
          "beta": [
            -29.269863977830624
          ],
          "mae": 0.27906062304973345
        }
      ]
    },
    "quadratic": {
      "full": [
        -40.9058330414767,
        151.39875530661797
      ],
      "mae": 0.14647746394707523,
      "interpolationMAE": 0.13649195865047095,
      "extrapolationMAE": 0.2962600433961391,
      "nExtrap": 1,
      "folds": [
        {
          "k": "La",
          "beta": [
            -42.47549455494804,
            199.3284201845283
          ],
          "mae": 0.11320651268305137
        },
        {
          "k": "Pr",
          "beta": [
            -44.258991430461165,
            170.80914233786496
          ],
          "mae": 0.17371552818157968
        },
        {
          "k": "Sm",
          "beta": [
            -40.976480741517676,
            152.54976575519203
          ],
          "mae": 0.08744453188872801
        },
        {
          "k": "Gd",
          "beta": [
            -38.61068517240745,
            123.79224296657698
          ],
          "mae": 0.2155652077212881
        }
      ]
    },
    "depletion2plus": {
      "full": [
        -51.088065041686114,
        -1.7926169209276201
      ],
      "mae": 0.15370472749556285,
      "interpolationMAE": 0.1408413966326476,
      "extrapolationMAE": 0.34665469043929154,
      "nExtrap": 1,
      "folds": [
        {
          "k": "La",
          "beta": [
            -59.24952428942202,
            -2.653639992839145
          ],
          "mae": 0.1271173715092646
        },
        {
          "k": "Pr",
          "beta": [
            -57.068311878583536,
            -2.1191488312010054
          ],
          "mae": 0.17493873200623233
        },
        {
          "k": "Sm",
          "beta": [
            -50.51768583279593,
            -1.749702451050551
          ],
          "mae": 0.08262778329009478
        },
        {
          "k": "Gd",
          "beta": [
            -46.918774231894936,
            -1.4662149310305346
          ],
          "mae": 0.23370392416041227
        }
      ]
    },
    "depletion3plus": {
      "full": [
        -35.81464725320915,
        -0.21945699005086694
      ],
      "mae": 0.17063121257232003,
      "interpolationMAE": 0.15006820675644725,
      "extrapolationMAE": 0.47907629981041167,
      "nExtrap": 1,
      "folds": [
        {
          "k": "La",
          "beta": [
            -40.40445225537791,
            -0.47877361444894223
          ],
          "mae": 0.1671323483757316
        },
        {
          "k": "Pr",
          "beta": [
            -40.11288959091891,
            -0.2887616558926435
          ],
          "mae": 0.1790446139756564
        },
        {
          "k": "Sm",
          "beta": [
            -35.327704960056195,
            -0.20611116228871362
          ],
          "mae": 0.07875425734919235
        },
        {
          "k": "Gd",
          "beta": [
            -34.367419941897495,
            -0.1783873381166043
          ],
          "mae": 0.25431727245086777
        }
      ]
    }
  },
  "slopes": [
    {
      "k": "La",
      "secants": [
        -36.1032866695469,
        -40.114602989281465,
        -31.036283319138303,
        -24.068870399833955,
        -25.12427263990308
      ]
    },
    {
      "k": "Pr",
      "secants": [
        -31.200342812165836,
        -45.94953817879288,
        -20.28027616673713,
        -22.063010928330534,
        -28.080269553589368
      ]
    },
    {
      "k": "Sm",
      "secants": [
        -28.08030056653919,
        -23.40028598361014,
        -73.00877128400359
      ]
    },
    {
      "k": "Gd",
      "secants": [
        -73.00879889483606,
        -44.9284833353346,
        -37.440414584190236
      ]
    }
  ],
  "common": [
    0.007,
    0.018
  ],
  "selectivity": [
    {
      "m": 0.007,
      "pairs": [
        {
          "pair": "Pr/La",
          "alpha": 1.9909987014535035
        },
        {
          "pair": "Sm/Pr",
          "alpha": 1.925541623620876
        },
        {
          "pair": "Gd/Sm",
          "alpha": 5.068483515481769
        }
      ]
    },
    {
      "m": 0.018,
      "pairs": [
        {
          "pair": "Pr/La",
          "alpha": 2.0075237405765707
        },
        {
          "pair": "Sm/Pr",
          "alpha": 2.18582600394158
        },
        {
          "pair": "Gd/Sm",
          "alpha": 3.8853569331147106
        }
      ]
    }
  ]
}
```

Reproduce with CSV text:
```js
function audit(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{let [e,m,d]=l.split(",");return {e,m:+m,y:Math.log(+d)}}),es=[...new Set(rows.map(r=>r.e))],mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const models={linear:[m=>m],quadratic:[m=>m,m=>m*m],depletion2plus:[m=>m,m=>Math.log1p(-2*m/.25)],depletion3plus:[m=>m,m=>Math.log1p(-3*m/.25)]};
function fit(train,fs){let a=0,b=0,c=0,d=0,e=0;for(let k of es){let g=train.filter(r=>r.e===k);if(!g.length)continue;let x=g.map(r=>fs[0](r.m)),z=g.map(r=>fs[1]?fs[1](r.m):0),y=g.map(r=>r.y),mx=mean(x),mz=mean(z),my=mean(y);for(let i=0;i<g.length;i++){let X=x[i]-mx,Z=z[i]-mz,Y=y[i]-my;a+=X*X;b+=X*Z;c+=Z*Z;d+=X*Y;e+=Z*Y;}}return fs.length===1?[d/a]:[(c*d-b*e)/(a*c-b*b),(a*e-b*d)/(a*c-b*b)];}
let out={};for(let [name,fs] of Object.entries(models)){let errors=[],folds=[];for(let k of es){let tr=rows.filter(r=>r.e!==k),g=rows.filter(r=>r.e===k),beta=fit(tr,fs),err=g.slice(1).map(r=>({m:r.m,err:Math.abs(r.y-g[0].y-fs.reduce((s,f,i)=>s+beta[i]*(f(r.m)-f(g[0].m)),0)),extrap:r.m>Math.max(...tr.map(r=>r.m))}));errors.push(...err);folds.push({k,beta,mae:mean(err.map(r=>r.err))});}out[name]={full:fit(rows,fs),mae:mean(errors.map(r=>r.err)),interpolationMAE:mean(errors.filter(r=>!r.extrap).map(r=>r.err)),extrapolationMAE:mean(errors.filter(r=>r.extrap).map(r=>r.err)),nExtrap:errors.filter(r=>r.extrap).length,folds};}
let slopes=es.map(k=>{let g=rows.filter(r=>r.e===k);return {k,secants:g.slice(1).map((r,i)=>(r.y-g[i].y)/(r.m-g[i].m))}});let common=[Math.max(...es.map(k=>Math.min(...rows.filter(r=>r.e===k).map(r=>r.m)))),Math.min(...es.map(k=>Math.max(...rows.filter(r=>r.e===k).map(r=>r.m))))];function interp(g,m){let i=g.findIndex(r=>r.m>=m);if(i===0)return g[0].y;let a=g[i-1],b=g[i];return a.y+(b.y-a.y)*(m-a.m)/(b.m-a.m);}
let selectivity=common.map(m=>({m,pairs:es.slice(1).map((k,i)=>({pair:k+"/"+es[i],alpha:Math.exp(interp(rows.filter(r=>r.e===k),m)-interp(rows.filter(r=>r.e===es[i]),m))}))}));return {out,slopes,common,selectivity};}
```
