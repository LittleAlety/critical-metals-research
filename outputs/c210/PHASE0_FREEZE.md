# 阶段 0 — v2.1 冻结与恢复

- 冻结时间: 2026-11-30
- 脚本: `scripts/c210_phase0_freeze.py`
- 完整机器可读记录: [`PHASE0_FREEZE.json`](PHASE0_FREEZE.json)

## 1. Git 状态（本地）

| 项 | 值 |
|---|---|
| HEAD | `61ff982d9732` |
| 分支 | `main` |
| 最近提交 | `61ff982d973222b8f2a4ea4a92d44e05d5726494|2026-11-29 23:21:35 +0800|docs: critica` |
| 已跟踪文件 | 250 |
| **未提交改动行数** | **12** |
| `git fetch --dry-run` | rc=128 `error: RPC failed; curl 56 Recv failure: Connection was reset
fatal: expected flush after ref listing` |

### 未提交改动清单

```
M DECISIONS.md
 M EVIDENCE_LEDGER.md
 M MANIFEST.sha256
 M PROJECT_STATE.md
 M README.md
?? MASTER_RESEARCH_PLAN.md
?? datasets/audit/p01_complete.py
?? datasets/audit/p01_matrix.py
?? outputs/
?? prompts/
?? reports/daily/2026-11-30.md
?? scripts/
```

> **D-01 仍未解决**：`git fetch` 因 github.com:443 连接重置失败，本地无法核对 `origin/main`。远端状态改用 GitHub API 读取（见下）。

## 2. 远端状态（GitHub API 视角）

| 项 | 值 |
|---|---|
| main HEAD | `1afae01cd330e5931cfdbee509591d7fb13bc23a` |
| 提交时间 | 2026-11-30T05:34:16Z |
| 提交信息 | `docs: critical metals research evidence base (v0.3)

稀土选择性分离的预研判定与证据链。

核心结论：在 O 给体酰胺类配体中，「有没有醚氧」决定 Nd/Dy 等金属对的方向
（有醚→重稀土优先、无醚→轻稀土优先）。Nd/Dy 的留一文献交叉验证精度 92.6%，
并经过 6 个独立角度检验（cluster-robust 置换 p=0.0010–` |

**本地 HEAD 与远端 main 是否同一提交**: **否**

## 3. 数据包哈希（v2.1 交接包）

| 归档 | 字节 | SHA-256 |
|---|---:|---|
| `CRST_data_v1.zip` | 69,583 | `aa8f9a041158f3ec52b4264508f1cde36e3518aa2d695bdb77c9bb691608d1d7` |
| `critical_metals_data_pilot.zip` | 67,591 | `9c0d6f29fb5a0fbc5803e1510cb5a2b3c6c21e058ad126caf9cdc5116e37dec3` |

包内 `MANIFEST.sha256` 条目数: **94**

### 解压副本 `CRST_data_v1/`（22 文件）

| 文件 | 字节 | SHA-256（前 16） |
|---|---:|---|
| `D_combined_review_pool.csv` | 83,541 | `ab0e71bc8e871efd` |
| `D_new_loading.csv` | 48,015 | `b8684d33db034614` |
| `PRIOR_PILOT_README.md` | 5,257 | `54fbdc12efe99308` |
| `README.md` | 5,034 | `8f859545e954db97` |
| `RESEARCH_DATA_PLAN.md` | 6,887 | `93b34aa57b4d7ea9` |
| `TOMANO_table2_consistency.csv` | 1,424 | `c272aaf18f9ba47e` |
| `aggregate_D.csv` | 2,349 | `b0aee1c6e7e71800` |
| `conditions_new_loading.csv` | 12,495 | `1bbf1e5b99564ba8` |
| `cross_section_audit.csv` | 1,267 | `b7b7493f4b1edcd9` |
| `extraction_PC88A_quarantine.csv` | 1,929 | `35cd69729630c29b` |
| `loading_capacity.csv` | 2,025 | `a4dd7b1488516786` |
| `missing_cells.csv` | 8,267 | `ab910b4bbd33e570` |
| `pairs_PC88A_quarantine.csv` | 12,087 | `6b39b682f5bb6f82` |
| `pairs_TOMANO_TBP.csv` | 21,518 | `ac69eda7bacb1548` |
| `pairs_new_loading.csv` | 39,954 | `92dbeedfb41873af` |
| `prior_experimental_logD.csv` | 37,447 | `54881b24d66a3ce6` |
| `prior_selectivity_pairs.csv` | 24,624 | `b4c53659989c8db6` |
| `response_intervals.csv` | 33,162 | `418a6dd1cfce20a4` |
| `reversal_candidates.csv` | 4,909 | `8e4688efb19f1358` |
| `single_mixed_matches.csv` | 271 | `d9954e476bb1dcdd` |
| `target_sources.csv` | 7,802 | `8e8a9f9e94e283a2` |
| `window_observations.csv` | 151 | `d83431d69de0c590` |

### 解压副本 `metals_data/`（10 文件）

| 文件 | 字节 | SHA-256（前 16） |
|---|---:|---|
| `README.md` | 5,257 | `54fbdc12efe99308` |
| `benchmark.py` | 3,299 | `11a9a3485509d48a` |
| `build.py` | 6,274 | `a1ee9627ecde4903` |
| `dataset_registry.csv` | 4,130 | `634619890127a8f3` |
| `experimental_logD.csv` | 37,447 | `54881b24d66a3ce6` |
| `fold_metrics.csv` | 12,693 | `68ec0bc98b2fcd49` |
| `model_metrics.csv` | 2,122 | `50adfe4110f3a4c4` |
| `oof_predictions.csv` | 250,300 | `c6087cf406339b74` |
| `resources.py` | 4,655 | `d118953d1001cfc2` |
| `selectivity_pairs.csv` | 24,624 | `b4c53659989c8db6` |

### 重复关系核验（交接包 §3 声称）

| CRST 文件 | Pilot 文件 | 交接包声称 | 本次实测 | 结论 |
|---|---|---|---|---|
| `prior_experimental_logD.csv` | `experimental_logD.csv` | SHA-256 相同 | 相同 | ✅ 确认 |
| `prior_selectivity_pairs.csv` | `selectivity_pairs.csv` | SHA-256 相同 | 相同 | ✅ 确认 |

## 4. 原始数据（P04 基线）

- 文件数: **17**
- 总字节: **30,660,666**
- 清单: `outputs/p04/RAW_HASH_MANIFEST.csv`（C210 结束时须逐一复核未变）

## 5. 环境

| 项 | 值 |
|---|---|
| Python | `C:\Users\Little Alety\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe` |
| 版本 | 3.12.14 |
| 平台 | Windows-11-10.0.26100-SP0 |

| 模块 | 版本 |
|---|---|
| numpy | 2.3.5 |
| pandas | 3.0.1 |
| openpyxl | 3.1.5 |
| lxml | 6.1.3 |
| scipy | 1.18.1 |
| sklearn | 1.9.1 |
| rdkit | 2026.09.2 |
| sympy | **未安装** |

## 6. 阶段 0 验收

| 验收项 | 状态 |
|---|---|
| Git commit/branch/status 记录 | ✅ `61ff982d` / `main` / 12 改动 |
| 两份数据包 SHA256 | ✅ 已记录 |
| 旧知识库版本保留 | ✅ v0.1/v0.2 原始 ZIP 在交接包内未改动 |
| 重复关系报告 | ✅ 见 §3 核验表 |
| 团队/Goal/任务板状态 | ✅ 见 `outputs/p00/TEAM_GOAL_TASKBOARD_RECORD.json` |
