# C213 T1 Follow-up: Sasaki 2019 Reference Analysis

**Date:** 2024-12-01  
**Task:** Verify if Sasaki 2019's cited references [26], [30], [31] contain TODGA vs TDGA data with ≥2 rare earths  
**Conclusion:** **NEGATIVE** — None contain matched T1 pair with multiple REEs

---

## 1. Reference Summary

| Ref | Citation | DOI | Extractants | Metal Coverage | Rare Earths? | TODGA vs TDGA? |
|-----|----------|-----|-------------|----------------|--------------|----------------|
| [26] | Sasaki 2017, *Hydrometallurgy* 169:576-584 | 10.1016/j.hydromet.2017.03.005 | TODGA, TDGA, MIDOA | Precious metals only | **NO** | YES (but no REEs) |
| [30] | Zhu 2004, *Anal. Chim. Acta* 527:163-168 | 10.1016/j.aca.2004.09.023 | TODGA only | 75 elements | Possible (trivalent ions mentioned) | **NO** (TODGA only) |
| [31] | Sasaki 2013, *Solvent Extr. Ion Exch.* 31:401-415 | 10.1080/07366299.2013.800431 | TODGA, DOODA, MIDOA, NTAamide | 74 metal ions | Unknown | **NO** (no TDGA) |

---

## 2. Detailed Analysis

### [26] Sasaki 2017 — Precious Metal Extraction

**Full Citation:** Sasaki, Y., Morita, K., Saeki, M., Hisamatsu, S., Yoshizuka, K. (2017). Precious metal extraction by N,N,N',N'-tetraoctyl-thiodiglycolamide and its comparison with N,N,N',N'-tetraoctyl-diglycolamide and methylimino-N,N'-dioctylacetamide. *Hydrometallurgy*, 169, 576-584.

