# 模板一致性审计（zip `05_TEMPLATES/`）

- 日期：2026-12-01
- 性质：**第三层合规审计**（验收标准/模板的具体字段是否被遵守）
- 结果：**两份模板不符合**，已给出映射与修正方案

---

## 一、`CALIBER_CARD_TEMPLATE.md`：不符合

### 1.1 zip 要求的 7 项

| # | 字段 | 要求 |
|:--:|---|---|
| 1 | **量** | 明确测量量、单位、变换、计算公式 |
| 2 | **比较方向** | A/B 的固定方向、正负号含义 |
| 3 | **符号约定** | log 底数、alpha 定义、是否反向、删失符号 |
| 4 | **统计** | 检验、重采样层级、CI、重复处理、多重检验 |
| 5 | **来源** | DOI、表/图/页、原始文件 hash、提取方式 |
| 6 | **独立 n** | 行数之外，明确独立实验/series/source/ligand 的数量 |
| 7 | **阈值** | 预先定义阈值、来源、敏感性分析和适用域 |

### 1.2 我实际用的是另一套

| # | 我的字段 | 与 zip 的对应 |
|:--:|---|---|
| 1 | 目的 | ❌ 无对应（zip 要的是「量」） |
| 2 | 输入 | ⚠️ 部分对应「来源」（但没有 DOI/页图/hash） |
| 3 | 输出 | ❌ 无对应 |
| 4 | 单位 | ⚠️ 部分对应「量」 |
| 5 | 口径 | ⚠️ 部分对应「符号约定」/「阈值」 |
| 6 | 局限 | ⚠️ 部分对应「阈值」中的敏感性 |
| 7 | 可复现 | ❌ 无对应 |

**⇒ 三个 zip 必填项完全缺失：**
- ❌ **比较方向**（A/B 固定方向、正负号含义）
- ❌ **符号约定**（log 底数、alpha 定义）
- ❌ **统计**（检验、重采样层级、CI、多重检验）
- ❌ **独立 n**（只在部分脚本的「口径」里隐含提到，没有独立字段）
- ❌ **阈值**（没有预先定义）

### 1.3 影响评估

| 脚本类型 | 影响 |
|---|---|
| **`scripts/c21x_*.py`（核心分析）** | ⚠️ **中** —— 这些脚本的「口径」栏里写了 logα 定义与 A/B 方向，但**没有独立的「符号约定」「统计」「阈值」字段** |
| `scripts/propagate_*` / `sync_*`（文档维护） | ✅ 低 —— 不涉及统计量 |
| `scripts/c218_*`（样本量计算） | ⚠️ 中 —— 写了 power/α，但没有预定义阈值 |

**⇒ 核心分析脚本的 CALIBER_CARD 信息是「有但散落」，不是「缺失」。**
**但不符合模板的字段结构，外部审计者按模板字段找不到内容。**

### 1.4 修正方案（两个选项）

| 选项 | 做法 | 代价 |
|---|---|---|
| **A. 事后补全** | 给核心分析脚本（约 12 个）补全 7 字段 | 改动 12 个文件，有引入错误风险 |
| **B. 建映射表（推荐）** | 建一份 `CALIBER_CARD_CONFORMANCE.md`，把每个脚本的实际内容映射到 zip 的 7 个字段 | **零改动风险**，且外部审计者可查 |

**建议 B**，理由：现有脚本的 CALIBER_CARD 内容其实**足够**（含口径、局限、复现命令），
只是字段名与模板不同。**映射表能让审计者按模板字段找到对应内容，不需要改脚本。**

**同时**：**从本文件起，新建脚本一律用 zip 的 7 字段模板。**

---

## 二、`AGENT_TASK_TEMPLATE.md`：部分符合

### 2.1 zip 要求的 15 字段

