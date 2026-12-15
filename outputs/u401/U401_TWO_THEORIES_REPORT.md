# U401 — two candidate theories: finite hydration capacity and competing acid partition
Date 2026-12-15. Executed on existing U396 Baldwin S1/S4 and Woodhead SI2 transcriptions. No new raw measurements, no wet work. Existing Baldwin D quarantine and U400 identity gate unchanged.

## H1: finite equivalent outer hydration sites
Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223, provides evidence for outer-sphere nitrate/water hydrogen bonding. The specific equivalent-site hypothesis below is our restricted candidate, not the source's established mechanism. At fixed water activity (or absorbing its variation into effective affinity), Z_W=(1+K_W a_W)^N, h=N logistic(a+b*(Z-64)/7), b>=0. W_pred=W0*(1-3M/0.25)+M*h. This assumes proportional loss of baseline ligand-associated water as three ligands bind metal, and treats excess water as an effective occupancy. It does not establish actual hydration stoichiometry. Fit directly measured W conditional on measured M; 29 rows, six elements. No use of digitized D. N in {3,6,9,12,24}; deterministic coarse grid and local search, not guaranteed global optimum. Compare constant/linear/Z-ramp plateau; breakpoint and N_auto selected in each training fold. Six LOEO folds, six highest-loading holdouts. Fixed source-informed Gd plateau also compared separately.

| Model | train W RMSE M | LOEO | high-loading |
|---|---:|---:|---:|
| constant | .025515 | .032854 | .046393 |
| linear Z | .011252 | .015098 | .025046 |
| training-selected plateau | .008104 | .023554 | .020611 |
| N=3 | .022954 | .025582 | .039192 |
| N=6 | .009063 | .011428 | .021994 |
| N=9 | .011500 | .015479 | .025405 |
| N=12 | .012238 | .017671 | .026449 |
| N=24 | .012939 | .019917 | .027455 |
| N selected within training | .009063 | .011428 | .021994 |

Source-informed fixed Gd plateau LOEO=.008872, better than finite-site candidate; not blind breakpoint selection. Training-selected plateau is sensitive to W0 and breakpoint selection. N=6 LOEO .010704–.012371 at W0=.047/.045. 24/29 central excess-water proxies >3; 22/29 exceed the conditional N=3 bound even with W lower bound .98W-.0005, M upper bound 1.02M+.0005, W0=.047. Illustrative bounds not statistical confidence intervals, and background model could fail. N=3 equivalent-site model refuted under assumptions; N=6 is a promising descriptive conditional model, not certified six physical sites, not superior to all baselines. No actual water activity perturbation or independent test.

## H2: acid partition versus multi-acid ligand occupancy
Woodhead et al. 2019 DOI 10.1080/07366299.2019.1625201, 58 included Exxsol D80 rows, three series. q=(gamma H)^2 using published gamma expression, c_ij=beta_ij q^i L^j, L_T=L+sum j c_ij. A=sum i c_ij+P q^s. P>=0, s=1 (ion-pair activity product) or .5 (alternative phenomenological dependence). Independent partition term consumes no ligand. Positive parameters and bounded multistart damped least squares in log-space; train-only refits in each fold; no global optimum certificate. Compare leave-series and held acid-concentration blocks (<1.5,1.5–4,>=4 M).

| Model | train ln RMSE | leave series | acid block |
|---|---:|---:|---:|
| bound 1/2 | .180521 | .191368 | .294466 |
| bound 1/2 + Pq | .130400 | .153904 | .195756 |
| bound 1/2 + P sqrt(q) | .161845 | .205397 | .221037 |
| bound 1/2/4 | .107029 | .125416 | .191771 |
| bound 1/2/4 + Pq | .107029 | .125476 | .191771 |
| full five bound species | .092244 | .122290 | .448705 |

Pq reduces leave-series error relative to bound 1/2 by 19.6%, but fails to match 1/2/4 bound architecture. For max two acid per ligand, necessarily A<=2T+Pq; at all central observations P must be >=.00168933 in the chosen units, or .00156046 after subtracting reported estimated errors (not Gaussian SD). Fitted P=.000745447; 6/58 central observations violate the capacity bound with that P. Adding Pq to 1/2/4 gives P close to zero (lnP=-28.51), negligible improvement; profile lnP=-10 delta log SSE=.002072, lnP=-8 delta=.047865. Analytical parameter gradient checked by finite differences, max 4.733e-11. These are conditional model diagnostics; no ligand-free Exxsol D80 rows in fitted table. Cannot conclude free acid is absent or that 4:1 complexes exist. A restricted free-partition model is insufficient for a consistent exact explanation; alternative partition laws, nonideal activities or aggregation remain possible. Kajan 2021 DOI 10.1039/D1RA07534A describes ligand-free acid extraction experiments across diluents; different media and concentration windows, no new quantitative blank recovered. Next seek matched ligand-free acid series and concentration variation to distinguish intercept from bound acid.

## Decisions
H1: retain as conditional candidate; reject strict N=3 within baseline assumptions; N=6 not identified as microscopic capacity. H2: retain multi-acid occupancy/partition competition as a model class; reject claim that simple free Pq + <=2 bound acid fully substitutes for higher-load response. Both theories require independent validation; overall PARTIALLY_SUPPORTED. No cross-source prediction. Next independently recover water activity perturbation, matched solvent blanks, and quantitative spectral/aggregation constraints.

Reproduce: node scripts/u401/u401_two_theories.mjs and node scripts/u401/u401_capacity_followup.mjs. Machine-readable outputs U401_TWO_THEORIES.json and U401_CAPACITY_FOLLOWUP.json. Source blob SHAs in first result. 
