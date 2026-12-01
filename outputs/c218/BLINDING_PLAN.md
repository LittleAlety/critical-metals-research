STATUS: PROPOSAL — 未经用户批准，不得执行

# C218 盲化/随机化计划

> ## 🔴 范围声明：本项目**不做湿实验**（2026-12-01 用户明确）
>
> **本文档是「若将来有条件做实验时该怎么做」的假设性设计，不是待办事项。**
>
> 本项目性质是**纯数据/计算研究**：数据审计、配对重建、模型训练、可识别性检验、方法学结论。
> **不做湿实验、不做合成、不做采购、不委托第三方。**
>
> 因此本文档里的样品数、批次、成本、预实验、精度要求等，
> **在本项目内不会被执行，也不构成需要用户批准的事项。**
> 见 `outputs/SCOPE_CORRECTION_NO_WET_LAB.md`。

---



**提案版本**: v0.1-draft  
**日期**: 2026-12-01  
**撰写人**: Lead  
**约束**: 本文档为实验设计提案，**不执行任何实验、不采购、不联系第三方**。

---

## 1. 盲化级别声明

**本设计为部分盲化（partial blinding）**。

| 角色 | 盲化状态 | 知道什么 | 不知道什么 |
|------|----------|----------|------------|
| **设计者（Lead）** | ❌ **不可盲** | 全部条件映射 | — |
| **实验执行员** | ⚠️ 半盲 | 样品编号与 batch_id | 不知道编号对应的配体/金属（从编码表查询） |
| **ICP 分析员** | ✅ **盲** | 样品是稀土 | 不知道样品对应的配体、pH、温度 |
| **数据录入员** | ✅ **盲** | 原始数值 | 不知道样品对应的条件 |
| **统计分析师** | ✅ **盲** | 数据结构 | 不知道哪个组是实验组（直到模型拟合完成） |

**为什么不是全盲**：小团队中设计者必须知道条件映射才能安排实验；实验执行员需要知道配体才能配制溶液。但这两个角色与数据分析角色分离，数据录入和分析阶段保持盲态。

---

## 2. 样品编号生成（可执行代码）

### 2.1 随机种子与编号生成

```python
import random
import csv
from datetime import datetime

# === 固定随机种子，确保可复现 ===
random.seed(20261201)

# === 条件定义（来自 EXPERIMENT_MATRIX.csv）===
# 注意：blind_id 不含配体号，配体号单独存放于 chain_of_custody 表
conditions = []
for row in csv.DictReader(open("EXPERIMENT_MATRIX.csv", encoding="utf-8-sig")):
    # blind_id 格式：C218-{exp_id}-{batch}-{rep}（不含 ligand_id）
    conditions.append({
        "exp_id": row["exp_id"],
        "batch_id": row["batch_id"],  # B01/B02
    })

# === 每个 exp_id + batch 内 3 重复随机编号 ===
from collections import defaultdict
groups = defaultdict(list)
for i, c in enumerate(conditions):
    key = (c["exp_id"], c["batch_id"])  # (S01, B01)
    groups[key].append(i)

blind_ids = [None] * len(conditions)
for key, indices in groups.items():
    reps = [f"R{r+1:02d}" for r in range(len(indices))]
    random.shuffle(reps)
    for idx, rep in zip(indices, reps):
        # blind_id 不含配体号，确保盲化有效
        blind_ids[idx] = f"C218-{key[0]}-{key[1]}-{rep}"
        # 例如：C218-S01-B01-R01（分析者看不到 D1/D2/D3）

# === 写入映射表 ===
# chain_of_custody 表包含 ligand_id，但独立存储，分析者不可见
fieldnames = ["blind_id", "exp_id", "batch_id", "replicate", "chain_of_custody"]

with open("BLINDING_MAP.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for i, c in enumerate(conditions):
        writer.writerow({
            "blind_id": blind_ids[i],
            "exp_id": c["exp_id"],
            "batch_id": c["batch_id"],
            "replicate": blind_ids[i].split("-")[-1],
            "chain_of_custody": "designer->experimenter（看 chain_of_custody_detailed 表）->analyst（盲态）->data_entry"
        })

# === 单独的 chain_of_custody_detailed 表（仅 design 和 experimenter 可见）===
detailed_fieldnames = ["exp_id", "ligand_id", "metal", "temperature_K", "pH_initial", "mode", "matching_strategy"]
# 此表由设计者单独保管，不随盲化编号流转

print(f"生成 {len(blind_ids)} 个盲化编号")
print(f"示例（不含配体号）: {blind_ids[0]}")
```

### 2.2 输出示例

```
blind_id,exp_id,batch_id,replicate,chain_of_custody
C218-S01-B01-R01,S01,B01,R01,designer->experimenter->analyst->data_entry
C218-S01-B02-R02,S01,B02,R02,designer->experimenter->analyst->data_entry
C218-M01-B01-R01,M01,B01,R01,designer->experimenter->analyst->data_entry
...
```

**重要**：`blind_id` **不含配体号（D1/D2/D3）**，配体号单独存放于 `chain_of_custody_detailed` 表。分析者看到的 `blind_id`（如 `C218-S01-B01-R01`）无法直接推断配体类型，确保盲化有效。

**格式说明**：`C218-{exp_id}-{batch_id}-{replicate}`
- `exp_id`：实验条件编号（如 S01, M01）
- `batch_id`：批次（B01/B02）
- `replicate`：技术重复（R01-R06，6 个重复 = 3×2 批次）

