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

### Status: **CHEMISTRY CORRECTION APPLIED** — BLOCKED — No accessible data

> ⚠️ **CRITICAL CORRECTION (2026-11-30):** The Narita 2004 MA→DOODA transformation was initially classified as "single-atom replacement (CH₂ vs O, MW diff ~1.97)". This is **WRONG**. 
>
> **Actual transformation:** Malonamide → DOODA is **chain extension** inserting −CH₂−O− into the diamide backbone:
> - MA: R₂N−CO−CH₂−CO−NR₂ (MW ~275)
> - DOODA: R₂N−CO−CH₂−**O**−CH₂−CO−NR₂ (MW ~305)
> - MW difference: **+30.03**, rotational difference: **+2**
>
> True single-atom replacement (−CH₂− → −O−) in a diamide would give an **anhydride** (R₂N−CO−O−CO−NR₂), which **does not exist** as a stable diamide. See `SOURCE_NOTES/T1b_matched_pair_correction.md` for full analysis.

**T1a Candidate (Chain Extension):**
- **Narita 2004** (`10.1081/sei-120030389`): MA vs DOODA with same R groups (N,N'-dimethyl-N,N'-diphenyl)
- MW diff = **+30.026**（插入 −CH₂−O−，非单原子替换）
- **Access:** CLOSED — Taylor & Francis paywall
- **Alternative routes:** JAEA institutional repository, author contact (Hirokazu Narita, AIST)

**T1b Candidate Search (Single-Atom Replacement):**
- Searching for CH₂/O/S replacement in **non-diamide scaffolds**: crown ethers, thioethers, etc.
- **Thiodiglycolamide (TDGA):** R₂N−CO−CH₂−**S**−CH₂−CO−NR₂ exists but full data not yet found
- See `EXTERNAL_SOURCES.csv` for current candidates

**Other Candidates:**
- `10.1080/07366290701285512` — BLOCKED (T&F)
- `10.1016/j.hydromet.2017.02.012` — OA candidate, not yet accessed
- `10.1039/d5qi01056j` — BLOCKED (RSC, NO_PMCID)

### Why T1 Matters
The ideal matched pair for testing H_ether would have:
- Same backbone except one atom change (C→O or C→S)
- **T1a reality:** Chain extension (MA→DOODA) tests incremental spacer effect
- **T1b search:** Still seeking true single-atom replacement in alternative scaffolds

---

## T2: Independent Nd/Dy logα Sources

### Status: 1 OA candidate, 3 paywalled

**Verified Candidates:**

| DOI | Title | Year | Access | Relevance |
|-----|-------|------|--------|-----------|
| `10.2139/ssrn.6838143` | Additive-Free Nd-Dy Separation in Ethanol-Water System | 2026 | OA (SSRN) | **PRECIPITATION** — not extraction |
| `10.1016/j.seppur.2017.09.062` | Separation of Nd/Dy from waste magnets | 2017 | BLOCKED (Elsevier) | Solvent extraction, Cyanex272 |
| `10.1016/j.mineng.2017.12.018` | Nd/Dy separation from nitrate solutions | 2018 | BLOCKED (Elsevier) | Same author as T1 candidate |
| `10.1021/acs.jpcb.6b09450` | Selective crystallization for Nd/Dy separation | 2016 | BLOCKED (ACS) | Precipitation, not extraction |

**Key Finding:** 
- **SSRN preprint (2026):** Only accessible Nd/Dy separation source, but it's **precipitation-based** (coordination control → selective crystallization), NOT liquid-liquid extraction.
- **No accessible T2 sources:** All solvent extraction Nd/Dy logα data is paywalled.
- **Implication:** Cannot validate D16 Nd/Dy selectivity patterns with external LLE data.

---

## T3: Mixed Feed Single vs Mixed Data

### Status: **NOT_FOUND** — T3 判据未满足

> **T3 正确判据**（single_mixed_match）：同一篇论文必须同时报告
> ① 金属 A 单独存在时的 D_A（single）
> ② 金属 B 单独存在时的 D_B（single）
> ③ A、B 同时存在时的 D_A 和 D_B（mixed）
> 四值齐备才能算 `single_mixed_match`。只有 separation factor 或只有 mixed 条件的不算。

**Candidates Evaluated:**

| DOI | Title | Status | Reason |
|-----|-------|--------|--------|
| `10.1039/d4gc01089b` | Hanada 2024 DES | NOT_FOUND | DES 体系，报告 E% 和 SF，无 single-vs-mixed 四值 |
| `10.1021/acs.inorgchem.5c03477` | Shapiro 2026 DOTAM | NOT_FOUND | 配位化学/晶体学研究，非萃取实验 |

