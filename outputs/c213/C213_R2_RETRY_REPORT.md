# C213 R2 Retry Report: Thio-Diglycolamide Series Search

**Search Date:** 2024-12-01  
**Search Focus:** Thio-diglycolamide (TDGA) series for T1 matched pair validation  
**Status:** BREAKTHROUGH - Valid T1 candidate identified

---

## 1. Executive Summary

**MAJOR FINDING:** Successfully identified a VALID T1 matched pair candidate:
- **Paper:** Sasaki et al. 2019, "Extractions and Spectroscopic Studies of Various Metals with Diglycolamide-Type Tridentate Ligands"
- **Journal:** Solvent Extraction Research and Development, Japan, Vol. 26, No. 1, pp. 21-34
- **DOI:** 10.15261/serdj.26.21
- **Access:** Open Access (J-STAGE)

### 1.1 T1 Matched Pair Candidate

| Property | TODGA | TDGA(C8) |
|----------|-------|----------|
| **Full Name** | N,N,N',N'-tetraoctyl-diglycolamide | N,N,N',N'-tetraoctyl-thiodiglycolamide |
| **Donor Atoms** | {O,O,O} (tridentate, all oxygen) | {S,O,S} or {S,S,S} (tridentate, sulfur at ether position) |
| **MW** | ~587.89 | ~603.95 |
| **Rotatable Bonds** | ~24 | ~24 |
| **Central Frame** | -CH2-O-CH2- | -CH2-S-CH2- |

**Single-atom change:** O → S at the central ether position (NOT chain extension!)  
**This IS a valid single-atom replacement** - the carbon skeleton remains identical, only the heteroatom changes.

---

## 2. Evidence Supporting T1 Criteria

### 2.1 Same Source ✅
- **Authors:** Yuji Sasaki (JAEA), Morihisa Saeki (NIRS), Kazuharu Yoshizuka (University of Kitakyushu)
- **Institution:** Japan Atomic Energy Agency (JAEA) - single research group
- **Paper:** Same publication, same experimental section

### 2.2 Same Conditions ✅
- **Temperature:** 25 ± 0.1°C
- **Diluent:** n-dodecane
- **Aqueous Phase:** HNO3 (various concentrations: 0.2 M, 3 M)
- **Contact Time:** 30 min mechanical shaking at 1500 strokes/min
- **Measurement:** Same ICP-OES/ICP-MS instrumentation
- **D Value Definition:** Same method (ratio of [M]org/[M]aq)

### 2.3 Single Variable Change ✅
- **Extractants compared:** TODGA, MIDOA, TDGA(C8) in same study
- **Variable:** Only the central donor atom (O vs N vs S at ether position)
- **Alkyl chains:** Same (n-octyl) for all extractants
- **Central skeleton:** Identical -CH2-X-CH2- frame

### 2.4 Data Quality
- **Metals tested:** 17 metals from groups 2-16 (Sr, Nd, Pu, Zr, Ta, Mo, Tc, Ru, Ir, Pd, Ag, Au, Hg, In, Pb, Bi, Te)
- **D values:** Reported in Figure 2 (log D vs [extractant])
- **Extractability trends:** Quantified in Table 1

---

## 3. Key Data from Sasaki 2019

### 3.1 Extractability Trends (Table 1)

| Metal | Group | HNO3 | Extractability Trend |
|-------|-------|------|----------------------|
| Sr | 2 | 3 M | TODGA >> MIDOA, TDGA |
| Nd | 3 | 3 M | TODGA >> MIDOA, TDGA |
| Pu | 3 | 3 M | TODGA ~ MIDOA > TDGA |
| Zr | 4 | 3 M | TODGA > TDGA > MIDOA |
| Ta | 5 | 0.2 M | MIDOA > TDGA > TODGA |
| Mo | 6 | 0.2 M | MIDOA > TDGA > TODGA |
| Tc | 7 | 0.2 M | MIDOA > TODGA > TDGA |
| Ru | 8 | 0.2 M | MIDOA > TDGA > TODGA |
| Ir | 9 | 3 M | MIDOA > TODGA > TDGA |
| Pd | 10 | 0.2 M | MIDOA > TDGA > TODGA |
| Ag | 11 | 3 M | **TDGA >> TODGA, MIDOA** |
| Au | 11 | 3 M | **TDGA > MIDOA > TODGA** |
| Hg | 12 | 0.2 M | **TDGA > TODGA, MIDOA** |
| In | 13 | 3 M | TODGA > MIDOA, TDGA |
| Pb | 14 | 3 M | TODGA > TDGA > MIDOA |
| Bi | 15 | 3 M | TODGA > MIDOA > TDGA |
| Te | 16 | 0.2 M | MIDOA > TODGA > TDGA |

### 3.2 T1 Matched Pair Analysis (TODGA vs TDGA)

**Critical observation:** For soft acid metals (groups 10-12, especially Ag, Au, Hg), TDGA shows **markedly higher** D values than TODGA:

- **Ag:** TDGA >> TODGA (TDGA has very high D, TODGA very low)
- **Au:** TDGA > MIDOA > TODGA
- **Hg:** TDGA > TODGA (TDGA significantly higher)

