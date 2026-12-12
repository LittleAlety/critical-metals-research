# U394 A10–A15 execution audit — 2026-12-13

## Scope and verdict
A10 PDF retrieval remains BLOCKED. The candidate RSC PDF endpoint https://www.rsc.org/suppdata/d5/ra/d5ra06417a/d5ra06417a1.pdf returned an access error again; the official listing exists but no SI bytes or raw rows were extracted. No PDF checksum or replicate estimates are available. The related Nobley et al. paper DOI 10.1039/d5ra06672g is a candidate for an unmodified acid/ligand series, but is from the same research group and not an independent water validation dataset. DOI 10.1039/d1ra07534a is a diluent/acid study that explicitly did not quantify water uptake; not a matched water dataset.

## Executed parallel track
Read the five existing repository CSVs and joined D to measured organic water by exact element/loading key, requiring exactly one match per row. 20 pairs, 29 water rows, 74 acid rows (58 used in published fit), 3+3 Nobley summary rows. Woodhead fitted HNO3 range 0.677–8.41 M, TODGA range 0.05–0.4 M. Sources have distinct observables and conditions; no raw observations are synthesized or pooled.

Six nested/alternative descriptive models use four element-specific intercepts and shared slopes. Ordinary least squares via QR, with log D as outcome. Metal loading and organic water are scaled in 0.01 M units. The depletion proxy is ln(1-3M/0.25), not measured free ligand. All 20 points used only for descriptive fits; every held-out prediction refits the remaining data. Lowest/highest loading of each element are held out jointly in two separate tests.

| Model | Train log RMSE | LOO log RMSE | Low extreme | High extreme |
|---|---:|---:|---:|---:|
| intercept | .5830 | .7063 | .9155 | .9440 |
| loading | .0959 | .1274 | .1772 | .1552 |
| depletion proxy | .2466 | .3766 | .4509 | .9442 |
| water | .1791 | .2404 | .2569 | .3296 |
| loading + water | .0857 | .1207 | .1467 | .1269 |
| depletion proxy + water | .1153 | .1570 | .1823 | .3364 |

Water coefficient conditional on linear loading: -0.02908 per 0.01 M, conditional iid residual-based 95% t interval [-0.06217,0.00400]; variance inflation 8.45. Conditional on the depletion proxy: -0.08535, interval [-0.11122,-0.05947]. These are model-dependent descriptive profiles, not physical parameter uncertainty. A digitization-only error assumption produces narrower intervals but omits model discrepancy, predictor errors and systematic uncertainty. The conditional acid coefficient profile is exactly flat because acid is fixed and its contribution is absorbed into the element intercepts.

## Gate-by-gate
- A10: BLOCKED; SI file access not recovered.
- A11: PARTIAL; existing five-source-table coverage and descriptive likelihood blocks scoped, numerical Baldwin fits complete; raw Nobley SI and shared physical parameter map absent.
- A12: PARTIAL; QR conditional rank and profile curvature computed; no joint mechanistic Fisher matrix without parameter/observable mapping.
- A13: PARTIAL; source-internal loading/water model comparison executed; independent acid-water-metal effects not identified.
- A14: PARTIAL; exact quadratic SSE profiles for conditional water coefficient and analytic flat acid profile; no mechanistic confidence intervals.
- A15: PARTIAL; leave-one-point and joint extreme-loading holdouts executed, **not** leave-source blind validation. No comparable independent matched dataset located.

## Reproducibility
scripts/u394/u394_a11_a15_source_block_audit.mjs
outputs/u394/U394_A11_A15_SOURCE_BLOCK_AUDIT.json

The source block fits do not identify a thermodynamic shared water parameter: adding likelihoods of disjoint observables cannot replace a justified transfer map. Both equilibrium loading and measured organic water are endogenous. Keep unified theory PARTIALLY_SUPPORTED; no causal or cross-source claim.
