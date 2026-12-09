# 任务验收标准补列（AGENT_TASK_TEMPLATE 处置）

- 日期：2026-12-01
- 依据：zip `05_TEMPLATES/AGENT_TASK_TEMPLATE.md`（17 字段）
- R78 审计结论：我的 `TASK_REPORT_CARDS.md` 用 10 字段，**缺 6 项**，其中 **`acceptance criteria`** 最重要
- 本文件处置：**只补 `acceptance criteria` 与 `checkpoint` 两列**，其余字段不适用（见 §三）

---

## 一、为什么只补这两列

| zip 字段 | 本项目是否适用 | 处理 |
|---|:---:|---|
| task_id | ✅ | 已有（C210/C211… 编号） |
| owner | ❌ | **单 Lead，无分工** —— 补了也是全填 lead，无信息量 |
| reviewer | ✅ | 已有「复核人」 |
| objective | ✅ | 已有「目标」 |
| exact input files / hashes | ✅ | 已有「输入」（部分含 SHA） |
| allowed write paths | ❌ | 无 write-path 限制（项目无多代理并发写） |
| forbidden write paths | ❌ | 同上 |
| dependencies | ⚠️ | 阶段有先后（C210→C211→C212），但不构成「阻塞」；已在 NAMING_MAP 说明 |
| commands actually run | ✅ | 已有「实际执行命令」 |
| expected outputs | ✅ | 已有「结果」 |
| **acceptance criteria** | ✅ | ❌ **缺 —— 本文件补** |
| failure/blocked conditions | ✅ | 已有「异常」 |
| resource budget | ❌ | 本项目无 HPC/无预算（湿实验未批） |
| **checkpoint/commit** | ✅ | ❌ **缺 —— 本文件补** |
| result | ✅ | 已有「结果」 |
| limitations | ✅ | 已有「局限」 |
| reviewer verdict | ✅ | 已有「状态」 |

**⇒ 补 2 列；说明 4 列不适用（owner / write paths / resource budget / forbidden paths）。**

---

## 二、补列内容

### 2.1 `acceptance criteria`（每个阶段「算不算做完」的可判定检查）

| 阶段 | **验收标准（可判定）** | 判定依据 | 结果 |
|---|---|---|:---:|
| **C210** | ①`volume ratio of solvent a/b` 与 O/A **在代码与报告中明确区分** ②`Ln c.c./mM` 是否入条件键有**逐行计数** ③酸类型缺失**如实保留**为 `NOT_SPECIFIED_IN_SI` ④原始 xlsx **SHA 不变** | `SCHEMA_SEMANTICS_AUDIT.md` + `CONDITION_KEY_TESTS.md`（10/10 PASS） | ✅ |
| **C211** | ①`STRICT_MIXTURE`、`STRICT_SINGLE_PROXY` 等**五层都有计数** ②偶数中位数用 `(v[n//2-1]+v[n//2])/2`（**不是** `v[n//2]`）③每对都报 `direction` 与 `independent_unit` ④重建对数与 diff 覆盖原对数 | `PAIR_RECONSTRUCTION_REPORT.md` + `PAIR_VALIDATION.py`（12/12 PASS） | ✅ |
| **C212** | ①两包文件级 SHA 重复**逐一列出** ②`146` 重复只保留 1 条 canonical、两份归档**原样保留** ③`492 = 146 + 346` 经**集合运算**验证 ④`single_mixed_matches = 0` 如实报告 | `DATASET_INTEGRATION_REPORT.md` + `DUPLICATE_MAP.csv` | ✅ |
| **C213** | ①每条记录都有 **DOI + 页/表/图 + 状态** ②付费墙记 `BLOCKED` 且**不绕过** ③**不把论文数当数据量**（报告写「0 条新数据」） | `TARGETED_DATA_ACQUISITION.csv`（54）+ `BLOCKED_ACCESS_LOG.md` | ✅ |
| **C214** | ①**无一条结构由 ECFP 反推**（C4 违规 = 0）②不确定结构留 `UNKNOWN` ③商业混合物用产品级表示 | `LIGAND_IDENTITY_REGISTRY.csv`（124） | ✅ |
| **C215** | ①5 条假设**全部冻结**且有 `test`/`falsification` ②`H1` 可识别性判定为 `NOT_IDENTIFIABLE` ③产出哈希已锁 | `HYPOTHESIS_REGISTRY.csv` + `PREREGISTRATION_FREEZE.json` | ✅ |
| **C216** | ①**未启动** ②未启动理由（Gate G-B 不满足）**书面记录** | 本文件 + `ZIP_COMPLIANCE_MATRIX.md` §五 | ✅（`NO_GO`） |
| **C217** | ①B0–B4 有 MAE/RMSE/方向 ②**三重切分**（source/series/ligand-family）都有结果 ③**五项决策指标**全有结论 ④不可算的标 `NOT_TESTABLE` 且说明缺什么 | `MODEL_LADDER.csv`（19 行）+ `DECISION_METRICS.csv`（36 行） | ✅ |
| **C218** | ①**三方向外部验证都有结论**（含 0 数据的如实报告）②DOE 有矩阵 + 盲化 + 模板 + 成本 + 停止规则 ③`USER_APPROVAL` 为 `PENDING`（**未执行实验**） | `EXTERNAL_VALIDATION_REPORT.md` + `USER_APPROVAL.md` | ✅ |

