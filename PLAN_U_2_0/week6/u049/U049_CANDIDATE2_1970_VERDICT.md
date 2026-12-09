# U049 候选 2：1970 年三元体系能否满足 UT07

**生成**：`scripts/pe_g239_ut07_1970thesis.py`
**来源**：OSTI 4102449（IS-T-412，Iowa State University, 1970，133 页，3,752,649 字节）
**★ 获取成功** —— 这是我用精确词组检索发现的候选，`literature-scout` 完全漏掉。

---

## 一、该论文的自述（逐字）

> 「The data for the binary salt system were obtained at total aqueous lanthanide concentrations of **~0.64 M and ~0.11 M** over a wide range of acidities and **mole fraction of Sm in the aqueous phase**. The ternary salt system was studied at a total aqueous metal concentration of **~0.64 M** over a wide range of acidities, **mole fraction of Ce and mole fraction of Sm on a cerium-free basis**.」

> 「The total aqueous lanthanide concentration, XT, was **kept constant** and the mole fraction of samarium was varied from **0.1 to 0.9**. The aqueous acidity was also varied from **0.35 M to 0.9 M**.」

## 二、UT07 七条验收

| # | 验收 | 判定 |
|---|---|---|
| 1 | 混合金属体系，至少追踪 3 个镧系 | **✅ 满足** —— **三元 Sm/Nd/Ce**（Table 8/9） |
| 2 | 一个金属的初始进料浓度在多个水平变化 | **⚠ 部分** —— **变的是【摩尔分数】0.1→0.9，不是【绝对浓度】**；**总浓度固定 0.64 M ⇒ Sm 增加时 Nd 必然减少** |
| 3 | 其他金属进料固定或独立测得足以校正 | **❌ 不满足（严格）** —— **总浓度固定 ⇒ 其他金属【随之反向变化】**，非「固定」；**但【组成变量独立】（xCe、xSm 可独立设定）** |
| 4 | 萃取剂、酸度、离子强度、相比、温度、规程固定或明示 | **⚠ 部分** —— **酸度【被作为变量】0.35–0.9 M**（不是固定）；**但每张表内酸度是恒定参数，可在【固定酸度】下做组成扫描** |
| 5 | 每个追踪金属在每个扰动水平都测了 D | **✅ 满足（若表完整）** —— **Table 8/9 给「equilibrium data and separation factors」，三个金属都有** |
| 6 | 足够多的独立扰动方向做秩检验 | **✅ 满足** —— **三元体系有 2 个独立组成变量（xCe、xSm）⇒ 足以确定 2×2 Jacobian ⇒ 可检验 rank ≤ 1** |
| 7 | 报告不确定度与重复 | **待查** —— 1970 年论文，需看实验部分是否报告重复实验 |

**⇒ 完全满足 3 / 7。**

## 三、数据表清单

| 表 | 内容 | 对 UT07 的意义 |
|---|---|---|
| Table 1 | CeCl3-HCl-H2O-1 M D2EHPA-Amsco 平衡数据 | **单金属基线** |
| Table 2 | SmCl3-NdCl3-HCl-H2O-1 M D2EHPA 平衡数据与分离因子 @ ~0.64 M | **二元 + 组成扫描** |
| Table 3 | 同上 @ ~0.11 M | **二元 + 组成扫描** |
| Table 4 | Sm-Nd 交互效应 @ 0.64 M | **交互效应** |
| Table 8 | SmCl3-NdCl3-CeCl3-HCl-H2O @ XT~0.64 M, xSm/(xSm+xNd)~0.9 | **三元** |
| Table 9 | (SmCl3-CeCl3 与 NdCl3-CeCl3) @ ~0.64 M | **二元子体系** |
| Table 10 | Sm-Nd-Ce 交互效应 @ xSm/(xSm+xNd)~0.1 | **三元交互** |
| Table 11 | Sm-Nd-Ce 交互效应 @ ~0.5 | **三元交互** |
| Table 12 | Sm-Nd-Ce 交互效应 @ ~0.9 | **三元交互** |

## 四、支持的理由

- **三元体系 + 2 个独立组成变量** ⇒ 可构造 2×2 Jacobian；
- **Table 10/11/12 明确给「交互效应」**（ΔYT、ΔYSm、ΔYNd、ΔYCe）—— **这几乎就是响应矩阵的原始形式**；
- **结论章明写**：「总交互效应 ΔYT 等于各单独交互效应之和」（ΔYT = ΔYSm + ΔYNd）⇒ **这正是「可加性 = 无高阶耦合」的表述**。

## 五、不满足的三点

1. **不是「单一金属扰动」**：总浓度固定 ⇒ 改 Sm 时 Nd 反向变化；
2. **酸度是变量而非固定**（0.35–0.9 M）；
3. **测的是「有机相总浓度 YT」与「分离因子 β」，不是逐金属 D 矩阵**（虽可反推，但需额外假设）。

## 六、对 CEIL-1 的影响

| 维度 | 判定 |
|---|---|
| 是多金属共存吗？| **✅ 是（三元）** |
| 有独立组成变量吗？| **✅ 有（2 个）** |
| 是「单一金属扰动、其他固定」吗？| **❌ 不是** |
| 有逐金属 D 吗？| **⚠ 需从 YT 与 β 反推** |
| 酸度固定吗？| **❌ 是变量** |
| **能否做 rank ≤ 1 检验？** | **⚠ 可做近似的，但不是 UT07 定义的 J_ij** |

**⇒ CEIL-1 表述再次精确化：从「文献中不存在」→「存在近似数据（1970 三元体系），但不满足『单一金属扰动』」**

**⇒ UT07 仍为 NOT_TESTED，但依据从「找不到数据」变为「有近似数据，但设计偏离 UT07 的定义」。**