**Key Finding:** 在现有文献中，**未找到**同时报告 single 和 mixed 条件下 per-metal D 值的论文。这符合 C212 的预期结果（现存数据中 T3 = 0 条），不是失败。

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
| `EXTERNAL_SOURCES.csv` | ✅ **FINAL** | 11 candidates; corrected T1a/T1b classification; mw_diff 列填满；T3 标记为 NOT_FOUND |
| `BLOCKED_LOG.md` | ✅ Created | Access barriers documented |
| `C218_SEARCH_REPORT.md` | ✅ Updated | 补 T3 判据与 T1a/T1b 化学区别 |
| `SOURCE_NOTES/T1a_malonamide_dooda.md` | ✅ **NEW** | T1a 详细分析 |
| `SOURCE_NOTES/T1b_matched_pair_correction.md` | ✅ **FINAL** | 化学修正文档 |
| `C218_PROGRESS_SUMMARY.md` | ✅ **FINAL** | 本文件 |

---

## Summary of Findings

### ❌ T3: Mixed Feed Validation
- **T3 = NOT_FOUND:** 未找到同时报告 single 和 mixed 条件下 per-metal D 值的论文
- 这符合 C212 预期结果（现存数据中 T3 = 0 条）
- Hanada 2024 是 DES 体系，报告 E% 和 SF，不满足 single_mixed_match 判据

### ❌ T1: Matched Pair Validation  
- **Chemistry correction applied:** MA→DOODA is chain extension (T1a), not single-atom replacement
- **True T1b does not exist** in diamide family (would require anhydride)
- 3 个 T1a 候选中，2 个为协同体系（NOT_A_MATCHED_PAIR），1 个为不同骨架（DIFFERENT_SCAFFOLD）

### ❌ T2: Independent Nd/Dy logα
- **SSRN 6838143** verified: precipitation-based, NOT LLE
- No accessible sources for external Nd/Dy logα validation

### 最诚实的结论
> **在二酰胺家族里，「只差一个桥原子」的 matched pair 在化学上不存在。**
> 可行的替代是 `−CH₂− / −O− / −S−` 同骨架系列，但那需要另外检索。

---

## Final Deliverables

| File | Status | Contents |
|------|--------|----------|
| `EXTERNAL_SOURCES.csv` | ✅ **COMPLETE** | 12 candidates; T1a (Narita 2004, mw_diff=+30.026); T1b (NOT_FOUND); T1其他 (NOT_A_MATCHED_PAIR/DIFFERENT_SCAFFOLD); T2 (SSRN 6838143, precipitation-based); T3 (NOT_FOUND) |
| `C218_PROGRESS_SUMMARY.md` | ✅ **COMPLETE** | MW diff corrected to +30.026; T3 = NOT_FOUND; 最诚实结论 |
| `C218_SEARCH_REPORT.md` | ✅ **COMPLETE** | T3 判据、T1a/T1b 化学区别、更新后的候选列表 |
| `BLOCKED_LOG.md` | ✅ **COMPLETE** | SSRN 标记为 precipitation-based; T3 = NOT_FOUND |
| `SOURCE_NOTES/T1a_malonamide_dooda.md` | ✅ **NEW** | Narita 2004 详细分析 |
| `SOURCE_NOTES/T1a_mixture_phosphoric.md` | ✅ **NEW** | 协同体系分析 (NOT_A_MATCHED_PAIR) |
| `SOURCE_NOTES/T1a_phenanthroline_diamide.md` | ✅ **NEW** | 芳香二酰胺分析 (DIFFERENT_SCAFFOLD) |
| `SOURCE_NOTES/T1b_matched_pair_correction.md` | ✅ **COMPLETE** | 化学修正文档 |
| `SOURCE_NOTES/SSRN_6838143.md` | ✅ **NEW** | SSRN 论文验证 (precipitation-based) |
| `SOURCE_NOTES/T3_criteria.md` | ✅ **NEW** | single_mixed_match 判据 |

---

## Honest Conclusion

> **在二酰胺家族里，「只差一个桥原子」的 matched pair 在化学上不存在。**
> 
> Malonamide → DOODA 是链延长（+30.026 Da），不是单原子替换。
> 
> 真正的单原子替换（CH₂ → O）会产生酸酐（anhydride），这在化学上不稳定，无法作为萃取剂。
> 
> **可行的替代：** 搜索 `−CH₂− / −O− / −S−` 同骨架系列（冠醚、硫醚等），但那需要另外检索策略。