**DOI:** [10.1016/j.hydromet.2017.03.005](https://doi.org/10.1016/j.hydromet.2017.03.005)

**OA Status:** CLOSED (Elsevier)

**Extractants:** TODGA, TDGA, MIDOA (matched series ✓)

**Metals Tested:**
- **Ag, Pd, Au, Hg** (precious metals only)
- **NO lanthanides** — explicitly stated as "precious metal extraction"

**Rare Earth Coverage:** 0 lanthanides

**T1 Matched Pair:** YES (TODGA vs TDGA) but **useless for REE selectivity**

**Conclusion:** Despite having the correct matched pair, this paper cannot contribute to REE pair selectivity validation because it doesn't test any lanthanides.

---

### [30] Zhu 2004 — TODGA Only

**Full Citation:** Zhu, Z.-X., Sasaki, Y., Suzuki, H., Suzuki, S., Kimura, T. (2004). Cumulative study on solvent extraction of elements by N,N,N',N'-tetraoctyl-3-oxapentanediamide (TODGA) from nitric acid into n-dodecane. *Analytica Chimica Acta*, 527(2), 163-168.

**DOI:** [10.1016/j.aca.2004.09.023](https://doi.org/10.1016/j.aca.2004.09.023)

**OA Status:** CLOSED (Elsevier)

**Extractants:** TODGA **only** (no TDGA, no MIDOA)

**Metals Tested:** 75 elements

**Abstract Quote:** "Trivalent and tetravalent ions with ionic radii of 87-113 and 83-94 pm, respectively, showed the D..."

**Rare Earth Coverage:** Likely includes some lanthanides (trivalent, ionic radii 87-113 pm matches REEs), but:
- **Only TODGA data** — no comparison extractant
- **Cannot form T1 matched pair**

**T1 Matched Pair:** NO (single extractant)

**Conclusion:** Even if it contains multiple REEs, without TDGA comparison, it cannot serve as T1 validation.

---

### [31] Sasaki 2013 — TODGA/DOODA/MIDOA/NTAamide (No TDGA)

**Full Citation:** Sasaki, Y., Tsubata, Y., Kitatsuji, Y., Sugo, Y., Shirasu, N., Morita, Y., Kimura, T. (2013). Extraction Behavior of Metal Ions by TODGA, DOODA, MIDOA, and NTAamide Extractants from HNO3 to n-Dodecane. *Solvent Extraction and Ion Exchange*, 31(4), 401-415.

**DOI:** [10.1080/07366299.2013.800431](https://doi.org/10.1080/07366299.2013.800431)

**OA Status:** CLOSED (Taylor & Francis)

**Extractants:** TODGA, DOODA, MIDOA, NTAamide

**Key Point:** **NO TDGA** in this paper — TDGA was synthesized later (first reported in 2017)

**Metals Tested:** 74 metal ions

**Rare Earth Coverage:** Unknown (likely includes some REEs given the scope)

**T1 Matched Pair:** NO (TDGA not yet synthesized in 2013)

**Conclusion:** This paper provides TODGA vs MIDOA/DOODA comparisons, but not TODGA vs TDGA.

---

## 3. Critical Finding

### The TDGA Timeline Problem

| Year | Paper | TDGA Status |
|------|-------|-------------|
| 2004 | Zhu [30] | Not yet synthesized |
| 2013 | Sasaki [31] | Not yet synthesized |
| 2017 | Sasaki [26] | First synthesis; tests on precious metals only |
| 2019 | Sasaki (SERDJ) | Full characterization; includes Nd (single REE) |

**Key Insight:** TDGA was developed specifically for precious metal extraction. The 2019 SERDJ paper that contains the matched TODGA/TDGA/MIDOA series only tested **one rare earth (Nd)** in addition to precious metals and other elements.

---

## 4. Conclusion for D16 Validation

### Can Sasaki 2019's matched series be used for REE pair selectivity?

**Answer: NO**

**Reasoning:**
1. T1 requires **same source, same conditions, single variable**
2. Sasaki 2019 provides this for TODGA vs TDGA ✓
3. But it only includes **one rare earth: Nd**
4. To calculate selectivity (e.g., SF_Dy/Nd = D_Dy / D_Nd), we need **at least 2 REEs**
5. Without Dy (or other REE) data, **no selectivity calculation is possible**

### What Sasaki 2019 CAN be used for:
- Validating O→S donor atom effect on **extraction strength** (hard vs soft acids)
- Confirming TODGA >> TDGA for hard metals (Sr, Nd, Pu)
- Confirming TDGA >> TODGA for soft metals (Ag, Au, Hg)
- HSAB principle validation

### What it CANNOT be used for:
- REE pair selectivity (Nd/Dy, Nd/La, etc.)
- Any quantitative selectivity factor calculations involving REEs

---

## 5. Updated Gap Status

| Gap | Description | Status | Rationale |
|-----|-------------|--------|-----------|
| G2 | DOODA / 二酰胺 / 单酰胺 与 DGA 对照 | **R2_PARTIAL** | TODGA/TDGA matched pair found but only covers 1 REE (Nd) — insufficient for selectivity |

**Note:** The status is downgraded from "R2_BREAKTHROUGH" to "R2_PARTIAL" because while the chemical matched pair exists, it cannot satisfy the REE pair selectivity requirement.

---

## 6. Recommendations

### Option A: Accept Limitation
- Use Sasaki 2019 for HSAB/qualitative validation only
- Acknowledge that T1 matched pair for REE selectivity is **not available** in this series
- Focus on Cyanex 272/302/301 series (if it has REE data)

### Option B: Search for TDGA + Multiple REEs
- Search for papers that test TDGA on multiple lanthanides (≥2)
- Contact authors (Sasaki group at JAEA) for unpublished data
- Check if TDGA has been tested on other REEs in later papers

### Option C: Alternative T1 Series
- Focus on Cyanex 272/302/301 series (phosphinic acids)
- These are commercially available and widely tested
- Check if any paper has Cyanex 272/302/301 with multiple REEs under same conditions

---

## 7. File Locations

- This report: `outputs/c213/T1_FOLLOWUP.md`
- Updated acquisition log: `outputs/c213/TARGETED_DATA_ACQUISITION.csv` (3 new entries)
- Updated gap analysis: `outputs/c213/GAP_ANALYSIS.md` (status revised)

---

## 8. Honest Assessment

**Original claim:** "Sasaki 2019 is a valid T1 matched pair for G2"  
**Revised assessment:** "Sasaki 2019 is a valid T1 matched pair **structurally**, but **fails the ≥2 REE requirement** for selectivity validation"

This is a critical distinction. The matched series exists and is chemically valid, but the specific metals tested don't meet the project's validation needs for REE selectivity.

The search for a valid T1 with ≥2 REEs continues.

---

*Report generated: 2024-12-01*  
*Status: Complete — negative finding documented*
