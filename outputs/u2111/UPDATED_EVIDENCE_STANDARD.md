# U2.1.1 §3.4：来源独立性五维判定框架

**生成**：`scripts/pe_g258_u2111_independence_five_dim.py`
**★ 本文件取代 `PLAN_U/EVIDENCE_STANDARD.md` 中的「三查清单」（三查规则仍保留，但其二元判决规则已废弃）。**

---

## 一、为什么要改

**§3.4 的核心批评：旧「三查」用【同一个二元判决规则】处理三个不同性质的问题。**

> **「相同配体不等于相同实验；作者重叠不必然等于相同实验；同一 PDF 已存在更不代表实验数据不独立。」**

## 二、五个维度

| # | 维度 | 问题 | 取值 | 判定权重 |
|---|---|---|---|---|
| 1 | **Publication identity**（文献身份）| 是否为同一篇论文或同一论文的重复版本？ | SAME/DIFFERENT/UNCERTAIN | **影响【文献计数】，不单独决定实验独立性** |
| 2 | **Experimental independence**（实验批次独立性）| 是否为独立的实验批次（独立配液、独立仪器、独立时间）？ | INDEPENDENT_BATCH/SAME_BATCH/UNCERTAIN | **★ 最高权重 —— 唯一能【直接】判 DEPENDENT 的维度之一** |
| 3 | **Chemical system identity**（化学体系同一性）| 是否使用相同配体（同一结构、同一立体异构体）与相同体系？ | SAME_LIGAND/SIMILAR_LIGAND/DIFFERENT_LIGAND | **★ 只影响【适用域】，【不决定】实验独立性** |
| 4 | **Local file identity**（本地文件同一性）| 是否为同一 PDF 文件的副本？ | SAME_FILE/DIFFERENT_FILE | **★ 纯【书目管理】信息，【与实验独立性无关】** |
| 5 | **Data lineage**（数据谱系）| 是否转录、引用或重用了此前的数据？ | ORIGINAL/TRANSCRIBED/REUSED/UNCERTAIN | **★ 最高权重 —— 唯一能【直接】判 DEPENDENT 的另一个维度** |

### 每个维度的说明

**维度 1 — Publication identity**：SAME ⇒ 不能计为两篇文献；但【不影响】「是否有两个独立实验」的判断

**维度 2 — Experimental independence**：SAME_BATCH ⇒ 直接 DEPENDENT；UNCERTAIN 极常见，须如实标注

**维度 3 — Chemical system identity**：**SAME_LIGAND ≠ SAME_EXPERIMENT** —— 相同配体完全可以在不同实验室独立测量

**维度 4 — Local file identity**：**SAME_FILE 只说明我存了两份，【什么也不证明】**

**维度 5 — Data lineage**：TRANSCRIBED/REUSED ⇒ 直接 DEPENDENT（不是新实验证据）

## 三、判定规则（事先固定）

| 判定 | 条件 | 理由 |
|---|---|---|
| **INDEPENDENT** | **维度2 = INDEPENDENT_BATCH** 且 **维度5 = ORIGINAL** 且 维度1 = DIFFERENT 或 SAME(不同实验) | **两个关键维度都明确支持独立** |
| **PROBABLY_INDEPENDENT** | 维度2 = **UNCERTAIN** 但 维度5 = ORIGINAL，且 **无相反证据**（不同组、不同条件） | **缺直接证据，但结构差异使其重概率很低** |
| **DEPENDENT** | 维度2 = SAME_BATCH **或** 维度5 ∈ {TRANSCRIBED, REUSED} | **任一关键维度直接否定独立性** |
| **UNCERTAIN** | 其余情况（尤其：维度2 与维度5 都 UNCERTAIN，或证据互相矛盾） | **必须如实保留不确定** |

**★★ 关键设计：只有维度 2 与维度 5 能直接导致 DEPENDENT。**

