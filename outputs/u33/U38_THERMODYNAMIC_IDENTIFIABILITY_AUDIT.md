# U3.8 — Thermodynamic Identifiability & Experimental Design Audit

**Status:** analytical audit; no new experimental data fitted
**Purpose:** complement U3.7 literature-matrix recovery by asking what the existing observable, distribution ratio, can actually identify.

## 1. Why this is a separate direction

U3.7 asks whether independent literature matrices reproduce metal–ligand response patterns. U3.8 asks whether those patterns uniquely identify the proposed thermodynamic mechanisms.

The current U3.6 material is a 14-metal, two-ligand contrast at one stated acidity condition. It supports a metal-dependent ligand contrast, but a single-condition distribution ratio cannot by itself separate intrinsic complex formation, ligand stoichiometry, proton dependence, aqueous speciation, activity coefficients, and organic-phase aggregation.

## 2. Observable versus latent thermodynamic quantities

The measured distribution ratio is operationally:

\[D_M=C_{M,org}^{tot}/C_{M,aq}^{tot}\]

Each total concentration can be a sum over multiple species. Schematically:

\[C_{M,org}^{tot}=\sum_j \nu_j[M L_{n_j}H_{m_j}]_{org}\]

\[C_{M,aq}^{tot}=\sum_i \nu_i[M(OH)_r(NO_3)_s]_{aq}\]

Thus, even a precisely measured D is not identical to a single formation constant. Its mapping to microscopic equilibrium constants depends on mass balance, free ligand activity, acidity, counterion activity, aqueous side reactions, and organic-phase species.

For one dominant extraction species, a schematic relation is:

\[D\propto K_{ex}a_L^p a_{H^+}^q a_{NO_3^-}^s\]

The signs and exponents depend on the balanced extraction reaction. They must be derived for the actual proposed species, not borrowed across systems.

At one condition, the intercept and unknown stoichiometric contributions are confounded. Multiple conditions help only when varied quantities are independently controlled and observables respond distinctly.

## 3. Structural-identifiability demonstration

The companion script u38_identifiability_design_audit.cjs calculates ranks of synthetic design matrices for: one condition; a ligand-concentration sweep; independent ligand and acidity sweeps; and ligand, acidity, and an additional independently varied activity proxy.

It uses the illustrative model:

\[y=\log K_{ex}+p_Lx_L+q_Hx_H+r_Ax_A\]

This is synthetic. It does not estimate chemical parameters and is not experimental evidence. It demonstrates that the number and independence of perturbations constrain how many parameter combinations can be estimated.

## 4. Consequences for the unified response theory

The empirical representation

\[G^{app}_{M,L,c}=g(M,c)+h(L,c)+J(M,L,c)\]

is useful predictively, but its terms are not automatically individually identifiable thermodynamic contributions.

1. A fitted metal–ligand interaction may absorb changes in extracted-complex stoichiometry.
2. A ligand effect may absorb changes in free ligand activity or aggregation.
3. An apparent acidity effect may combine proton-coupled extraction and aqueous hydrolysis/speciation.
4. A metal-specific residual may reflect activity-coefficient or aqueous-complexation differences, not necessarily donor geometry.
5. Distribution-ratio data alone generally cannot assign a unique microscopic species model.

Retain the superscript app until independent observables constrain microscopic interpretation.

## 5. Proposed minimum experimental design

| Axis | Minimum useful levels | Purpose |
|---|---:|---|
| Analytical ligand concentration | 4 | Distinguish concentration dependence and candidate ligand stoichiometry |
| Acidity | 4 | Test proton coupling and aqueous side reactions |
| Nitrate activity / ionic strength | 3 | Separate nitrate participation from nominal acid concentration |
| Metal concentration | 3 | Test loading, saturation, and aggregation |
| Temperature | 2–3 | Estimate conditional temperature dependence |
| Independent speciation observable | at least 1 | Constrain extracted or aqueous species |

This is a design target, not a requirement for a full Cartesian experiment. Use staged D-optimal or Bayesian design after specifying candidate equilibrium networks. Include replicate anchor conditions and analytical uncertainty/detection limits.

Potential orthogonal observables include slope analysis across ligand/acidity ranges, UV–vis/FTIR when diagnostic, ESI-MS as supporting rather than sole solution-speciation evidence, NMR where feasible, and independent aqueous-phase speciation or metal-loading measurements.

## 6. Required modelling protocol

1. Write balanced candidate extraction reactions, including charge and proton/nitrate bookkeeping.
2. Enumerate plausible aqueous and organic species.
3. Enforce metal, ligand, proton, and counterion mass balances.
4. Define activity models and state ideality assumptions.
5. Simulate observables from the full equilibrium model.
6. Compute sensitivity/Jacobian rank and parameter-profile likelihoods.
7. Identify parameter pairs with near-collinear sensitivities.
8. Test recovery on synthetic data with known parameters.
9. Fit experimental data only after these checks, retaining source uncertainty and censoring.
10. Compare alternative species networks using predictive checks, not fit quality alone.

## 7. Decision rules

- IDENTIFIABLE: recoverable with bounded uncertainty under the specified design and model.
- CONDITIONALLY_IDENTIFIABLE: recoverable only under explicit assumptions.
- NON_IDENTIFIABLE: multiple parameter combinations produce observationally equivalent predictions.
- NOT_TESTED: required observables or perturbations are absent.

Do not label a parameter identifiable merely because an optimizer returns a finite estimate.

## 8. Immediate conclusion for current PLAN U3

Current DGA distribution-ratio evidence can support conditional empirical response comparisons and double differences when conditions are matched. It does not by itself uniquely decompose response into intrinsic complexation free energy, hydration penalty, proton coupling, nitrate participation, and organic-phase aggregation.

Preserve two layers: (1) a predictive layer for observable conditional response, such as G_app(M,L,c) or logD; (2) a mechanistic layer using explicit equilibrium/speciation models, promoted only when independently identifiable.

**Current verdict:** MECHANISTIC_DECOMPOSITION_NOT_IDENTIFIABLE_FROM_SINGLE_CONDITION_D_ONLY.

This is a limitation statement, not a negative result about the existence of metal–ligand interactions.

## 9. Reproducibility

- Script: outputs/u33/u38_identifiability_design_audit.cjs
- Output is deterministic and synthetic.
- No external raw data are copied.
- No quantum-chemical or HPC calculation is required.
- Full repository tests have not been run.