### 2.2 `checkpoint / commit`

**本项目的 git 状态说明**（与常规仓库不同，必须写清）：

| 项 | 实际 |
|---|---|
| 本地 HEAD | **陈旧** —— 推送走 GitHub Git Data API，`git fetch` 会重置 |
| 远端 main | 每轮推送后更新（最新见 `TEAM_GOAL_TASKBOARD_RECORD.json` 或远端 API） |
| **checkpoint 形式** | **不是 git commit message，而是每轮的 `DECISIONS.md` 条目 + `MANIFEST.sha256` 重算** |
| tag | `p00-baseline` 建在远端 `5ab93d29dea7cc7d7a90c0c205f937b670105804`（含 682 条 manifest） |

**⇒ 本项目的「checkpoint」= `DECISIONS.md` 的 DEC 编号 + 当轮 manifest**。
**每个阶段的完成对应 DEC 区间**：

| 阶段 | 对应 DEC 区间（约） |
|---|---|
| C210 | DEC-1xx（Phase 0 冻结） |
| C211 | DEC-1xx–2xx（配对重建） |
| C212 | DEC-2xx（整合） |
| C213 | DEC-3xx（定向获取，含 R2 重试） |
| C214 | DEC-3xx（配体身份） |
| C215 | DEC-4xx（预注册 v3 冻结） |
| C217 | DEC-4xx–5xx（模型阶梯 + 五项指标） |
| C218 | DEC-4xx–6xx（DOE + 设计规格 + 预注册） |

**注**：DEC 编号未按阶段严格分段（是全局递增），**上表是「近似区间」，不可当作精确定位**。

---

## 三、明确不适用的字段（附理由）

| 字段 | 不适用理由 |
|---|---|
| `owner` | 本项目**单 Lead**（团队成员只做审校/提案，不做实现分工）。填 `lead` 无信息量 |
| `allowed write paths` / `forbidden write paths` | 无多代理并发写；实际约束是「不覆盖 raw」（`MANIFEST` + `RAW_HASH` 已保证） |
| `resource budget` | **无 HPC 使用、无湿实验支出**（未批准）。唯一资源是 token，未设预算 |
| `dependencies` | 阶段有先后但不构成阻塞；`NAMING_MAP.md` 已说明阶段对应关系 |

---

## 四、与 `TASK_REPORT_CARDS.md` 的关系

| 文件 | 作用 |
|---|---|
| `TASK_REPORT_CARDS.md` | 10 字段的**内容卡**（目标/输入/命令/版本/独立单位/结果/局限/异常/复核人/状态） |
| **本文件** | 补 **acceptance criteria**（可判定标准）与 **checkpoint**（DEC + manifest） |
| **合起来** | 覆盖 zip 17 字段中**适用的 13 项**；4 项明确不适用并给了理由 |

---

## 五、一句话

> **zip 的 AGENT_TASK_TEMPLATE 有 17 字段，本项目适用 13 项。**
> **之前缺的是 2 项（acceptance criteria / checkpoint），本文件补上；**
> **另 4 项（owner / write paths / resource budget / forbidden paths）在本项目结构下不适用，已逐一说明理由。**