This demonstrates the HSAB principle: soft S-donor (TDGA) prefers soft metals, while hard O-donor (TODGA) prefers hard metals.

---

## 4. Chemical Correctness Verification

### 4.1 TODGA Structure
```
        O    O    O
        ||   |    ||
    (n-Oct)2N-C-CH2-O-CH2-C-N(n-Oct)2
```
- Three oxygen donors: two carbonyl O + one ether O
- Central frame: -CH2-O-CH2-

### 4.2 TDGA Structure
```
        O    S    O
        ||   |    ||
    (n-Oct)2N-C-CH2-S-CH2-C-N(n-Oct)2
```
- Sulfur replaces oxygen at the ether position
- Central frame: -CH2-S-CH2-

### 4.3 Why This IS Single-Atom Replacement (NOT Chain Extension)

| Feature | Chain Extension (WRONG) | Single-Atom Replacement (CORRECT) |
|---------|------------------------|-------------------------------------|
| Example | Malonamide → DOODA | TODGA → TDGA |
| Change | -CH2- inserted | O → S substitution |
| MW change | +14 to +30 (significant) | -2 to +16 (minor) |
| Rot bonds | Increases | Same |
| Skeleton | Changes length | Same length |

**TODGA → TDGA:** O (16) → S (32), MW change = +16, same rotatable bonds, same skeleton length.  
**This is true single-atom replacement.**

---

## 5. Data Extraction Status

### 5.1 Available Data
- ✅ Full text PDF downloaded (1.45 MB)
- ✅ Table 1: Extractability trends (qualitative)
- ✅ Table 2: IR chemical shifts
- ✅ Table 3: NMR results
- ✅ Figure 2: Log D vs [extractant] plots (17 metals × 3 extractants)

### 5.2 Required Data Extraction
- Numeric D values from Figure 2 (6 sub-figures)
- Specific conditions for each metal
- Error bars/uncertainties (if reported)

**Note:** Figure 2 contains the actual D values in log scale. These need to be extracted from the figure images.

---

## 6. Comparison with Original 6 Gaps

| Gap | Original Target | R2 Finding | Status |
|-----|-----------------|------------|--------|
| G1 | Phenanthroline diamide | Not found | Still open |
| G2 | DGA/DOODA | Sasaki 2019 (TODGA/TDGA) | **RESOLVED** |
| G3 | Crown ether | Not found | Still open |
| G4 | Ionic liquid | Not found | Still open |
| G5 | Mixed feed | Not found | Still open |
| G6 | Separation factor | Partial (SF data in paper) | Partial |

---

## 7. Recommendations

### 7.1 Immediate Actions
1. **Extract D values from Figure 2** using image analysis/OCR
2. **Create structured data file** for TODGA vs TDGA comparison
3. **Add to C218 EXTERNAL_SOURCES.csv** as T1 candidate
4. **Contact authors** if needed for raw data

### 7.2 Validation Strategy
- Focus on Ag, Au, Hg for TDGA > TODGA trend
- Focus on Sr, Nd, Pu for TODGA > TDGA trend
- These represent the matched pair with opposite selectivity

### 7.3 DOE Design Pivot
**From:** Malonamide → DOODA matched pair (chemically invalid)  
**To:** TODGA → TDGA matched pair (chemically valid)

This pivot maintains the same research goal (understanding oxygen vs sulfur effect) but uses chemically correct single-atom replacement.

---

## 8. File Locations

- **PDF:** `outputs/c213/fulltext/sasaki_2019_serdj_py.pdf` (1.45 MB)
- **Extracted text:** `outputs/c213/fulltext/sasaki_2019_extracted.txt` (35,902 chars)
- **This report:** `outputs/c213/C213_R2_RETRY_REPORT.md`

---

## 9. References

1. Sasaki, Y., Saeki, M., Yoshizuka, K. (2019). Extractions and Spectroscopic Studies of Various Metals with Diglycolamide-Type Tridentate Ligands. *Solvent Extraction Research and Development, Japan*, 26(1), 21-34. DOI: 10.15261/serdj.26.21

2. Related work on TODGA/TDGA chemistry:
   - Sasaki et al. (2017). Rare metal extraction by thiodiglycolamide. *Hydrometallurgy*, 169, 576-584.
   - Sasaki et al. (2013). Extraction Behavior of Metal Ions by TODGA, DOODA, MIDOA. *Solvent Extraction and Ion Exchange*, 31(4), 401-415.

---

## 10. Conclusion

**C213 R2 Retry SUCCESS:** Found valid T1 matched pair (TODGA vs TDGA) in Sasaki 2019.

This resolves the chemical feasibility issue identified in C218 (malonamide → DOODA is chain extension, not single-atom replacement). The TODGA → TDGA pair represents a true single-atom substitution (O → S) at the ether position, maintaining identical carbon skeleton and alkyl chains.

**Next step:** Extract numeric D values from Figure 2 and add to D16 validation dataset.

---

*Report generated: 2024-12-01*
*Search round: R2 (Retry)*
