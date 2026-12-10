# U388-B2-I/J/K: shared-pool inversion, feedback gauge and synthetic uncertainty

Status: analytic propositions under stated assumptions; synthetic numerical checks only. No experimental fit. All concentrations are M, phase ratio phi = organic/aqueous, initial aqueous metal concentrations C_i, fixed temperature and medium, concentration-form coefficients k_in in M^-n. Metals are modeled as independent mononuclear species sharing one scalar free ligand pool; no mixed-metal complexes or changing activities.

## I. Multi-metal uniqueness and exact inverse

D_i(x)=sum_n k_in x^n, N_i=sum n k_in x^n, M_i=sum n^2 k_in x^n, B_i=N_i/(1+phi D_i), B=sum_i C_i B_i. Mass balance is x+A+B=L. For fixed A=f L, a=1-f>0, F_x=1+sum_i C_i [M_i(1+phi D_i)-phi N_i^2]/[x(1+phi D_i)^2]>0 (Cauchy-Schwarz), hence a unique positive root for L>0. At least one positive load gives x<a L.

Tracer-limit effective coefficients beta_in=k_in a^n are identifiable from exact curves for known distinct exponents. Let P_i(u)=sum beta_in u^n. All measured D_i at a common equilibrium must give the same u_i=P_i^{-1}(D_i)=x/a. With u common, B=sum C_i u P_i'(u)/(1+phi D_i). Then a=B/(L-u), k_in=beta_in/a^n. This is global identifiability conditional on exact tracer curves, fixed common acid fraction, known C_i and phi and positive total loading. It is an overidentification check when several ratios are measured. Disagreement among inferred u_i is evidence against the exact shared-pool/constant-coefficient model or data consistency; agreement does not prove that model uniquely. Under noise do not use an arbitrary tolerance without calibration.

## J1. Rank-one competition theorem

At fixed L, phi, A and k, differentiate F=0 with respect to C_j:
dx/dC_j=-B_j/F_x.
d ln D_i/dC_j=-(N_i/D_i)/(x F_x) * B_j.
Thus the log-response Jacobian in metal-loading directions is an outer product and has rank one when all factors are nonzero. All 2x2 minors vanish; all derivatives are negative for positive coefficients. This rank is a necessary consequence of scalar mediation, not sufficient proof of species stoichiometry or absence of other processes. Even with differentiable loading-dependent A, or a nonlinear common scalar mediator, rank remains at most one if all D_i depend on load only through x. With extra direct dependence, rank can increase; noise/condition drift can also yield nonzero empirical minors. This does not assert that a ligand-by-metal distribution matrix has rank one.

## J2. Exact counterexample to unconditional gauge breaking

Let A=f0 L+gamma B, a0=1-f0, gamma>=0 (phenomenological coupling of acid-bound ligand to metal-bound ligand; not asserted as real acid speciation). Then x+(1+gamma)B=a0 L. Let u=x/a0 and beta_in=k_in a0^n. Divide balance by 1+gamma: [a0/(1+gamma)](L-u)=B. Therefore *every* tracer and finite-load distribution ratio, including multimetal mixtures, is invariant under replacing the model by constant acid fraction a_eff=a0/(1+gamma), k_eff=beta/a_eff^n. For gamma=.25, f0=.2, f_eff=.36, k_eff/k=(1.25)^n. There is no amount of additional D-only data that distinguishes these models at fixed assumptions. The previous B2-H identifiability theorem is not contradicted: its fixed-A assumption is essential.

An independent absolute acid-bound ligand observation A (or direct free x) at a common equilibrium breaks this ambiguity in the stated model: a0=(L-A-B)/u, provided u>0 and positive physically admissible a0. If B>0, gamma=(A-f0 L)/B. Acid concentration alone is not necessarily acid-bound ligand concentration; require binding stoichiometry, volume basis, and matched conditions. For a general load-dependent A, a single acid measurement cannot establish its full response function.

## Numerical tests

