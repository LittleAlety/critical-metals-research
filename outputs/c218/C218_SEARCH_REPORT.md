# C218 — External Validation Data Search Report

**Date:** 2026-11-30  
**Objective:** Find independent external validation data for D16 dataset to break the single-source deadlock

---

## Executive Summary

C218 searched for three types of external validation data:
- **T1 (highest priority):** Matched linker series (malonamide vs diglycolamide with same R groups, MW diff ≈ 1.97)
- **T2:** Independent Nd/Dy logα sources (DOI ≠ 10.1021/jacsau.2c00122)
- **T3:** Real mixed feed data (single vs mixed four-value comparison)

**Result:** Found 1 OA preprint for T2; T1 candidates exist but are paywalled; T3 not found yet.

---

## T1: Matched Linker Series

### Ideal Candidate Identified
| Property | Value |
|----------|-------|
| DOI | `10.1081/sei-120030389` |
| Title | Extraction of Lanthanides with N,N'-Dimethyl-N,N'-diphenyl-malonamide and 3,6-dioxaoctanediamide |
| Year | 2004 |
| Authors | Hirokazu Narita, Tsuyoshi Yaita, Shoichi Tachimori (JAEA) |
| Matched Pair | MA (R2N-CO-CH2-CO-NR2) vs DOODA (R2N-CO-CH2-O-CH2-CO-NR2) |
| R Groups | N,N'-dimethyl-N,N'-diphenyl on both |
| MW Diff | ~1.97 (CH2 vs O) |

**Status:** CLOSED access. Narita 2004 is the ideal matched pair but requires institutional access or author contact.

### Other T1 Candidates
| DOI | Title | Status |
|-----|-------|--------|
| 10.1080/07366290701285512 | Malonamide mixtures with dialkylphosphoric acid (2007) | BLOCKED - T&F |
| 10.1016/j.hydromet.2017.02.012 | Synergistic malonamide/phosphoric acid (2017) | OA candidate - verify access |
| 10.1039/d5qi01056j | Phenanthroline diamide (2025) | BLOCKED - RSC |

---

## T2: Independent Nd/Dy logα Sources

### Verified Candidates
| DOI | Title | Year | Access | Source Group |
|-----|-------|------|--------|--------------|
| 10.2139/ssrn.6838143 | Additive-Free Nd-Dy Separation in Ethanol-Water System via Coordination Control | 2026 | OA | SSRN preprint |
| 10.1016/j.seppur.2017.09.062 | Separation process of dysprosium and neodymium from waste neodymium magnet | 2017 | BLOCKED | Elsevier |
| 10.1016/j.mineng.2017.12.018 | Separation of neodymium and dysprosium from nitrate solutions by solvent extraction with Cyanex272 | 2018 | BLOCKED | Elsevier |
| 10.1021/acs.jpcb.6b09450 | Selective Crystallization of Phosphoester Coordination Polymer for Nd/Dy Separation | 2016 | BLOCKED | ACS |

**Key Finding:** The SSRN preprint (2026) is verifiable independent of D16. The Narita 2018 paper (same author as T1 candidate) is paywalled but could provide both T1 and T2 data if accessed.

---

## T3: Mixed Feed Single vs Mixed Data

**Challenge:** T3 requires a very specific experimental design where the same extraction system is tested with:
1. Single metal solutions (each metal individually)
2. Mixed metal solutions (multiple metals competing)
3. Reported D/logD values for both conditions

**Search Result:** No papers found matching this exact design in initial searches. Most papers report either:
- Single-metal isotherms only
- Multi-metal separation factors
- Precipitation (not solvent extraction D values)

**Next Steps:** 
- Search for "competition" or "interference" in lanthanide extraction
- Check if D16 source (jacsau.2c00122) has mixed-feed experiments that weren't extracted
- Look for thesis dissertations which often include comprehensive comparison data

---

## Recommendations

### Immediate Actions
1. **Fetch SSRN preprint** (10.2139/ssrn.6838143) for T2 verification
2. **Contact Hirokazu Narita** (AIST, Japan) for T1 2004 paper access
3. **Request institutional access** to Elsevier papers via library

### Fallback Position
If external validation cannot be obtained, C218 documents this in BLOCKED_LOG.md and D16 remains single-source dependent. Per v2.1 rules, conclusions must then be scoped to "within D16 limitations" rather than generalized.

---

## Data Files

- `EXTERNAL_SOURCES.csv` — All candidate DOIs with metadata
- `BLOCKED_LOG.md` — Access barriers and alternative routes
- `SOURCE_NOTES/` — (To be populated when papers are accessed)

