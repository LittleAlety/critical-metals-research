# U385 — Source-conditioned thermodynamic response and U37 reconciliation

**Status:** analysis addendum; not an experimental refit and not an independent review.
**Parent evidence:** U37 at `79055e822ea94a3f30593e67989435e6a5b9f027`.
**Purpose:** update the U38 thermodynamic-identifiability programme using the recovered Stamberga2020 matrix and explicitly separate (i) within-source response structure, (ii) cross-source transfer, and (iii) molecular mechanism.

## 1. Evidence carried forward

U37 reports an independent Stamberga2020 matrix with 15 DGA ligands, 14 lanthanides (Pm absent), and 186 usable observations, under one reported condition block: 0.1 M DGA, 3 M HCl, Isopar L + 30% Exxal 13, 25 °C, 1 h. The source is distinct from Mowafy2014 in laboratory and extraction medium.

Digitization validation against printed Table 1 gives median absolute |ΔlogD| = 0.011; 14/15 comparisons are ≤0.044. Right-censored observations are retained as censored and are not assigned fabricated numerical values.

Within Stamberga, leave-one-ligand CV-RMSE improves from 0.126 (rank 1) to 0.100 (rank 2), 0.077 (rank 3), and 0.053 (rank 4). This supports a multi-dimensional *descriptive response surface within this source and condition block*. It does not identify four molecular states or four free-energy mechanisms.

## 2. Cross-source result: condition on the ligand pair

The strict cross-source comparison uses the common chemical pair TODGA → DMDODGA and five predeclared metal pairs. The repository's `U37_CROSS_LIGANDPAIR_CHECK.csv` reports:

| Metal pair | Stamberga ΔΔG (kJ mol⁻¹) | Mowafy ΔΔG (kJ mol⁻¹) | Sign |
|---|---:|---:|---|
| Nd–Gd | +3.853 | −2.535 | flip |
| Sm–Gd | +3.231 | −1.850 | flip |
| Eu–Gd | −3.042 | −0.707 | agree |
| La–Lu | +4.686 | −0.035 | flip |
| Nd–Dy | +5.480 | −1.185 | flip |

Thus 1/5 signs agree and 4/5 flip for this specific common ligand pair. The result rejects an unconditional transfer claim for this pair across the two reported media. It does **not** isolate acid identity as the cause: acid, diluent, laboratory, concentration regime, and potentially digitization/transcription conventions differ together.

The separate `U37_CROSS_SOURCE_CHECK.csv` contains values (-1.637/+0.763 etc.) that do not match the common-pair table. Its schema is an aggregate/source check and it must not be substituted for the common-pair result. Any future summary must name the exact comparison file and ligand pair.

## 3. Thermodynamic interpretation

A measured distribution ratio is a ratio of total analytical metal concentrations in two phases, not a direct observation of one formation constant. A useful decomposition is:

`log D_{M,L,s} = A_{M,s} + B_{L,s} + J_{M,L,s} + R_{M,L,s}`

where `s` indexes the complete source/condition block; `A` and `B` are source-conditioned main effects, `J` is a metal–ligand interaction surface, and `R` collects unresolved speciation, activity, aggregation, and measurement effects. This is a statistical bookkeeping identity, not a claim that the terms are independently measurable thermodynamic state functions.

The U37 sign flips imply that `J_{M,L,s}` cannot be assumed source-invariant. The most conservative model class is therefore **source-conditioned response**:

`J_{M,L,s} = J^{(0)}_{M,L} + Σ_k z_{s,k} J^{(k)}_{M,L}`

where `z_{s,k}` denotes measured medium descriptors (acid identity/activity, nitrate/chloride activity, diluent descriptors, water loading, temperature, ligand/metal loading). With only two sources and several simultaneously changing descriptors, the individual modulation terms are not identifiable. The data establish heterogeneity between source-condition blocks, not which descriptor causes it.

## 4. Updated identifiability verdict

| Claim | Current evidence status |
|---|---|
| Independent second matrix recovered | SUPPORTED by U37 |
| Within-source rank > 1 predictive description | PARTIALLY_SUPPORTED; leave-one-ligand CV |
| One universal cross-source interaction direction | NOT_SUPPORTED for the tested common pair |
| Acid identity alone causes the flips | NOT_IDENTIFIABLE (confounded with diluent/source/other conditions) |
| Rank-2/3/4 components correspond to named physical states | NOT_IDENTIFIABLE |
| Unique separation of complexation, dehydration, acid co-extraction, nitrate/chloride association, aggregation | NOT_IDENTIFIABLE from single-condition D matrices |

**Updated overall interpretation:** retain CPFE as a thermodynamic *framework*, but parameterize the observed response conditionally. Do not present the present empirical interaction surface as a universal transferable law or as a unique mechanistic decomposition.

## 5. Minimum discriminating dry-data programme

Before attributing source heterogeneity to acid or diluent:

1. Recover any existing literature datasets with the same ligand pair under matched diluent but different acid, and matched acid but different diluent.
2. Record full condition vectors, not a single “acid system” label: acid identity and analytical concentration, free acid/acid loading if available, anion activity, diluent composition, modifier, phase ratio, ligand and metal loading, temperature, contact time.
3. Keep source as a grouping variable. Use leave-one-source-out only when at least three genuinely independent source blocks exist; with two blocks report a contrast, not a generalization estimate.
4. Treat right-censored D values with a censored likelihood or interval bounds. Never replace them by arbitrary maxima/minima.
5. Compare rank models using identical masks, identical ligand folds, and source-stratified folds. Report singular values and CV uncertainty; rank selection is predictive, not mechanistic.
6. Add orthogonal observables where available: organic-phase acid and water loading, free-ligand activity, spectroscopy with species-discriminating evidence, or independently measured stoichiometry.

## 6. Explicit falsification tests

- **Universal-interaction hypothesis:** falsified for the tested common ligand pair if the source-specific sign disagreement survives a verified common sign convention, ligand identity audit, and raw-data re-extraction.
- **Acid-controlled interaction hypothesis:** supported only if matched-acid contrasts across different diluents are small while matched-diluent acid contrasts reproduce the change; otherwise remain unresolved.
- **Low-rank universal basis:** challenged if a common basis trained on one source fails held-out-source prediction after condition descriptors are included.
- **Mechanistic rank interpretation:** rejected unless each proposed component has an independent observable or perturbation with a predeclared directional prediction.

## 7. Reconciliation and review requirements

U37 explicitly records `UNREVIEWED_BY_INDEPENDENT`. This addendum does not change that status. Before publication or merge to a protected/main branch, an independent reviewer should:
- recompute the five common-pair double differences from the two source matrices;
- verify the TODGA/DMDODGA identity mapping and sign convention;
- inspect the printed Table 1 D_Nd anomaly without overwriting the printed value;
- verify that right-censored observations never enter ordinary least-squares matrix completion as exact values;
- reproduce the rank-CV split and ensure ligand 9/12 incomplete coverage is handled by the same mask.

## Final status

`SOURCE_CONDITIONED_RESPONSE_REQUIRED; UNIVERSAL_TRANSFER_NOT_SUPPORTED; MECHANISTIC_DECOMPOSITION_NOT_IDENTIFIABLE`.

This is a conservative update to the theory, not a claim that U37 has been independently reviewed or that a causal medium effect has been isolated.
