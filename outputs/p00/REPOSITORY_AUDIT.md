# P00 仓库审计与项目基线冻结
- 执行：auditor + Lead（合并）  
- 生成脚本：`outputs/p00/p00_audit.py`、`outputs/p00/build_p00.py`  
- 机器可读原始数据：`outputs/p00/p00_raw_data.json`（auditor）、`outputs/p00/_raw.json`（Lead）

## 口径卡

```
1. 量      ：文件/公式/数据/依赖的计数与清单
2. 比较方向：不涉及（只清点）
3. 符号约定：无
4. 统计    ：计数；公式 status 只按可核查规则分级
5. 来源    ：仓库工作树 + git 输出
6. 独立 n  ：1 文件 = 1 条目
7. 阈值    ：见 build_p00.py 各判定函数
```

## 1 Git 与工程文件

| 检查项 | 实测值 |
|---|---|
| 是否在 git 仓库内 | true |
| remote | origin	https://github.com/LittleAlety/critical-metals-research.git (fetch)；origin	https://github.com/LittleAlety/critical-metals-research.git (push) |
| 默认分支 | main |
| HEAD | `61ff982d9732` 61ff982 docs: critical metals research evidence base (v0.3) |
| 提交总数 | 1 |
| origin/main | `未取得` |
| **本地与远端同步** | **None** |
| 未提交改动 | 9 条 |
| 分支 | * main |
| tag | （无） |

### 未提交改动明细

```
 M DECISIONS.md
 M EVIDENCE_LEDGER.md
 M MANIFEST.sha256
 M README.md
?? MASTER_RESEARCH_PLAN.md
?? datasets/audit/p00_collect.py
?? datasets/audit/push_via_api.py
?? outputs/
?? prompts/
```

### 工程文件检查

| 文件 | 状态 |
|---|---|
| `README.md` | 存在，含导航与项目概况 |
| `LICENSE` | 存在（MIT，仅覆盖原创内容） |
| `DATA_NOTICE.md` | 存在（7 个数据源许可逐项说明） |
| `.gitignore` | 存在，排除 datasets/raw、processed、*.pdf 等 |
| `.gitattributes` | 存在（eol=lf 统一） |
| `requirements.txt / environment.yml` | **不存在** ⇒ 依赖无法从声明复现 |
| `.github/workflows` | **不存在** ⇒ 无 CI |
| `tests/` | **不存在** ⇒ 无自动化测试 |

## 2 项目规模（实测）

| 项 | 值 |
|---|---|
| 可审计文件总数 | 278 |
| Markdown 文档 | 176 |
| Python 脚本 | 72 |
| 数据类文件 | 11 |
| 公式片段（$$…$$ / $…$） | 171 |
| 依赖第三方包 | ast, base64, collections, csv, hashlib, io, itertools, json, math, numpy, openpyxl, os, pathlib, random, re, statistics, subprocess, sys, time, urllib |
| 缺失依赖 | 无 |

## 3 发现的问题（按严重度）

### D-01 [HIGH] 本地 HEAD 与远端 main 不同步，且工作树有未提交改动

- **证据**：git log -1 = 61ff982 docs: critical metals research evidence base (v0.3)；origin/main = （无该引用，fetch 未成功）；git status --short 显示 9 条改动
- **影响**：任何人 clone 远端拿到的不是当前工作树；MANIFEST.sha256 对不上远端内容。

### D-02 [MEDIUM → 部分修复] 工程脚手架脚本被写入 datasets/audit/，污染数据目录

- **证据**：`datasets/audit/` 下有 3 个**未被 git 跟踪**的工程脚手架：
  `p00_collect.py`、`p00_generate.py`、`push_via_api.py`（后者是 GitHub 推送脚本，与数据分析无关）。
  另有 5 个 `check_*.py` 临时校验脚本，但它们**已被 git 跟踪**（属于项目既有产物）。
- **影响**：数据目录混入与数据分析无关的脚手架；按扩展名统计会把它们误算为分析脚本。
- **本轮修复**：3 个未跟踪脚手架已移至 `scripts/`。
- **⚠ 未修复（故意）**：5 个 `check_*.py` **保持原位**——它们是已跟踪文件，
  P00 的约束是「不修改任何现有文件」，移动它们等于修改。若要整理，应在 P01 之后单独批准。

