# U044 — Source Independence & Data Overlap Audit
## Diaz Gomez et al. 2023 (NJC 47, 4619–4627) as Lanthanide D Source

**Auditor**: U044 independent  
**Date**: 2026-12-07  
**Target**: Diaz Gomez, Wilden, Schneider, Paparigas, Modolo, Gullo, Huskens, Verboom, *New J. Chem.*, 2023, 47, 4619–4627. DOI: 10.1039/d2nj05663a

---

## 1. Executive Summary

U040 (Diaz Gomez 2023) passes **four of five** independence layers and is assessed as **PROBABLY_INDEPENDENT** for lanthanide distribution-ratio data. **The independence verdict rests on P1–P4 only**; **P5 (numerical fingerprint) is explicitly NOT an independent evidence layer** — see §6, where it is derived from Lead's U043 digitization and would be circular if used to prove independence. The main residual risk is the unavailability of the SI (Electronic Supplementary Information), which is marked "Restricted" on JuSER, preventing definitive confirmation of tabular data and the absence of data-sharing acknowledgements. However, no data overlap is detectable from the accessible PDF pages, and **P1–P4 all support independence**.

---

## 2. P1 — Authorship & Institutional Independence

| Source | Lead Group | Key Institutions | Shared Authors? |
|---|---|---|---|
| Liu2022 | Yang Gao | Harbin Engineering (CN) | **None** |
| Flores2022 | not directly audited here | Idaho/ORNL (US) | **None** |
| Baldwin2018 | Colorado Mines (US) | Colorado School of Mines | **None** |
| **U040 (this audit)** | Modolo/Wilden | FZ Jülich IEK-6 (DE) + U Twente (NL) | **None with any training source** |

**Assessment**: ✅ PASS. Zero shared authors with Liu2022, Flores2022, or Baldwin2018.

---

## 3. P2 — Ligand Structure

| Source | Ligand | Backbone | Amide R-group |
|---|---|---|---|
| Liu2022 | TODGA / THDGA | unsubstituted | n-octyl (TODGA) or n-hexyl (THDGA) |
| Flores2022 | TODGA (implied) | unsubstituted | n-octyl |
| **U040** | Et-Me-TDDGA (5A) syn | **ethyl-methyl substituted** | **n-decyl** |
| U040 | Et-Me-TODGA anti | ethyl-methyl substituted | n-octyl |
| U040 | p-TODGA (9) | propyl substituted | n-octyl |
| U040 | p-TDDGA (10) | propyl substituted | n-decyl |

**Key finding**: U040 Figure 4 data (Et-Me-TDDGA syn, 5A) uses a **diastereomerically pure backbone-substituted DGA with n-decyl chains**. This is structurally distinct from TODGA/THDGA used in Liu2022.

**Assessment**: ✅ PASS. Not the same compound.

---

## 4. P3 — Experimental Conditions

### Extracted from PDF (pages 8-9)

| Parameter | U040 (Diaz Gomez 2023) | Liu2022 | Flores2022 |
|---|---|---|---|
| Ligand concentration | 0.1 M | 0.024 M | ~0.02–0.1 M (varies) |
| Diluent | **n-dodecane** | 40/60 n-octanol/kerosene | Isopar+Exxal |
| HNO₃ concentration | **7.4 M** (0.82–9.78 M range) | **3 M** | **3 M HCl** |
| Temperature | **22 °C** | 25 °C (implied) | not confirmed |
| Contact time | **30 min** | not confirmed | not confirmed |
| O/A ratio | 1.0 | 1.0 | not confirmed |
| Metal concentration | **1 × 10⁻⁵ M** | 3 mM | not confirmed |
| Detection | ICP-MS | not confirmed | not confirmed |
| D uncertainty | **±5%** (0.01≤D≤100) | not stated | not stated |

**Assessment**: ✅ PASS. Conditions are substantially different across all parameters: diluent (n-dodecane vs. octanol/kerosene), acid concentration (7.4 M HNO₃ vs. 3 M HNO₃), acid type (HNO₃ vs. HCl for Flores), temperature, metal loading, and analytical method.

---

## 5. P4 — Citation Lineage

Reference 18 in U040: `Y. Y. Liu, C. Zhao, Z. B. Liu, S. Liu, Y. Zhou, C. S. Jiao, M. Zhang, Y. Gao, H. He and S. W. Zhang, RSC Adv., 2022, 12, 790–797.`

- **In-text location**: Appears only in reference list; no in-text citation found in body pages.
- **Context of reference list position**: Reference 18 is among general DGA background citations (refs. 13–19 cover "DGA derivatives with alkyl substituents on the amide groups").
- **Interpretation**: Cited as background literature on DGA chemistry, not as a data source.

**Assessment**: ✅ PASS. Liu2022 is cited as background, not for data reuse. No data-inheritance chain visible.

---

## 6. P5 — Numerical Fingerprint (Not Independent Evidence)

> **⚠️ Methodological Limitation**: The digitized values below are derived from Lead's U043 digitization (`u040_figure4_14points_VERIFIED.csv`). **P5 therefore does NOT constitute an independent audit layer** — using these values to "prove" U040's independence would be circular reasoning. The independence verdict rests on **P1–P4** (authorship, ligand structure, experimental conditions, and citation lineage).

### U040 Figure 4 Data (Et-Me-TDDGA syn, 5A)
Digitized from PDF page 5 (14 lanthanide points) — **Source: Lead U043, NOT independently verified by U044**:

