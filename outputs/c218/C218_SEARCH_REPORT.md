# C218 — External Validation Data Search Report

**Date:** 2026-11-30  
**Objective:** Find independent external validation data for D16 dataset to break the single-source deadlock

---

## Executive Summary

C218 searched for three types of external validation data:
- **T1 (highest priority):** Matched linker series — **T1a** = chain extension (MW diff ≈ +30, e.g. MA→DOODA); **T1b** = single-atom replacement (MW diff ≈ +1.97, e.g. CH₂→O)
- **T2:** Independent Nd/Dy logα sources (DOI ≠ 10.1021/jacsau.2c00122)
- **T3:** Real mixed feed data — **single_mixed_match** (四值齐备：D_A(single), D_B(single), D_A(mixed), D_B(mixed))

**Result:** 
- T1a candidates identified but inaccessible (paywalled); T1b **does not exist** in diamide family
- T2: 1 OA preprint (SSRN) verified but precipitation-based, not LLE
- T3: **NOT_FOUND** — no papers satisfy single_mixed_match 判据

---

## T1: Matched Linker Series

### Chemistry Correction (2026-11-30)

> **T1a (Chain Extension):** Malonamide → DOODA inserts −CH₂−O−, MW diff = **+30.026**
> **T1b (Single-Atom Replacement):** −CH₂− → −O− in diamide bridge would give anhydride R₂N−CO−O−CO−NR₂, which **does not exist** as stable diamide
>
> **结论：在二酰胺家族里，T1b 化学上不存在。** 可行替代是 `−CH₂− / −O− / −S−` 同骨架系列，但那需要另外检索。

### T1a Candidate (Chain Extension)

| Property | Value |
|----------|-------|
| DOI | `10.1081/sei-120030389` |
| Title | Extraction of Lanthanides with N,N'-Dimethyl-N,N'-diphenyl-malonamide and 3,6-dioxaoctanediamide |
| Year | 2004 |
| Authors | Hirokazu Narita, Tsuyoshi Yaita, Shoichi Tachimori (JAEA) |
| Matched Pair | MA (R2N-CO-CH2-CO-NR2) vs DOODA (R2N-CO-CH2-O-CH2-CO-NR2) |
| R Groups | N,N'-dimethyl-N,N'-diphenyl on both |
| MW Diff | **+30.026** (插入 −CH₂−O−) |
| rot_diff | +2 |

**Status:** BLOCKED (Taylor & Francis paywall)

### Other T1 Candidates

| DOI | Title | Status | mw_diff | Reason |
|-----|-------|--------|---------|--------|
| 10.1080/07366290701285512 | Malonamide mixtures with dialkylphosphoric acid (2007) | BLOCKED - T&F | NOT_A_MATCHED_PAIR | 协同体系，非 MA vs DOODA |
| 10.1016/j.hydromet.2017.02.012 | Synergistic malonamide/phosphoric acid (2017) | OA_CANDIDATE | NOT_A_MATCHED_PAIR | 协同体系，非 MA vs DOODA |
| 10.1039/d5qi01056j | Phenanthroline diamide (2025) | OA_CANDIDATE | DIFFERENT_SCAFFOLD | 芳香二酰胺，与 DGA 骨架不同 |

---

## T2: Independent Nd/Dy logα Sources

### Verified Candidates
| DOI | Title | Year | Access | Source Group | Data Type |
|-----|-------|------|--------|--------------|-----------|
| 10.2139/ssrn.6838143 | Additive-Free Nd-Dy Separation in Ethanol-Water System via Coordination Control | 2026 | OA (SSRN) | SSRN preprint | **PRECIPITATION** — not extraction |
| 10.1016/j.seppur.2017.09.062 | Separation process of dysprosium and neodymium from waste neodymium magnet | 2017 | BLOCKED | Elsevier |
| 10.1016/j.mineng.2017.12.018 | Separation of neodymium and dysprosium from nitrate solutions by solvent extraction with Cyanex272 | 2018 | BLOCKED | Elsevier |
| 10.1021/acs.jpcb.6b09450 | Selective Crystallization of Phosphoester Coordination Polymer for Nd/Dy Separation | 2016 | BLOCKED | ACS |

**Key Finding:** The SSRN preprint (2026) is verifiable independent of D16. The Narita 2018 paper (same author as T1 candidate) is paywalled but could provide both T1 and T2 data if accessed.

---

## T3: Mixed Feed Single vs Mixed Data

### T3 判据 (Single_Mixed_Match)

同一篇论文必须同时报告：
1. **金属 A 单独存在时的 D_A（single）**
2. **金属 B 单独存在时的 D_B（single）**
3. **A、B 同时存在时的 D_A（mixed）**
4. **A、B 同时存在时的 D_B（mixed）**

四值齐备才能算 `single_mixed_match`。**只有 separation factor 或只有 mixed 条件的不算。**

### Search Result: **NOT_FOUND**

| DOI | Title | Year | Status | Reason |
|-----|-------|------|--------|--------|
| 10.1039/d4gc01089b | Hanada 2024 DES | 2024 | NOT_FOUND | 报告 E% 和 SF，无 single-vs-mixed 四值 |
| 10.1021/acs.inorgchem.5c03477 | Shapiro 2026 DOTAM | 2025 | NOT_FOUND | 配位化学/晶体学研究，非萃取实验 |

**Key Finding:** 在现有文献中，**未找到**同时报告 single 和 mixed 条件下 per-metal D 值的论文。

**这符合 C212 预期结果**（现存数据中 T3 = 0 条），不是失败。

### Next Steps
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

## T2-C: Cyanex 272/301/302 Series

### Background

