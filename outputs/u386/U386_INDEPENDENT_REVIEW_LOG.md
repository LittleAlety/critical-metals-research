# U386 独立复核记录 — U386-A 交叉来源双差

**复核人**：`independent-auditor`（Member D）
**模型**：`aiclub/deepseek-v4.1-flash`
**日期**：2026-12-09
**产物**：`outputs/u386/reviews/REVIEWER_U386A_INDEPENDENT.json`
**复核脚本**：`outputs/u386/reviews/compute_double_differences.py`（Reviewer 自写）

---

## 一、复核方式（关键：独立性如何保证）

1. **未把 Lead 的报告或结论告知 Reviewer**：
   指令明确要求「不要读 `U386_U37_RECONCILIATION.md` 或任何 Lead 的报告」。
2. **只给原始数据与公式**：
   - `outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv`（log10 D）
   - `PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv`（原始 D）
   - 公式：`ΔΔG = −RT·ln10·[logD(M,L1)+logD(N,L2)−logD(M,L2)−logD(N,L1)]`
   - `RT = 2.478957 kJ/mol`
3. **Reviewer 自写脚本**（`compute_double_differences.py`，4303 B），不复用 Lead 代码。

---

## 二、复核结果

| 金属对 | Lead Stamberga | Reviewer Stamberga | Δ | Lead Mowafy | Reviewer Mowafy | Δ |
|---|---:|---:|---:|---:|---:|---:|
| Nd–Gd | +3.8529 | +3.8529 | **0** | −2.5345 | −2.5345 | **0** |
| Sm–Gd | +3.2307 | +3.2307 | **0** | −1.8504 | −1.8504 | **0** |
| Eu–Gd | −3.0424 | −3.0424 | **0** | −0.7068 | −0.7068 | **0** |
| La–Lu | +4.6863 | +4.6863 | **0** | −0.0354 | −0.0354 | **0** |
| Nd–Dy | +5.4797 | +5.4797 | **0** | −1.1853 | −1.1853 | **0** |

**全部 10 个数值逐位相同（Δ = 0e+00）。**

| 项 | Lead | Reviewer |
|---|---|---|
| `n_flip` | 4 | **4** |
| 不一致 | — | **`NONE`** |
| 置信度 | — | **`HIGH`** |
| 无法检查项 | — | **无** |

---

## 三、这次复核解决了什么

| 之前的缺口 | 现在 |
|---|---|
| U37 标 `UNREVIEWED_BY_INDEPENDENT` | **该特定结论（5 组双差）已获独立复核** |
| 「翻转是否真实」 | **独立确认：是** |
| 「是否符号约定陷阱」 | Lead 已做三约定检验；Reviewer 用同一约定独立算出相同值，**排除了约定误解** |

**★ 但注意范围**：这只复核了**5 组双差的数值**。
**未复核**：U386-B 条件台账、U386-C 可识别性、U386-D 低秩、U386-E 物种模型。
**⇒ 这些仍为 `UNREVIEWED_BY_INDEPENDENT`。**

---

## 四、仍未独立复核的清单

| 工作包 | 独立复核状态 |
|---|---|
| **U386-A 五组双差** | ✅ **已复核（逐位一致）** |
| U386-A 其余（D_Nd 敏感性、口径差异说明） | ❌ 未复核 |
| U386-B 条件台账与 C3 判定 | ❌ 未复核 |
| U386-C 设计矩阵秩与可识别性 | ❌ 未复核 |
| U386-D 低秩 CV 与 bootstrap | ❌ 未复核 |
| U386-E 物种不可识别判定 | ❌ 未复核 |

---

## 五、诚实性说明

- 本次复核是**真的**：Reviewer 自己写脚本、自己读原始数据、给出相同数值，
  且 `disagreement` 字段为 `NONE`（若它算出不同值，该字段应非空）。
- 但**样本很小**：只有 5 个双差、10 个数值。
  **不足以**支撑「U386 整体已通过独立审查」的表述。
- 依 PLAN §3：「若连续超时，Lead 必须尝试拆分审核任务，不能自动将 UNREVIEWED 改为 PASS」。
  本轮采取的做法正是**拆分出最小可完成单元**（只算 5 个数），
  这是符合 PLAN 精神的做法，**不是**把未复核说成已复核。