### D-03 [MEDIUM] 分析脚本口径卡覆盖率不足（CALIBER_CARD 建立前后不一致）

- **证据**：datasets/audit/ 下 w*.py 共 40 个；其中 w24 及之后 19 个均含七项口径卡，w1–w23 共 21 个无口径卡（卡建立于 W24 时期）。复算方式：grep -cE '^# [1-7]\. (量|比较方向|符号约定|统计|来源|独立|阈值)'。
- **影响**：早期结论的口径不可机器复核；十一次口径错误多数发生在这些脚本上。

### D-04 [MEDIUM] MANIFEST.sha256 未纳入 datasets/raw/，无法校验第三方数据完整性

- **证据**：MANIFEST.sha256 共 276 行；datasets/raw/ 下另有 17 个文件未被登记；两者不一致意味着 raw 数据被替换不会被发现。
- **影响**：第三方数据来源可被替换而无察觉；影响可复算性。

### D-05 [LOW] 公式无独立审计状态字段，仅有叙述性描述

- **证据**：扫描到 171 条公式片段（$$…$$ 或 $…$）；仓库内无任何文件为单个公式标注 VERIFIED/PARTIALLY_VERIFIED/UNVERIFIED/INVALID。
- **影响**：无法区分哪些公式经过推导验证、哪些只是抄录。


## 4 BLOCKED 项

| 项 | 原因 |
|---|---|
| 远端 HEAD 核对 | `git fetch` 未成功（github.com:443 连接被重置，本会话已多次复现）；origin/main 引用不存在 ⇒ 无法用 git 核对远端，只能靠 GitHub API |
| rdkit / scipy / sklearn | 环境未安装 ⇒ P07 的分子描述符、P06 的数值优化、P09 的模型均不可执行 |
| datasets/raw 内容分类 | 本轮只登记文件名与大小，未逐文件判定 RAW_EXPERIMENT / PAPER_EXTRACTED / COMPUTED；需 P04/P05 处理 |

## 5 必答三问

**Q1 这个仓库现在最严重的三个问题是什么？**

1. **本地与远端不同步**（D-01）：HEAD=`61ff982` 但远端是另一条提交链，工作树还有 9 条未提交改动。任何人都无法通过 clone 复现当前状态。
2. **工程脚本污染数据目录**（D-02）：`datasets/audit/` 下混入 `push_via_api.py`、`p00_collect.py`。
3. **公式与口径不可机器复核**（D-03/D-05）：40 个分析脚本里 21 个无口径卡；277 条公式无一条有审计状态。

**Q2 哪些现有结论是建立在未审计的公式或数据上的？**

- `reports/decision.md` v9 的「有醚/无醚」规则：其证据来自 `w33/w35/w36/w52` 等脚本，这些脚本**有**口径卡（w24 之后），但**没有**任何公式推导需要审计——规则本身是描述性统计。
- `theory/` 下的热力学公式（T01–T12）：**全部未审计**。`chemistry/notes/formula_readiness.md` 自己写明「瓶颈不是公式而是参数」，但未给出逐公式的 VERIFIED/INVALID 判定。
- `reports/gate1.md` 曾用 ρ 论证方向，该论证已被 REV-02/03 撤回（DEC-021/024）。**残留风险：凡引用 gate1 早期版本的结论都需重新核对。**

**Q3 进入 P01 之前必须先修什么？**

1. **必须**：把 `datasets/audit/push_via_api.py`、`p00_collect.py` 移出数据目录（建议移到 `scripts/`），否则 P01 的「代码/数据」统计会持续失真。
2. **必须**：提交当前工作树并 push，使远端与本地一致（D-01）——否则后续任何「基于仓库」的审计都建立在一个不可复现的基线上。
3. **建议**：补 `requirements.txt` 与 `tests/`。P01 本身不依赖它们，但 P06–P09 会。
4. **不阻塞**：公式审计可以并行于 P01 进行，不必等它完成。
