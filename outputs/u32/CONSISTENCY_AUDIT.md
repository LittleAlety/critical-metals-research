# 交付物一致性审计

**生成**：`scripts/u32/u32_consistency_audit.py`

**目的**：Lead 已撤回「D01 拒绝 rank-1」，检查是否有交付物仍引用旧结论。

---

## 一、扫描范围

扫描文件: **184**

## 二、残留旧结论

**无残留。**

所有提及撤回结论的文件都已含撤回声明，或在白名单内（撤回记录本身 / 审计报告 / 已标 RETRACTED 的矩阵）。

## 三、门禁一致性

| 门禁 | GATE_STATUS | FINAL_VERDICT | 一致 |
|---|---|---|---|
| G0 | `PASS` | `PASS` | ✅ |
| G59 | `PASS_WITH_CORRECTIONS` | `PASS_WITH_CORRECTIONS` | ✅ |
| G60 | `PARTIAL` | `PARTIAL` | ✅ |
| G61 | `PARTIAL` | `PARTIAL` | ✅ |
| G62 | `PARTIAL` | `PARTIAL` | ✅ |
| G63 | `PARTIAL` | `PARTIAL` | ✅ |
| G64-R | `BLOCKED_BY_DESIGN` | `BLOCKED_BY_DESIGN` | ✅ |
| G64-E | `BLOCKED` | `BLOCKED` | ✅ |
| G64-I | `BLOCKED_BY_DATA` | `BLOCKED_BY_DATA` | ✅ |

## 四、CLAIM_MATRIX 的 RETRACTED 条目

- `C32-21`: RETRACTED: D01/EHEHPA 曾被声称拒绝 rank-1（该结论已撤回）
- `C32-22`: RETRACTED: D01 曾被认为提供二维支持（条件数 6.16）

## 五、结论

**全部一致**
