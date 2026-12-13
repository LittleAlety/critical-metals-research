# U394 B24.4 / B24.6D-E: competition and transfer gates

Input: Nobley 2025 Table 2, DOI 10.1039/D5RA06417A, blob b925b0a42655f8724f857cb7bbe6cb63b8af66f5.

For ideal two-state Z=K2 a^2+K3 a^3, s=2+p3, ds/dln a=p3(1-p3)<=1/4, and odds(s)=(s-2)/(3-s)=K3 a/K2. Thus low/high slope intervals require a minimum activity ratio (assuming local slopes, fixed other activities, and shared K3/K2 within each modifier condition). Regression slopes are not local derivatives; without raw concentration windows this is a conditional diagnostic only. The unmodified high slope is incompatible with [2,3].

For two metals with ideal fixed stoichiometry, equal phase volumes, total metal t_i, D_i=K_i x^n_i, bound metal m_i=t_i D_i/(1+D_i), ligand closure L=x+sum n_i m_i. Strict monotonicity gives unique x in (0,L]. Mixed separation ratio D2/D1=(K2/K1)x^(n2-n1). Equal stoichiometry cancels shared free ligand exactly, but ratios of separately measured single-metal D need not cancel because their free ligand differs. No real mixed-metal data tested. K values and totals are synthetic, not calibrated.

Executed results:
```json
{
  "out": [
    {
      "modifier": "unmodified",
      "slopeIntervals": [
        [
          2.94,
          3
        ],
        [
          3.18,
          3
        ]
      ],
      "compatible": false,
      "minimumActivityRatio": null,
      "minimumLogActivitySpan": 0
    },
    {
      "modifier": "0.25_M_TBP",
      "slopeIntervals": [
        [
          2.3000000000000003,
          2.56
        ],
        [
          2.84,
          2.96
        ]
      ],
      "compatible": true,
      "minimumActivityRatio": 4.124999999999996,
      "minimumLogActivitySpan": 1.1199999999999988
    },
    {
      "modifier": "1.0_M_TBP",
      "slopeIntervals": [
        [
          2,
          2.12
        ],
        [
          2.4299999999999997,
          2.71
        ]
      ],
      "compatible": true,
      "minimumActivityRatio": 5.532163742690047,
      "minimumLogActivitySpan": 1.2399999999999989
    }
  ],
  "tests": 324,
  "maxResidual": 1.1102230246251565e-16,
  "maxRatioError": 4.440892098500626e-16,
  "equalNMaxNaiveError": 2.7016035689715756,
  "maxNaiveError": 2.7016035689715756,
  "worst": {
    "n1": 3,
    "n2": 3,
    "K1": 100000,
    "K2": 10,
    "t1": 0.05,
    "t2": 0.001,
    "mixed": 0.0001,
    "naive": 0.0014903611542322248,
    "logError": 2.7016035689715756
  }
}
```

Reproduction (JS function, pass pinned CSV text):
```js
function audit(csv){
const rows=csv.trim().split("\n").slice(1).map(l=>l.split(","));
const out=rows.map(r=>{const lo=+r[3],hi=+r[5],el=+r[4],eh=+r[6];const odds=s=>(s-2)/(3-s);const a=Math.max(2,lo-el),b=Math.min(3,lo+el),c=Math.max(2,hi-eh),d=Math.min(3,hi+eh);return {modifier:r[0],slopeIntervals:[[a,b],[c,d]],compatible:a<=b&&c<=d,minimumActivityRatio:a<=b&&c<=d&&b>2&&c<3?Math.max(1,odds(c)/odds(b)):null,minimumLogActivitySpan:Math.max(0,4*(hi-eh-lo-el))}});
let tests=0,maxResidual=0,maxRatioError=0,changes=[];
for(const n1 of [2,3])for(const n2 of [2,3])for(const K1 of [10,1000,100000])for(const K2 of [10,1000,100000])for(const t1 of [.001,.02,.05])for(const t2 of [.001,.02,.05]){
const L=.25;function solve(a,b){let lo=0,hi=L;for(let k=0;k<100;k++){let x=(lo+hi)/2;let d1=K1*x**n1,d2=K2*x**n2;if(x+n1*a*d1/(1+d1)+n2*b*d2/(1+d2)>L)hi=x;else lo=x;}let x=(lo+hi)/2,d1=K1*x**n1,d2=K2*x**n2;maxResidual=Math.max(maxResidual,Math.abs(x+n1*a*d1/(1+d1)+n2*b*d2/(1+d2)-L));return {x,ratio:d2/d1};}
let mixed=solve(t1,t2),single1=solve(t1,0),single2=solve(0,t2);let naive=K2*single2.x**n2/(K1*single1.x**n1);maxRatioError=Math.max(maxRatioError,Math.abs(Math.log(mixed.ratio/(K2/K1))-(n2-n1)*Math.log(mixed.x)));changes.push({n1,n2,K1,K2,t1,t2,mixed:mixed.ratio,naive,logError:Math.log(naive/mixed.ratio)});tests++;}
return {out,tests,maxResidual,maxRatioError,equalNMaxNaiveError:Math.max(...changes.filter(x=>x.n1===x.n2).map(x=>Math.abs(x.logError))),maxNaiveError:Math.max(...changes.map(x=>Math.abs(x.logError))),worst:changes.sort((a,b)=>Math.abs(b.logError)-Math.abs(a.logError))[0]};}
```

Overall PARTIALLY_SUPPORTED. No CI run. Next: recover mixed-metal data with both phase concentrations and phase ratio; test equal-stoichiometry cancellation under matched free ligand, then unequal stoichiometry and nonideal terms. Do not infer mixed selectivity from unmatched single-metal ratios.
