# U394 B25.1G / B25.3A0: common inactive ligand inventory falsification

Input: U394_B25_1BD_EXTRACTION_ERROR.md blob 44e2fbf16935378567d4ade9cccc9d2947a04901; Qiu 2021 DOI 10.3390/s21248316. No new experimental data. This tests a constant common unavailable ligand inventory, not a dynamic acid equilibrium.

For fixed n, common phase ratio phi and constant inactive ligand concentration B, define Lambda=phi*(L0-B). For low/high feed t_l=.005, t_h=.03 M and extraction fractions e,f, R= f(1-e)/(e(1-f))*((Lambda-n*t_l*e)/(Lambda-n*t_h*f))^n. For physical positive free ligand and t_h*f>t_l*e, R decreases strictly with Lambda, decreases with e and increases with f. Hence the unique compatible inventory is Lambda*=n*(t_h*f+(t_h*f-t_l*e)/(q-1)), q=[e(1-f)/(f(1-e))]^(1/n). For e>f, its extrema on the extraction-error rectangle are opposite corners by implicit differentiation. e=1 is a limit, not a finite D observation.

At hypothetical ±0.5 percentage points, inventory intervals (M, aqueous-volume basis):
| element | n=2 | n=3 |
|---|---|---|
| La | .052727–.056826 | .094951–.104450 |
| Ce | .050511–.054336 | .090046–.098954 |
| Pr | .039322–.042553 | .064854–.073062 |
| Nd | .043206–.049096 | .064810–.083865 |

Neither fixed n=2 nor n=3 has a common intersection even allowing arbitrary common inactive inventory. Even choosing n=2 or 3 separately for each metal cannot reconcile La and Pr: their unions are disjoint. For n=3 the gap between La lower and Pr upper is .021889 M. At phi=1 and L0=.1 M, Pr requires B>=.026938 M while La permits B<=.005049 M (nonnegative B). A common constant acid-bound ligand pool cannot alone explain both. This does NOT exclude dynamic acid competition, element-specific activity, mixed states, different phase ratios between runs, or other mechanisms. Minimum common extraction error for n=3 with unrestricted common positive inventory is 1.859629 pp, intersection first occurs at .082588 M. No measured uncertainty available.

Executed JS (reproducible):
```js
const a=[.9675,.9709,.9906,.9983],b=[.7013,.6896,.6193,.7251];
const inv=(e,f,n)=>{let q=Math.exp((Math.log(e/(1-e))-Math.log(f/(1-f)))/n);return n*(.03*f+(.03*f-.005*e)/(q-1))};
const bounds=(i,h,n)=>[inv(Math.min(a[i]+h,1-1e-15),b[i]-h,n),inv(a[i]-h,b[i]+h,n)];
for(let n of [2,3])console.log(n,a.map((_,i)=>bounds(i,.005,n)));
let l=0,r=.05;for(let j=0;j<60;j++){let h=(l+r)/2,bs=a.map((_,i)=>bounds(i,h,3));if(Math.max(...bs.map(x=>x[0]))<=Math.min(...bs.map(x=>x[1])))r=h;else l=h}console.log(r*100,a.map((_,i)=>bounds(i,r,3)));
```

Next: recover Woodhead acid loading table and constrain a dynamic acid-ligand mass balance independently. Default-branch code search for Woodhead returned no results; no claim of Woodhead data analysis. No CI run, no main modification. Overall PARTIALLY_SUPPORTED.
