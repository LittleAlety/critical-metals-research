# U394 B22.9-C — free-acid partition feasibility

Input: data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv, blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916. Fit subset n=58. Conditional model H=p A+B, 0<=B<=q L, p>=0 common across series. A is measured equilibrium aqueous acid; L nominal TODGA. This is a relaxed feasibility test, not a mass-action fit. Each row imposes max(0,(Hlo-qL)/A)<=p<=Hhi/A. Intersection is necessary and sufficient for this relaxation. Hlo/Hhi=H*(1±estimated_error_pct/100) in sensitivity arm, not confidence intervals; A and L treated exact. No original SI verification. Series-specific p is diagnostic, not evidence for different intrinsic constants.

Results (line numbers include header):

```json
{
  "global": [
    {
      "q": 1,
      "adj": false,
      "lo": 0.06191066997518611,
      "hi": 0.01006036217303823,
      "il": 71,
      "ih": 32,
      "feasible": false
    },
    {
      "q": 1,
      "adj": true,
      "lo": 0.060027171215880894,
      "hi": 0.014688128772635815,
      "il": 71,
      "ih": 32,
      "feasible": false
    },
    {
      "q": 2,
      "adj": false,
      "lo": 0.024689826302729534,
      "hi": 0.01006036217303823,
      "il": 71,
      "ih": 32,
      "feasible": false
    },
    {
      "q": 2,
      "adj": true,
      "lo": 0.022806327543424324,
      "hi": 0.014688128772635815,
      "il": 71,
      "ih": 32,
      "feasible": false
    },
    {
      "q": 3,
      "adj": false,
      "lo": 0,
      "hi": 0.01006036217303823,
      "il": null,
      "ih": 32,
      "feasible": true
    },
    {
      "q": 3,
      "adj": true,
      "lo": 0,
      "hi": 0.014688128772635815,
      "il": null,
      "ih": 32,
      "feasible": true
    }
  ],
  "series": [
    {
      "g": 1,
      "adj": false,
      "lo": 0.012423109395730308,
      "hi": 0.021319796954314723,
      "il": 22,
      "ih": 5,
      "feasible": true
    },
    {
      "g": 1,
      "adj": true,
      "lo": 0.010785068146182604,
      "hi": 0.0270761421319797,
      "il": 22,
      "ih": 5,
      "feasible": true
    },
    {
      "g": 2,
      "adj": false,
      "lo": 0.024689826302729534,
      "hi": 0.03249630723781388,
      "il": 71,
      "ih": 60,
      "feasible": true
    },
    {
      "g": 2,
      "adj": true,
      "lo": 0.022806327543424324,
      "hi": 0.03481563913353964,
      "il": 71,
      "ih": 67,
      "feasible": true
    },
    {
      "g": 4,
      "adj": false,
      "lo": 0,
      "hi": 0.01006036217303823,
      "il": null,
      "ih": 32,
      "feasible": true
    },
    {
      "g": 4,
      "adj": true,
      "lo": 0,
      "hi": 0.014688128772635815,
      "il": null,
      "ih": 32,
      "feasible": true
    }
  ],
  "minQ_false": 2.3930449362843733,
  "minQ_true": 2.218108940308518
}
```

Reproduce with Node (pass CSV path):
```js
const fs=require('node:fs');
const f=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/).slice(1).map((s,i)=>({x:s.split(','),line:i+2})).filter(z=>z.x[7]==='true');
const calc=(rr,q,adj)=>{let lo=0,hi=Infinity,il=null,ih=null;for(const {x,line} of rr){let L=+x[1],A=+x[3],H=+x[4],e=adj?+x[8]/100:0;let l=(H*(1-e)-q*L)/A,h=H*(1+e)/A;if(l>lo){lo=l;il=line}if(h<hi){hi=h;ih=line}}return {lo,hi,il,ih,feasible:lo<=hi}};
for(const q of [1,2,3])for(const adj of [false,true])console.log(q,adj,calc(f,q,adj));
for(const g of [1,2,4])for(const adj of [false,true])console.log(g,adj,calc(f.filter(z=>+z.x[0]===g),2,adj));
for(const adj of [false,true]){let lo=0,hi=3;for(let i=0;i<60;i++){let m=(lo+hi)/2;if(calc(f,m,adj).feasible)hi=m;else lo=m}console.log('minQ',adj,hi)}
```

Conclusion: common linear free-acid partition cannot rescue q=2 even under the stated error sensitivity. This does not exclude nonlinear free-acid activity, condition-dependent partition, or other species. q=3 feasibility does not establish physical species. Next: verify series conditions and original uncertainty definition; compare nonlinear activity-based partition with held-series-out validation. Computation executed in JS; Node CLI and CI not run. Overall PARTIALLY_SUPPORTED.
