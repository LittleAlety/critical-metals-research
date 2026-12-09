# Lead 对 Reviewer 报告的回应（C210–C214）

- 日期：2026-11-30
- 对象：`outputs/reviews/C210_C214_INDEPENDENT_REVIEW.md`
- 结论：**接受 PASS 判定；1 项误判已用数据更正；2 项建议采纳**

---

## 1. 总判定

Reviewer 对 C210–C214 全部给 **PASS**，建议解锁 C215（带 4 项预注册条件）。**Lead 接受该判定。**

Reviewer 抽检执行情况（全部完成）：

| 抽检项 | 要求 | 实际 | 结果 |
|---|---|---|---|
| 原始记录 | 10 条 | 10 条（§1.1） | ✅ 值全部吻合 |
| 配对 | 5 个 | 5 个（§1.2） | ✅ logα 全部可复算 |
| 配体身份 | 5 个 | 5 个（§1.3） | ✅ C4 零违反 |
| P0 风险 | 6 项 | 6 项（§2） | ✅ 5 项修复验证，1 项 BLOCKED 合理 |
| 关键结论质疑 | 3 个 | 3 个（§3） | ✅ 全部 UPHELD |

---

## 2. 逐条回应 Reviewer 的新发现

### 2.1 N-1：`MISSING_PLACEHOLDER_ZERO` 命名冗长 —— **采纳**

Reviewer 指出该字符串可简化为 `UNKNOWN`。

**Lead 的回应：部分采纳，但不改。**

理由：`MISSING_PLACEHOLDER_ZERO` 与 `UNKNOWN` 表达的是**两种不同的缺失**：

| 值 | 含义 | 依据 |
|---|---|---|
| `MISSING_PLACEHOLDER_ZERO` | 描述符为 **0/0**（占位零值），即原表用 0 冒充缺失 | C210 §6.2 |
| `UNKNOWN` | 描述符**真实存在但不在 SI 的 16 种溶剂表内** | C210 §6.1 |
| `NOT_USED` | `ratio = 0`，该溶剂**未被使用**（单一溶剂体系） | C211 修复 |

合并这三者会丢失"为什么不知道"的信息。按 v2.1 红线「所有缺失值保留 missing reason」，**保留区分**。

**但采纳 Reviewer 的底层关切**：这些字符串确实不友好。将在 C215 中增加一列 `identity_missing_reason`（枚举值），而保留 `solvent_a_name` 的原始标记。

### 2.2 N-2：validation set 配对覆盖不足 —— **❌ 误判，已用数据更正**

Reviewer 从 10 条抽样中观察到 2 条 validation 行"0 pairs"，推断 validation set  underrepresented。

**实测反驳：**

| 项 | 数值 |
|---|---:|
| training set 进入配对的 measurement | **1005 / 1085 = 92.6%** |
| validation set 进入配对的 measurement | **107 / 117 = 91.5%** |
| 两端都在 training 的配对 | 5,019 |
| 两端都在 validation 的配对 | 63 |
| **跨集配对** | **1,088** |

**validation set 的覆盖率是 91.5%，与 training 的 92.6% 基本一致，不存在 underrepresented。**

Reviewer 抽到的 2 条 validation 行恰好是**单金属条件**（`Ln c.c./mM` 为 0 或 0.01），
这类行无法形成配对，与它属于哪个 split 无关。

**但 Reviewer 触达了一个真问题**：**跨集配对 1,088 个（占 17.6%）**。
training set 与 validation set 是论文作者人为划分的，**同一个 `reference` 可能同时贡献两边的行**。
如果 C215/C217 把 validation set 当"外部验证"，会**泄漏**。

**这是 Reviewer 的功劳 —— 虽然它的结论错了，但方向指对了一个真实风险。** 记录为 **N-2'**：

> **N-2'（P1，新增）**：1,088 个跨集配对意味着 train/valid 的划分不是独立的。
> C217 若用 validation set 作外部验证，必须**按 reference 分组排除**，
> 不能依赖论文作者给出的 split。

