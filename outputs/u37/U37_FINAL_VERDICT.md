# U37 最终裁决 — PLAN U3.7

**日期**：2026-12-09
**裁决人**：Lead
**依据**：`U37_DISTRIBUTION_MATRIX.csv`、`U37_DOUBLE_DIFFERENCE.csv`、
`U37_STATS.json`、`U37_CROSS_LIGANDPAIR_CHECK.csv`、`U37_LIGAND_IDENTITY_AUDIT.csv`、
`U37_VALIDATION_REPORT.md`

---

## 一、最终状态

# `PARTIALLY_SUPPORTED`

**并附明确的子判定：**

| 分项 | 状态 |
|---|---|
| P0 独立实验矩阵恢复 | **`SUPPORTED`** |
| P1 配体结构身份（同分异构级） | **`SUPPORTED`** |
| P2 实验条件登记（含匹配分级） | **`SUPPORTED`** |
| 双差可在两来源各自计算 | **`SUPPORTED`** |
| **交互方向跨来源可迁移（H37-1）** | **`NOT_SUPPORTED`** |
| 低秩响应结构（源内留一 CV） | **`PARTIALLY_SUPPORTED`**（描述性） |
| 局部配位几何机制 | **`DESCRIPTIVE_ONLY`** |
| 物理机制命名 | **不赋予**（无独立配位证据） |

---

## 二、为什么不是 SUPPORTED

核心科学问题是：**Mowafy2014 中的金属—配体交互效应与低秩结构，
是真实的、可迁移的化学规律，还是单篇文献/条件/数据处理的统计现象？**

**我们给出的答案是：**
- **低秩结构**是真的：在独立的 Stamberga2020 数据中，
  留一配体交叉验证显示 Rank 2–4 显著优于 Rank 1（RMSE 0.126→0.053）。
  **⇒ 这不是单一数据集的假象。**
- **交互"热点"不是可迁移的化学定律**：在**同一配体对** (TODGA→DMDODGA) 的
  严格比较下，5 个预注册金属对中 **4 个符号翻转**。
  **⇒ Mowafy 的交互方向不能外推到不同酸体系。**

**两个来源的配体强度顺序甚至相反**（DMDODGA ≫ TODGA in 3M HCl；
TODGA > DMDODGA in repo-transcribed Mowafy 1.5M HNO3）。
这一矛盾使**任何跨来源的定量双差比较都不可靠**。

**⇒ 不能说「统一理论已获外部验证」。恰恰相反：它受到独立数据的部分否证。**

## 三、为什么不是 BLOCKED_INDEPENDENT_MATRIX_UNAVAILABLE

**因为独立矩阵确实被恢复了**：Stamberga2020，15 配体 × 14 镧系 × 186 观测，
共同条件块，DOI/页/图/表全可追溯，且经 Table 1 印刷值校验（中位误差 0.011 log）。
这是本阶段最实在的成果。

## 四、为什么不是 NOT_SUPPORTED 或 DESCRIPTIVE_ONLY（针对整体）

- **NOT_SUPPORTED** 过于否定：矩阵恢复、低秩结构、跨子图一致性都是真实的正面结果。
- **DESCRIPTIVE_ONLY** 适用于**机制**层面（我们确实对物理机制只给了描述），
  但不适用于**数据与统计**层面（低秩结构是可检验的、有 CV 支持的）。

故整体 `PARTIALLY_SUPPORTED`，机制层 `DESCRIPTIVE_ONLY`，迁移性 `NOT_SUPPORTED`。

---

## 五、必须随裁决一起交付的负结果

1. **H37-1（交互方向跨来源一致）被否定**：1/5 一致。
2. **两来源配体强度顺序相反**：DMDODGA/TODGA 次序在 3M HCl 与 1.5M HNO3 相反。
3. **原文 Table 1 一处印刷错误**：DMDODGA 的 D_Nd=482 与同表 SF=2.8 矛盾（应 ≈48）。
4. **配体 9/12 数字化覆盖不全**（7/14、5/14 元素）。
5. **右删失点未赋数值**（Eu@lig3；Dy,Er–Lu@lig9）。

## 六、不可宣称的事项（明令禁止）

- ❌ 不得写「统一理论获得独立验证」；
- ❌ 不得把 Stamberga 的 logD 数字化值称为「直接测量」——它们是 `IMAGE_DIGITIZED`；
- ❌ 不得把 Mowafy2014 数据作为独立验证（它就是被检验的那一方）；
- ❌ 不得把低秩的「数学模式」命名为物理机制（如「Gd 热点」）而无独立配位证据；
- ❌ 不得声称已通过独立第三方复核（Reviewer 未对 U37 产出 verdict）。

## 七、对 10 个科学问题的最终回答（摘要）

| # | 问题 | 回答 |
|---|---|---|
| 1 | 找到独立第二矩阵？ | **是**（Stamberga2020, 15×14×186）|
| 2 | Nd–Gd 热点再现？ | **否**（同配体对下符号翻转）|
| 3 | Gd 附近可由连续镧系收缩解释？ | **描述性一致**，非机制证明 |
| 4 | Rank2/3 优于 Rank1 跨来源？ | 源内**是**；跨来源**不可检验** |
| 5 | 结构差异解释选择性？ | **定性可，定量未证** |
| 6 | 醚氧角色？ | **不可判定**（醚氧恒定）|
| 7 | 哪些自由能可识别？ | 半径差引起的相对自由能 |
| 8 | 哪些不可识别？ | 醚氧贡献/溶剂化/聚集/酸效应 |
| 9 | 最小可迁移统一模型？ | 「源内低秩结构成立；跨酸体系参数不可迁移」|
| 10 | 关键后续实验？ | 同配体跨酸对照、去醚氧变体、EXAFS、多温度 |

---

## 八、GitHub 与合规

- 输出目录：`outputs/u37/`（11 项规定交付物齐备）
- 本地资料：`research/{raw,processed}_literature/u37/`、
  `research/ligand_structures/u37/`、`research/experimental_tables/u37/`、
  `research/validation/u37/`
- **未上传受版权保护的论文/SI 到公开仓库**；只保留派生数据、元数据、SHA256、渲染图。
- **未覆盖冻结数据**；U37 全部为新增文件。

**裁决生效条件**：Lead 自查完成；**独立 Reviewer 复核仍缺**（见验证报告 §七）。
