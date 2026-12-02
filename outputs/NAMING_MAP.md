# 目录命名对照（重要 —— 防误读）

v2.1 zip 里的阶段编号是**权威定义**。此前 Lead 把 C215 预注册的**分析执行**
放在了 `outputs/c217/`，与 zip 的 C217 定义不符。已整理如下。

| zip 阶段 | zip 定义 | 本仓库目录 | 状态 |
|---|---|---|---|
| C210 | Phase0 冻结 / 字段语义 / 重复行 | `outputs/c210/` | ✅ 完成 |
| C211 | 配对重建 | `outputs/c211/` | ✅ 完成 |
| C212 | 数据整合 / 血缘 | `outputs/c212/` | ✅ 完成 |
| C213 | 定向数据获取 | `outputs/c213/` | ✅ 完成（0 新数据，6 缺口） |
| C214 | 配体身份登记 | `outputs/c214/` | ✅ 完成（124 条） |
| C215 | **预注册**（假设/统计方案/拆分清单） | `outputs/c215/` | ✅ 已冻结 v3 |
| **C215-exec** | **执行 C215 预注册的三层分析** | **`outputs/c215_exec/`** | ✅ 完成（L-A/L-B/L-C） |
| C216 | DFT 方法审计 | — | ⛔ **未启动**（G-B 不满足，禁止） |
| **C217** | **条件响应与物理残差模型（B0–B7 阶梯）** | `outputs/c217/` | ⏳ **待做** |
| C218 | 独立外部验证 + DOE | `outputs/c218/` | 🔄 进行中 |

## 关键澄清

1. **`outputs/c215_exec/`** = 执行 C215 冻结的预注册分析（L-A 单源配对 / L-B 来源级 / L-C 配体类别）。
   它**不是** zip 的 C217。三层结论：L-A 方向一致但结构差为 −CH₂−O− 插入 ⇒ 不可归因；
   L-B ICC = 0.783 ⇒ 来源主导、不可识别；L-C 与 L-A 同向。

> **ICC 口径**：0.783 仅适用于 **Nd/Dy + 酰胺子集（18 来源 / 55 对）**。全数据集（4,761 对 / 31 来源）的 ICC = **0.4919**；Nd/Dy 全配体（65 对 / 23 来源）= **0.7450**。三者不可混用。

2. **`outputs/c217/`** = zip 定义的 **C217 条件响应与物理残差模型**，要求 B0–B7 模型阶梯 +
   leave-one-series/source-group/ligand-family-out 三重切分 + MAE/RMSE/方向准确率/PI 覆盖率/拒绝率/适用域。

3. **（2026-12-01 更新）`outputs/c217/` 现已收录 R41–R95 的 12 份新分析**，共 33 个文件：

   | 文件 | 内容 |
   |---|---|
   | `C217_MODEL_REPORT.md` / `MODEL_LADDER.csv` | zip 要求的 B0–B7 模型阶梯 |
   | `C217_VERDICT.md` | 结项判定（7 条「无法检验核心假说」理由） |
   | `C217_METRICS_ADDENDUM.md` / `DECISION_METRICS.csv` | zip 要求的五项决策指标 |
   | `COLUMN_CONDITION_VS_SOURCE.md` | **245 列 × 45 来源分类**：条件其实是来源标签 |
   | `B1_LNC_CONTAMINATION.md` / `B1_DECOMPOSITION*.md` | `ln` 负载是来源常量；**含一处已更正错误** |
   | `B2_SOURCE_CONFOUNDING.md` | 90% 配体类别只属 1 来源 |
   | `METAL_PAIR_CROSS_SOURCE_VARIATION.md` | **91 金属对 0 个方向一致** |
   | `CONDITION_EFFECT_LOCAL_VS_GLOBAL.md` | **条件效应局部可学、全局不可聚合** |
   | `LANTHANIDE_CONTRACTION_EXPLORATORY.md` | 镧系收缩解释 26% 方差（唯一不受来源混杂） |
   | `CHEMICAL_DISTANCE_STABILITY.md` | 符号一致率随 ΔZ 下降（p=0.0004） |

   **此前的三层分析仍在 `outputs/c215_exec/`（8 个文件）**，未移动。
   历史版本见 git 提交 `29b8e7ad` 之前。

4. **（2026-12-01 新增）`outputs/d01_replication/`** = R36–R40 的**跨数据集复制检验**。
   用 D01（MARIS，633 对 / 22 组）独立检验 D16 的两项核心结论：
   **ICC 0.4716 vs 0.4919（差 0.02）**、**B1−B0 = +11.7% vs +34%（同向）**。
   **边界**：D01 的 Nd/Dy 仅 11 对 / 3 组 ⇒ 无法做 Nd/Dy 子集复制。

