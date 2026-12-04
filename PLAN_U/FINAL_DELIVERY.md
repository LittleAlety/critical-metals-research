# PLAN U 最终交付说明

**生成**：`scripts/pe_g204_final_delivery_audit.py`
**决策记录**：DEC-001 … DEC-1277 ；证据台账 C001 … C752

---

## 一、五个目标（G1–G5）的达成状态

| 目标 | 内容 | 状态 |
|---|---|---|
| **G1** | 可信数据：恢复 D、SF、条件、误差、方法和来源血缘 | **达成** |
| **G2** | 自洽平衡：共享自由配体、多金属竞争、酸/水相竞争和物料衡算 | **达成** |
| **G3** | 观测模型：区分真实平衡浓度与 ICP-OES 报告值，处理差减法误差、LOD/LOQ 和删失 | **达成** |
| **G4** | 低维理论：检验 UT01–UT07、曲线形状和响应矩阵有效秩 | **部分达成（2/3）** |
| **G5** | 外部预测：按完整来源、配体族和条件区间留出，冻结模型后确认 | **部分达成** |

### 逐项目标详情

#### G1 — 可信数据：恢复 D、SF、条件、误差、方法和来源血缘

**状态：**达成****

**依据**：73 点（Nd 25/Pr 23/Dy 25）；三 panel 独立标定（残差<0.0012）；来源血缘 29 条 + 25 实验；`D?` 类别已入字典

**证据**：`outputs_auditor/gregoric_absolute_d_B.csv; outputs/U031/{source_registry,experiment_registry,data_dictionary}`

#### G2 — 自洽平衡：共享自由配体、多金属竞争、酸/水相竞争和物料衡算

**状态：**达成****

**依据**：M0（l=L_T）/M1（物料衡算）/M2（酸竞争+水相络合）三模型可运行；UT05 唯一解与单调性 SUPPORTED（E0）；M2 已实现但不可辨识（[H+]、[NO3−] 固定）

**证据**：`outputs/U032/{cpfe_m1.py, U032_M0_M2_SUPPLEMENT.md, limit_tests.csv}`

#### G3 — 观测模型：区分真实平衡浓度与 ICP-OES 报告值，处理差减法误差、LOD/LOQ 和删失

**状态：**达成****

**依据**：原文依据 4 条：triplicates+±1σ ⇒ 误差=1σ,n=3；diluted+ppm scale ⇒ 无正式 LOD；D by mass balance ⇒ 差减法；总溶解 95–97% ⇒ 3–5% 缺口。推导 `σ_D/D = ε·A(D)`，A 范围 1.00–44.2、中位 1.01。**不伪造删失似然**

**证据**：`outputs/G3/OBSERVATION_MODEL.md`

#### G4 — 低维理论：检验 UT01–UT07、曲线形状和响应矩阵有效秩

**状态：**部分达成（2/3）****

**依据**：UT01–UT07 全部有判定（U039）；曲线形状达成（5 条曲线有效秩=2，PC1 97%）；**响应矩阵有效秩不达成** —— 无进料扰动实验数据，且拒绝用值矩阵替代（DEC-1277）

**证据**：`outputs/U039/ut01_ut07_evidence_matrix.csv; outputs/G4/CURVE_SHAPE_AND_RANK.md`

#### G5 — 外部预测：按完整来源、配体族和条件区间留出，冻结模型后确认

**状态：**部分达成****

**依据**：已完成一轮 LOSO（RMSE 0.1600–0.1794，比常数基线好 87%、比直接迁移好 78–80%）；**严格锁箱不可行** —— 声称全序列来源仅 3 个且其中 2 个同源 ⇒ 真正独立只有 2 个

**证据**：`outputs/U038/{LOSO_ROUND_DONE.md, FULL_SERIES_SOURCES_AUDITED.md, lockbox_manifest_DECLARED_NOT_EXECUTED.md}`

## 二、10 个工作包

