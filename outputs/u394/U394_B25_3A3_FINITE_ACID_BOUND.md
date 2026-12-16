# U394 B25.3A3: finite acid inventory no-go extension

Baseline blob 055de48e86885f80c8ae180cc416a50ee803ef56. Qiu endpoints inherited, not redigitized. Conditional theorem, not an experimental acid calibration.

Assume ideal concentrations, common phase ratio, aqueous acid-equivalent inventory H0=5 M, no other acid sinks, and all organic acid-bearing species (including metal complexes) consume at most P acid equivalents per ligand. Acid equivalents must be consistently defined; nitrate from metal salts is not automatically acid. Let metal binding polynomial D=sum K_np x^n h^p, n in {2,3}, 0<=p<=Q and p<=P*n. Acid-only species have nu>=1 and 0<=p<=P*nu. All coefficients nonnegative and fixed. Then h in [H0-P*Lambda,H0], with Lambda=phi L0. This is a restricted ideal acid balance, not a model of real concentrated nitric acid activity.

Let r=H0/(H0-P*Lambda_max). For S(x,h)=phi*(x+sum b_np*x^nu*h^p), h_l/h_h and its reciprocal <=r. Thus S(x_l/r^P,h_h)<=S(x_l,h_l) (termwise, including free ligand). If x_l/r^P>=x_h, monotonic S(x,h_h)/x gives x_l/x_h<=r^P*S_l/S_h. Otherwise x_l/x_h<r^P. Consequently x_l/x_h<=r^P*max(1,S_l/S_h). With B=(Lambda-2*t_l*e)/(Lambda-3*t_h*f)>1 on tested domain, S_l/S_h<=B. Termwise D_l/D_h<=r^(3P+Q)*B^3, regardless of ordering of x_l,x_h. Therefore U*r^(3P+Q)>=1 is necessary, where U is the prior fixed-acid bound. Using separate worst-case Lambda endpoints is conservative, not an exact maximum.

Executed JS:
```js
const a=[.9675,.9709,.9906,.9983],b=[.7013,.6896,.6193,.7251];
const U=(e,f,L)=>f*(1-e)/(e*(1-f))*((L-2*.005*e)/(L-3*.03*f))**3;
for(const Qmode of [0,1]) for(const P of [1,2,3,4,5]){
 const Q=Qmode?3:3*P,r=5/(5-P*.11025),factor=r**(3*P+Q);
 console.log({P,Q,r,factor,Pr:U(a[2]-.005,b[2]+.005,.09025)*factor,Nd:U(a[3]-.005,b[3]+.005,.09025)*factor});
}
```
Q=3P results: P=1 Pr .364868 Nd .731172; P=2 Pr .548386 Nd 1.098930; P=3 Pr 1.094077 Nd 2.192458. Values below one exclude only the specified class. Q=3 sensitivity results:
[
  {
    "P": 1,
    "Q": 3,
    "r": 1.022547164987985,
    "factor": 1.143141769570899,
    "Pr": 0.36486840642137935,
    "Nd": 0.731172070335727
  },
  {
    "P": 2,
    "Q": 3,
    "r": 1.046134532900931,
    "factor": 1.5006791393524554,
    "Pr": 0.4789873143476084,
    "Nd": 0.9598587878053377
  },
  {
    "P": 3,
    "Q": 3,
    "r": 1.0708357873320127,
    "factor": 2.27339302158157,
    "Pr": 0.7256224127522847,
    "Nd": 1.4540991559608096
  },
  {
    "P": 4,
    "Q": 3,
    "r": 1.0967317394165386,
    "factor": 3.994902478540994,
    "Pr": 1.2750944283150598,
    "Nd": 2.5552046069671537
  },
  {
    "P": 5,
    "Q": 3,
    "r": 1.1239112110143297,
    "factor": 8.18796655089274,
    "Pr": 2.6134381463265237,
    "Nd": 5.237156592662339
  }
]

No new measured uncertainties; inherited +/-0.5 pp extraction, +/-5% L0 and common phi. H0 fixed, initial metal concentrations fixed. P and Q are hypothetical bounds, not measured stoichiometries. No Woodhead fit, no actual mixed-metal blind test, no CI. Next recover independent acid inventory and activity data; do not equate nitrate stoichiometry with acid uptake. Overall PARTIALLY_SUPPORTED.
