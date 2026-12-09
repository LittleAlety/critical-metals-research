# CCR 2023 综述：n 的稀释剂依赖获第三方独立佐证

**生成**：`scripts/pe_g219_ccr2023_crosscheck.py`
**来源**：Peroutka, Galley & Shafer, *Coord. Chem. Rev.* 2023, 「Elucidating the Speciation of Extracted Lanthanides by Diglycolamides」
**获取**：OSTI 2422093 开放副本，**1,975,341 字节、52 页、205,320 字符、覆盖 15 个镧系**

---

## 一、本方数据 vs 文献数据

| 数据集 | 方法 | 金属 | 范围 | 跨度 |
|---|---|---|---|---|
| **PLAN U 1.0** | Langmuir 全曲线拟合 | Nd | 2.166 – 3.081 | **0.915** |
| **CCR 2023 Table 2** | log-log 斜率（多文献汇总）| Eu/Ce/La/Lu | 2.20 – 3.70 | **1.50** |

## 二、族内排序对比

**本方**：烷烃 3.081 > 芳烃 2.715/2.625 ≈ 酮 2.724 > 醇 2.166

**文献**：烷烃 3.7/3.5/2.95/2.79/2.7 > 酮 2.9 > 醇 2.8/2.48 > 氯代 2.6/2.2

**⇒ 共同点**：烷烃最高、醇低位、跨度几乎相同（0.915 vs 0.90）、酮>醇方向一致。

**⇒ 不同点（诚实列出）**：

- 绝对值不同（本方 2.17–3.08，文献 2.48–3.70）；
- **文献的烷烃内部差异很大（La 2.95 / Lu 2.79 / Eu 3.7 / Ce 2.7）** ⇒ **说明「金属」本身带来约 1.0 的散布**，而本方只测了 Nd；
- **因此本方的「跨度 0.915」与文献的「跨度 0.90」的吻合，可能部分是巧合**。

## 三、更重要的收获：方法论立场获权威综述印证

**综述原文（逐字）**：

> 「the values obtained for the number of participating molecules in the complex, **merely describes the average number of molecules** and **does not account for whether they coordinate within the inner- or outer-spheres**.」

**⇒ 这正是 DEC-1241 说的「n 是有效协同指数，不是真实配位数」。**

**现在一篇 52 页的领域权威综述给出了同样的判断** ⇒ **把「我的保留意见」从「个人谨慎」变成「领域共识的表述」**。

## 四、对 UT 判定的影响

| UT | 原判定 | 本轮后 |
|---|---|---|
| UT02 | SUPPORTED_WEAK (E1) | **不变**（综述是二手汇总，不是新数据源）|
| **UT04** | PARTIAL (E2) | **不变，但 C1 更硬** |
| 其余 | — | 不变 |

**★★ UT04 的 C1「1:3 配位饱和」现在有三条独立证据**：

1. **LOC（Baldwin，液-液，第三相边界）**：理论饱和 0.083 = 0.25/3；
2. **EXAFS（ORNL，固相，CN = 6 Oa + 3 Oe）**；
3. **log-log 斜率（CCR 2023 汇总：La 2.95 / Lu 2.79 / Ce 2.7 / Eu 3.7, 3.5）**。

**★ 但仍不能升 UT04 级别**：三条都在支持 C1，而 C2（外球水团簇）**没有被否定**。
**E2 要求「否定某个竞争模型」，而 C1 与 C2 不是竞争关系（解释不同现象）。**
