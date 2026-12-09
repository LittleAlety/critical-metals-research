# PLAN U3.8 — Speciation-Resolved Thermodynamic Closure of DGA Lanthanide Extraction

**Workstream:** independent of U3.7 literature-matrix reconstruction  
**Repository:** LittleAlety/critical-metals-research  
**Status:** hypothesis-driven theory development; no new experimental data claimed  
**Date:** 2026-12-09

## 1. Scientific question

Why can the same nominal DGA extractant exhibit different apparent ligand reaction orders, extracted-complex stoichiometries, and metal selectivity across the lanthanide series?

U3.8 will test whether these observations can be explained by a single thermodynamic framework containing multiple coexisting extracted species, free-ligand activity, nitrate activity, acid adducts, and organic-phase nonideality.

The goal is not to assume a discrete coordination-number transition at Gd. The goal is to determine what the existing evidence can and cannot identify, and to derive falsifiable predictions.

## 2. Literature anchors and evidence boundaries

### 2.1 Neutral DGA solvation extraction

The established neutral-ligand description for TODGA-type systems is commonly written:

`M^{3+}_{aq}+3NO_3^-{}_{aq}+nL_{org} \rightleftharpoons [M(NO_3)_3\cdot nL]_{org}`

with a conditional extraction relation of the form:

`D_M \propto K_n a_{NO_3^-}^{3}a_{L,f}^{n}`

under a fixed speciation and activity-coefficient convention.

A published DGA study reports 1:2 complexes for La, Ce and Pr and 1:3 complexes for the other lanthanides for one isomeric DGA system, based on ligand-concentration slope analysis. It also discusses activity coefficients and uses temperature-dependent extraction constants for thermodynamic parameters. See Liu et al. (2022), DOI 10.1039/D1RA07020G:
- https://doi.org/10.1039/D1RA07020G
- https://pmc.ncbi.nlm.nih.gov/articles/PMC8978646/

This is a source-specific result, not a universal stoichiometry rule.

### 2.2 Different DGA architectures can change stoichiometry

A tripodal DGA-family study describes 1:2 extracted complexes for its preorganized ligands, contrasting them with the commonly reported 1:3 TODGA complexes. The authors attribute this to ligand architecture and the number/arrangement of available DGA arms. This is evidence that ligand architecture can alter the extracted species; it is not direct proof of a universal lanthanide-dependent switch.
- https://ris.utwente.nl/ws/files/169836628/acs.inorgchem.9b00985.pdf

### 2.3 Acidic diglycolamic-acid extractants are a different mechanism class

Diglycolamic acids are acidic extractants and may operate by cation exchange rather than the neutral DGA nitrate-solvation mechanism. Published work writes a proton-coupled extraction relation and notes that additional neutral ligand molecules may reside in a second coordination sphere. These systems must not be pooled with neutral DGA systems as if they shared one reaction equation.
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6906934/

### 2.4 Kinetics must be separated from equilibrium

A 2025 study of Nd(III) extraction by TODGA reports rate laws involving interfacial adsorption/desorption and fast association/dissociation equilibria among TODGA, nitrate and nitric-acid adducts. This motivates a separate kinetic layer; an apparent time-dependent distribution ratio must not be treated as an equilibrium constant without evidence of equilibration.
- https://pubs.rsc.org/en/content/articlehtml/2025/ra/d5ra06672g

### 2.5 Acid loading and organic-phase composition

A 2025 DGA speciation study reports that the organic phase was not pre-equilibrated with acid and that equilibrium acid concentrations were titrated. This is an important protocol distinction: nominal initial acid concentration is not necessarily the equilibrium acid activity experienced by the extractant.
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11956679/

## 3. Central model: coexisting extracted species

Do not force every metal to have one integer ligand stoichiometry. Start with a mixture of candidate extracted species:

`M^{3+}+3NO_3^-+2L \rightleftharpoons ML_2(NO_3)_3`
`M^{3+}+3NO_3^-+3L \rightleftharpoons ML_3(NO_3)_3`

For a deliberately simplified conditional model at fixed nitrate activity and organic medium:

`D_M = K_{2,M}a_{NO_3^-}^{3}a_{L,f}^{2}+K_{3,M}a_{NO_3^-}^{3}a_{L,f}^{3}`

This is a model hypothesis, not a claim that these are the only species.

The effective ligand order is:

`n_{eff,M}=\partial\ln D_M/\partial\ln a_{L,f}`

For the two-species model:

`n_{eff,M}= (2D_{2,M}+3D_{3,M})/(D_{2,M}+D_{3,M})`

where `D_{n,M}` denotes the contribution of the n-ligand species.

Therefore `2 \le n_{eff,M}\le 3` in this restricted model. A measured non-integer slope need not imply a fractional molecular stoichiometry; it can arise from coexisting integer-stoichiometry species, changing free-ligand activity, or nonideality.

A key prediction is that `n_eff` can vary with free ligand concentration even at fixed metal and acid conditions if the two species coexist.

