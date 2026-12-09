# U3.3 Mechanism Audit: Competing Explanations for the Ether-Linked Amide Signal

**Status:** hypothesis-generation memo; not a mechanistic verdict  
**Scope:** literature/data-only. No wet-lab work, synthesis, procurement, third-party work, or new quantum-chemistry calculations are authorized by this memo.  
**Created:** 2026-12-09  
**Repository baseline inspected:** `main`; latest observed commit before this memo: `d94a271476dde182a8948b4607818be96c137462`.

## 1. Why this memo is needed

The current evidence summary reports a strong association in the R06 O-donor amide subset between an ether-containing linker and the sign of the Nd/Dy selectivity descriptor. It also explicitly limits the claim: the 92.6% leave-one-reference-out score is not a new-scaffold accuracy estimate; the mechanism is unresolved; ligand identity/classification is not independently confirmed for all structures; and the result must not be generalized to non-amide families.

The next step should therefore not be to add generic molecular descriptors to a predictor. It should be to distinguish chemically plausible explanations that can produce the same observed sign association.

## 2. Primary-source clues that constrain the mechanism

### 2.1 Narita et al. (1999): malonamide versus diglycolamide

Narita, Yaita, Tamura and Tachimori compared N,N'-dimethyl-N,N'-diphenyl-malonamide (MA) with the corresponding diglycolamide (DGA) in nitric-acid extraction of Ln(III). The indexed abstract states that the strength of the Ln–ligand bond in extracted complexes was related to the magnitude of the distribution ratio.

- DOI: https://doi.org/10.1007/BF02349516
- Journal: *Journal of Radioanalytical and Nuclear Chemistry* 239 (1999), 381–384.

**Interpretation limit:** this is a useful near-paired structural comparison, but the available abstract alone does not establish the full coordination stoichiometry, the causal role of the ether oxygen, or a general Nd/Dy selectivity mechanism. The exact experimental tables/figures and ligand structures must be checked against the original article before numeric reuse.

### 2.2 Spjuth et al. (2000): ether substitution changes malonamide basicity

Spjuth et al. compared substituted malonamides and their basicities. The indexed article text reports that replacing a carbon in the central chain with an ether oxygen decreases basicity and increases metal extraction. It also discusses co-extraction/solubilization of water by malonamide–HNO3 species and concentration-dependent extraction behaviour.

- Title: *Comparison of Extraction Behaviour and Basicity of Some Substituted Malonamides*
- Journal: *Solvent Extraction and Ion Exchange* 18 (2000), 1–23.
- Bibliographic record / accessible report excerpt: https://skb.se/publikation/18256/R-01-17_OCR.pdf

**Interpretation limit:** the reported basicity/extraction relationship is a plausible confound or mediator for extraction strength. It does not by itself explain why the sign of a metal-pair selectivity metric changes. Nor does a lower ligand basicity necessarily imply a larger or smaller Nd/Dy separation factor.

### 2.3 Liu et al. (2022): data provenance and experimental-condition heterogeneity

Liu et al. describe the R06-style machine-learning dataset as 1,202 literature logD values and state that the supporting spreadsheet contains ligand representations, extraction conditions, lanthanide descriptors, and source references. Their newly synthesized DGA ligands 1–3 were tested under 3 M HCl, whereas ligand 4 was tested under 1 M HNO3 with a different diluent formulation.

- DOI: https://doi.org/10.1021/jacsau.2c00122
- Open article: https://pmc.ncbi.nlm.nih.gov/articles/PMC9241157/

**Interpretation limit:** these new-ligand experiments are not a single directly pooled condition block. Any reanalysis must preserve acid identity, acid concentration, diluent, ligand concentration, phase ratio, temperature, contact time, and replicate structure.

## 3. Competing mechanistic hypotheses

The hypotheses below are deliberately non-exclusive. The current literature evidence does not identify one as the established mechanism.

| ID | Candidate explanation | Physical route | Observable implication in existing data | Current status |
|---|---|---|---|---|
| H-E1 | Additional donor / altered denticity | Ether O participates in inner-sphere coordination or changes effective coordination number | Ether effect should track structural opportunity for chelation and metal-dependent coordination preferences | Unresolved |
| H-E2 | Basicity / protonation mediation | Ether substitution changes amide basicity, protonation and HNO3-adduct equilibria; free extractant availability changes | Ether indicator may correlate with basicity proxies and acid-dependent extraction strength, not necessarily selectivity after conditioning | Literature-supported as a plausible pathway; not established for Nd/Dy sign |
| H-E3 | Conformational preorganization | Ether bridge changes linker torsions, donor spacing and reorganization penalty | Same-scaffold matched structures should differ in conformer populations or geometry descriptors | Unresolved |
| H-E4 | Hydration / outer-sphere and phase-solvation effects | Linker polarity changes water uptake, complex solvation and organic-phase activity coefficients | Effects may vary with diluent, water loading, acid and phase composition | Plausible; unresolved |
| H-E5 | Kinetic / aggregation confounding | Ether substitution changes aggregation, interfacial transfer or equilibration rate | Apparent selectivity may vary with contact time and ligand concentration | Must be considered; literature notes concentration/time dependence |

## 4. A thermodynamic bookkeeping framework

For a metal-pair selectivity free energy, use one sign convention throughout:

`DeltaDeltaG_{M1/M2} = -RT ln(alpha_{M1/M2})`

where `alpha_{M1/M2} = D_{M1}/D_{M2}`. The project must explicitly state whether positive values mean M1 is less extractable than M2.

A useful decomposition is:

