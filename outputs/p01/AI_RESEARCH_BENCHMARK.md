# AI Research Benchmark 2026

> Generated: 2026-11-29T16:20:36Z

## Three Critical 2026 AI Works Verification

### 1. MARIS (764 points / 20 systems)
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.17632/v2ntys72b6.1 | Mendeley Data |
| **Access** | Open Access (CC BY 4.0) | Verified via API |
| **Data points** | 764 | Dataset metadata |
| **Systems** | 20 | Dataset metadata |
| **Source DOI list** | ❌ Not available | Landing page inspection |
| **Verification status** | PARTIAL | Counts verified; source provenance blocked |

### 2. R07 (Krishna 2026) — 1,202 points, active learning
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.1021/acsomega.6c07482 | ACS Omega |
| **Access** | Open Access | Europe PMC |
| **Data points** | 1,202 | Abstract + SI |
| **Ligands** | 93 | Abstract |
| **Lanthanides** | 14 | Abstract |
| **Literature sources** | 45 | Abstract |
| **Source DOI list** | ✅ In SI | ao6c07482_si_001.pdf |
| **Model** | Random Forest | Paper text |
| **R² (RF)** | 0.94 | Paper text |
| **RMSE** | 0.33 | Paper text |
| **Leakage-controlled CV** | R² 0.20 to -0.03 | Paper text |
| **Verification status** | HIGH | Source list extractable |

### 3. R08/R09 (Zhang 2025) — CatBoost, 3,343 points
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.1016/j.jre.2025.09.016 | Journal of Rare Earths |
| **Access** | ❌ PAYWALLED | Verified blocked |
| **Data points** | 3,343 | Abstract only |
| **Model** | CatBoost | Abstract |
| **R²** | 0.96 | Abstract |
| **Source DOI list** | ❌ Not accessible | Paywalled |
| **Verification status** | BLOCKED | Cannot verify without access |

---

## Dataset Overlap Assessment

| Dataset Pair | Overlap Likelihood | Evidence | Can Verify? |
|---|---|---|---|
| MARIS ↔ R07 | **HIGH** | R07 uses Liu 2022; MARIS likely overlaps | ❌ MARIS sources not extractable |
| R07 ↔ R08/R09 | **UNKNOWN** | R08 paywalled | ❌ No |
| MARIS ↔ R08/R09 | **UNKNOWN** | Both may use common sources | ❌ No |

**Critical Conclusion**: **Cannot confirm independence of any pair.** All three likely share common literature sources (1990s–2020s rare earth extraction studies).

---

## Method Comparison

| Feature | MARIS | R07 (Krishna 2026) | R08/R09 (Zhang 2025) |
|---|---|---|---|
| Data Points | 764 | 1,202 | 3,343 |
| Train/Test Split | Not reported | Group CV (leakage-controlled) | Not reported |
| Source Transparency | Medium | High (SI has 45 DOIs) | Unknown |
| Independent Validation | Possible | Yes (4 prospective) | No |
| Code Available | Unknown | Yes | Unknown |
| Paywall | No | No | **YES** |

---

## What Each Work Cannot Do

1. **MARIS**: Cannot predict; cannot provide source DOI list; cannot verify independence from R07
2. **R07**: Cannot extrapolate to new families (trained on mostly phosphoric acids + amides); cannot separate kinetic vs. thermodynamic contributions
3. **R08/R09**: Cannot be verified at all (paywalled); claimed R²=0.96 but no leakage control details accessible

---

## Gaps in Current AI Work

1. **No cross-dataset validation**: Each study validates on its own test set; no study uses another as independent holdout
2. **Source overlap unclear**: Without DOI-level audit, cannot confirm independence
3. **Paywall blocks verification**: R08/R09 cannot be independently verified
4. **Condition coverage**: No study reports full condition matrix coverage (pH, T, O/A, concentration)
5. **Family generalization untested**: No explicit family-leave-out validation in any 2026 work
