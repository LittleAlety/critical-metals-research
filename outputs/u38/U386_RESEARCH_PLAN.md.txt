# PLAN U3.86 — Source-conditioned CPFE: identifiability, model discrimination, and predictive closure

**Repository:** LittleAlety/critical-metals-research  
**Parent:** U3.85 source-conditioned identifiability addendum  
**Branch:** research/u386-source-conditioned-cpfe-plan-20261209  
**Status:** planned research programme; no new experimental validation is claimed  
**Priority:** P0 evidence reconciliation; P1 model identifiability; P2 predictive integration  
**Core principle:** unify the thermodynamic bookkeeping and reaction-cycle rules, not necessarily every conditional parameter across media.

---

## 0. Executive decision

U3.86 asks whether a source-conditioned CPFE model can explain and predict lanthanide–DGA extraction responses without falsely treating acid, diluent, laboratory, loading, and measurement protocol as interchangeable.

The programme must distinguish three levels:

1. **Thermodynamic invariants:** balanced reactions, charge/mass conservation, standard-state definitions, and cycle consistency.
2. **Condition-dependent quantities:** conditional extraction constants, free-ligand activity, acid/water loading, activity coefficients, species populations, and metal–ligand interaction surfaces.
3. **Mechanistic assignments:** ML2/ML3 coexistence, nitrate coordination, dehydration, aggregation, acid adducts, and coordination geometry. These require orthogonal evidence and must not be inferred from matrix rank alone.

The target is a minimal model with identifiable parameters and out-of-source predictions. If the available literature does not identify a parameter, the correct result is an identifiability boundary and a precise experimental requirement—not a more flexible fit.

## 1. Why this is the next step

U3.7 recovered a genuinely independent Stamberga2020 matrix (15 ligands, 14 lanthanides excluding Pm, 186 usable observations) and found source-internal rank-2 to rank-4 predictive improvement. Yet the strict common-ligand-pair comparison TODGA→DMDODGA produced 4/5 sign flips between Stamberga and Mowafy. This rejects the assumption that the observed interaction direction is universally transferable across those two source-condition blocks.

However, U3.7 does not isolate the cause: acid system, diluent, laboratory, loading, and possibly digitization/transcription conventions differ together. Two source blocks are insufficient to estimate a general source-population distribution or to separate acid from diluent effects.

U3.8 already establishes that:
- a conditional ML2/ML3 mixture can generate a non-integer apparent ligand order;
- total ligand concentration is not necessarily free-ligand activity;
- acid/water adducts, aggregation, and metal loading can confound inferred stoichiometry;
- K2, K3, free-ligand activity, and acid loading are not jointly identifiable from a single D matrix without extra observables.

U3.86 therefore links U3.7's empirical source heterogeneity to U3.8's species-resolved thermodynamics, while keeping the two evidence streams separate until comparability is demonstrated.

## 2. Primary research questions

**RQ1 — Invariance:** Which elements of CPFE are genuinely invariant across sources, and which parameters must be conditioned on the complete experimental medium?

**RQ2 — Attribution:** Can the observed cross-source interaction changes be attributed to acid identity, diluent composition, anion activity, water/acid loading, or ligand loading using existing matched-condition evidence?

**RQ3 — Structure:** Does a source-conditioned low-rank interaction surface improve held-out prediction beyond metal and ligand main effects, and does this improvement survive strict masking and source grouping?

**RQ4 — Speciation:** Can ML2/ML3 coexistence or another species mixture explain concentration-dependent apparent orders when free-ligand activity is available or bounded?

**RQ5 — Thermodynamic closure:** Can the inferred quantities be expressed as balanced reaction free energies on consistent standard states, with cycle closure and uncertainty propagation?

**RQ6 — Minimum experiment:** What smallest matched-condition experiment would distinguish the leading competing explanations?

## 3. Model hierarchy (do not jump directly to the largest model)

Let y_{m,l,s,c} = log10 D for metal m, ligand l, source s, and condition vector c.

### Model M0 — additive baseline

y = μ + α_m + β_l + γ_s

This is a descriptive baseline. γ_s is a source-condition block effect, not a causal laboratory effect.

