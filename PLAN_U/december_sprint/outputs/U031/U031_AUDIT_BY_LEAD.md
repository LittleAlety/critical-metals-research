# t29（U031）的 Lead 核验

**生成**：`scripts/pe_g148_u031_audit.py`

## 一、不可信项（元数据层）

| 来源 | 问题 |
|---|---|
| S01 | hash 指向的文件标题不符（`PLAN_D\raw\source_pdf\d1ra07020g.pdf`） |
| S02 | hash 无对应文件 |
| S03 | hash 无对应文件 |

## 二、independent_group 问题

**7 个实验的 independence_group 为空或占位值 '1'**：

- E14（S03）：group='1'
- E15（S03）：group='1'
- E16（S03）：group='1'
- E17（S03）：group='1'
- E23（S06）：group='1'
- E24（S08）：group='1'
- E25（S13）：group=''

## 三、做得好的部分（应保留）

1. **单位换算审计（20 条）**：覆盖 mol/L↔mg/L↔ppm↔ppb，每条写明 basis 与原子量来源（IUPAC 2021），按风险分级，并明确「ppm (w/w) vs (w/v) 未说明基准可差密度倍 10–30%」—— **DEC-1171 的机制化，做对了**。
2. **`D?`（D_UNKNOWN）类别**：写明「删失值不得置零、不得替换为任意小数」—— **正对应 DEC-1173**。
3. **字段设计正确**（fulltext_status 五档、source_hash、notes）。