**chain_of_custody 保管人**：设计者（Lead）持有完整映射表，实验执行员仅持有 `blind_id → batch_id` 的子集，ICP 分析员仅持有 `blind_id` 列表。

---

## 3. 分析者盲化执行

### 3.1 ICP 分析员盲化

- **样品标签**：只贴 `blind_id`（如 `C218-S01-B01-R03`），不包含任何条件信息
- **样品架**：每批 40 个位置，样品随机排列，每 10 个位置插入 1 个 QC 样
- **分析员信息表**：ICP 操作员收到 `blind_id` 列表 + 浓度范围（5–50 mM 稀土），**不知道配体类型**

### 3.2 数据录入员盲化

- 接收 ICP 原始输出（`.csv` 或 `.xlsx`），列名为 `blind_id, element, concentration_mg_L`
- 不知道 `blind_id` 对应的真实条件
- 数据录入完成后，文件以 `batch_id` 命名，移交统计分析师

---

## 4. 批次效应控制

### 4.1 批次定义

| 批次 | 配体溶液配制 | 酸碱标定 | ICP 校准 | 执行日 |
|------|-------------|----------|----------|--------|
| B01 | 第 1 批 | 第 1 批 | 第 1 批 | Day 1 |
| B02 | 第 2 批 | 第 2 批 | 第 2 批 | Day 8（建议） |

**最小间隔**：不同批次至少间隔 1 天，避免连续配制导致的系统误差。

### 4.2 每批 QC 样规格

| QC 类型 | 数量/批 | 组成 | 可接受范围 |
|---------|---------|------|------------|
| 空白（Blank） | 2 | 0.01 M HCl | < 3×LOD |
| 低浓度 QC（Low） | 2 | 1 mM La + 1 mM Nd + 1 mM Sm | 标称值 ±10% |
| 高浓度 QC（High） | 2 | 10 mM La + 10 mM Nd + 10 mM Sm | 标称值 ±10% |
| 质控样（CRM） | 1 | 商用多元素稀土标准液 | 标称值 ±5% |

**QC 失败处理**：若任一 QC 超出可接受范围，该批所有数据标记 `QC_FAIL`，重做整批。

### 4.3 样品顺序随机化

- 每批 40 个样品位置随机排列
- 使用 `random.shuffle()` 生成顺序，种子记录在 `BLINDING_MAP.csv` 中
- 每批第一个和最后一个位置为空白，检测 Carryover

---

## 5. 异常值处理规则（看数据前定义）

### 5.1 异常值检测

1. **Grubbs 检验**：每组（同一 blind_id 的 3 个重复）内进行，α=0.05
2. ** Dixon Q 检验**：若 n=3 且 Grubbs 检验不显著，用 Dixon Q 检验（n=3 时 Qcritical=0.941）
3. **残差诊断**：拟合线性模型后，标准化残差 > |3| 标记为潜在异常值

### 5.2 异常值处理

| 情形 | 动作 | 记录字段 |
|------|------|----------|
| 单次重复偏离 >3σ | 标记 `OUTLIER_FLAGGED`，**不得删除** | `analytical_flag=OUTLIER_FLAGGED` |
| 3 重复中 2 个偏离 >2σ | 整组标记 `REPEAT_DUE_TO_HIGH_RSD`，重做 | `analytical_flag=REPEAT_DUE_TO_HIGH_RSD` |
| QC 样超出范围 | 整批标记 `QC_FAIL`，重做整批 | `record_status=QC_FAIL` |

**关键规则**：异常值不得直接删除或替换，必须保留原始值并标记。分析时同时运行「包含」和「排除」两种方案，若结论方向改变，则在报告中说明。

---

## 6. 揭盲条件

以下情形可**提前揭盲**（由设计者执行，记录于 `UNBLINDING_LOG.md`）：

| 情形 | 揭盲范围 | 审批人 | 记录内容 |
|------|----------|--------|----------|
| 安全事件 | 该批全部样品 | 安全员 + Lead | 事件描述、时间、涉及样品 |
| 质量失控 | 该批全部样品 | Lead | 失控指标、处理措施 |
| 仪器故障 | 该批全部样品 | 分析员 + Lead | 故障类型、维修记录 |
| 数据录入错误 | 单个样品 | 数据录入员 + Lead | 错误字段、更正值 |

**正常揭盲时机**：所有数据录入完成、QC 全部通过、统计分析完成后，由 Lead 执行全量揭盲。

---

## 7. 失败结果处理

| 失败类型 | 盲化编号保留？ | 数据记录 | 后续处理 |
|----------|----------------|----------|----------|
| 相分离失败 | ✅ 保留 | `record_status=PHASE_SEPARATION_FAILED`，D/logD/SF 留空 | 该条件排除，记录于 `EXCLUDED_COMBINATIONS.md` |
| 质量平衡失败 | ✅ 保留 | `record_status=MASS_BALANCE_FAIL`，保留原始 D 值 | 分析时分开展示 |
| QC 失败 | ✅ 保留 | `record_status=QC_FAIL` | 重做整批 |
| 空白污染 | ✅ 保留 | `record_status=BLANK_CONTAMINATION` | 排查污染源，决定是否重做 |

---

## 8. 文件清单

| 文件 | 内容 | 保管人 | 揭盲后 |
|------|------|--------|--------|
| `BLINDING_MAP.csv` | blind_id ↔ 真实条件映射 | Lead | 归档，不可修改 |
| `UNBLINDING_LOG.md` | 揭盲记录 | Lead | 随报告提交 |
| `QC_LOG.csv` | 每批 QC 结果 | 分析员 | 随数据提交 |

---

*文档结束。*
