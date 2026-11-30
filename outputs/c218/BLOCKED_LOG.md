# C218 Access Block Log

## Blocked T1 Sources (Matched Pair)

| DOI | Title | Reason | Alternative Routes |
|-----|-------|--------|-------------------|
| 10.1081/sei-120030389 | Extraction of Lanthanides with N,N'-Dimethyl-N,N'-diphenyl-malonamide and 3,6-dioxaoctanediamide (Narita 2004) | CLOSED access - Taylor & Francis paywall | JAEA institutional repository request; author contact (Hirokazu Narita, AIST) |
| 10.1080/07366290701285512 | Extraction of Lanthanides(III) and Am(III) by Mixtures of Malonamide and Dialkylphosphoric Acid (2007) | NO_PMCID - not in Europe PMC | Direct T&F access; institutional subscription |
| 10.1016/j.hydromet.2017.02.012 | Synergistic effect on lanthanides extraction by malonamide/dialkyl phosphoric acid | NO_PMCID - Elsevier | Direct Elsevier access; Sci-Hub (not permitted per v2.1 rules) |
| 10.1039/d5qi01056j | Phenanthroline diamide extraction (2025) | NO_PMCID - RSC | Direct RSC access |

## Blocked T2 Sources (Nd/Dy logα)

| DOI | Title | Reason |
|-----|-------|--------|
| 10.1016/j.seppur.2017.09.062 | Separation process of dysprosium and neodymium from waste neodymium magnet | Elsevier paywall |
| 10.1016/j.mineng.2017.12.018 | Separation of neodymium and dysprosium from nitrate solutions by solvent extraction with Cyanex272 (Narita 2018) | Elsevier paywall |
| 10.1021/acs.jpcb.6b09450 | Selective Crystallization of Phosphoester Coordination Polymer for Nd/Dy Separation | ACS paywall |

## Verified T2 Candidate (OA) — but NOT extraction

| DOI | Title | Status | Data Type |
|-----|-------|--------|-----------|
| 10.2139/ssrn.6838143 | Additive-Free Neodymium–Dysprosium Separation in Ethanol-Water System via Coordination Control (2026) | OA preprint via SSRN | **PRECIPITATION-BASED**: Selective crystallization in ethanol-water; NOT liquid-liquid extraction; no D/logD data |

## T3 Status: NOT_FOUND

**T3 判据（single_mixed_match）：** 同一篇论文必须同时报告
① D_A(single) ② D_B(single) ③ D_A(mixed) ④ D_B(mixed)

**候选论文评估：**

| DOI | Status | Reason |
|-----|--------|--------|
| 10.1039/d4gc01089b | NOT_FOUND | DES 体系，报告 E% 和 SF，无 single-vs-mixed 四值 |
| 10.1021/acs.inorgchem.5c03477 | NOT_FOUND | 配位化学/晶体学研究，非萃取实验 |

**结论：** 在现有文献中，**未找到**满足 T3 判据的论文。这符合 C212 预期结果（现存数据中 T3 = 0 条），不是失败。

**下一步：**
- 搜索 "competition" 或 "interference" 研究
- 检查 D16 原始数据是否有未提取的 mixed-feed 实验

---

## ⚠️ Critical Gap: Cyanex 302 ({O,S}) Quantitative Data Missing

**Context:** DOE design uses `{O,O} → {O,S} → {S,S}` progression:
- Cyanex 272: {O,O} — data abundant
- **Cyanex 302: {O,S} — quantitative lanthanide data MISSING**
- Cyanex 301: {S,S} — data abundant

**The ONLY paper with Cyanex 302 + lanthanide D values:**
- **Jensen 2002** (`10.1524/ract.2002.90.4_2002.205`)
- Tests: Sm, Eu (not Nd/Dy)
- Data: Distribution ratios for 272, 301, 302
- Status: **BLOCKED** (Radiochimica Acta paywall, De Gruyter)
- OpenAlex: OA=False, no OA locations found

**Why this is critical:**
Without 302 data, the three-point DOE progression cannot be anchored at the {O,S} intermediate. The design would degrade to a two-point comparison ({O,O} vs {S,S}), losing the ability to test monotonicity of the O→S substitution effect.

---

## Cyanex 302 Search Summary

| Paper | Metals | 302 Data | Access | Verdict |
|-------|--------|----------|--------|---------|
| Jensen 2002 | Sm, Eu | YES | BLOCKED | Critical gap |
| Wu 2005 | La only | YES | BLOCKED | Partial (La only) |
| Basualto 2013 | La-Nd | NO | OA_SCANNED | 272+301 only |
| Zhu 1996 | Eu, La, Nd | NO | BLOCKED | 272+301 only |
| RSC Adv 2026 | Mn, Co, Ni, Zn | NO | OA | Wrong metals |

**Honest conclusion:**
> **Cyanex 302（{O,S} 中间点）的定量稀土萃取数据在可及文献中缺失。**
> 若执行三点递进实验，中间点无先验数据可对照；
> 建议或（a）把 302 作为独立新数据点（而非对照），或（b）接受两点对比的局限。