### Model M1 — source-conditioned interaction

y = μ + α_m + β_l + γ_s + J_{m,l,s}

J is source-specific. Estimate it only where the data support it; use regularization or low-rank structure as predictive compression, not as a physical mechanism.

### Model M2 — condition-modulated interaction

J_{m,l,s} = J0_{m,l} + Σ_k z_{s,k} Jk_{m,l}

z variables may include measured acid identity/activity, anion identity/activity, diluent descriptors/composition, modifier fraction, temperature, equilibrium acid loading, water loading, ligand concentration, and metal loading.

**Critical identifiability rule:** with only two source-condition blocks and multiple covariates changing simultaneously, the individual Jk terms are not identifiable. M2 must initially be used for symbolic design and rank/collinearity audits, not causal coefficient estimation.

### Model M3 — species-resolved conditional extraction

For a specified balanced reaction and declared standard state, allow candidate extracted species:

M + 3NO3 + 2L ⇌ ML2(NO3)3  
M + 3NO3 + 3L ⇌ ML3(NO3)3

At fixed medium this gives the restricted conditional form:

D_m = K2,m a_NO3^3 a_L,f^2 + K3,m a_NO3^3 a_L,f^3

This is a candidate model, not a universal reaction assignment. Other species (acid adducts, water adducts, ion pairs, aggregates) are added only when evidence supports them or when explicitly included in sensitivity analysis.

### Model M4 — thermodynamic closure layer

For every reaction, declare phases, stoichiometry, charge balance, standard states, and activity conventions. Convert K to ΔG° only when the constant is dimensionless under the declared convention. Do not subtract constants with different ligand powers or different standard states without constructing a balanced cycle.

## 4. Work packages and deliverables

### U386-A — P0: Freeze and reconcile U37 evidence

Tasks:
1. Pin the exact U37 parent commit and input hashes.
2. Recompute the common TODGA→DMDODGA double differences directly from the Stamberga wide matrix and the Mowafy transcription, using one explicit sign convention.
3. Verify ligand number mapping (Stamberga ligand 1 = TODGA; ligand 3 = DMDODGA) against the identity audit and primary source.
4. Recompute both CSVs separately: `U37_CROSS_LIGANDPAIR_CHECK.csv` is the common-pair comparison; `U37_CROSS_SOURCE_CHECK.csv` is a different aggregate comparison. Document why their values differ and prohibit mixing them in summaries.
5. Check the D_Nd printed-value anomaly, digitized estimate, separation factor arithmetic, and censoring flags.
6. Verify incomplete ligand coverage (notably ligands 9 and 12) and ensure the same mask is used in every matrix comparison.
7. Obtain independent reviewer verdict if possible; until then retain `UNREVIEWED_BY_INDEPENDENT`.

Deliverables:
- `outputs/u386/U386_U37_RECONCILIATION.md`
- `outputs/u386/u386_recompute_cross_pair.py`
- `outputs/u386/tests/test_u386_cross_pair.py`
- `outputs/u386/U386_INPUT_SHA256SUMS`

Acceptance:
- independently recomputed five pair values agree with the committed common-pair table within rounding tolerance;
- sign convention is stated in code and report;
- aggregate table is explicitly distinguished;
- censored observations remain censored;
- reviewer status is not overstated.

### U386-B — P0: Build a condition and comparability ledger

Create one row per independently measured matrix or experimental condition block, not one row per paper. Required fields:

- DOI, paper, lab, year, source ID, table/figure locator;
- ligand identity, canonical structure identifier, stereochemistry/isomer status;
- metal, oxidation state, aqueous species assumptions;
- acid identity and analytical concentration;
- nitrate/chloride/other anion concentration and activity status;
- diluent identity, composition, modifier and volume fraction;
- ligand total concentration and range;
- metal loading and phase ratio;
- temperature, contact time, equilibration evidence;
- equilibrium acid loading, water loading, if measured;
- D definition, log base, units, detection limit, censoring;
- data type: printed table, digitized figure, author-supplied, derived;
- uncertainty and source locator.

