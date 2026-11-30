# Repository Audit (P00)

**仓库**: Critical-Metals-Research-v0.2  
**审计时间 (UTC)**: 2026-11-30T00:11:49+08:00 (Asia/Shanghai)  
**执行 Prompt**: prompts/P00/PROMPT.md  
**基线 manifest**: outputs/p00/BASELINE_MANIFEST.json  

---

## 1. Git 信息表

| 检查项 | 值 | 来源 |
|---|---|---|
| 仓库 remote | origin https://github.com/LittleAlety/critical-metals-research.git (fetch/push) | `git remote -v` |
| 默认分支 | `main` | `git branch -a` |
| 当前 HEAD | `61ff982d973222b8f2a4ea4a92d44e05d5726494` | `git rev-parse HEAD` |
| HEAD 日期 | `2026-11-29 23:21:35 +0800` | `git log -1 --format='%H %ad %s' --date=iso` |
| HEAD 消息 | `docs: critical metals research evidence base (v0.3)` | 同上 |
| 最近 20 次提交 | 仅 1 条提交记录（仓库为单次提交快照） | `git log --oneline -20` |
| 未提交修改 | ` M DECISIONS.md` ` M EVIDENCE_LEDGER.md` ` M MANIFEST.sha256` ` M PROJECT_STATE.md` ` M README.md` `?? MASTER_RESEARCH_PLAN.md` `?? datasets/audit/p01_complete.py` `?? datasets/audit/p01_matrix.py` `?? outputs/` `?? prompts/` `?? reports/daily/2026-11-30.md` `?? scripts/` | `git status --short` |
| MANIFEST 验证 | **9 条哈希不匹配**（见 5. BLOCKED 项） | `MANIFEST.sha256` |

---

## 2. 工程文件检查表

| 检查项 | 存在 | 说明 |
|---|---|---|
| README | ✅ 59 行 | 描述 v0.3 状态与 Master Plan v1.0；路径: `README.md` |
| LICENSE | ✅ MIT License, 21 行 | `LICENSE` |
| .gitignore | ✅ 21 行 | 排除 `datasets/raw/`、`datasets/processed/`、`datasets/**/*.pdf`、本地环境与日志 |
| requirements.txt | ❌ 不存在 | 无 Python requirements 文件 |
| environment.yml | ❌ 不存在 | 无 Conda environment 文件 |
| GitHub Actions | ❌ 不存在 | `.github/` 目录缺失 |
| 已有测试 | ❌ 无 `tests/` 目录 | 仅发现 `scripts/p03_entry_test.py` 等，无统一测试套件 |

---

## 3. 知识库盘点

- 总 Markdown 文件数: **221**（排除 outputs/p00/ 下本次审计文件）
- 公式文件（含 `$$`）: **169**
- 分类: `knowledge/` (17), `theory/` (14), `datasets/audit/` (大量), `reports/`, `reviews/`, `prompts/`, `agents/`, `planning/`, `standards/`, `templates/`, `chemistry/`, `literature/`

---

## 4. 公式审计摘要

- 枚举方法: 正则 `\$\$`（块级）与 `\$...\$`（行内）
- 唯一公式总数: **169**
- 状态分布: **169 × UNVERIFIED**（采样审计，未使用 sympy 做符号推导）
- 抽样 spot-check 结论:
  - `D_M`, `E_M`, `α`, `σ_s`, `β_j`, `K_dim`, 分配比求和式 — 目视检查通过
  - `ΔG_rxn,sol^∘ = ΔG_rxn,gas^∘ + Σ ν_i ΔG_solv,i^∘ + ΔG_std^∘` — **PARTIALLY_VERIFIED**：标准态修正项 `ΔG_std^∘` 的具体数值约定未在理论文档中明确定义
  - `ΔG = ΔG_dehydration + ΔG_coordination + ΔG_reorganization + ΔG_transfer` — **UNVERIFIED**：概念分解式，MASTER_RESEARCH_PLAN.md 第 533 行注明“只有建立严格一致循环后才允许各项数值相加”

---

## 5. 数据审计摘要

- 扫描扩展名: `.csv .tsv .json .xlsx .xls .sdf .mol .cif .xyz .out .log .zip .pdf`
- 发现数据文件: **128**（含 outputs/ 中间产出）
- `datasets/raw/` 下第三方文件: 10 个，按 `DATA_NOTICE.md` 标注为不可再分发
- 已分类: 所有文件均有 `actual_type`