`task_id / owner / reviewer / objective / exact input files+hashes / allowed write paths /
forbidden write paths / dependencies / commands actually run / expected outputs /
acceptance criteria / failure+blocked conditions / resource budget / checkpoint+commit /
result / limitations / reviewer verdict`

（实为 17 个 bullet）

### 2.2 我在 `TASK_REPORT_CARDS.md` 里用的 10 字段

`目标 / 输入 / 实际执行命令 / 版本 / 独立样本单位 / 结果 / 局限 / 异常 / 复核人 / 状态`

### 2.3 逐项对比

| zip 字段 | 我的字段 | 状态 |
|---|---|:---:|
| task_id | （卡内以 C210/C211 标识） | ⚠️ 近似 |
| owner | — | ❌ 缺 |
| reviewer | 复核人 | ✅ |
| objective | 目标 | ✅ |
| exact input files / hashes | 输入（部分含 SHA） | ⚠️ 部分 |
| allowed write paths | — | ❌ 缺 |
| forbidden write paths | — | ❌ 缺 |
| dependencies | — | ❌ 缺 |
| commands actually run | 实际执行命令 | ✅ |
| expected outputs | 结果 | ⚠️ 近似 |
| acceptance criteria | — | ❌ **缺（重要）** |
| failure/blocked conditions | 异常 | ⚠️ 部分 |
| resource budget | — | ❌ 缺 |
| checkpoint/commit | — | ❌ 缺 |
| result | 结果 | ✅ |
| limitations | 局限 | ✅ |
| reviewer verdict | 状态 | ✅ |

**⇒ 缺 6 项**：`owner`、`allowed/forbidden write paths`、`dependencies`、
**`acceptance criteria`**、`resource budget`、`checkpoint/commit`。

**其中 `acceptance criteria` 最重要** —— 没有它，无法判断任务「算不算做完」。

### 2.4 修正方案

**建 `TASK_ACCEPTANCE_BACKFILL.md`**：只为 9 个阶段补 `acceptance criteria` 与 `checkpoint/commit`
两列（其余字段对本项目不适用：单 Lead 无 owner 分工、无 write-path 限制、无资源预算）。

**不追溯改 `TASK_REPORT_CARDS.md`**（改动风险 > 收益），新表补充。

---

## 三、`DATA_RECORD_TEMPLATE.md` / `PAIR_AUDIT_TEMPLATE.md`：已覆盖

| 模板 | 对应产物 | 状态 |
|---|---|:---:|
| `DATA_RECORD_TEMPLATE`（26 字段） | `outputs/c218/DATA_TEMPLATE.csv`（**50 列**，超集） | ✅ |
| `PAIR_AUDIT_TEMPLATE` | `outputs/c211/PAIRS_REBUILT.csv`（含 pair_id / metal_A/B / direction / measurement_id_A/B / source / series / 独立单位 / tier） | ✅ |

**⇒ 这两份模板的字段**全部**被现有产物覆盖（甚至是超集）。**

---

## 四、汇总

| 模板 | 状态 | 缺失字段 | 处理 |
|---|:---:|---|---|
| `CALIBER_CARD_TEMPLATE` | ❌ **不符合** | 比较方向 / 符号约定 / 统计 / 独立n / 阈值（5 项） | **建映射表** + 新脚本用标准模板 |
| `AGENT_TASK_TEMPLATE` | ⚠️ **部分符合** | owner / write paths / dependencies / **acceptance criteria** / budget / commit（6 项） | **补建 acceptance + commit 两列** |
| `DATA_RECORD_TEMPLATE` | ✅ 符合 | — | 无需处理 |
| `PAIR_AUDIT_TEMPLATE` | ✅ 符合 | — | 无需处理 |

---

## 五、一句话

> **四份模板里两份符合、两份不符合。**
> **不符合的两份，问题都是「内容有但字段结构不同」** ——
> 所以选择**建映射/补列**而不是改写历史文件，避免引入新错误。
>
> **从本文件起，新建脚本与任务记录一律用 zip 的标准字段。**
