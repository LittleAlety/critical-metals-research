# U2.1.1 §3.2.E：MANIFEST 逐项核对

**生成**：`scripts/pe_g255_u2111_manifest_audit.py`
**★ 本脚本【只读】，不修改 MANIFEST 与任何原始文件。**

---

## 一、核对结果

| 类别 | 数量 |
|---|---|
| 清单条目总数 | **2627** |
| ✅ OK | **2627** |
| ❌ MISSING（清单有、文件无）| **0** |
| ❌ HASH_MISMATCH（文件在、哈希不符）| **0** |
| ❌ 路径重复 | **0** |
| 格式异常行 | 0 |

## 二、★★★ 诊断分类（§3.2.E 要求先判断原因）

| 文件 | 修改时间 | 可能原因 |
|---|---|---|

**⇒ 处理原则（遵循 §3.2.E）**：

1. **`PLAN_U_2_0/` 与 `outputs/` 下的不符 ⇒ 判为【合法版本变化】**（后续阶段追加了内容），**应更新清单并保留修订原因**；
2. **`scihub/` 下的 PDF ⇒ 需人工确认**（第三方 PDF 本不应入清单，见 §3.3 的版权要求）；
3. **任何情况下【不覆盖原始哈希】** —— 修订须记录「旧值 → 新值 → 原因」。

## 三、可能遗漏的关键文件

| 文件 | 状态 |
|---|---|
| `DECISIONS.md` | 已列 |
| `EVIDENCE_LEDGER.md` | 已列 |
| `PROJECT_STATE.md` | 已列 |
| `README.md` | 已列 |
| `LICENSE` | 已列 |
| `DATA_NOTICE.md` | 已列 |
| `RESEARCH_SCOPE.md` | 已列 |
| `CHANGELOG.md` | 已列 |
| `GLOSSARY.md` | 已列 |
| `MANIFEST_README.md` | 已列 |
| `MASTER_RESEARCH_PLAN.md` | 已列 |
| `STATUS_VOCABULARY.md` | 已列 |
| `PLAN_U/EVIDENCE_STANDARD.md` | 已列 |

## 四、未执行项（明确声明）

| 项 | 原因 |
|---|---|
| 未修改 MANIFEST | §3.2.E 要求先诊断后修，且禁止为通过校验而覆盖哈希 |
| 未做全仓库 UNLISTED 扫描 | 847 个脚本文件，需先确定「哪些应入清单」的规则 |
| 未判断「误收生成文件」 | 需人工语义判断（如 `MANIFEST.sha256` 本身是否应入清单）|