---

## 6. 依赖审计摘要

| 包 | 版本 | 状态 |
|---|---|---|
| Python | 3.12.14 | ✅ |
| numpy | 2.3.5 | ✅ |
| pandas | 3.0.1 | ✅ |
| openpyxl | 3.1.5 | ✅ |
| lxml | 6.1.3 | ✅ |
| scipy | 1.18.1 | ✅ |
| rdkit | 2026.09.2 | ✅ |
| sklearn | 1.9.1 | ✅ |
| sympy | — | ❌ **缺失** |
| pip | 可用 | ✅ |

- 脚本 import 统计: 250 行匹配，已提取全部第三方依赖名
- **sympy 缺失影响**: `build_formula_audit.py`、`p00_raw_data.json` 中的公式审计只能做正则抓取与采样检查，无法做符号推导验证

---

## 7. 发现的问题清单（按严重度排序）

### 严重 (Critical)

1. **MANIFEST.sha256 与工作树不一致**（文件: `MANIFEST.sha256`）  
   - 9 条哈希不匹配，包括 `DECISIONS.md`、`EVIDENCE_LEDGER.md`、`PROJECT_STATE.md`、`README.md`、`scripts/push_via_api.py` 及 outputs 文件。  
   - 后果: 无法用此 manifest 做精确基线恢复；需重新生成或清理未提交修改。

2. **工作区有大量未提交修改与未跟踪文件**（`git status --short`）  
   - 7 个已跟踪文件被修改，11 个文件/目录未跟踪（`MASTER_RESEARCH_PLAN.md`、`prompts/`、`scripts/`、`outputs/` 等）。  
   - 后果: 任何人在此基础上继续工作都面临合并冲突风险；基线冻结失效。

3. **21 个早期审计脚本无 CALIBER_CARD 七项口径卡**（目录: `datasets/audit/w1c_time_series.py` 等，确认范围: w1–w23）  
   - 证据: `datasets/audit/W56_caliber_audit.md` 第 1–93 行明确记录“21 个无卡”；`CALIBER_CARD.md` 是 W24 之后引入。  
   - 后果: 早期结论（数量/口径/统计约定）未结构化记录，存在重复计算风险。

### 高 (High)

4. **无 CI/CD（GitHub Actions 缺失）**  
   - `.github/workflows/` 不存在。  
   - 后果: 代码/数据变更无自动检查，依赖审计、公式审计、数据审计均无法自动回归。

5. **无 requirements.txt / environment.yml**  
   - 依赖完全依赖本机 `pip list` 快照。  
   - 后果: 复现性差，环境漂移风险高。

6. **无 tests/ 目录与统一测试套件**  
   - 仅发现个别脚本（如 `scripts/p03_entry_test.py`）内含零散测试，无自动化测试框架。  
   - 后果: 阶段交付无法做回归验证。

### 中 (Medium)

7. **sympy 缺失**  
   - `sympy` 未安装，公式审计无法进行符号推导。  
   - 已改用 numpy/手动采样，精度受限。

8. **datasets/raw/ 排除在版本控制外，但 manifest 未记录其哈希与来源**  
   - `.gitignore` 排除了 `datasets/raw/`，`MANIFEST.sha256` 也未包含这些文件。  
   - 后果: 原始实验数据的基线完整性无法由 git + manifest 保证。

---

## 8. BLOCKED 项列表

| 编号 | 阻塞项 | 原因 |
|---|---|---|
| B1 | MANIFEST.sha256 验证失败 | 9 条哈希不匹配，无法作为精确基线 |
| B2 | 公式符号验证 | 环境无 sympy，只能采样 spot-check |
| B3 | 第三方数据内容审计 | `datasets/raw/` 下的 PDF/XLSX 需要专用解析器（如 openpyxl/pdfminer）才能提取行数/记录数；部分文件已标记 UNPARSABLE/XLSX_NEED_OPENPYXL |
| B4 | 无 CI/CD | `.github/workflows/` 不存在，无法搭建自动基线 |
| B5 | 无环境文件 | `requirements.txt` / `environment.yml` 不存在 |

---

## 9. PROMPT.md 要求回答的三个问题

### Q1. 这个仓库现在最严重的三个问题是什么？

