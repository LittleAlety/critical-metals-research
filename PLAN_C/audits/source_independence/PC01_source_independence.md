# PC01 来源独立性审计

- 阶段：PLAN C / PC01
- 审计对象：`DMDODGA` 跨实验室对照
- 日期：2026-12-03

---

## 一、审计问题

**PC01 声称有「三个重要参照」：Liu2022 的 LI、Liu2020 的 ref.16、Mowafy 2014 的 DMDODGA。**

**需要判定：这三个是几次独立实验？**

---

## 二、证据链

### 2.1 Liu2022 的 LI 列

**Liu2022（RSC Adv. 12:790–797）p.792 Table 1 表下注：**
> "**Literature¹⁶**  Previous study"

**p.791 正文：**
> "The solvent extraction experiments about ligand L¹ and various lanthanides were
> carried out in our **previous studies;¹⁶** therefore, the experiments concerning the
> extraction performance of L¹¹ for lanthanide metals are reported here."

**⇒ Liu2022 的 LI 列**不是**本文新测，是 ref.16 的数据。**

### 2.2 ref.16 是哪篇

**Liu2022 参考文献 16 = Liu, Zhao, Liu, Zhou, Jiao, Zhang, Hou, Gao, He, Tian.
「Extraction and stripping behaviors of 14 lanthanides from nitric acid medium by
N,N′-dimethyl-N,N′-dioctyl diglycolamide」J Radioanal Nucl Chem 325:409–416 (2020)。
DOI `10.1007/s10967-020-07242-1`。**

**⇒ 已取得原文（用户提供 `s10967-020-07242-1.pdf`，SHA256 `9f66f9b5…521327`）。**

### 2.3 独立重复的规模（ref.16 p.410）

> "At the same experimental conditions, **three extraction experiments were conducted**,
> and for each experiment, **two aliquots** of the aqueous raffinate were taken...
> each DLn in the following plots was attained by averaging over **6 samples**."

**⇒ 一批实验内 3 次独立萃取 × 2 份取样。**
**⇒ 这是**技术重复 + 批次内重复**，不是 3 个独立实验室。**

---

## 三、判定

| 编号 | 名称 | 实际归属 | 是否独立实验 |
|---|---|---|---|
| 1 | Liu2022 的 LI 列 | **= ref.16 = Liu2020** | ❌ 与 #2 同一批 |
| 2 | Liu2020（ref.16） | 哈尔滨工程大学实验室 | ✅ **独立批次 A** |
| 3 | Mowafy 2014 的 DMDODGA | 埃及（Mowafy 组）实验室 | ✅ **独立批次 B** |

**⇒ 独立实验批次 = 2，不是 3。**

**⇒ PC01 的 n（独立单位）= 2，金属点（8 个）不是独立单位。**

---

## 四、这个审计为什么重要

**若不区分，会得出：**
- ❌ 「三个独立来源都测得 DMDODGA 的选择性」
- ❌ 把 n=2 当成 n=3，虚增证据强度
- ❌ 把「Liu2022 转述 ref.16」当成本文新测的独立支持

**正确表述：**
- ✅ 「两个独立实验室测过 DMDODGA」
- ✅ 其中一批有 3 次独立萃取（6 样平均），但只报平均值
- ✅ 另一批（Mowafy）未报重复

---

## 五、附带发现：条件差异不是单因子

| 条件 | Liu2020 | Mowafy2014 | 差异 |
|---|---|---|---|
| 酸 | 3 M | 1.5 M | **2× 不同** |
| 稀释剂 | 40:60 辛醇/煤油 | 甲苯 | **完全不同体系** |
| 配体浓度 | 0.024 M | 0.1 M | **4.2× 不同** |
| O:A | 1:1 | 1:1 | 同 |
| 起始 [Ln] | 3 mM | ~5 mM | 1.7× 不同 |
| 温度 | 298 K | 25±0.5 °C | ≈同 |
| 接触时间 | 2 h | 15 min | **8× 不同** |

**⇒ 至少**五项**条件不同 ⇒ 672× 的选择性差异**不能归因于任何单一因素**。**

**⇒ 这也是为什么 PC01 必须把「绝对 D」和「相对选择性」分开报告，
并明确「方向一致、幅度不可归因」。**

---

## 六、结论

| 项 | 判定 |
|---|---|
| DMDODGA 的独立实验批次数 | **2** |
| 是否可称「三个独立来源」 | ❌ **不可以** |
| 是否可称「方向被独立复现」 | ✅ **可以（两个实验室、7/7 金属对同向）** |
| 是否可归因于单一条件因子 | ❌ **不可以（五项条件同时变）** |
| 是否可用于「选择性幅度」的定量结论 | ❌ **不可以（只能报方向 + 幅度范围）** |
