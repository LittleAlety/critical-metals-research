# Blind Audit Counterexamples — v6 Package

**Auditor:** independent-auditor (lead session)  
**Date:** 2026-12-03  
**Scope:** 4 core claims (A01–A04) in `DGA_Hypothesis_Pack_v6`  

---

## Summary

| Item | Claim | Verdict | Key Finding |
|---|---|---|---|
| A01 | Liu 2022 28/28 PDF-CSV match | **CONFIRMED** (28/28) | Float tolerance corrects previous false mismatches |
| A02 | LI/LII are constitutional isomers, C22H44N2O3 | **CONFIRMED** | Canonical SMILES: LI=`CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC`, LII=`CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(C)C` |
| A02 | BertzCT/BalabanJ differ | **CONFIRMED** | LI(BertzCT=340.569, BalabanJ=3.680) ≠ LII(BertzCT=356.569, BalabanJ=4.183) |
| A02 | Figure 1 visual check for structure | **WARNING** | Image evidence only; low strength |
| A03 | Chen 2020 44/44 match | **CONFIRMED** (44/44) | Float tolerance corrects previous false mismatches |
| A03 | Replicate scope correctly assigned | **CONFIRMED** | Triplicate scope interpretation correct |
| A04 | Mowafy 8/8 metals THDGA>TODGA | **CONFIRMED** | 24/24 data points verified (3 ligands × 8 metals) |
| A04 | 8/8 represents independent repeat experiments | **REJECTED** | Single run, 8 metals, no independent repeats recorded |

---

## Counterexamples Found

### A01 — Liu 2022: Methodological Bug in String Comparison

**My previous error:** Used strict string equality (`pd[0] == cd[0]`) which falsely flagged two values as mismatches:
- `Tm/LI`: PDF `975.70` vs CSV `975.7` (identical numeric value)
- `Yb/LII`: PDF `180.50` vs CSV `180.5` (identical numeric value)

**Correct verdict:** **28/28 exact match** using float tolerance (`abs(float(a)-float(b)) < 1e-9`).

**Counterexample against my own work:** I incorrectly reported "26/28" in the first audit. The package's 28/28 claim is **correct**.

---

### A03 — Chen 2020: Same String Comparison Bug

**My previous error:** Three false mismatches from string comparison:
- `Gd/Nd ±`: PDF `0.40` vs CSV `0.4`
- `Yb/Er D`: PDF `1.30` vs CSV `1.3`
- `T4 THDGA Δδ`: PDF `0.20` vs CSV `0.2`

**Correct verdict:** **44/44 exact match** using float tolerance.

**Counterexample against my own work:** I incorrectly reported "41/44" in the first audit. The package's 44/44 claim is **correct**.

---

### A04 — Mowafy 8/8: Independent Replicate Fallacy (Most Significant)

**Package claim:** The 8 metals showing THDGA > TODGA is presented as "8/8 consistent" without distinguishing:
- (a) within-experiment consistency across 8 different metals, vs
- (b) 8 independent repeat experiments of the same metal.

**Finding:**
- Mowafy 2014 PDF states: *"For each sample, three aliquots were considered and the results were critically treated."* (p.2)
- Table 1 lists 8 metals extracted under **identical conditions** in a single batch (1.5 M HNO3, 0.1 M DGA, toluene, 25 ± 0.5 °C, O:A 1:1, ~15 min, 5 mM feed)
- The package CSV (`mowafy2014_table1_D_transcribed.csv`) has **no columns for**: `experiment_date`, `batch_id`, `replicate_id`, `operator`, or `lot_number`
- The text implies 3 technical aliquots per metal, but the table shows **single values per metal**, not averages ± SD

**Counterexample statement:**
> *Package claims 8/8 THDGA > TODGA consistent. The 8 data points are from a single experimental run across 8 different metals, not 8 independent repetitions. Without replicate_id or batch_id, the package cannot distinguish technical triplicates from independent experiments. Claiming "8/8 independent consistency" overstates the evidence.*

**Risk:** If a future analyst treats these 8 points as 8 independent studies, they may incorrectly assign statistical weight or ignore the condition that acid, diluent, and time all differ from Chen 2020.