## 4. Free ligand is not necessarily total ligand

The measured analytical concentration of extractant is not automatically the thermodynamic activity of free ligand.

Introduce the minimum competing equilibria:

`L_{org}+HNO_3{}_{aq}\rightleftharpoons L\cdot HNO_3{}_{org}`
`L_{org}+H_2O\rightleftharpoons L\cdot H_2O{}_{org}`

and, only if supported by evidence, aggregation:

`2L_{org}\rightleftharpoons L_2{}_{org}`

The free-ligand balance is then schematically:

`L_T=L_f+L_{acid}+L_{water}+\sum_n n[ML_n(NO_3)_3]+2[L_2]+... `

The terms must be expanded only when the corresponding species are supported or when sensitivity analysis explicitly labels them hypothetical.

Consequences:
- A slope against total ligand can differ from a slope against free ligand.
- Acid loading can alter the free-ligand pool.
- Water co-extraction can alter organic-phase activity and coordination environment.
- Metal loading can consume free ligand and change apparent reaction order.
- An apparent change from slope near 2 to slope near 3 may be a speciation crossover, not necessarily a sharp structural phase boundary.

## 5. Activity-aware extraction constant

For each identified species n, distinguish thermodynamic and conditional constants.

A thermodynamic form must use activities and a declared standard state:

`K_{n,M}=a_{ML_n(NO_3)_3,org}/(a_{M^{3+},aq}a_{NO_3^-,aq}^{3}a_{L,org}^{n})`

The experimentally fitted conditional constant absorbs activity coefficients, aqueous nitrate/metal speciation, organic-phase nonideality and any concentration-based approximations.

Never compare conditional `K` values from different ionic strengths, diluents or acid compositions as if they were intrinsic thermodynamic constants.

For concentrated nitric acid systems, do not assume `a_{NO_3^-}=[NO_3^-]`. An activity model (e.g. a validated Pitzer/SIT treatment for the exact mixed electrolyte range) is required before interpreting nitrate reaction orders quantitatively.

## 6. Thermodynamic closure and cycle consistency

Define a consistent extraction free energy for one specified reaction and standard state:

`\Delta G_{ex,n,M}^\circ=-RT\ln K_{n,M}^\circ`

For a metal-pair selectivity under the same species definition and conditions:

`\Delta\Delta G_{M/N,n}^\circ=-RT\ln(K_{n,M}^\circ/K_{n,N}^\circ)`

For ligand substitution at fixed metal pair, use the four-corner cycle only when the compared reactions have the same stoichiometric definition and standard states.

If M forms predominantly ML2 while N forms predominantly ML3, their raw conditional extraction constants do not share the same ligand standard-state power. Do not subtract them naively. Instead compare total distribution ratios at matched activities, or construct a balanced reaction cycle that explicitly includes the extra free ligand.

This is a central U3.8 audit rule.

## 7. Three competing explanations for apparent 1:2 / 1:3 changes

| Hypothesis | Mechanism | Discriminating prediction |
|---|---|---|
| H1: genuine species crossover | ML2 and ML3 coexist; their relative populations vary with M, free L and nitrate activity | Curvature in logD vs log aL; effective slope varies systematically with free L; spectroscopy detects both species |
| H2: free-ligand/activity artefact | acid adducts, water loading, aggregation or activity coefficients distort the analytical concentration slope | slope changes when using equilibrium free ligand/activity; dependence on acid/diluent/loading |
| H3: genuine architecture-dependent coordination | preorganization, donor geometry or steric accessibility changes the stable species | matched structural series show corresponding coordination-number/stoichiometry evidence independent of simple concentration effects |

These explanations can coexist. The project must not choose among them from one slope plot.

## 8. U3.8 work packages

### U381 — Reaction-equation and dimensional audit (P0)
- Audit every extraction equation used in the current repository.
- Check atom, charge and phase balance.
- Check whether nitrate exponent and ligand stoichiometry are consistent.
- Separate neutral DGA from acidic diglycolamic acid systems.
- Record every standard-state convention.
- Flag ambiguous or inconsistent equations rather than silently correcting source papers.

**Deliverable:** `U381_REACTION_EQUATION_AUDIT.md`.

### U382 — Literature stoichiometry evidence ledger (P0)
For every candidate paper, extract:
- ligand identity/class;
- metal identity;
- acid and nitrate conditions;
- ligand concentration range;
- slope and fit uncertainty;
- whether slope uses total or free ligand;
- evidence type (slope, EXAFS, X-ray, ESI-MS, IR, UV-vis, DFT);
- reported species formula;
- whether species assignment is direct or inferred.

**Deliverable:** `U382_STOICHIOMETRY_EVIDENCE.csv` and source notes.

### U383 — Mixed-species identifiability analysis (P1)
Implement the two-species conditional model:

`D=K_2a_L^2+K_3a_L^3`

