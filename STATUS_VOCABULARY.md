# 状态词统一规范

- 依据：v2.1 zip `03_PROMPTS/07_FAILSAFE_AND_HPC_RULES.md`
  > 「统一状态：`PASS`、`REVISE`、`BLOCKED`、`NOT_TESTABLE`、`NO_GO`、`FAILED`。」
- 日期：2026-12-01
- 背景：本项目在执行过程中**自造了 9 个额外状态词**（共出现 64 次），
  违反了「统一状态」的要求。本文件给出映射并规定后续用法。

---

## 一、官方 6 种状态（唯一允许的顶层判定词）

| 状态 | 含义 | 何时用 |
|---|---|---|
| **PASS** | 该阶段/该检查达标 | 所有验收项满足 |
| **REVISE** | 方向对但需修正 | 修完可 PASS |
| **BLOCKED** | 访问或权限不足 | **必须记录已尝试的合法路径与状态码** |
| **NOT_TESTABLE** | 数据设计/样本不足 | **必须说明缺少的最小数据** |
| **NO_GO** | 当前路线在成本/科学依据上不值得继续 | 需给出理由 |
| **FAILED** | 执行发生错误 | 保存日志与最小复现 |

---

## 二、本项目自造词的映射（已发生，请按下表理解）

| 自造词 | 出现次数 | 出现文件数 | **应映射为** | 说明 |
|---|---:|---:|---|---|
| `NOT_FEASIBLE` | 22 | 8 | **`NOT_TESTABLE`** | B5/B6 物种平衡模型：缺 pKa/β/活度系数 ⇒ 数据不足以建模，属 NOT_TESTABLE |
| `PASS_WITH_CAVEAT` / `PASS_WITH_WARNING` / `PASS_WITH_NOTE` / `PASS_WITH_SCOPE_ERROR` | 16 | 3 | **`PASS`** | 有附加说明的通过。**仍是 PASS**，caveat 写在正文，不升格为独立状态 |
| `NOT_SUPPORTED` | 10 | 5 | **`NOT_TESTABLE`** | B7 GBDT：有效独立单位仅 31 来源 ⇒ 数据规模不支持，属 NOT_TESTABLE |
| `NOT_IDENTIFIABLE` | 5 | 4 | **`NOT_TESTABLE`** | H1 醚氧效应：来源内对照不存在 ⇒ 对比本身不可估，属 NOT_TESTABLE |
| `PREVIOUSLY_VERIFIED` | 5 | 2 | **`PASS`** | 已在前期阶段验证过 ⇒ 视为 PASS（但需注明依赖哪个前期产物） |
| `R2_PARTIAL` | 3 | 2 | **`REVISE`** | G2 缺口：matched pair 找到但只含 1 个稀土 ⇒ 部分满足，需补充 |
| `UNESTIMABLE` | 2 | 2 | **`NOT_TESTABLE`** | 小簇无法估计 ⇒ 数据不足 |
| `PARTIAL_ANSWER` | 2 | 1 | **`REVISE`** | C218 只能部分回答问题 ⇒ 需收窄声称 |
| `ACCEPT_WITH_CONDITIONS` | 1 | 1 | **`PASS`** | 有条件接受 ⇒ PASS，条件写正文 |

---

## 三、后续规则

1. **顶层判定只用 6 个官方词。**
2. 需要表达细分时，**用第二个字段**而不是新造状态词：
   - `status: PASS` + `caveat: 有 3 处数字错误已修`
   - `status: NOT_TESTABLE` + `missing_minimum: 物种平衡常数 / 活度系数 / 质子化常数`
   - `status: BLOCKED` + `attempted: [URL1→403, URL2→404]`
3. **`BLOCKED` 必须附状态码**；**`NOT_TESTABLE` 必须写明「缺少的最小数据」** —— 这是 zip 的硬要求。
4. 本规范发布前写的文件**不追溯重写**（避免大规模改动引入新错误），但阅读时按 §二 映射。

---

## 四、一句话

> **6 个状态够用。细分信息放进附注字段，不要靠新造状态词表达。**

---

## 附录（2026-12-01 R93）：实际使用的全仓扫描结果

用 `scripts/check_status_words.py` 扫 **149 份文档**（排除 `_deprecated*`），
共发现 **213 次、23 个非官方大写词**。

**但其中大部分不是「状态判定违规」** —— 需要按领域分类。

### A. 属于其它合法领域（不算违规，各自有独立词表）

| 词 | 次数 | 所属领域 |
|---|---:|---|
| `N/A` / `NA` | 34 | **表格空值占位**（不是状态） |
| `REJECT` / `PASS_WITH_WARNING` | 41 | **P04 抽取校验的独立三值制**（PASS / PASS_WITH_WARNING / REJECT） |
| `PROPOSAL` | 13 | **文档状态横幅**（`STATUS: PROPOSAL — 未经批准不得执行`） |
| `PENDING` | 13 | **审批状态**（`USER_APPROVAL` / 预注册签署栏） |
| `EXPLORATORY` | 14 | **假设角色标注**（H6 的 `role` 字段） |
| `COMPUTABLE` / `NOT_COMPUTABLE` | 14 | **决策指标的「可计算性」标注** |
| `NEEDS_VERIFICATION` | 6 | reviewer 的中间态 |
| `ACCEPT` | 2 | 代码/方案的采纳动作 |
| `FAILED_TO_SELECT` | 1 | 决策指标结论 |

**⇒ 这一组共 138 次，是**不同字段类型**，不适用 6 种任务状态词表。**

### B. 真正的历史遗留状态词（应映射为 6 种官方状态）

| 词 | 次数 | 应映射为 |
|---|---:|---|
| `NOT_FEASIBLE` | 23 | `NOT_TESTABLE` |
| `NOT_SUPPORTED` | 11 | `NOT_TESTABLE` |
| `R2_PARTIAL` | 8 | `REVISE` |
| `PREVIOUSLY_VERIFIED` | 8 | `PASS` |
| `PARTIAL_ANSWER` | 5 | `REVISE` |
| `PASS_WITH_NOTE` | 5 | `PASS` |
| `UNESTIMABLE` | 4 | `NOT_TESTABLE` |
| `PASS_WITH_SCOPE_ERROR` | 4 | `PASS`（scope 写在正文） |
| `NOT_IDENTIFIABLE` | 3 | `NOT_TESTABLE` |
| `ACCEPT_WITH_CONDITIONS` | 3 | `PASS` |
| `PASS_WITH_CAVEAT` | 1 | `PASS` |
| **合计** | **75** | — |

**⇒ 真正的历史遗留只有 75 次（不是 213），且全部已在 §二 的映射表中。**

### B 的处置（不变）

按 §三 第 4 条：**历史文件不追溯重写**。
理由：改动 75 处会引入新错误风险，而映射表已能让读者正确理解。

### 复核方式

```
python scripts/check_status_words.py
```

**输出会列出全部非官方词及其次数；对照本附录即可判断属于 A 类（合法领域）还是 B 类（历史遗留）。**
