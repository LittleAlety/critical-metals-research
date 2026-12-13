# U394 B24.3I / B24.6A — deterministic bounded digitization audit

Input: data/transcribed/baldwin2018_figure2b_distribution_digitized.csv blob beb1c5964143330d44f8a99b21c3826ea9d69134. Treat 5.8% relative D uncertainty as a hypothetical hard independent box, not a confidence interval. Concentrations fixed. Since log D enters linearly into fixed-effects OLS and log-linear interpolation, extrema are exact over the box, using signed coefficient weights. Curvature reports quadratic coefficient gamma, not 2 gamma. Pair contrast is log ratio at 0.018 M minus log ratio at 0.007 M, single-metal matched loading, not competitive separation. Shared multiplicative D scale cancels. No claim about concentration error or interpolation bias.

```json
{
  "curvature": [
    {
      "exclude": null,
      "value": 151.3987553066163,
      "lower": 32.27499412049916,
      "upper": 270.5225164927334
    },
    {
      "exclude": "La",
      "value": 199.32842018452766,
      "lower": 53.82517801955609,
      "upper": 344.8316623494992
    },
    {
      "exclude": "Pr",
      "value": 170.80914233786655,
      "lower": 51.6232854441339,
      "upper": 289.9949992315992
    },
    {
      "exclude": "Sm",
      "value": 152.54976575519152,
      "lower": 37.435531578285975,
      "upper": 267.66399993209706
    },
    {
      "exclude": "Gd",
      "value": 123.79224296657418,
      "lower": 10.411339211990196,
      "upper": 237.17314672115816
    }
  ],
  "pairs": [
    {
      "pair": "Pr/La",
      "value": 0.008265619836198446,
      "lower": -0.13551479844422656,
      "upper": 0.15204603811662346,
      "percent": [
        0.829987438515273,
        -12.673376014888662,
        16.42138334105881
      ],
      "weightSum": 5.551115123125783e-17
    },
    {
      "pair": "Sm/Pr",
      "value": 0.12678649986674406,
      "lower": -0.06676406320305883,
      "upper": 0.32033706293654696,
      "percent": [
        13.5174631972511,
        -6.458412567148954,
        37.75920213017172
      ],
      "weightSum": 0
    },
    {
      "pair": "Gd/Sm",
      "value": -0.26582680921353674,
      "lower": -0.4980874848973002,
      "upper": -0.03356613352977331,
      "percent": [
        -23.342812080835973,
        -39.23082312750718,
        -3.3009041408631217
      ],
      "weightSum": 0
    }
  ]
}
```

Reproduce by invoking audit(csv) with pinned CSV:
```js
function audit(csv){
const rows=csv.trim().split("\n").slice(1).map(l=>{let [e,m,d]=l.split(",");return {e,m:+m,y:Math.log(+d)}});
const es=[...new Set(rows.map(r=>r.e))];
function fit(rs){let a=0,b=0,c=0,d=0,e=0;for(const g of es){let q=rs.filter(r=>r.e===g);if(!q.length)continue;let mean=k=>q.reduce((s,r)=>s+k(r),0)/q.length;let x=mean(r=>r.m),z=mean(r=>r.m*r.m),y=mean(r=>r.y);for(let r of q){let u=r.m-x,v=r.m*r.m-z,w=r.y-y;a+=u*u;b+=u*v;c+=v*v;d+=u*w;e+=v*w;}}return (a*e-b*d)/(a*c-b*b);}
function interp(g,m){let q=rows.filter(r=>r.e===g);let i=q.findIndex(r=>r.m>=m);if(i<0)throw Error("outside");if(q[i].m===m)return {[rows.indexOf(q[i])]:1};let t=(m-q[i-1].m)/(q[i].m-q[i-1].m);return {[rows.indexOf(q[i-1])]:1-t,[rows.indexOf(q[i])]:t};}
function bounds(w){let v=0,lo=0,hi=0;for(let i=0;i<rows.length;i++){let c=w[i]||0;v+=c*rows[i].y;lo+=c*Math.log(c>=0?.942:1.058);hi+=c*Math.log(c>=0?1.058:.942);}return {value:v,lower:v+lo,upper:v+hi};}
function curvature(exclude){let rs=rows.filter(r=>r.e!==exclude);let w=rows.map(r=>rs.includes(r)?fit(rs.map(s=>({...s,y:s===r?1:0}))):0);return bounds(w);}
let pairs=[];for(let i=1;i<es.length;i++){let w=Array(rows.length).fill(0);for(let [g,m,s] of [[es[i],.018,1],[es[i],.007,-1],[es[i-1],.018,-1],[es[i-1],.007,1]])for(let [j,v] of Object.entries(interp(g,m)))w[j]+=s*v;let b=bounds(w);pairs.push({pair:es[i]+"/"+es[i-1],...b,percent:[b.value,b.lower,b.upper].map(x=>100*Math.expm1(x)),weightSum:w.reduce((a,b)=>a+b,0)});}
return {curvature:[null,...es].map(exclude=>({exclude,...curvature(exclude)})),pairs};
}
```