At fixed nitrate activity, derive:
- effective slope;
- crossover activity `a_L^*=K_2/K_3`;
- curvature in logD vs log aL;
- sensitivity to measurement noise and restricted concentration windows.

Use synthetic data only for method validation and label it clearly. Do not present synthetic results as experimental evidence.

**Deliverable:** reproducible script and unit tests.

### U384 — Free-ligand and acid-loading sensitivity (P1)
Build nested models:
- Model A: total ligand equals free ligand (baseline assumption).
- Model B: one acid-adduct equilibrium.
- Model C: acid adduct plus water adduct.
- Model D: add aggregation only if source evidence supports it.

Compare parameter identifiability. If parameters cannot be separately identified from available observables, report the confounding explicitly.

**Deliverable:** identifiability map and required-measurement table.

### U385 — Kinetic/equilibrium separation (P1)
Define an equilibrium acceptance protocol:
- time-course plateau evidence;
- forward/reverse equilibration where available;
- phase separation reproducibility;
- mass-balance closure;
- no unexplained time dependence in D.

Keep kinetic rate constants separate from equilibrium extraction constants.

**Deliverable:** kinetic-vs-equilibrium evidence audit.

### U386 — Thermodynamic cycle closure (P1)
- Choose one exact balanced extraction reaction per species.
- Fix standard states.
- Convert K to ΔG only when units and activity conventions permit.
- Check cycle closure for ligand and metal substitutions.
- Keep species stoichiometries explicit.
- Quantify uncertainty propagation.

**Deliverable:** cycle equations, code and closure residuals.

### U387 — Unified model integration (P2)
Only after U381–U386:
- connect the species-resolved thermodynamic model to the metal-ligand interaction term J(M,L,c);
- test whether local response hotspots coincide with changes in species populations;
- compare rank-1/2/3 response models only on compatible conditions;
- do not identify PCA modes as species without direct evidence.

**Deliverable:** U3.8 integration report.

## 9. Falsifiable acceptance criteria

The mixed-species explanation gains support only if:
1. a two-species model improves prediction over a single-species model on held-out concentration points;
2. the fitted crossover is inside the measured free-ligand range;
3. inferred parameters are identifiable under realistic uncertainty;
4. independent spectroscopy or stoichiometric evidence is compatible;
5. the result survives changes in concentration window and activity treatment.

The free-ligand artefact explanation gains support only if measured equilibrium acid/water loading or validated activity corrections materially change the inferred order.

The architecture explanation gains support only if matched ligand structures have independent coordination evidence consistent with different species or coordination geometry.

Otherwise mark the relevant hypothesis `UNRESOLVED`.

## 10. Repository and reproducibility rules

Create:
- `outputs/u38/U381_REACTION_EQUATION_AUDIT.md`
- `outputs/u38/U382_STOICHIOMETRY_EVIDENCE.csv`
- `outputs/u38/U383_MIXED_SPECIES_MODEL.md`
- `outputs/u38/u383_mixed_species_model.py`
- `outputs/u38/tests/`
- `outputs/u38/U384_IDENTIFIABILITY.md`
- ``outputs/u38/`U385_KINETIC_EQUILIBRIUM_AUDIT.md```
- ``outputs/u38/`U386_THERMODYNAMIC_CYCLE.md```
- ``outputs/u38/`U38_FINAL_VERDICT.md```

Every script must contain the seven-field CALIBER_CARD.
Every derived dataset must record input hashes, DOI, source locator, units, denominator and exclusions.
Never copy copyrighted full papers or SI into the public repository.
Never report a script/test as run unless it was actually run.
Do not overwrite frozen data or merge into main without review.

## 11. Immediate first actions

1. Inspect current main and active research branches; do not assume prior chat commits are on main.
2. Create a separate branch `research/u38-speciation-thermodynamics-20261209`.
3. Read the existing U3.5/U3.6 outputs and record which data are usable for U3.8.
4. Complete U381 using the literature anchors above.
5. Build U382 source ledger; include neutral DGA, tripodal DGA, acidic diglycolamic acid and kinetic studies as separate mechanism classes.
6. Implement and test U383 on clearly labelled synthetic data only.
7. Stop before claiming experimental validation if no compatible concentration-series data are available.

## 12. Final questions

At completion, answer:
1. Is the apparent 1:2-to-1:3 change a genuine species crossover, an apparent slope effect, or unresolved?
2. Does free-ligand activity materially alter inferred stoichiometry?
3. Are reported equilibrium constants thermodynamically comparable across sources?
4. Can the extraction free-energy cycles be closed without mixing standard states?
5. What additional observable is minimally required to distinguish the competing mechanisms?
6. How should the species-resolved model modify the unified response equation?

Final status must be one of:
`SUPPORTED`, `PARTIALLY_SUPPORTED`, `DESCRIPTIVE_ONLY`, `NOT_SUPPORTED`, `BLOCKED_INSUFFICIENT_DATA`.

The objective is a physically consistent and falsifiable model, not a predetermined positive conclusion.