Diamide matched pair (T1) was ruled out chemically. New DOE design uses **Cyanex 272/301/302** series:
- Cyanex 272: {O,O} donor, MW 290.43
- Cyanex 302: {O,S} donor, MW 306.50
- Cyanex 301: {S,S} donor, MW 322.56

**Key advantage:** Same R groups, same rot count (6), single-variable O→S substitution.

### T2-C1: Same-Paper 272 vs 301 Comparison

| DOI | Title | Year | Metals | 272 vs 301 | Access | Note |
|-----|-------|------|--------|------------|--------|------|
| `10.4067/S0717-97072013000200032` | Study of lighter lanthanides with organophosphorus extractants | 2013 | La, Ce, Pr, Nd | YES | **OA_OBTAINED_BUT_SCANNED** | PDF obtained via scielo.conicyt.cl but scanned images only; no text layer; data not structured |
| `10.1080/07366299608918355` | Extraction of Am and lanthanides with Cyanex 272 and 301 | 1996 | Am, Eu, La, Nd | YES | BLOCKED | T&F paywall; SF_Am/Eu=200 reported |
| `10.1039/c5cp03100a` | Accurate quantum chemical modelling of Eu/Am/Cm extraction with Cyanex272 | 2015 | Eu, Am, Cm | YES | BLOCKED | Computational study, not experimental |

### T2-C2: Cyanex 302 Data Status

**302 data is scarce.** Only 2 papers found:
1. Jensen 2002 (Radiochim Acta) - all three extractants, but only La+Eu for lanthanides
2. Wu 2005 (JCIS) - Cyanex 302 only, La only

**Conclusion:** {O,S} intermediate point is not well characterized in literature.

### T2-C3: Mixed Feed Data

**Not yet assessed.** Need to check if any of the above papers include mixed-feed experiments.

### 诚实结论

**Cyanex 系列的同篇对照文献存在，但定量数据目前均未获取。**
- Basualto 2013：PDF 已下载，但是扫描件，无数值 D 可提取
- Zhu 1996 / Jensen 2002：付费墙，无法获取
- Cao 2015：计算模拟，非实验 D

**下一步：**
1. 尝试通过 `repositorio.uchile.cl` 获取 Basualto 2013 可读版本
2. 尝试 OpenAlex 定位 Jensen 2002 的 OA 副本
3. 若均失败，标记为「边界」并转向 D16 内部配对分析

---

## T2-C4: Cyanex 302 Quantitative Data Search

### Search Results (2026-11-30)

**Exhaustive search for Cyanex 302 + lanthanide D values:**

| Source | Metals | Data | Access |
|--------|--------|------|--------|
| Jensen 2002 (Radiochim Acta) | **Sm, Eu** | **YES** — distribution ratios for 272/301/302 | ❌ BLOCKED |
| Wu 2005 (JCIS) | La only | YES — D values for 302 only | ❌ BLOCKED |
| Basualto 2013 (J. Chil. Chem. Soc.) | La-Nd | 272+301 only, NO 302 | OA but scanned PDF |
| Zhu 1996 (Solvent Extr Ion Exch) | Eu, La, Nd | 272+301 only, NO 302 | ❌ BLOCKED |
| RSC Adv 2026 (PMC12766893) | Mn, Co, Ni, Zn | DTPhos (synthetic 301), NO lanthanides | OA |
| ACS Omega 2025 (PMC11447746) | Review | Mentions 302 in refs only | OA |
| RSC Adv 2021 (PMC9057479) | N/A | Atmospheric degradation, NO extraction data | OA |

**Key finding:** Jensen 2002 is the **ONLY** paper with Cyanex 302 + lanthanide D values (Sm, Eu).

### Honest Conclusion

> **Cyanex 302（{O,S} 中间点）的定量稀土萃取数据在可及文献中缺失。**
>
> 唯一含 302 定量数据的 Jensen 2002 仅覆盖 Sm 和 Eu（非 Nd/Dy），且为付费墙。
> 这意味着 DOE 三点递进设计 `{O,O}→{O,S}→{S,S}` 的中间点 **无完整稀土系列数据可对照**。

### Warning for USER_APPROVAL.md

> 「Cyanex 302（{O,S} 中间点）的定量稀土萃取数据在可及文献中缺失。
> 若执行三点递进实验，中间点无先验数据可对照；
> 建议或（a）把 302 作为独立新数据点（而非对照），或（b）接受两点对比的局限。」

---

## Methodological Appendix

### SciELO OA Access Trick

**Problem:** `scielo.cl` returns 403 for PDF downloads.

**Solution:** Use legacy domain `scielo.conicyt.cl`:
```
https://scielo.conicyt.cl/pdf/jcchems/v58n2/art32.pdf
→ 4.3 MB PDF obtained (Basualto 2013)
```

**Note:** This is an official old domain, not a mirror or bypass.

### OpenAlex OA Check Pattern

```bash
curl -s "https://api.openalex.org/works/https://doi.org/<DOI>" | python -c "
import json,sys; d=json.load(sys.stdin)
print('OA:', d.get('open_access', {}).get('is_oa'))
print('PDF:', d.get('open_access', {}).get('pdf_url'))
print('Landing:', d.get('open_access', {}).get('landing_page_url'))
"
```

**Caveat:** OpenAlex may show OA=True but provide no PDF URL (metadata-only).

---

## Data Files

- `EXTERNAL_SOURCES.csv` — All candidate DOIs with metadata
- `BLOCKED_LOG.md` — Access barriers and alternative routes
- `CYANEX_SOURCES.csv` — Cyanex series candidate DOIs
- `CYANEX_NOTES/` — Per-paper analysis
- `SOURCE_NOTES/` — (To be populated when papers are accessed)