```text
DeltaG_app(M,c,L) =
    DeltaG_dehydration(M,c)
  + DeltaG_inner-sphere_binding(M,L,c)
  + DeltaG_ligand_reorganization(M,L,c)
  + DeltaG_outer-sphere_solvation(M,L,c)
  + DeltaG_speciation/protonation(M,c,L)
  + DeltaG_nonideality/aggregation(M,L,c)
```

This is a bookkeeping identity only if the standard states and thermodynamic cycle are defined consistently. It is **not** permission to estimate each term independently and sum quantities with incompatible reference states. In particular:

- Do not add a hydration free energy twice if it is already embedded in a measured aqueous formation constant.
- Do not equate gas-phase basicity with solution-phase protonation free energy.
- Do not equate a metal–ligand binding energy with an extraction free energy.
- Do not infer an inner-sphere ether coordination bond from a binary ether fingerprint.
- Keep kinetic apparent distribution ratios separate from equilibrium thermodynamic quantities.

## 5. Immediate computational/data-only work packages

### U33-A — Ligand identity and structure provenance audit (P0)

Build a ligand-level table for the 93 R06 ligands with:

- paper/reference ID and exact original structure source (page, scheme, figure, SI sheet/cell);
- reported name and any aliases;
- canonical and isomeric SMILES only where unambiguously reconstructable;
- InChIKey and structure hash;
- ether oxygen count and topological position (bridging / side-chain / other);
- amide count, donor atoms, formal charge, and stereochemical ambiguity;
- confidence status: `PRIMARY_SOURCE_CONFIRMED`, `SECONDARY_SOURCE_ONLY`, `STRUCTURE_AMBIGUOUS`, `NOT_RECOVERED`;
- independent reviewer and discrepancy note.

Do not infer a ligand's exact connectivity from molecular weight, an ECFP bit vector, a product name, or a family label. Preserve unknown structures as unknown. A chemistry reviewer must check every reconstructed structure against the cited primary source.

**Acceptance:** every one of the 93 entries has an explicit status; no silent imputation; all primary-source-confirmed structures have a traceable image/text location; an independent reviewer checks the ether position/count for every structure.

### U33-B — Recompute the ether association under a chemically verified denominator (P0)

Once U33-A exists, rerun the original binary split using only structures marked `PRIMARY_SOURCE_CONFIRMED`. Report:

1. the exact denominator before and after structure verification;
2. exclusions and their reasons;
3. counts by ligand, paper, scaffold, and metal pair;
4. DOI/reference-clustered permutation and leave-one-reference-out results;
5. sensitivity to ambiguous structures under best/worst-case assignments;
6. whether the original effect survives after removing all unverified structures.

The primary analysis must be frozen before sensitivity results are inspected. Do not select a new ether definition after seeing p-values.

### U33-C — Separate extraction strength from selectivity (P1)

For each ligand and matched condition, calculate both:
- extraction-strength coordinate `A = (logD_M1 + logD_M2)/2`;
- selectivity coordinate `S = logD_M1 - logD_M2`.

Use only genuinely matched metal-pair measurements. Test whether the ether indicator predicts `A`, `S`, or both. Preserve condition/source clusters and do not combine unmatched acids, diluents, or contact times.

This directly tests whether the literature basicity signal is mainly associated with extraction strength rather than selectivity direction.

### U33-D — Existing-data mechanism discrimination (P1)

Search only for already-published, accessible evidence with explicit ligand identity and conditions. Extract separately:
- aqueous/organic acid loading and water co-extraction;
- protonation/basicity measurements;
- Ln–O coordination evidence (IR, UV–Vis, EXAFS, crystallography);
- stoichiometry and slope-analysis evidence;
- time and concentration dependence.

For each source, record whether it supports, contradicts, or cannot discriminate H-E1–H-E5. Do not count multiple papers from the same underlying dataset as independent replications.

## 6. Pre-registered decision rules

| Result | Permitted conclusion |
|---|---|
| Ether association disappears in the primary-source-confirmed subset | Downgrade the current structure association; investigate classification error |
| Association survives, but tracks A not S | Ether may influence extraction strength; no evidence yet for selectivity mechanism |
| Association survives for S after matched-condition and DOI-cluster controls | Robust conditional association; still not causal proof |
| Same-scaffold matched data show ether-position/denticity dependence and independent coordination evidence | Mechanistic support may be upgraded, with scope limited to tested chemistry |
| Existing evidence remains confounded by scaffold/acid/diluent/source | Mark mechanism `UNRESOLVED`; do not fit a causal model |

## 7. Reproducibility and governance

- The repository's `DATA_NOTICE.md` states that third-party raw datasets are intentionally excluded. Do not upload publisher SI or copyrighted source files.
- Scripts must include the seven-field `CALIBER_CARD` before any calculation.
- Every result must record code commit, input file hashes, source IDs, denominator, exclusions, units, sign convention, and random seed where applicable.
- Keep raw extraction, normalized data, and derived analysis separate.
- Do not claim a script ran if the raw input is absent. In a clean clone, missing raw data must produce an explicit `BLOCKED_MISSING_INPUT` result.
- A reviewer must independently reconstruct at least one full analysis path from source to result; copying the lead's verdict is not independent validation.

## 8. Current conclusion

The ether-associated direction split is a useful, falsifiable empirical signal in the defined O-donor amide subset. Existing literature also supplies a plausible alternative pathway: ether substitution can alter malonamide basicity and acid/water association, which may affect extraction strength. The present evidence does not decide whether the Nd/Dy direction signal arises from direct coordination, ligand preorganization, protonation/speciation, phase solvation, kinetics, or a combination.

**Next priority is U33-A followed by U33-B.** Do not launch a new ML model, new DFT campaign, or wet-lab design until chemical identity and the matched-condition denominators are audited.
