# U394 B25.3A3b: coupled inventory bound audit
Baseline blob 9fe0ce252bc85f158e058316b097b1b325ae9ee9. No new experimental data. Retain prior assumptions and hypothetical errors. Improve the conservative bound by using the SAME inventory Lambda in both factors rather than independently maximizing them.

Let a=2*t_l*e, b=3*t_h*f, k=3P+Q, C=f*(1-e)/(e*(1-f)). For the tested boxes b>a and Lambda>b, H0>P*Lambda. The previous necessary upper bound is V(Lambda)=C*((Lambda-a)/(Lambda-b))^3*(H0/(H0-P*Lambda))^k. It decreases in e and increases in f, so e=e0-.005, f=f0+.005 maximize it. The log second derivative in Lambda is 3*((Lambda-b)^(-2)-(Lambda-a)^(-2))+k*P^2/(H0-P*Lambda)^2 >0. Hence log V is convex and its maximum on [.09025,.11025] occurs at an endpoint. This is an exact maximum of the bounding expression, NOT of the chemical model. Assumes common phase ratio, H0=5, ideal concentrations, and the prior acid-equivalent constraints.

Executed JS:
```js
for(const [el,e0,f0] of [["Pr",.9906,.6193],["Nd",.9983,.7251]])for(const P of [1,2,3]){
const e=e0-.005,f=f0+.005,Q=3;
const U=L=>f*(1-e)/(e*(1-f))*((L-2*.005*e)/(L-3*.03*f))**3*(5/(5-P*L))**(3*P+Q);
console.log(el,P,U(.09025),U(.11025),Math.max(U(.09025),U(.11025)));
}
```
Results (P, Pr max, Nd max): 1 .356040923806 .713482381051; 2 .444373695941 .890495393807; 3 .622542417561 1.247533686965. All maxima at lower endpoint. No change in binary verdict for Q=3; stronger margins. For P=3 Pr requires additional multiplicative response >=1/.622542417561=1.6063 under this bound. Do not interpret as a measured activity coefficient.

Chemical caveat: acid equivalents and nitrate inventory must be separate. For extraction of neutral Ln(NO3)3 L_n from Ln(NO3)3 feed, three nitrate equivalents do not imply three proton equivalents consumed. A physically specified model must conserve nitrate, protons (or acid equivalents with defined reference), ligand, metal and charge. Acid activity may not equal acid concentration. Next prioritize independent Woodhead data and chemically balanced species definitions, rather than further tightening this single-source bound. No CI, no mixed-metal validation, no new measured uncertainty. PARTIALLY_SUPPORTED.