5. **（2026-12-02 新增）`outputs/c219/`** = **对用户提供的「24 项文件」数据集的质量审计**。
   核心产出：
   | 文件 | 结论 |
   |---|---|
   | `NEW_DATASET_ASSESSMENT.md` | 22,444 行 / 150 DOI；**SMILES 与酸类型是 D16 缺的**；顶部有两次自我更正 |
   | `SMILES_INTEGRITY_ISSUE.md` | **`(PhSO3Na)2-BTBP` 的 SMILES 竟是 TODGA**，19 个 SMILES 被多个配体名共用 |
   | `OVERLAP_WITH_D16.md` | **来源 A = D16 的 `ref=5`**（14 个无醚 logD 逐字符相同）；30 个 DOI 是 D16 老数据 |
   | `ACID_TYPE_BACKFILL.md` | 给 D16 补酸类型：**39/45 来源可判定，其中 38 个 HNO₃**（置换对照 8% vs 72%） |
   | `CORRECTED_WORKBOOK_VERIFICATION.md` | 逐条核验用户修正版的 5 条声明（4 条完全属实） |
   | `CORDIS_1274_ROWS_PROVENANCE.md` | 1,274 行最可能出自 `10.1021/jacs.5c19738`；CORDIS 只是项目号 |
   | `WITHIN_DOI_LIGAND_CONTRAST.md` | 同 DOI 内换配体 logD 跨度中位 **0.91** vs 跨来源 **2.246** |
   | `D16_SOURCE_DOI_RECOVERY.md` | D16 的 45 条题录 → **28 个 DOI 已确认**（2 条主题跑题已降级） |

6. **（2026-12-02 新增）`outputs/c220/`** = **在修正合并工作簿上做「控制来源后的结构回归」**。
   | 文件 | 结论 |
   |---|---|
   | `C220_STRUCTURE_WITHIN_DOI.md` | 原始分析（顶部有 2026-12-02 更正声明，**不得直接引用其 8/15 显著性**） |
   | **`C220_ROBUSTNESS_AUDIT.md`** | **当前有效结论**：DOI 聚类后 `n_ether` 在原组键 Holm p=0.900、严格条件 p=0.580；CORDIS 敏感性 p=0.008；LODO 只测条件化残差且不优于基线 |
   | `REVIEWER_ROBUSTNESS.md` | 独立审校（REVISE）；关键发现是单/多变量样本不匹配（616/11 vs 1457/35） |
   | `C220_ROBUSTNESS.csv` | 6 个模型的完整系数/CR1 SE/Holm/LODO 表 |
   | `C220_DOI_JACKKNIFE.csv` | 30 个 DOI 逐一剔除的 `n_ether` 系数 |

   **⇒ 引用 C220 时必须指明是「原始分析」还是「稳健性审计」；当前以 `C220_ROBUSTNESS_AUDIT.md` 为准。**

7. **（2026-12-02 新增）`outputs/c223/` ~ `c226/`** = **结构-性质关联的连续稳健性检验**（同一工作簿，逐层收紧）。
   | 目录 | 结论 |
   |---|---|
   | `c223/` | 同一样本增量：`n_ether` ΔR²=+0.0151、VIF=4.73 ⇒ **「共线性产物」撤回** |
   | `c224/` | **5 个 TWE 同名多结构名字（C48/C64）从未进入回归**（每组仅 1 行）；剔除后 β 不变 |
   | `c225/` | **逐 DOI：4 负 5 正，p=0.50，I²=94.2%** ⇒ 方向在文献间相反、无法合并 |
   | **`c226/`** | **9 个 DOI 里 8 个 `n_ether` 完全共线（R²=1.000）**，根因每组仅 2–3 结构 ⇒ **「醚氧」从未被单独识别（第 7 条不可识别理由）** |
   | **`c227/`** | **全表 strict/medium 层 0 个 matched pair**（无「只差醚氧」的对照）；loose 仅 2 个且「醚 vs 糠环氧」矛盾 |
   | **`c228/`** | 描述性对比：仅 26 组（0.6%）可对比，来自 2 DOI 且方向相反，**不可称效应** |

   **⇒ 引用时必须按此顺序理解：c223 的「弱增量」被 c225 解释为「方向相反被平均掉」，再被 c226 解释为「结构性共线、根本无法分离」。**

## 为什么必须澄清

若把「三层探索性分析」误当成「C217 模型阶梯」，会跳过 v2.1 要求的：
- 物理信息是否**真正改善**条件外/来源外/配体家族外预测（而非随机拆分 R²）
- 与 B0 常数基线的对比
- 适用域与拒绝预测
- 预处理器只在训练折拟合、目标泄漏检查