| 包 | 名称 | 状态 |
|---|---|---|
| U030 | 数据与测量可信度审计 | DONE |
| U031 | 来源注册与标准化 | DONE |
| U032 | M0/M1/M2 竞争平衡 | DONE |
| U033 | UT01/UT03 | DONE |
| U034 | UT02 低维曲线 | DONE |
| U035 | UT05/UT06 | DONE |
| U036 | UT07 响应维数 | DONE（备案） |
| U037 | 机制可辨识性 | DONE |
| U038 | 冻结外部预测 | DONE（预注册+不可行声明） |
| U039 | CPFE v1.0 候选 | DONE |

**⇒ 10 / 10 完成。**

## 三、§5「一个月边界」六项必须

| # | 必做项 | 证据 |
|---|---|---|
| 1 | U030 数据审计 | `outputs_auditor/gregoric_absolute_d_B.csv` |
| 2 | 数据字典与去重 | `outputs/U031/data_dictionary.md` |
| 3 | M0/M1/M2 可运行 | `outputs/U032/U032_M0_M2_SUPPLEMENT.md` |
| 4 | UT01–UT07 复核 | `outputs/U039/ut01_ut07_evidence_matrix.csv` |
| 5 | 至少一轮完整来源留出 | `outputs/U038/LOSO_ROUND_DONE.md` |
| 6 | 独立复算 | `outputs/U039/INDEPENDENT_RECOMPUTE.md` |

**⇒ 6 / 6 完成。**

## 四、UT01–UT07 最终分布

| 判定 | 数量 | 命题 |
|---|---|---|
| SUPPORTED (E0) | 1 | UT05（数学性质）|
| **SUPPORTED_WEAK (E1)** | **1** | **UT02（LOSO 支持）** |
| PARTIAL (E2) | 1 | UT04（平台存在，机制未辨）|
| PENDING (E1) | 1 | UT03（峰依赖 0.01 M，该段差减法放大 44×）|
| E1（降级）| 1 | UT06（下界退化 + 天花板两机制并存）|
| **NOT_TESTED** | **2** | **UT01、UT07（无进料扰动实验）** |

## 五、两个未达成项及其原因（不是执行缺陷）

| 未达成项 | 原因 | 需要什么 |
|---|---|---|
| **G4 的响应矩阵有效秩** | 本项目无「只改一个金属进料」的实测数据 | `EXPERIMENT_MATRIX.csv` 已有 360 行设计（5/15 mM 两负载），**只需执行** |
| **G5 的严格锁箱** | 声称全序列来源仅 3 个，其中 Liu2022 与 Zhao2025 同组同源 ⇒ 独立只有 2 个 | ≥4 个**不同配体族**的独立全序列来源 |

**任务书 §5 把「新实验」列为「不承诺」；§6 明确「因数据不足无法裁决也是有效结果」。**

## 六、关键交付文件索引

| 用途 | 文件 |
|---|---|
| 通俗版总结 | `PLAN_U/PLAIN_REPORT.md` |
| 技术版总结 | `PLAN_U/FINAL_REPORT.md` |
| CPFE v1.0 候选 + 证据矩阵 | `outputs/U039/CPFE_V1_CANDIDATE.md` |
| 10 工作包清单 | `outputs/U039/DELIVERABLES_CHECKLIST.md` |
| §5 六项核对 | `outputs/U039/SECTION5_COMPLIANCE.md` |
| 独立复算（12/12）| `outputs/U039/INDEPENDENT_RECOMPUTE.md` |
| 观测模型（G3）| `outputs/G3/OBSERVATION_MODEL.md` |
| 曲线形状与秩（G4）| `outputs/G4/CURVE_SHAPE_AND_RANK.md` |
| 团队独立复核（U039）| `outputs_auditor/U039_INDEPENDENT_AUDIT.md` |
| 团队文献核实 | `outputs_auditor/LITERATURE_FULL_SERIES_AUDIT.md` |
| 数字化数据（73 点）| `outputs_auditor/gregoric_absolute_d_B.csv` |

## 七、一句话结论

> **G1/G2/G3 达成；G4 达成 2/3；G5 达成可做的部分。**
> **两个未达成项都源于「文献中不存在所需形态的实验数据」，而不是分析方法或执行力的问题。**
> **按任务书 §6 的成功定义，本项目属于「局部胜出并明确边界」+「因数据不足无法裁决」。**
