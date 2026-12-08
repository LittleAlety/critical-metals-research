# U063 真实一致性检验（元素/电荷守恒）

**生成**：`scripts/u063/u063_lead_real_consistency.py`

**背景**：Agent E 的脚本只统计 CSV 行数，不验证守恒。本脚本做真实验证。

---

## 逐条结果

| 反应 | 判定 | 元素不符 | 左电荷 | 右电荷 |
|---|---|---|---|---|
| `R_DGA_1` | **ELEMENT_FAIL** | M:1/0 | 2 | 0 |
| `R_DGA_HL` | **CHARGE_FAIL** | — | 1 | 0 |
| `R_D2EHPA_1` | **CHARGE_FAIL** | — | 3 | 1 |
| `R_D2EHPA_2` | **ELEMENT_FAIL** | H:12/3 | 3 | 1 |
| `R_D2EHPA_HL_Dimerization` | **ELEMENT_FAIL** | H:2/0 | 0 | 0 |
| `R_D2EHPA_Metal_Dependent_Stoichiometry` | **ELEMENT_FAIL** | O:0/2 | 3 | 1 |
| `R_CYCLE_DGA_D2EHPA` | **ELEMENT_FAIL** | H:6/9 | 3 | 0 |
| `R_SAME_FAMILY_DGA` | **PASS** | — | 3 | 3 |
| `R_SAME_FAMILY_D2EHPA` | **CHARGE_FAIL** | — | 3 | 1 |

## 汇总

- **CHARGE_FAIL**: 3
- **ELEMENT_FAIL**: 5
- **PASS**: 1

**⇒ 通过 1 / 9**
