# U394 B22.9F — conditional point prediction pilot
Input blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916; 58 fit-marked rows. Unweighted squared loss, equilibrium aqueous acid concentration as known covariate (not initial-feed prediction), concentration proxy for activity. Deterministic 12-start coordinate search; no global optimality or convergence certification. Bounds log constants [-25,15], free exponent [0,8]. Each fold fits only other series. No uncertainty weighting, SI verification or independent DOI validation. Parameters are log p, log K1..Kq, optional beta. Results executed in JS; CLI wrapper not separately tested.

```json
[
  {
    "m": {
      "q": 2,
      "b": 2
    },
    "full": {
      "n": 58,
      "mae": 0.02403426250706652,
      "rmse": 0.035572991940010026,
      "bias": 0.0038053346515711777
    },
    "parameters": [
      -6.174399185142534,
      -24.838246494596778,
      -2.1040077796611047
    ],
    "folds": [
      {
        "g": 1,
        "train": {
          "n": 39,
          "mae": 0.02371359692725496,
          "rmse": 0.03699022322575248,
          "bias": 0.003977106642130841
        },
        "test": {
          "n": 19,
          "mae": 0.029626515927146678,
          "rmse": 0.03465615707031737,
          "bias": 0.009424759818068918
        },
        "parameters": [
          -6.059729385337847,
          -24.838246494596778,
          -2.1590309730204797
        ]
      },
      {
        "g": 2,
        "train": {
          "n": 46,
          "mae": 0.01462608992161834,
          "rmse": 0.021215082367869974,
          "bias": 0.0021262915165147257
        },
        "test": {
          "n": 12,
          "mae": 0.04706167530477181,
          "rmse": 0.07738895145796938,
          "bias": -0.03862379419952789
        },
        "parameters": [
          -6.5373941062155545,
          -20.214094872278586,
          -2.047909419929141
        ]
      },
      {
        "g": 4,
        "train": {
          "n": 31,
          "mae": 0.03336507021319484,
          "rmse": 0.043855162859705324,
          "bias": 0.004917638989671066
        },
        "test": {
          "n": 27,
          "mae": 0.019497006179342913,
          "rmse": 0.02555083759113016,
          "bias": 0.018195661323443336
        },
        "parameters": [
          -6.119810525050922,
          -25,
          -2.0285440085593045
        ]
      }
    ]
  },
  {
    "m": {
      "q": 2,
      "b": null
    },
    "full": {
      "n": 58,
      "mae": 0.018467471348793785,
      "rmse": 0.03043420968421312,
      "bias": 0.0024741322287778135
    },
    "parameters": [
      -10.41691440688686,
      -24.04913647952865,
      -1.959040224379617,
      4.08251953125
    ],
    "folds": [
      {
        "g": 1,
        "train": {
          "n": 39,
          "mae": 0.017412486118247278,
          "rmse": 0.03227148911020437,
          "bias": 0.0025967516808911525
        },
        "test": {
          "n": 19,
          "mae": 0.02107013122663275,
          "rmse": 0.027398755274978478,
          "bias": 0.002855299572974688
        },
        "parameters": [
          -9.82737583266811,
          -25,
          -2.004389345473367,
          3.826171875
        ]
      },
      {
        "g": 2,
        "train": {
          "n": 46,
          "mae": 0.012244912105329025,
          "rmse": 0.018402832250011963,
          "bias": 0.0014222203687623742
        },
        "test": {
          "n": 12,
          "mae": 0.04076064479586477,
          "rmse": 0.05972633170281977,
          "bias": -0.016639874489078662
        },
        "parameters": [
          -10.241473971816525,
          -25,
          -1.966822203199384,
          3.9256439208984375
        ]
      },
      {
        "g": 4,
        "train": {
          "n": 31,
          "mae": 0.027728893504096252,
          "rmse": 0.03946522042118987,
          "bias": 0.004071590490373141
        },
        "test": {
          "n": 27,
          "mae": 0.012877029647175698,
          "rmse": 0.017389173171243985,
          "bias": 0.012267881413048796
        },
        "parameters": [
          -10.050721668745195,
          -23.216735086019874,
          -1.876953125,
          3.900634765625
        ]
      }
    ]
  },
  {
    "m": {
      "q": 3,
      "b": 1
    },
    "full": {
      "n": 58,
      "mae": 0.021205326247255255,
      "rmse": 0.026311864970785272,
      "bias": 0.003064979447451304
    },
    "parameters": [
      -5.367222935026465,
      -1.0011628548216054,
      -25,
      -4.107104619177087
    ],
    "folds": [
      {
        "g": 1,
        "train": {
          "n": 39,
          "mae": 0.023355280428857688,
          "rmse": 0.02821245516086704,
          "bias": 0.0036106533777728036
        },
        "test": {
          "n": 19,
          "mae": 0.02037970123739155,
          "rmse": 0.024270797068705725,
          "bias": 0.002644787106942602
        },
        "parameters": [
          -5.0681472058545705,
          -1.1188499541839345,
          -25,
          -4.2171446494213285
        ]
      },
      {
        "g": 2,
        "train": {
          "n": 46,
          "mae": 0.01322756278204173,
          "rmse": 0.017336549958461706,
          "bias": 0.001998710726809555
        },
        "test": {
          "n": 12,
          "mae": 0.045852887690751964,
          "rmse": 0.0641524413687265,
          "bias": -0.03629012015765392
        },
        "parameters": [
          -5.7652383444968045,
          -1.544707054895773,
          -2.882046382819766,
          -4.552032470703125
        ]
      },
      {
        "g": 4,
        "train": {
          "n": 31,
          "mae": 0.020623506748625616,
          "rmse": 0.02571069873944989,
          "bias": 0.0025170792170799553
        },
        "test": {
          "n": 27,
          "mae": 0.024812775937515408,
          "rmse": 0.03136534576137524,
          "bias": 0.019756826563122432
        },
        "parameters": [
          -5.446136474609375,
          -1.0270056376380534,
          -24.975336560329346,
          -3.9748620582335823
        ]
      }
    ]
  },
  {
    "m": {
      "q": 3,
      "b": 2
    },
    "full": {
      "n": 58,
      "mae": 0.01972345696709557,
      "rmse": 0.02445440160373573,
      "bias": 0.003537083318810487
    },
    "parameters": [
      -7.062336026731417,
      -1.0350269815403674,
      -4.1093764539014455,
      -4.187647402113992
    ],
    "folds": [
      {
        "g": 1,
        "train": {
          "n": 39,
          "mae": 0.021347763270997577,
          "rmse": 0.025709932151157747,
          "bias": 0.0037473271547807693
        },
        "test": {
          "n": 19,
          "mae": 0.02040419806365507,
          "rmse": 0.024037365682719296,
          "bias": 0.00280916364108332
        },
        "parameters": [
          -6.8322898955901845,
          -1.1605935183371603,
          -3.9832765572131876,
          -4.300143533228525
        ]
      },
      {
        "g": 2,
        "train": {
          "n": 46,
          "mae": 0.011844426646547526,
          "rmse": 0.01610744237964442,
          "bias": 0.0023079764623061116
        },
        "test": {
          "n": 12,
          "mae": 0.04053236731657485,
          "rmse": 0.05968349066163011,
          "bias": -0.03172840529724046
        },
        "parameters": [
          -7.272375869712846,
          -1.6433917582686526,
          -2.6564369788798547,
          -4.713592529296875
        ]
      },
      {
        "g": 4,
        "train": {
          "n": 31,
          "mae": 0.01913729052378224,
          "rmse": 0.02354830895787112,
          "bias": 0.0036437820904857286
        },
        "test": {
          "n": 27,
          "mae": 0.02350738261553229,
          "rmse": 0.029400720451338513,
          "bias": 0.0183960471583778
        },
        "parameters": [
          -7.271947056120215,
          -0.8739045540403554,
          -23.609718754001307,
          -3.922808964880212
        ]
      }
    ]
  }
]
```