Comparability classes:
- C0: exact matched conditions and same definitions;
- C1: same reaction/ligand/medium class with minor documented differences;
- C2: chemically related but condition differences likely alter conditional constants;
- C3: not quantitatively comparable; qualitative context only.

Deliverables:
- `outputs/u386/U386_CONDITION_LEDGER.csv`
- `outputs/u386/U386_COMPARABILITY_RULES.md`

Acceptance:
- every numeric dataset used downstream has a condition-block ID;
- no cross-source ΔG or K comparison is made across incompatible standard states;
- missing fields are explicit null/unknown, never imputed silently.

### U386-C — P1: Audit design-matrix identifiability before fitting

Tasks:
1. Construct the source × condition descriptor design matrix.
2. Report exact aliasing, rank, singular values, condition number, pairwise covariate dependencies, and source-level sample size.
3. Identify which effects are estimable from current data and which are perfectly or near-perfectly confounded.
4. Run a simulation-based recovery experiment with known synthetic coefficients, using the actual observed design matrix and realistic noise.
5. Test whether a model can recover acid and diluent effects separately under current coverage. If not, quantify the failure.
6. Do not treat many metal–ligand observations within one paper as many independent medium replicates.

Deliverables:
- `outputs/u386/U386_DESIGN_IDENTIFIABILITY.md`
- `outputs/u386/u386_design_identifiability.py`
- `outputs/u386/U386_SYNTHETIC_RECOVERY.json`

Acceptance:
- every proposed coefficient is labelled identifiable, weakly identifiable, aliased, or not estimable;
- synthetic data are labelled synthetic and never mixed with observed data;
- no causal claim is made from a rank-deficient design.

### U386-D — P1: Reassess low-rank response without leakage

Tasks:
1. Reproduce U37 rank-1..4 leave-one-ligand CV exactly.
2. Add uncertainty intervals by resampling ligands, not individual cells alone.
3. Repeat using a common observation mask across ranks and report the number of retained cells/ligands.
4. Compare additive M0, interaction M1, and low-rank interaction models.
5. Perform leave-one-ligand-out validation within each source.
6. Do not call leave-one-source-out validation with only two sources a reliable generalization estimate; report the two directional transfer experiments separately and descriptively.
7. Test whether the rank improvement survives exclusion of any one ligand and any one metal.
8. Report singular vectors as mathematical patterns only; do not label them as dehydration, coordination number, or Gd-centered states.

Deliverables:
- `outputs/u386/U386_LOW_RANK_REASSESSMENT.md`
- `outputs/u386/u386_low_rank_cv.py`
- `outputs/u386/U386_LOW_RANK_METRICS.json`

Acceptance:
- identical masks and folds across compared models;
- no random cell-wise split that leaks ligand or source identity;
- predictive improvement reported with uncertainty and scope;
- rank selection is explicitly not mechanistic identification.

### U386-E — P1: Species and free-ligand sensitivity envelope

Tasks:
1. Implement single-species ML2, single-species ML3, and mixed ML2+ML3 conditional models.
2. Generate synthetic profiles across wide and narrow free-ligand activity ranges to map parameter recovery and crossover identifiability.
3. Replace free-ligand activity with total ligand under nested mass-balance assumptions: baseline, acid adduct, acid + water adduct; aggregation only as an evidence-labelled sensitivity case.
4. Include nitrate activity as a separate input; do not assume concentration equals activity in concentrated electrolyte.
5. Quantify parameter correlation, profile likelihood or posterior geometry, confidence intervals, and crossover location relative to observed concentration range.
6. For literature data without free-ligand activity, report bounds/sensitivity rather than pretending the fitted K2/K3 are intrinsic.
7. Keep synthetic demonstration outputs in a separate directory and namespace.

Deliverables:
- `outputs/u386/U386_SPECIES_IDENTIFIABILITY.md`
- `outputs/u386/u386_species_sensitivity.py`
- `outputs/u386/tests/test_u386_species_sensitivity.py`
- `outputs/u386/synthetic/`

Acceptance:
- recover K2/K3 only when the design contains enough curvature and activity range;
- label crossovers outside the observed range as extrapolated/weakly identified;
- no experimental species coexistence claim without compatible concentration-series data or orthogonal evidence.