**Mitigation:** The cross-source conflict section in `C235_C236_SECOND_LAYER_AUDIT.md` correctly notes the condition differences (1.5 M vs 3.0 M HNO3, toluene vs octanol/kerosene, 15 min vs 60 min). However, the numeric "8/8" claim should be reframed as "single-study, 8-metal consistency" not "8 independent experiments."

---

## Items Without Counterexamples

- **A01 core:** All 28 D values and 28 ± values are numerically correct per PDF.  
- **A02 core:** LI and LII are indeed constitutional isomers with formula C22H44N2O3.  
- **A03 core:** All 44 Table 1/4/5 values are numerically correct per PDF.  
- **A03 replicate scope:** The package correctly assigns triplicate scope to extraction (Table 1) and fluorescence titration (Table 5), and correctly excludes NMR and microcalorimetry injections.  
- **A04 direction:** THDGA > TODGA for all 8 metals in Mowafy 2014 is verified.

---

## Evidence Quality Notes

1. **Precision discipline:** The package truncates trailing zeros (e.g., `975.70` → `975.7`). This does NOT change the numeric claim but reduces evidence level from perfect L2 to minor caveat. Recommendation: store numeric values as strings or floats with explicit precision metadata.

2. **Visual checks:** Structure claims based solely on PDF images (Figure 1) are L1 evidence at best. The package should label them as L1 and require orthogonal validation before L3 admission.

3. **Replicate metadata:** Mowafy CSV lacks independent replicate metadata. Without it, the 8/8 claim cannot support conclusions about reproducibility across experiments.

---

## A02: Structural Evidence Detail (Critical for C234)

**The A02 finding is the most important audit result because it underpins C234 "17/20 descriptors same".**

### Canonical SMILES Comparison

| Ligand | Input SMILES | Canonical SMILES (RDKit) |
|--------|--------------|-------------------------|
| LI | `CN(CCCCCCCC)C(=O)COCC(=O)N(C)CCCCCCCC` | `CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC` |
| LII | `CN(C)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC` | `CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(C)C` |

### Key Observation

The canonical SMILES are **different**, confirming:
- **Not the same molecule** (same canonical SMILES would mean identical connectivity)
- **Constitutional isomers** (same formula C22H44N2O3, different atom connectivity)

### Descriptor Differences

| Descriptor | LI | LII | Same? |
|------------|----|-----|-------|
| MolWt | 384.605 | 384.605 | ✓ |
| BertzCT | 340.569 | 356.569 | ✗ |
| BalabanJ | 3.680 | 4.183 | ✗ |

The different BertzCT and BalabanJ values confirm that RDKit sees them as **topologically distinct** molecules, consistent with constitutional isomerism.

### Visual Check Limitation

The PDF Figure 1(b),(c) shows structural diagrams, but:
- No bond angles, lengths, or coordinates provided
- No stereochemical labels
- No spectral data (NMR, MS) in the figure itself

Therefore, the "visual check" claim is **L1 evidence only**. The structural identity relies on:
1. The SMILES interpretation of the image
2. RDKit validation that these are valid constitutional isomers
3. The consistency of the SMILES with the textual description in the paper

**Recommendation:** For L3 admission, the package should require orthogonal validation (e.g., 1H NMR integration ratios confirming N-substitution pattern, or elemental analysis matching calculated values).

---

## Files Verified

- `audit/liu2022_table1_D_condition_aware.csv` vs PDF `d1ra07020g.pdf` p.3  
- `audit/liu2022_structure_verification.csv` vs PDF `d1ra07020g.pdf` p.2 (Fig. 1)  
- `audit/chen2020_transcription_audit_44.csv` vs PDF `Chen2020_ICA_119928.pdf` pp.5, 8, 9  
- `audit/chen2020_replicate_scope.csv` vs Methods sections in PDF  
- `audit/mowafy2014_table1_D_transcribed.csv` vs PDF `Mowafy2014_SPT_128_18-24.pdf` p.3  
- `audit/TODGA_THDGA_cross_source_conflict.csv` vs PDFs above