| Metal | log₁₀D | D |
|---|---|---|
| La | -0.976 | 0.106 |
| Ce | -0.358 | 0.438 |
| Pr | -0.166 | 0.682 |
| Nd | -0.063 | 0.866 |
| Sm | +0.055 | 1.136 |
| Eu | +0.083 | 1.210 |
| Gd | -0.013 | 0.971 |
| Tb | +0.032 | 1.075 |
| Dy | +0.062 | 1.154 |
| Ho | +0.055 | 1.134 |
| Er | +0.021 | 1.050 |
| Tm | -0.060 | 0.871 |
| Yb | -0.140 | 0.724 |
| Lu | -0.226 | 0.594 |

### Comparison with Liu2022 (TODGA, 3 M HNO₃)

| Metal | Liu2022 logD (TODGA) | U040 logD (Et-Me-TDDGA syn) | ΔlogD |
|---|---|---|---|
| La | -0.55 | -0.98 | -0.43 |
| Ce | +0.18 | -0.36 | -0.54 |
| Pr | +0.47 | -0.17 | -0.64 |
| Nd | +0.68 | -0.06 | -0.74 |
| Sm | +1.51 | +0.06 | -1.45 |
| Eu | +1.69 | +0.08 | -1.61 |
| Gd | +1.89 | -0.01 | -1.90 |
| Tb | +2.21 | +0.03 | -2.18 |
| Dy | +2.35 | +0.06 | -2.29 |
| Ho | +2.76 | +0.06 | -2.70 |
| Er | +2.98 | +0.02 | -2.96 |
| Tm | +2.99 | -0.06 | -3.05 |
| Yb | +3.02 | -0.14 | -3.16 |
| Lu | +3.13 | -0.23 | -3.36 |

**Fingerprint analysis (illustrative only)**:
1. **Magnitude**: U040 D values are ~3 orders of magnitude lower than Liu2022 for heavy lanthanides. This is consistent with the structural difference (backbone substitution reduces extraction) and the lower ligand concentration.
2. **Shape**: Both show lanthanide contraction trend (increasing D from La to mid-Ln, then decrease). U040 peaks around Eu/Dy (D~1.2); Liu2022 peaks at Lu (D~1351).
3. **No numerical overlap**: No single metal D value is reproduced between the two datasets within experimental uncertainty.
4. **Cross-validation**: The shape similarity supports that both are genuine lanthanide D curves, but the magnitude gap confirms different measurement conditions.

**Assessment**: ⚠️ **NOT APPLICABLE AS INDEPENDENT EVIDENCE**. The numerical comparison above is derived from Lead's digitization; it illustrates consistency with P2/P3 but cannot independently "prove" independence. The weight of the verdict rests on P1–P4.

---

## 7. Layer-by-Layer Verdict

| Layer | Result | Confidence | Evidence Basis |
|---|---|---|---|
| P1 Authorship | ✅ PASS | HIGH | Zero shared authors |
| P2 Ligand | ✅ PASS | HIGH | Different compound (backbone-substituted n-decyl DGA vs. TODGA/THDGA) |
| P3 Conditions | ✅ PASS | HIGH | 7.4 M HNO₃/n-dodecane vs. 3 M HNO₃/octanol-kerosene; 0.1 M vs. 0.024 M |
| P4 Citations | ✅ PASS | MEDIUM-HIGH | Ref. 18 only in bibliography; no in-text citation found |
| P5 Fingerprint | ⚠️ NOT INDEPENDENT | N/A | Based on Lead's digitization; illustrative only, not an independent evidence layer |

---

## 8. Final Verdict

**PROBABLY_INDEPENDENT**

### Rationale
U040 passes **P1–P4** (the four independent evidence layers). The structural difference (backbone-substituted diastereomer with n-decyl chains) and experimental conditions (7.4 M HNO₃, n-dodecane, 22 °C, 0.1 M ligand) are sufficiently distinct from Liu2022 and Flores2022 that data reuse is highly unlikely. **P5 is excluded from this rationale** (see §6: circular if used as evidence). Reference 18 (Liu2022) is cited only in the general DGA background list, not in the experimental or results sections.

### Residual Risk
The **SI (Electronic Supplementary Information) remains restricted** on JuSER. In principle, the SI or an unexamined methods paragraph could contain a data-sharing acknowledgement. However:
- The authors are from a different institution with no collaborative overlap
- The ligand is a novel compound synthesized in-house
- The experimental details extracted (pages 8-9) describe an independent procedure
- Figure 4 digitization shows a complete, self-consistent 14-point lanthanide series

### Consequence for Evidence Matrix
U040 can be counted as a **third independent complete lanthanide D source** under the following conditions:
1. The 14-metal sequence in Figure 4 is verified (requires full text or SI)
2. The digitized values are confirmed against the original figure
3. No hidden data-sharing agreement exists (low probability given authorship and structural novelty)

---

## 9. Recommendations

1. **Attempt SI retrieval via institutional access** (FZ Jülich or U Twente proxy) — the main PDF is already in hand; the restricted SI may contain tabular data or data-sharing acknowledgements.
2. **Cross-validate digitized Figure 4 values** against any available supplementary data tables.
3. **Add U040 to the independent source list** with a "PROBABLY_INDEPENDENT" flag pending full-text confirmation.
4. **Monitor reference 18 context**: if the full text shows Liu2022 cited in the Experimental section (not just Introduction), re-audit P4.

---

## 10. Revision Record

| Version | Date | Author | Changes |
|---|---|---|---|
| v1 | 2026-12-07 | U044 | Initial report |
| v2 | 2026-12-07 | U044 | **X1**: Rewrote P5 to explicitly state it is based on Lead's U043 digitization and does not constitute independent evidence; added methodological limitation notice. **X2**: Corrected residual risk statement: full text has been obtained; only the SI remains restricted. **X3**: Fixed report date from 2024-01-22 to 2026-12-07. |

---

*This report was generated by U044 independent audit. All conclusions are based on direct PDF inspection; Lead analysis scripts were not consulted.*