### U386-F — P1: Thermodynamic reaction and cycle closure

Tasks:
1. Write balanced reactions for each mechanism class separately: neutral DGA nitrate solvation, acidic diglycolamic-acid cation exchange, and any distinct ion-pair route.
2. Check atom, charge, phase and ligand stoichiometry.
3. Declare dimensionless activities and standard states.
4. Convert equilibrium constants to standard free energies only after dimensional and convention audit.
5. Build four-corner cycles only for reactions with compatible stoichiometry; if ligand number differs, include free ligand explicitly to balance the cycle.
6. Propagate uncertainties from D, activity corrections, equilibrium constants, and digitization.
7. Calculate closure residuals and flag any cycle with inconsistent standard states.

Deliverables:
- `outputs/u386/U386_REACTION_CATALOG.csv`
- `outputs/u386/U386_THERMODYNAMIC_CYCLES.md`
- `outputs/u386/u386_cycle_closure.py`
- `outputs/u386/tests/test_u386_cycle_closure.py`

Acceptance:
- every ΔG has a balanced reaction and standard-state declaration;
- no raw conditional K values from different media are treated as intrinsic constants;
- cycle closure residuals and uncertainties are explicit.

### U386-G — P2: Minimum discriminating experiment design (paper-first)

First search existing literature and supplementary data for:
- same ligand pair under different acid but same diluent;
- same acid under different diluent;
- matched ligand concentration series with free-ligand or acid-loading measurements;
- direct speciation evidence (EXAFS, XAS, IR, Raman, UV-vis, ESI-MS), with method limitations noted;
- time-course and equilibration evidence.

If no suitable matched dataset exists, design (do not claim to perform) a compact factorial experiment:
- two acids (e.g. nitrate vs chloride medium, with ionic strength and anion chemistry explicitly controlled);
- two diluents (one hydrocarbon diluent and one contrasting polar/modifier-containing medium, selected based on practical compatibility);
- same purified TODGA and DMDODGA pair;
- at least five to seven ligand concentrations spanning a range likely to expose curvature;
- at least three metal probes chosen to span lanthanide contraction and the previously tested pairs;
- fixed temperature, phase ratio, metal loading, and contact protocol;
- measure equilibrium acid loading, water loading, free-ligand proxy/activity, and time-course plateau;
- include replicate measurements and mass-balance checks;
- use spectroscopy only for predeclared species-discrimination questions.

The exact acid/diluent choices and safety/procedure details must be justified by literature and laboratory capability; this plan does not prescribe operational handling.

Deliverables:
- `outputs/u386/U386_MINIMUM_EXPERIMENT_DESIGN.md`
- `outputs/u386/U386_LITERATURE_GAP_MATRIX.csv`
- a pre-registered prediction table.

Acceptance:
- design can distinguish acid main effect from diluent main effect;
- every added measurement maps to a named identifiability problem;
- no unnecessary broad ligand/metal screening.

### U386-H — P2: Integrated source-conditioned CPFE and final verdict

Only after A–F:
1. Integrate source-conditioned interaction surfaces with species-resolved conditional extraction equations.
2. Compare M0–M4 on identical data masks.
3. Report within-source prediction, between-source transfer, and mechanistic evidence as separate scorecards.
4. Provide a domain-of-applicability map: acid class, diluent class, ligand architecture, concentration range, temperature, and evidence quality.
5. State which model parameters are universal by definition, which are conditional, and which remain unidentified.
6. Generate a short list of falsifiable predictions for new matched-condition measurements.

Deliverables:
- `outputs/u386/U386_INTEGRATED_CPFE.md`
- `outputs/u386/U386_FINAL_VERDICT.md`
- `outputs/u386/U386_SHA256SUMS`

Possible verdicts:
- `SUPPORTED_WITHIN_DECLARED_DOMAIN`
- `PARTIALLY_SUPPORTED`
- `DESCRIPTIVE_ONLY`
- `NOT_SUPPORTED`
- `BLOCKED_INSUFFICIENT_COMPARABLE_DATA`

No result may be upgraded because a more flexible model fits better in-sample.

