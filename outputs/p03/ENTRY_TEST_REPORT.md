# P03 端到端录入测试报告

> 由 `scripts/p03_entry_test.py` 生成，可复算。

## 口径卡

```
1. 量      ：七表内存记录
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：违规计数
5. 来源    ：D01/MARIS（CC BY 4.0）真实数据点
6. 独立 n  ：1 measurement = 1 条
7. 阈值    ：零违规
```

## 使用的真实数据点

| 点 | 萃取剂 | 金属 | pH | lgD | 置信 | 图号 | 等级 |
|---|---|---|---:|---:|---|---|---|
| P1 | EHEHPA | Ce | 0.57 | -2.0 | high | Fig1_Ce_EHEHPA | A/Q1 |
| P2 | EHEHPA | Ce | 0.95 | -0.9 | high | Fig1_Ce_EHEHPA | A/Q1 |
| P3 | Cekanoic acid | La | 1.0 | -10.79 | high | Table1_Cekanoic_La_pH1 | C/Q3（含左删失） |

## 测试结果

| 测试 | 结果 | 详情 |
|---|---|---|
| T1 正常数据 0 违规 | ✅ PASS | 0 违规 |
| T2 跨 condition SF 被拒绝 | ✅ PASS | 1 违规 |
| T3 同 condition SF 通过 | ✅ PASS | 0 违规 |
| T4 专有混合物带 SMILES 被拒绝 | ✅ PASS | 1 违规 |
| T5 删失置零被拒绝 | ✅ PASS | 1 违规 |
| T6 E 级不进训练 | ✅ PASS | 2/3 |

**总判定：全部通过**

## 六条硬约束（已在 `scripts/p03_schema.py` 的 schema 里声明）

| 编号 | 约束 | 校验函数 |
|---|---|---|
| C1 | 外键完整性 | `check_fk()` |
| **C2** | **SF 只能由同一 condition 的两个 measurement 构造** | `check_sf_pairing()` |
| C3 | E 级（估算）不得进入实验训练集 | `is_training_ok()` |
| C4 | 专有混合物/未知组成不得有 SMILES | `check_composition()` |
| C5 | 删失必须有检测限，且不得置零 | `check_censoring()` |

## 三步可追溯验证

每个 measurement 都能通过：

```
Measurement.measurement_id
  → Evidence.measurement_id  (页码/表号/图号)
  → Source.source_id         (DOI / 许可 / 访问状态)
```

本次测试中 M1/M2/M3 均已建立该链条。
