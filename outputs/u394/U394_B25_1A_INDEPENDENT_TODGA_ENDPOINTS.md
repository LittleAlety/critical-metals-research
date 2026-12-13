# U394 B25.1A: independent TODGA source and endpoint screen

Source: https://doi.org/10.3390/s21248316 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC8704705/ ; section 3.1.3 Figure 10 text. Eight reported extraction fractions, not digitized. Single-metal feed 0.005 and 0.030 M; nominal TODGA 0.10 M, petroleum ether, 5 M nitric acid. Mixed-metal separation/back-extraction also reported, but not admitted as local Jacobian data: stage compositions are not matched equilibrium perturbations. Phase ratio not verified in this run; equal volumes used ONLY as conditional screen.

For phi=1, E=extracted fraction, D=E/(1-E), x=L0-n*t*E. Constant ideal K predicts R=(D_high/D_low)/(x_high/x_low)^n=1. Executed JS results:

```csv
element,E_low,E_high,R_n2,R_n3
La,0.9675,0.7013,0.19179171626336927,0.9820421717224856
Ce,0.9709,0.6896,0.15795452025185402,0.7606235441446034
Pr,0.9906,0.6193,0.03172776460578418,0.10986046591342744
Nd,0.9983,0.7251,0.011403953414475847,0.06584634201788575
```

Pr and Nd show large deviations even for n=3; La close to unity. Not a definitive rejection without phase ratio, uncertainty, acid/water activity and source condition verification. Near-unity extraction amplifies D uncertainty. No mixed-metal blind test or rank inference. Next recover methods phase ratio and Fig 10 intermediate points, then independent mixed-feed equilibrium concentrations and matched perturbation design. Do not pool stripping stages.

Reproduction:
```js
const a=[.9675,.9709,.9906,.9983],b=[.7013,.6896,.6193,.7251];
for(let i=0;i<4;i++){let e=a[i],f=b[i],d=(f/(1-f))/(e/(1-e));for(let n of [2,3])console.log(i,n,d/((.1-n*.03*f)/(.1-n*.005*e))**n)}
```
