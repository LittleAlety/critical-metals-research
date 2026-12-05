# Thakur 1993 的 UT07 裁决

**生成**：`scripts/pe_g212_thakur_ut07_adjudicate.py`
**来源**：Sci-Hub 获取，416 KB、10 页、17,947 字符
**背景**：这是 2.0 包 `ut07_intervention_audit.csv` 里唯一标 `Needs full-text check` 的条目

---

## 一、逐条核对 7 条验收

| # | 验收标准 | 结论 |
|---|---|---|
| 1 | 混合金属体系，至少追踪 3 个镧系 | **⚠ 部分**：论文涉及 La/Ce/Pr/Nd/Sm 5 个，但 Table 1 的实测只有 Nd 一个 |
| 2 | 一个金属的初始进料浓度在多个水平变化 | **✅ 满足**：Nd 在 0.05 / 0.10 / 0.20 / 0.30 M 四个水平 |
| 3 | 其他金属进料固定或独立测得足以校正 | **❌ 不满足**：Table 1 的实验【只有 Nd】，其他金属【不在体系中】 |
| 4 | 萃取剂浓度、酸度、离子强度、相比、温度、规程固定或明示 | **✅ 满足**：1.0 M 20% 皂化 PC 88A + 5% isodecanol，O/A=1.0，HCl 介质，Hi 已校正 |
| 5 | 每个追踪金属在每个扰动水平下都测了 D | **❌ 不满足**：La/Ce/Pr/Sm 的 D 是「computed theoretically」，**不是实测** |
| 6 | 有足够多的独立扰动方向做目标秩检验 | **❌ 不满足**：只有 1 个方向（Nd），秩检验需要 ≥3 |
| 7 | 报告不确定度与重复 | **⚠ 未知**：正文未见 triplicate/±σ 的明确表述 |

**⇒ 完全满足 2 / 7。**

## 二、决定性排除理由

**原文逐字**：「Similar data (D vs Hi) for La, Ce, Pr and Sm, were **computed (Table 2) theoretically** using the data of Table 1 and the following relationship reported by Thakur [3]」

**⇒ Table 1 的实验只有 Nd 一个金属；La/Ce/Pr/Sm 的 D 是【从 Nd 推算】的。**

**⇒ UT07 需要 `∂ln D_i/∂M_j`（改变 j 的进料、看 i 的响应），而这个推算关系【没有任何跨金属耦合信息】。**

## 三、触犯的禁止项

| 禁止项 | 是否触犯 |
|---|---|
| **单金属饱和** | **✅ 触犯（Table 1 就是单金属饱和测量）** |
| **模拟 Jacobian** | **✅ 触犯（Table 2 是理论推算）** |

**⇒ Thakur 1993 不能满足 UT07。**

## 四、但它仍有价值（意外收获）

**① Table 1 的单金属 Nd 的 D vs Hi（4 浓度 × 5 酸度 = 20 点）可用于检验 M4（酸竞争）** ——
   而这正是 Week 2 约束图里**唯一无强约束的机制**（DEC-1291）。

**② 「负初始酸度」概念**：「-0.1 M Hi means the solvent saponified is 10%」——
   皂化萃取剂特有，**与 Gergoric 非皂化体系不同，不能合并**。

**③ 20% 皂化 + 5% isodecanol 的相改性剂组合** —— 与稀释剂效应讨论相关。

**⇒ 结论：「不能用于 UT07，但 Table 1 可用于 M4」。**
