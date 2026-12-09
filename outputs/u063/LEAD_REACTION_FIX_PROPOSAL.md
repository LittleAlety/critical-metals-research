# U063 两条缺陷反应的修正提案

**生成**：`scripts/u063/u063_lead_fix_reactions.py`

---

## ① R_D2EHPA_Metal_Dependent_Stoichiometry

**原文**：`M³⁺ + 2 HL(org) ⇌ ML₂(org) + 2 H⁺(aq) + H₂O(org)`

**判定**：`UNFIXABLE_AS_STATED`

| 问题 | 详情 |
|---|---|
| 电荷 | 左 +3 vs 右 +2，差 +1 |
| 元素 O | 左侧 0，右侧 1（H₂O 无来源）|
| 元素 H | 左侧 2，右侧 4 |

**★ 不只是电荷问题，原子层面也不成立。**

**Lead 修正建议**：`M³⁺ + 3 HL(org) ⇌ ML₃(org) + 3 H⁺(aq)`（标准机理，已平衡）

**说明**：原式的 `H₂O` 没有化学必要性。若确实观察到 8 配位水合物，应写成**加合反应**（`ML₂ + H₂O ⇌ ML₂·H₂O`）单列，不能塞进取代主反应。

## ② R_CYCLE_DGA_D2EHPA

**原文**：`M³⁺ + 3 L_DGA + 3 HL_D2EHPA ⇌ ML₃_DGA + 3 HL_DGA + 3 L_D2EHPA`

**判定**：`UNFIXABLE_AS_STATED`

| 问题 | 详情 |
|---|---|
| 电荷 | 左 +3 vs 右 0 |
| 元素 L_DGA | 左 3 vs 右 6 |

**Lead 修正建议**：`ML₃_DGA + 3 HL_D2EHPA ⇌ ML₃_D2EHPA + 3 HL_DGA`（中性配合物配体交换，已平衡）

**★ 但修正改变了含义**：原式是「金属从 DGA 相转入 D2EHPA 相」，修正版是「配体交换」。若 U061 需要金属迁移自由能，必须确认取哪个含义。

## 结论

**两条如所述都不可配平；但两条都可以修正为自洽形式。**

**修正版改变了原式含义 ⇒ 必须由提出者确认，不能由 Lead 单方面替换。**
