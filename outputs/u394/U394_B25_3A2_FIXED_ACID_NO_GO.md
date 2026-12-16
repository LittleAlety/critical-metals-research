# U394 B25.3A2: fixed-acid dynamic competition no-go bound

Baseline: U394_B25_1G_3A0_COMMON_INVENTORY.md, blob 3894b23bae505b5243b0465e0fe35c76b6d14313. Qiu 2021 DOI 10.3390/s21248316 endpoints inherited, not independently redigitized.

## Theorem
At fixed acid activity and fixed other intensive conditions, let x be free ligand concentration (or concentration-proportional activity). On aqueous-volume basis let S(x)=phi*(x+sum_k b_k*x^nu_k), b_k>=0, nu_k>=1, phi>0. This includes arbitrary ideal dynamic acid binding with fixed acid activity. S(x)/x is nondecreasing, hence for x_l>=x_h>0, x_l/x_h<=S(x_l)/S(x_h). Acid binding buffers free ligand depletion rather than amplifying its logarithmic response. This does not apply to changing acid activity, nonideal activity, or metal-containing acid complexes whose coefficients vary.

Let D=Z(x)=sum_{n=2,3} K_n*x^n, K_n>=0, not both zero, unchanged between endpoints. Effective stoichiometry nbar=d ln Z/d ln x lies in [2,3]. Since observed e>f at fixed phi, x_l>x_h. Conservation S(x_l)=Lambda-nbar_l*t_l*e and S(x_h)=Lambda-nbar_h*t_h*f, Lambda=phi*L0. Therefore
D_l/D_h <= (x_l/x_h)^3 <= [(Lambda-2*t_l*e)/(Lambda-3*t_h*f)]^3.
Define U=f*(1-e)/(e*(1-f))*[(Lambda-2*t_l*e)/(Lambda-3*t_h*f)]^3. Necessary condition U>=1. This is a deliberately loose bound, not sufficient for feasibility. It applies to all positive coefficients and arbitrary numbers of acid binding states satisfying assumptions. For fixed n replace both 2 and 3 by n and exponent by n. A constant inactive pool is not included; S(0)=0.

## Error certificate
t_l=.005, t_h=.03 M. In the tested rectangle e>f, t_h*f>t_l*e, Lambda>3*t_h*f. U decreases with e, increases with f and decreases with Lambda (differentiate log U). Hence maximum at e-.005, f+.005, Lambda=.09025, corresponding to hypothetical ±0.5 percentage points extraction, ±5% common phi and L0. These are not measured uncertainties. No initial concentration uncertainty included.

| Element | U nominal | U max |
|---|---:|---:|
| La | 1.1583670583 | 2.5847646385 |
| Ce | .8977859554 | 1.9697726692 |
| Pr | .1301705692 | .3191803643 |
| Nd | .0781371695 | .6396162662 |

Pr and Nd violate the necessary condition even under joint stress. La/Ce not excluded by stress bound, not validated. Thus even arbitrary fixed-acid ideal dynamic acid binding plus mixed 2/3 ligand metal states cannot explain all endpoints under assumptions. No Woodhead fit required for this restricted no-go result. Variable acid activity and other coupling remain open.

Executed JS:
```js
const a=[.9675,.9709,.9906,.9983],b=[.7013,.6896,.6193,.7251];
const bound=(e,f,L)=>f*(1-e)/(e*(1-f))*((L-2*.005*e)/(L-3*.03*f))**3;
console.log(a.map((e,i)=>({nominal:bound(e,b[i],.1),stress:bound(e-.005,b[i]+.005,.09025)})));
```
No new experimental data, no independent Woodhead calibration, no CI or main change. Next: variable acid activity mass balance, acid-loading data recovery, independent mixed-metal validation. Overall PARTIALLY_SUPPORTED.