- 维度1（同一论文）⇒ 影响**文献计数**；
- 维度3（同配体）⇒ 只影响**适用域**，不影响独立性；
- 维度4（同文件）⇒ 纯**书目管理**信息。

## 四、案例验证（5 / 5 通过）

| 案例 | 五维 | 判定 | 理由 |
|---|---|---|---|
| U040 (DiazGomez 2023) vs Liu2022 | 1=DIFFERENT；2=UNCERTAIN；3=DIFFERENT_LIGAND；4=DIFFERENT_FILE；5=ORIGINAL | **PROBABLY_INDEPENDENT** | **不同组（FZ Jülich/U Twente vs Harbin）、不同配体（Et-Me-TDDGA vs TODGA/THDGA）、不同条件（7.4 M HNO3/n-dodecane vs 3 M/octanol-kerosene）；**但实验批次关系【无法确认】**（SI 未获取）⇒ 只能是 PROBABLY** |
| DGDGA2020 vs Liu2022 | 1=DIFFERENT；2=UNCERTAIN；3=SAME_LIGAND；4=SAME_FILE（曾重复下载）；5=UNCERTAIN | **UNCERTAIN** | **★ 这是 §3.4 点名的陷阱案例**：**① 作者重叠 8 人（同组）⇒ 实验批次【很可能】相关，但无直接证据；② 配体 DMDODGA 与 Flores 相同，但【与 Liu2022 不同】；③ 同一 PDF 曾被我重复下载 ⇒ 【与实验独立性无关】。****⇒ 三个「命中」分属不同维度，不能合并成一个「不独立」的判决** ⇒ **正确判定是 UNCERTAIN（而非我上轮草率的「非独立」）** |
| DGDGA2020 vs Flores2022 | 1=DIFFERENT；2=UNCERTAIN；3=SAME_LIGAND；4=DIFFERENT_FILE；5=UNCERTAIN | **UNCERTAIN** | **相同配体 DMDODGA，但【不同实验室】（Harbin vs Idaho/ORNL）** ⇒ **SAME_LIGAND 不推得 SAME_EXPERIMENT**；**实验批次与数据谱系均无法确认** ⇒ UNCERTAIN |
| 同一论文的两份 PDF | 1=SAME；2=SAME_BATCH；3=SAME_LIGAND；4=SAME_FILE；5=ORIGINAL | **DEPENDENT** | **同一文献的同一实验**（如 U040 的 `main.pdf` 与 `nj2023_portal.pdf`）⇒ 维度1 SAME + 维度2 SAME_BATCH ⇒ **直接 DEPENDENT** |
| 综述转录他人数据 | 1=DIFFERENT；2=UNCERTAIN；3=SAME_LIGAND；4=DIFFERENT_FILE；5=TRANSCRIBED | **DEPENDENT** | **综述/汇编里转录的数据【不是新实验证据】** ⇒ 维度5 = TRANSCRIBED ⇒ **直接 DEPENDENT**，与作者是否相同无关 |

## 五、★★★ 该框架对我此前结论的修正

**DGDGA2020 vs Liu2022**：我上轮（DEC-1382）判为「非独立来源（同组）」。

**按本框架，这个判断下得太快**：

1. 作者重叠是**风险信号**，但 §3.4 明确说「作者重叠不必然等于相同实验」；
2. 我**没有实验批次的直接证据**（无共享样品声明、无相同实验日期）；
3. **配体不同**（vs Liu2022）反而是**反向信号** —— 不同配体意味着不同合成与配液。

**⇒ 正确判定应为 `UNCERTAIN`，而非 `DEPENDENT`。**

**★ 但这不改变来源计数结论**：即使实验独立，它**仍不能提升 CEIL-2 计数** —— 理由是**维度3**（与 Flores2022 同配体 DMDODGA，而 CEIL-2 需不同配体族）。

**⇒「不能计入独立来源」与「不是独立实验」是两个不同的判断 —— 我上轮混为一谈了。**
