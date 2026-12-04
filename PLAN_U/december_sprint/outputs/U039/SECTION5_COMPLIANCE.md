# §5「一个月边界」六项必做核对

**生成**：`scripts/pe_g201_section5_audit.py`
**依据**：`00_MASTER_PLAN.md` §5

---

## 一、六项【必须】

| 必做项 | 判定 | 证据 |
|---|---|---|
| 1. U030 数据审计 | DONE | `PLAN_U/december_sprint/outputs_auditor\gregoric_absolute_d_B.csv`（73 行） |
| 2. 数据字典与去重 | DONE | `data_dictionary.md` + `source_registry.csv`（29 来源）+ `experiment_registry.csv`（25 实验） |
| 3. M0/M1/M2 可运行 | DONE | `cpfe_m1.py`（存在）+ `U032_M0_M2_SUPPLEMENT.md`（存在） |
| 4. UT01–UT07 复核 | DONE | `PLAN_U/december_sprint/outputs\U039\ut01_ut07_evidence_matrix.csv`（7 条） |
| 5. 至少一轮完整来源留出 | DONE | `PLAN_U/december_sprint/outputs\U038\LOSO_ROUND_DONE.md`（存在） |
| 6. 独立复算 | DONE | `PLAN_U/december_sprint/outputs\U039\INDEPENDENT_RECOMPUTE.md` |

**⇒ 6 / 6 完成。**

## 二、逐项详情

### 1. U030 数据审计 — DONE

- 证据：`PLAN_U/december_sprint/outputs_auditor\gregoric_absolute_d_B.csv`（73 行）
- 详情：73 点；三 panel 独立标定（残差<0.0012）；图例 15 点已剔；守恒检验通过（DEC-1224）

### 2. 数据字典与去重 — DONE

- 证据：`data_dictionary.md` + `source_registry.csv`（29 来源）+ `experiment_registry.csv`（25 实验）
- 详情：含 D? 类别（删失不可判）；independence_group 用于去重；注：初版有 7 行 group 为空/占位，经退回后修正

### 3. M0/M1/M2 可运行 — DONE

- 证据：`cpfe_m1.py`（存在）+ `U032_M0_M2_SUPPLEMENT.md`（存在）
- 详情：M1 原有；M0/M2【本轮才补】（此前只有 M1，M0 出现 0 次）；M3 按验收「仅在独立约束存在时加」⇒ 不加；M0 RMSE 0.268 vs M1 0.252；M2 已实现但不可辨识

### 4. UT01–UT07 复核 — DONE

- 证据：`PLAN_U/december_sprint/outputs\U039\ut01_ut07_evidence_matrix.csv`（7 条）
- 详情：7 条全部有判定；其中 2 条 NOT_TESTED（UT01/UT07）；UT02 本轮由 NOT_IDENTIFIABLE 升为 SUPPORTED_WEAK（DEC-1269）

### 5. 至少一轮完整来源留出 — DONE

- 证据：`PLAN_U/december_sprint/outputs\U038\LOSO_ROUND_DONE.md`（存在）
- 详情：本轮才做（此前未做）；LOSO RMSE 0.1600–0.1794，比常数基线好 87%、比直接迁移好 78–80%；但仅 2 个来源 ⇒ 只能 2 折

### 6. 独立复算 — DONE

- 证据：`PLAN_U/december_sprint/outputs\U039\INDEPENDENT_RECOMPUTE.md`
- 详情：12 项全部一致（数据点数、UT05 单调性与残差、UT04 两个 ΔAICc、UT06 两个下界与两个违反数、UT03 显著峰数、UT02 两种口径 RMSE）

## 三、§5「尽力」与「不承诺」

**「尽力」四项**：

| 项 | 状态 |
|---|---|
| M3 非理想性 | **未做**（验收要求「仅在独立约束存在时加」，无独立约束）|
| 多金属响应矩阵文献搜集 | **已做**（U036：设计存在但无实测 D）|
| 跨配体族留出 | **不可行**（Zhao2025 与 Liu2022 同源）|
| 参数可辨识性 | **已做**（U032 两版 precheck + DEC-1181 澄清）|

**「不承诺」五项**：新实验 / 全量 DFT·MD / 全部原始数据恢复 / UT07 实验确认 / 理论必然成立 —— **均未做，且按计划不算失败**。
