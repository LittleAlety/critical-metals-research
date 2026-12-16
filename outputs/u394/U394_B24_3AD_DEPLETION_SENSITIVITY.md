# U394 B24.3A/D: ligand depletion baseline and digitization sensitivity

Inputs (pinned blobs):
- data/transcribed/baldwin2018_figure2b_distribution_digitized.csv beb1c5964143330d44f8a99b21c3826ea9d69134
- data/transcribed/baldwin2018_table_s4_water_loading.csv 3e4467d2a65399565965792a6635fbaf700669d3

Compare element-centered training and first-point anchored leave-one-element-out predictions. L0=0.25 M assumed from dataset baseline; free ligand proxy L0-n*m ignores acid binding and other sinks. Compare linear load, log free-ligand with fitted slope for n=2 or 3, and fixed ideal exponent n. All models use measured equilibrium metal loading, not initial-feed predictions. No water predictor or selection on test folds. Sensitivity: 2000 deterministic independent uniform multiplicative perturbations within reported estimated 5.8% digitization error; not a confidence interval, ignores correlated axis errors and metal concentration uncertainty. Results:
```json
{
  "n": 20,
  "base": {
    "linear": {
      "mae": 0.1569221521552557,
      "folds": [
        {
          "e": "La",
          "beta": -28.537800768262777,
          "mae": 0.17310387031341085
        },
        {
          "e": "Pr",
          "beta": -31.310867602710516,
          "mae": 0.11615074275675855
        },
        {
          "e": "Sm",
          "beta": -29.408873764900047,
          "mae": 0.07576649999468124
        },
        {
          "e": "Gd",
          "beta": -29.269863977830624,
          "mae": 0.27906062304973345
        }
      ]
    },
    "free2": {
      "mae": 0.2228385073771472,
      "folds": [
        {
          "e": "La",
          "beta": 2.3896574299495157,
          "mae": 0.25028524114350564
        },
        {
          "e": "Pr",
          "beta": 2.4777351847089206,
          "mae": 0.16279232274459451
        },
        {
          "e": "Sm",
          "beta": 2.3703484609187955,
          "mae": 0.1405240696191559
        },
        {
          "e": "Gd",
          "beta": 2.3677383501420426,
          "mae": 0.35948536324546226
        }
      ]
    },
    "free3": {
      "mae": 0.4071929914829935,
      "folds": [
        {
          "e": "La",
          "beta": 1.0389939215879116,
          "mae": 0.4579327657305699
        },
        {
          "e": "Pr",
          "beta": 0.8593807064347122,
          "mae": 0.43401313040918355
        },
        {
          "e": "Sm",
          "beta": 0.893813611853147,
          "mae": 0.24743708778440965
        },
        {
          "e": "Gd",
          "beta": 0.8950183349508946,
          "mae": 0.4376823732253003
        }
      ]
    },
    "free2fixed": {
      "mae": 0.33591484300951013,
      "folds": [
        {
          "e": "La",
          "beta": 1,
          "mae": 0.41918157682373003
        },
        {
          "e": "Pr",
          "beta": 1,
          "mae": 0.31234240294392285
        },
        {
          "e": "Sm",
          "beta": 1,
          "mae": 0.1829157760808573
        },
        {
          "e": "Gd",
          "beta": 1,
          "mae": 0.3894234203571089
        }
      ]
    },
    "free3fixed": {
      "mae": 0.9381481240693341,
      "folds": [
        {
          "e": "La",
          "beta": 1,
          "mae": 1.5764097579093186
        },
        {
          "e": "Pr",
          "beta": 1,
          "mae": 1.2407352307312656
        },
        {
          "e": "Sm",
          "beta": 1,
          "mae": 0.13997335150384657
        },
        {
          "e": "Gd",
          "beta": 1,
          "mae": 0.16824166246496267
        }
      ]
    }
  },
  "wins": {
    "linear": 2000
  },
  "free3MinusLinearSensitivity": [
    0.19220801212289407,
    0.24484173735104606,
    0.291160982814222
  ],
  "minFree3": 0.019000000000000017
}
```

Do not interpret best model as identified stoichiometry. Four elements from one source, anchored test baselines, and idealized ligand proxy limit inference. Overall PARTIALLY_SUPPORTED. No CI or original figure redigitization.

Reproduction (call with CSV text):
```js
function run(a,b){
const parse=s=>s.trim().split(/\r?\n/).slice(1).map(l=>l.split(","));
const rows=parse(a).map(r=>({e:r[0],m:+r[1],y:Math.log(+r[2]),w:+parse(b).find(s=>s[1]===r[0]&&+s[3]===+r[1])[2]}));
const es=[...new Set(rows.map(r=>r.e))],mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const features={linear:r=>r.m,free2:r=>Math.log1p(-2*r.m/.25),free3:r=>Math.log1p(-3*r.m/.25),free2fixed:r=>2*Math.log1p(-2*r.m/.25),free3fixed:r=>3*Math.log1p(-3*r.m/.25)};
function evaluate(ys){let out={};for(const [name,f] of Object.entries(features)){let errors=[],folds=[];for(const e of es){let train=es.filter(k=>k!==e).flatMap(k=>{let g=rows.map((r,i)=>({...r,y:ys[i]})).filter(r=>r.e===k);return g.map(r=>[f(r)-mean(g.map(f)),r.y-mean(g.map(r=>r.y))]);});let beta=name.endsWith("fixed")?1:train.reduce((s,[x,y])=>s+x*y,0)/train.reduce((s,[x])=>s+x*x,0);let g=rows.map((r,i)=>({...r,y:ys[i]})).filter(r=>r.e===e);let err=g.slice(1).map(r=>Math.abs(r.y-g[0].y-beta*(f(r)-f(g[0]))));errors.push(...err);folds.push({e,beta,mae:mean(err)});}out[name]={mae:mean(errors),folds};}return out;}
let y=rows.map(r=>r.y),base=evaluate(y),seed=394;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};let wins={},diff=[];for(let i=0;i<2000;i++){let v=evaluate(y.map(z=>z+Math.log(1+.058*(2*rng()-1))));let best=Object.keys(v).sort((a,b)=>v[a].mae-v[b].mae)[0];wins[best]=(wins[best]||0)+1;diff.push(v.free3.mae-v.linear.mae);}diff.sort((a,b)=>a-b);
return {n:rows.length,base,wins,free3MinusLinearSensitivity:[diff[50],diff[1000],diff[1950]],minFree3:Math.min(...rows.map(r=>.25-3*r.m))};
}
```