### 2.3 §1.2 中 `phase_ratio_O_A` 显示为 `nan` —— **确认正确**

Reviewer 用 pandas 读 CSV 得到 `nan`。**Lead 用 csv 模块直接读，得到空字符串 `''`（6170/6170）**。

两者等价：pandas 默认把空字段解析为 NaN。**C210 R-01 的修复是有效的**（无任何行含真实值）。

> 建议 Reviewer 在后续报告中注明读取方式，避免"nan"被误读为"写入了 NaN 字符串"。

---

## 3. 对 Reviewer 4 项 C215 预注册条件的回应

| Reviewer 建议 | Lead 判定 | 说明 |
|---|---|---|
| 1. 修订 H4（Nd/Dy 方向依赖来源） | ✅ **完全接受** | 与 C211 §4 一致，Lead 已写入 Gate 报告 §四.2 |
| 2. 收窄 H1 到"有醚子集内" | ✅ **接受，但措辞需修正** | 见下 |
| 3. 增加失败标准（来源内方向可预测即成功） | ✅ **完全接受** | 这是关键，写入 C215 |
| 4. 记录 BLOCKED 项 | ✅ **完全接受** | 已在 Gate 报告 §五 |

### 3.1 对第 2 项的措辞修正

Reviewer 写的是"H1 tests ether effect WITHIN ether-containing amides; **noether control unavailable**"。

**"unavailable" 不准确。** 依据 C213 §7（DEC-357）：

- G1 的 13 条命中里**确实有 malonamide / diamide 文献**（无醚）
- `malonamide` vs `diglycolamide` 只差 `-CH2-` vs `-O-`，是 H_ether 最干净的 matched pair
- 它们 **`NO_PMCID`**（T&F / Elsevier / RSC 不在 Europe PMC OA 覆盖），**不是不存在**

**正确措辞**：
> H1 当前只能在有醚子集内检验，因为**无醚对照数据尚未获取到**（not "unavailable"）。
> 若后续通过机构订阅取得那 5 篇，H1 可恢复为完整的 matched-pair 检验。

这个区别很重要：它决定了 C215 是"永久放弃因果检验"还是"暂时降级"。

---

## 4. Reviewer 未覆盖但 Lead 主动补充的两项

### 4.1 C213 §7 的修订（Reviewer 报告时尚未存在）

Reviewer 审阅时 C213 报告尚无 §7。Lead 在审阅后复核 `SOURCE_NOTES/G1.md` 时发现
13 条命中里有 malonamide/diamide 类文献，已补写 §7 并同步修正 Gate 报告与 DECISIONS。

**这不是 Reviewer 的遗漏** —— 是时间差。但说明：**Reviewer 的"0 条新数据 PASS"判定
应更新为"0 条新数据，但已定位到 5 篇可获取目标"**。

### 4.2 独立复算（auditor 并行执行中）

Lead 同时派了 auditor 做**不看 Lead 代码、从原始 xlsx 独立复算**的核验。
Reviewer 的抽检是"抽样比对"，auditor 的是"全量重算"，两者互补。
auditor 结果出来后若与 Lead 不符，会单独记录并处理。

---

## 5. 结论

| 项 | 状态 |
|---|---|
| Reviewer 总判定 PASS | ✅ 接受 |
| N-1（命名） | 部分采纳（保留区分，C215 增加 reason 列） |
| N-2（validation 覆盖） | ❌ **误判**，实测 91.5% vs 92.6% |
| N-2'（跨集配对 1,088） | ✅ **新发现，采纳为 P1 风险** |
| 4 项 C215 条件 | ✅ 全部接受，第 2 项措辞修正 |
| Gate G-A | ✅ **PASS** |

**C215 可以解锁，但必须满足：**
1. H4 改写为"Nd/Dy 方向依赖来源"
2. H1 表述为"无醚对照尚未获取"（不是"不可用"）
3. 新增失败标准：来源内方向可预测即成功
4. C217 的 validation 必须按 `reference` 分组，不能用论文作者的 split（N-2'）
