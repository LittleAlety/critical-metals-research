# PLAN U 3.1 PHASE 0：基线审计

**生成**：`scripts/u31_baseline_freeze.py`
**冻结时间**：2026-12-08T00:35+08:00
**★ 本审计全部为实测，不引用历史叙述。**

---

## 一、Git 状态

| 项 | 值 |
|---|---|
| 本地 HEAD | `61ff982 docs: critical metals research evidence base (v0.3)` |
| 远端 main | `32f746720764` |
| 本地分支数 | 8 |
| 远端分支 | main, pe-data-hypotheses-20261204, plan-u-v02-finite-loading, u040-source-audit-20261206, u041-preflight-20261206, u041-source-reconciliation-20261206 |
| 未提交/未跟踪 | **32** |

## 二、关键计数（实测）

| 项 | 值 |
|---|---|
| DECISIONS | **1445** 条（DEC-1..1445），缺号 无 |
| EVIDENCE_LEDGER | **926** 行 / **920** 唯一（**冲突 6**）|
| MANIFEST | **2683** 非空行 |

## 三、与 U2.1.1 冻结基线的漂移

| 文件 | 冻结时 | 当前 | 状态 |
|---|---|---|---|
| `DECISIONS.md` | 7aedcc19e772… | 5ec05e246587… | **已变** |
| `EVIDENCE_LEDGER.md` | 8ecc30b92b29… | a92ce0b74fee… | **已变** |
| `MANIFEST.sha256` | 38e8b0976cd9… | 0882189e958d… | **已变** |
| `PROJECT_STATE.md` | 6dfe436308db… | 2e4eef6dc05c… | **已变** |

**⇒ 4 / 4 个文件发生变化（因 U2.1.1 关闭后继续追加 DEC 与台账）。**

## 四、交付物盘点

| 工作包 | 状态 |
|---|---|
| **U2.1.1** | 11 / 11 |
| **U050** | 8 / 8 |
| **U051** | 8 / 8 |
| **U052** | 1 / 1 |

## 五、★★★ 五条禁令的现状核查

| 项 | 现状 | 判定 |
|---|---|---|
| ① 编号冲突未重编号 | 冲突 6 处，已标记 6 处 | **✅ 遵守** |
| ② Reviewer FAIL 文件保留 | 存在，729 字节 | **✅ 遵守** |
| ③ 原始数据存在性 | extraction_measurements.csv=2b9589f4b3bb; li_lii_table1.csv=d329d9f8d536; u040_figure4_14points_VERIFIED.csv=47d9898fddee | **✅ 核查通过** |
| ④ 第三方 PDF 分发 | 本地 2 个 PDF，未做新上传 | **✅ 未变更** |
| ⑤ Git 历史 | 未执行任何 rewrite 操作 | **✅ 未变更** |

## 六、PLAN U 3.1 的六条研究原则（PART 5）

- **数学定理不等于物理发现**
- **数值模拟不等于独立实验**
- **文献数量不等于独立来源数量**
- **拟合良好不等于机制正确**
- **参数可以优化不等于参数可辨识**
- **模型复杂不等于模型更真实**

## 七、下一步

**PHASE 1（U051.1）必须在其他理论扩展前完成** —— 因为若 CPFE 的 Jacobian 有错，则基于它的秩 1 结论与可辨识性结论都需要重算。
