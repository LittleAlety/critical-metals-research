# C218 Progress Summary — External Validation Data Search

**Date:** 2026-11-30  
**Status:** IN PROGRESS — 1 strong T3 candidate found, T1/T2 candidates identified but access limited

---

## Executive Summary

C218 searched for three types of external validation data to break the D16 single-source deadlock:
- **T1 (Matched Pair):** 4 candidates identified, all paywalled or inaccessible
- **T2 (Nd/Dy logα):** 4 candidates identified, 1 OA preprint available
- **T3 (Mixed Feed):** **1 strong candidate found** with direct comparison data

---

## T1: Matched Linker Series (malonamide vs diglycolamide)

### Status: BLOCKED — No accessible data

**Ideal Candidate:**
- **Narita 2004** (`10.1081/sei-120030389`): MA vs DOODA with same R groups (N,N'-dimethyl-N,N'-diphenyl)
- MW diff = 1.97 (CH₂ vs O)
- **Access:** CLOSED — Taylor & Francis paywall
- **Alternative routes:** JAEA institutional repository, author contact (Hirokazu Narita, AIST)

**Other Candidates:**
- `10.1080/07366290701285512` — BLOCKED (T&F)
- `10.1016/j.hydromet.2017.02.012` — OA candidate, not yet accessed
- `10.1039/d5qi01056j` — BLOCKED (RSC, NO_PMCID)

### Why T1 Matters
Malonamide (R2N-CO-CH2-CO-NR2) vs diglycolamide (R2N-CO-CH2-O-CH2-CO-NR2) is the cleanest matched pair for testing H_ether:
- Same backbone length
- Only difference: central atom (CH2 vs O)
- Exactly what W34 requires for "near scaffold, -CH2- vs -O-"

---

## T2: Independent Nd/Dy logα Sources

### Status: 1 OA candidate, 3 paywalled

**Verified Candidates:**

| DOI | Title | Year | Access | Relevance |
|-----|-------|------|--------|-----------|
| `10.2139/ssrn.6838143` | Additive-Free Nd-Dy Separation in Ethanol-Water System | 2026 | OA (SSRN) | Coordination control, not extraction |
| `10.1016/j.seppur.2017.09.062` | Separation of Nd/Dy from waste magnets | 2017 | BLOCKED (Elsevier) | Solvent extraction, Cyanex272 |
| `10.1016/j.mineng.2017.12.018` | Nd/Dy separation from nitrate solutions | 2018 | BLOCKED (Elsevier) | Same author as T1 candidate |
| `10.1021/acs.jpcb.6b09450` | Selective crystallization for Nd/Dy separation | 2016 | BLOCKED (ACS) | Precipitation, not extraction |

**Key Finding:** The SSRN preprint (2026) is the only currently accessible Nd/Dy separation source, but it's a coordination chemistry study, not solvent extraction.

---

## T3: Mixed Feed Single vs Mixed Data

### Status: **STRONG CANDIDATE FOUND**

**Hanada 2024** (`10.1039/d4gc01089b`, Green Chem 26:9671-9675)

**Why This Is Perfect for T3:**

1. **Direct comparison:** LLE (single metal) vs dissolution (mixed metal oxides)
2. **Separation factors reported:** SF_Nd/Dy = 4.0 (LLE) vs SF_Nd/Dy = 936 (dissolution)
3. **Same metals:** Nd and Dy tested in both systems
4. **Independent of D16:** Uses deep eutectic solvents (DES), completely different chemistry
5. **OA:** Full text available in Europe PMC (PMC13725688)

**Data Points:**
- LLE: E% for Nd(III), Dy(III), Fe(III), Co(II) at pH 1-3
- Dissolution: Nd₂O₃, Dy₂O₃, Fe₂O₃, CoO in HBTA/TBPO with additives
- SF values: Dy/Co = 785, Nd/Co = 312, Nd/Dy = 936 (with acetic acid)

**Limitations:**
1. Non-traditional extraction system (DES)
2. Only 4 metals (not full lanthanide series)
3. Some data in supplementary figures (S1-S6)
4. D values not explicitly reported (E% and SF only)

---

## Recommendations

### Immediate Priority
1. **Extract numeric values from Hanada 2024** figures for T3 analysis
2. **Contact Hirokazu Narita** for T1 2004 paper access
3. **Fetch SSRN preprint** for T2 verification

### Fallback Position
If T1 data remains inaccessible, C218 documents:
- H_ether hypothesis cannot be tested with external matched pair data
- D16 remains single-source for "no ether vs ether" comparison
- Per v2.1 rules, conclusions must be scoped to "within D16 limitations"

---

## Deliverables Created

| File | Status | Notes |
|------|--------|-------|
| `EXTERNAL_SOURCES.csv` | ✅ Updated | 10 candidates (4 T1, 4 T2, 2 T3) |
| `BLOCKED_LOG.md` | ✅ Created | Access barriers documented |
| `C218_SEARCH_REPORT.md` | ✅ Created | Initial search report |
| `SOURCE_NOTES/T3_Hanada2024.md` | ✅ Created | Detailed analysis of key T3 candidate |
| `C218_PROGRESS_SUMMARY.md` | ✅ Created | This file |

---

## Next Actions

1. Extract numeric SF/E% values from Hanada 2024 supplementary figures
2. Attempt to access Narita 2004 via institutional repository
3. Search for additional T2 candidates with full lanthanide D series
4. Continue T3 search for papers with explicit single-vs-mixed D comparisons