## 5. Statistical and scientific guardrails

- Experimental source, not each metal–ligand cell, is the independent unit for source-level generalization.
- No random train/test split over matrix cells.
- Use identical masks when comparing ranks or models.
- Right-censored values require censored likelihood/interval treatment; never replace by arbitrary finite values.
- Distinguish digitized values from printed table values and direct measurements.
- Use DOI + page/table/figure locator + SHA256 for every derived input.
- Preserve raw transcriptions and frozen U37 outputs; new corrections go in versioned files with an audit trail.
- Do not pool neutral DGA, acidic diglycolamic acids, and other mechanism classes under one reaction equation.
- Do not infer a molecular species from PCA/SVD rank.
- Do not infer causation from two confounded source-condition blocks.
- Synthetic model demonstrations must be physically plausible but clearly labelled and stored separately.
- No computational chemistry or HPC is required for the core U386 deliverables. Use HPC only if a later, separately approved quantum-chemical or molecular simulation question becomes necessary.

## 6. Suggested execution order and stop/go gates

| Stage | Priority | Work | Stop/go gate |
|---|---|---|---|
| A | P0 | U37 reconciliation | Stop if sign convention/mapping cannot be verified |
| B | P0 | condition ledger | Stop cross-source fitting if conditions are materially unknown |
| C | P1 | design identifiability | No causal coefficient fitting if acid/diluent are aliased |
| D | P1 | low-rank reassessment | No rank-mechanism interpretation |
| E | P1 | species sensitivity | No experimental ML2/ML3 claim without activity-range evidence |
| F | P1 | cycle closure | No ΔG comparison without balanced reactions and standard states |
| G | P2 | experiment design | Prefer existing data; specify new experiment only for irreducible gaps |
| H | P2 | integration/verdict | Integrate only components that passed their gates |

Suggested effort allocation: 20% reconciliation and ledger; 20% design identifiability; 15% low-rank robustness; 20% species sensitivity; 15% thermodynamic cycles; 10% synthesis and review. Reallocate only with a written rationale.

## 7. Independent review checklist

Reviewer must be separate from the analyst and should:
1. reproduce the common-pair double differences from frozen inputs;
2. verify the condition-block ledger against source locators;
3. inspect design-matrix aliasing and the correct independent unit;
4. rerun rank CV and check identical masks/folds;
5. test synthetic parameter recovery and verify synthetic/experimental separation;
6. audit reaction balance, standard states, and cycle signs;
7. verify censoring, digitization, provenance, and SHA256;
8. issue a verdict with disagreements recorded, not silently reconciled.

Until this is done, use `UNREVIEWED_BY_INDEPENDENT`.

## 8. Expected outcomes (not promised results)

Most likely useful outcome:
- a defensible distinction between invariant thermodynamic structure and condition-dependent conditional parameters;
- confirmation that some source-specific interaction structure is predictive within the tested domain;
- a quantitative map of which medium effects are aliased by current literature coverage;
- a narrower, testable ML2/ML3/free-ligand hypothesis rather than an unsupported universal coordination switch;
- a minimum matched-condition experiment capable of separating the leading hypotheses.

Possible negative outcomes are scientifically valuable:
- the low-rank gain may shrink under common masks or ligand-level uncertainty;
- the source interaction may be too underdetermined to predict beyond each source;
- ML2/ML3 may remain unidentifiable without free-ligand and orthogonal speciation measurements;
- the only defensible unified theory may be a thermodynamic accounting framework with medium-specific parameters.

## 9. Why this is a better use of effort than immediately adding more data or DFT

A larger matrix cannot fix perfect confounding if all new observations come from the same condition block. More DFT cannot identify equilibrium acid loading or free-ligand activity from distribution ratios alone. A more flexible latent-factor model can fit the observed matrix while making mechanistic overinterpretation easier.

U386 first determines what is identifiable from existing evidence, what data are missing, and which exact measurement breaks each confounding. This prevents spending resources on calculations that cannot answer the central thermodynamic question.

**Final objective:** a unified, falsifiable thermodynamic framework with explicit domains of validity—not a universal empirical coefficient forced onto incompatible extraction media.