Run node scripts/u388/u388_b2_multimetal.mjs. Exact authored benchmark function executed in JS runtime and remote content equality verified (blob 91a466db6e641f84e6444ecdc0a76a8ea5f7fcba). Three distinct coefficient vectors: (2000,20000,100000), (4000,7000,40000), (800,30000,200000); 4 a values, 4 L values, 3 phase ratios, 4 three-metal loading vectors. All 192 combinations passed each gate:
- max |a_recovered-a| 6.772360450213455e-15
- max common-u spread 1.1102230246251565e-16 M
- max |log(D_feedback/D_equivalent)| 1.7763568394002489e-15
- max normalized analytic-vs-central-difference Jacobian discrepancy 6.261033478011002e-10 (denominator max(1,abs(analytic)))
- max normalized finite-difference minor discrepancy 6.464064613554e-10 (denominator max(1,abs(product1),abs(product2)))
- max fixed-acid mass residual 1.1102230246251565e-16 M
- one deliberately perturbed metal ratio by exp(.02) gave u spread .0007423186871252374 M; illustrative only, not detection threshold.

## K. Synthetic uncertainty propagation

Run node scripts/u388/u388_b2_noisy_multimetal.mjs; exact function executed and remote content checked (blob 4ef7b7950dc2816bd180f5be4e20d91a048aaa76). Fixed L=.1 M, phi=1, a=.8; equal C per each of 3 metals; SD[ln D]=.02 independent; tracer calibration perturbation either zero or independent log-scale SD .02 per metal common to that metal's beta coefficients. This is a limited calibration-error scenario, not covariance from an actual estimated polynomial. Pool individual inverse u by unweighted mean, then B using the pooled u and perturbed beta. Reject any observation above/equal its tracer limit or pooled a outside (0,1]. This is not joint maximum likelihood. Quantiles are conditional on physical estimates and exclude failures; report full denominator.

| C per metal mM | tracer log SD | domain fails | nonphysical pooled | physical / 1000 | conditional median f | conditional 2.5–97.5% |
|---:|---:|---:|---:|---:|---:|---|
|0.2|0|25|158|817|.252994|.019576–.458520|
|0.2|.02|126|176|698|.301944|.029855–.532509|
|1|0|0|0|1000|.200352|.129279–.265023|
|1|.02|0|0|1000|.201795|.087983–.285277|
|5|0|0|0|1000|.200116|.186431–.214463|
|5|.02|0|0|1000|.199979|.179973–.217498|
|20|0|0|0|1000|.199910|.187102–.212376|
|20|.02|0|0|1000|.199601|.186148–.213700|

8000 trials total; failure filtering can introduce selection bias (especially low-load). High-load cases purely synthetic, no experimental feasibility demonstrated. Do not infer universal loading recommendation or calibrated interval. Need joint errors-in-variables fit using actual tracer uncertainty and held-out conditions.

## B3 source recovery gate

D5RA06672G: article data availability statement indexed at https://pmc.ncbi.nlm.nih.gov/articles/PMC12624388/ identifies SAFE (https://safe.lanl.gov/) as archive of equilibrium distribution ratios. SAFE Nd browsing redirected to login; official user documentation https://www.safe.lanl.gov/doc describes authenticated CSV download. No account created, no credentials used, no data downloaded. D5RA06417A landing-page search indexes a supplementary PDF (273K) at https://pubs.rsc.org/en/content/articlelanding/2025/ra/d5ra06417a ; direct landing and candidate supplementary endpoint inaccessible via current web tool. No primary numeric coordinates recovered. B3 remains BLOCKED_DATA, not a completed real-data fit.

## Scope and next gates

B2-I/J are proven conditional on their mathematical assumptions and computationally checked. B2-K is exploratory synthetic screening. No independent external reviewer or complete Python suite was run this increment. No HPC or main changes. Next: refine finite-load profile intervals, fit tracer and load measurements jointly with uncertainties, test independent acid-bound observations and scalar-pool residuals in real rare-earth data once recovered. Avoid claims of general validity from these counterexamples or synthetic checks.
