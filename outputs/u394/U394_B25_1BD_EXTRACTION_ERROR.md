# U394 B25.1B/D: phase-ratio audit and bounded extraction uncertainty

Source: Qiu et al. 2021 https://www.mdpi.com/1424-8220/21/24/8316 sections 2.2.1(1–4), 2.3.1, 3.1.3. Equal 10 mL phases explicitly used in preceding single-metal protocols; concentration sweep does not restate volumes, so phi=1 is protocol-inferred, not explicitly confirmed for Fig 10. Mixed loading explicitly equal volumes, approximately 2.5 or 10 mM per metal, 0.10 M TODGA, petroleum ether, 20 C, 20 min. Do not treat stripping stages as matched perturbations. Input report blob 618209d7ea6ecb5dd1ddc4db68d5537feb7d37a1.

For fixed n=3 and phi=1, R=(f/(1-f))/(e/(1-e))*((0.1-0.015e)/(0.1-0.09f))^3. R strictly decreases with low-load extraction e and increases with high-load extraction f on physical domain, by logarithmic differentiation. Thus rectangular absolute extraction-error bounds are exact at opposite corners, with limiting lower bound zero when e can reach 1. Bisection gives minimum common absolute error (percentage points) required for R=1.

| element | nominal R | minimum error pp | R at ±0.1 pp | R at ±0.5 pp |
|---|---:|---:|---|---|
| La | .982042 | .040964 | .938931–1.026190 | .776391–1.213616 |
| Ce | .760624 | .613360 | .724758–.797343 | .589460–.953135 |
| Pr | .109860 | 4.180932 | .097015–.123001 | .048469–.178636 |
| Nd | .065846 | 1.811034 | .026728–.106090 | 0 (limit)–.278888 |

These are hypothetical error budgets, not reported experimental uncertainty or confidence intervals. Pr is more robust than Nd despite smaller nominal discrepancy. No claim of mechanism identification; no uncertainty in ligand inventory, phase ratio or feed concentration included. No new figure digitization or mixed blind test. 

Executed JS:
```js
const a=[.9675,.9709,.9906,.9983],b=[.7013,.6896,.6193,.7251];for(let i=0;i<4;i++){let e=a[i],f=b[i];let R=(e,f,n)=> (f/(1-f))/(e/(1-e))*((.1-n*.005*e)/(.1-n*.03*f))**n;let lo=0,hi=.1;for(let j=0;j<60;j++){let h=(lo+hi)/2;if(R(e-h,f+h,3)>=1)hi=h;else lo=h}console.log(["La","Ce","Pr","Nd"][i],R(e,f,3),hi*100,[R(e+.001,f-.001,3),R(e-.001,f+.001,3)],[R(Math.min(e+.005,1-1e-12),f-.005,3),R(e-.005,f+.005,3)])}
```
