# Swami et al. 2020：链长 × 聚集（PE-G02 第二批）

**论文**：K.R. Swami, K.A. Venkatesan, P. Sahu, S.M. Ali,
「The effect of alkyl chain length attached to the diglycolamide and n-paraffin on the aggregation behaviour of diglycolamide and MD simulation of aggregates」
*J. Mol. Struct.* 2020, DOI `10.1016/j.molstruc.2020.128795`
（accepted manuscript，scihub 获取；BARC 印度，与 Kajan 2021 同一实验室群）

## 一、研究设计

> the DGAs ranging from **tetrahexyl DGA to tetradodecyl DGA** have been prepared
> and diluted in different **n-paraffins such as n-octane to n-tetradecane** and
> studied for the extraction of nitric acid in 0.2 M tetraalkyl DGA in n-paraffin

**⇒ 二维矩阵：DGA 链长 C6→C14 × 烷烃链长 C8→C16**，用 SAXS + MD 研究反胶束聚集。

## 二、SAXS 聚集尺寸（链长的直接效应）

| 稀释剂 | C 数 | 聚集峰位 (nm) | 相对上一项 |
|---|---|---|---|
| n-octane | 8 | 4.5 ± 0.5 |  |
| n-decane | 10 | 5.5 ± 0.5 | ΔC=2, Δ峰位 +1.0 nm |
| n-dodecane | 12 | 9.0 ± 0.5 | ΔC=2, Δ峰位 +3.5 nm |
| n-tetradecane | 16 | 13.0 ± 0.5 | ΔC=4, Δ峰位 +4.0 nm |

**⇒ 稀释剂链长每增加 2 个碳，聚集尺寸单调增大；C8→C16 峰位从 ~4.5 增至 ~13 nm（≈2.9×）**

## 三、三相倾向的「链长反向匹配」判据

> the DGAs with **shorter alkyl chain** and the **n-paraffins with longer chain length**,
> if present in the solvent phase, were **susceptible to early third phase formation**

**⇒ 短链 DGA + 长链烷烃 ⇒ 更早发生三相。**

## 四、对本项目三个假说的作用

| 假说 | 本文献提供 | 边界 |
|---|---|---|
| **H02 链长/支化** | 机制解释层：链长不只改分配比，还改**聚集结构** | TODGA + 锕系体系，**机制类比** |
| **H12 聚集非单调** | SAXS 定量手段 + 聚集尺寸随链长单调的实测 | 未测「非单调」，只测了单调 |
| **H14 三相** | 「短链 DGA + 长链烷烃」的定量判据 | 未给具体 LOC/CAC 数值表 |
| **H17 溶解度** | LOC/CAC 的标准定义 | 未给本项目的 DGA 数值 |

## 五、证据等级声明

**★ 聚集峰位为读图估值（L1），不是原文表格数字（L2）。**
读取方式：`office_render` 渲染第 2 页，目视读图 2 峰顶横坐标，精度 ±0.5 nm。
**若需 L2**：须找到原文的 SAXS 拟合表，或对渲染图做图像分析精确定位峰值。

---

*产物：`swami2020_chainlength_aggregation.csv`、`swami2020_key_quotes.csv`*