Reproduction source:
```js
// Reproduce with: node script.mjs path/to/woodhead.csv
import fs from 'node:fs';
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(',')).filter(a=>a[7]==='true').map(a=>({g:+a[0],L:+a[1],x:+a[3],y:+a[4]}));
function run(rows){
const models=[{q:2,b:2},{q:2,b:null},{q:3,b:1},{q:3,b:2}];
function pred(r,t,m){let z=1,n=0;for(let j=1;j<=m.q;j++){let w=Math.exp(t[j]+j*Math.log(r.x));z+=w;n+=j*w}return Math.exp(t[0]+(m.b??t[m.q+1])*Math.log(r.x))+r.L*n/z}
function fit(rs,m){let best=null;const d=m.q+1+(m.b===null?1:0);const loss=t=>rs.reduce((s,r)=>s+(pred(r,t,m)-r.y)**2,0)/rs.length;for(let k=0;k<12;k++){let t=Array.from({length:d},(_,j)=>j===m.q+1?1+k%5:-4+3*Math.sin((k+1)*(j+2)));let v=loss(t),step=2;for(let it=0;it<2500&&step>1e-5;it++){let improved=false;for(let j=0;j<d;j++){for(const sign of [-1,1]){let u=t.slice();u[j]=Math.max(j===m.q+1?0:-25,Math.min(j===m.q+1?8:15,u[j]+sign*step));let w=loss(u);if(w<v-1e-14){t=u;v=w;improved=true}}}if(!improved)step*=.5}if(!best||v<best.v)best={t,v}}return best}
function metrics(rs,t,m){let e=rs.map(r=>pred(r,t,m)-r.y);return {n:e.length,mae:e.reduce((s,x)=>s+Math.abs(x),0)/e.length,rmse:Math.sqrt(e.reduce((s,x)=>s+x*x,0)/e.length),bias:e.reduce((s,x)=>s+x,0)/e.length}}
return models.map(m=>{let f=fit(rows,m);return {m,full:metrics(rows,f.t,m),parameters:f.t,folds:[1,2,4].map(g=>{let train=rows.filter(r=>r.g!==g),test=rows.filter(r=>r.g===g),f=fit(train,m);return {g,train:metrics(train,f.t,m),test:metrics(test,f.t,m),parameters:f.t}})}})
}
console.log(JSON.stringify(run(rows),null,2));

```