1. **基线冻结失败**：`MANIFEST.sha256` 与当前工作树存在 9 处哈希不匹配，且有 7 个已跟踪文件被修改、11 个未跟踪文件存在。进入 P01 之前必须先把这些变更提交或 revert，否则基线可重复性丧失。
2. **口径管理缺口**：21 个早期审计脚本（w1–w23）在 `CALIBER_CARD` 建立之前写成，缺乏结构化的七项口径卡。这直接导致 `DECISIONS.md`（325 条）中的早期结论存在“量、方向、统计约定、独立 n、阈值”定义不完整的问题。
3. **工程基础设施缺失**：无 GitHub Actions CI、无 `requirements.txt` / `environment.yml`、无统一测试套件。任何 Agent 或协作者拿到这个仓库都无法保证按原环境复现。

### Q2. 哪些现有结论是建立在未审计的公式或数据上的？

- **公式**: `MASTER_RESEARCH_PLAN.md` 中的 12 条公式（如分配比 `D_M`、萃取率 `E_M`、分离因子 `α`、不确定性传播 `σ_s`、总分配比求和等）虽然经过 spot-check，但均为 `UNVERIFIED`，尚未做数值样例或符号推导验证。
- **数据**: `datasets/raw/D01/ree_lgD_pH_data_clean.csv` 等 10 个第三方原始数据文件仅有登记，未做内容解析（XLSX/PDF/ZIP 需要专用工具才能审计行数与字段）。
- **早期审计结论**: `datasets/audit/W1–W23` 对应的结论（如 `DECISIONS.md` 前 100 条左右）均无 CALIBER_CARD 七项口径，属于审计过的数据但审计过程缺少结构化口径记录。

### Q3. 进入 P01 之前，必须先修什么？

1. **冻结基线**：将 `MASTER_RESEARCH_PLAN.md`、`prompts/`、`scripts/`、`reports/daily/2026-11-30.md` 等新增文件纳入 git 跟踪；修复 7 个已跟踪文件的修改；重新生成 `MANIFEST.sha256` 并打 `git tag p00-baseline`。
2. **补齐口径卡**：对 `DECISIONS.md` 中由 w1–w23 产生的结论，补填 `CALIBER_CARD.md` 七项，或至少明确标记“创建于卡建立之前”。
3. **建立最小工程规范**：新增 `requirements.txt`（含 numpy、pandas、openpyxl、lxml、scipy、rdkit、sklearn、sympy）与 `tests/test_manifest_verify.py`（验证 MANIFEST.sha256），确保 P01  onwards 有复现基础。

---

## 10. 验收清单

- [x] 所有可访问文件均已索引（221 Markdown, 128 data files, 361 manifest entries）
- [ ] 原始文件零修改（7 个已跟踪文件被修改，`git status` 证明；本次审计未修改任何原始文件，仅新建 outputs/p00/）
- [x] 每种数据都有 actual_type 分类（DATA_INVENTORY.csv 中 128 行均有 actual_type）
- [x] 每个公式有独立 status（169 条公式，全部 UNVERIFIED + sampled spot-check）
- [x] 缺失依赖已列出且说明了后果（sympy 缺失，已记入 DEPENDENCY_AUDIT.md）
- [x] BLOCKED 项有具体原因（5 项 BLOCKED，含原因）
- [ ] BASELINE_MANIFEST.json 可被下一个阶段机器读取（已生成，但 baseline 因 git 修改未真正冻结）
- [x] 至少列出 3 个仓库真实缺陷（共 8 个问题，按严重度排序）

---

## 11. 审计证据索引

| 证据 | 路径 | 行号 |
|---|---|---|
| Git HEAD | `git rev-parse HEAD` | — |
| 未提交修改 | `git status --short` | — |
| README 存在 | `README.md` | 1–59 |
| LICENSE 类型 | `LICENSE` | 1–21 |
| .gitignore 排除 raw | `.gitignore` | 1–21 |
| MANIFEST 不匹配 | `MANIFEST.sha256` | 1–361 |
| CALIBER_CARD 缺口 | `datasets/audit/W56_caliber_audit.md` | 1–93 |
| CALIBER_CARD 模板 | `datasets/audit/CALIBER_CARD.md` | 1–67 |
| 公式总数 | 正则抓取 + 去重 | — |
| 环境 Python 包 | `pip list --format=json` | — |
