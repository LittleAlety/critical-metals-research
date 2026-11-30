# P04 文献抽取校验报告

- 校验脚本: `scripts/p04_validate_extract.py`
- 文件数: 22
- 结果: {'PASS': 18, 'PASS_WITH_WARNING': 4}
- 通过篇数提取记录总数: 18

| 文件 | 判定 | 记录数 | DOI | 错误 | 警告 |
|---|---|---:|---|---|---|
| B-08.json | PASS | 0 | 10.1021/acssuschemeng.5c11109 |  |  |
| B-18.json | PASS | 0 | 10.3390/membranes15070188 |  |  |
| B-19.json | PASS | 0 | 10.3390/membranes16020069 |  |  |
| B-21.json | PASS | 0 | 10.3390/polym18141742 |  |  |
| B-22.json | PASS | 0 | 10.55730/1300-0527.3745 |  |  |
| R01_acsomega.6c06153.json | PASS_WITH_WARNING | 0 | 10.1021/acsomega.6c06153 |  | reported_form 非标准值: E% (group-level) + SF |
| R02_acsomega.6c07645.json | PASS | 0 | 10.1021/acsomega.6c07645 |  |  |
| R03_membranes16080268.json | PASS | 0 | 10.3390/membranes16080268 |  |  |
| R04_acsomega.6c07482.json | PASS | 0 | 10.1021/acsomega.6c07482 |  |  |
| R05_d6sc03531k.json | PASS | 0 | 10.1039/d6sc03531k |  |  |
| R06_anal_sci.2026.00889y.json | PASS | 0 | 10.1007/s44211-026-00889-y |  |  |
| R07_acs.est.5c16688.json | PASS | 0 | 10.1021/acs.est.5c16688 |  |  |
| R08_acs.iecr.5c02137.json | PASS | 0 | 10.1021/acs.iecr.5c02137 |  |  |
| R09_acsomega.4c06091.json | PASS | 0 | 10.1021/acsomega.4c06091 |  |  |
| R10_sci_rep.2026.48985-3.json | PASS | 0 | 10.1038/s41598-026-48985-3 |  |  |
| R11_commun_chem.2025.1565.json | PASS | 0 | 10.1038/s42004-025-01565-4 |  |  |
| R12_commun_chem.2025.1668.json | PASS | 0 | 10.1038/s42004-025-01668-y |  |  |
| R13.json | PASS_WITH_WARNING | 0 | 10.1039/d4gc01089b |  | reported_form 非标准值: SF_only |
| R13_10.1039_d4ra08474h.json | PASS | 12 | 10.1039/d4ra08474h |  |  |
| R14.json | PASS_WITH_WARNING | 0 | 10.1039/d4sc05061d |  | reported_form 非标准值: qualitative |
| R15.json | PASS_WITH_WARNING | 0 | 10.1039/d6sc00975a |  | reported_form 非标准值: SF_only |
| R17_10.3390_ma17112648.json | PASS | 6 | 10.3390/ma17112648 |  |  |

## 校验规则

**拒绝 (REJECT) 条件** — 任一命中即整篇不进汇总:

1. 缺 18 个必填顶层字段之一
2. `access_level` / `confidence` / `composition_status` 取值非法
3. `records_count` 与实际 `records` 长度不一致
4. 某条 record 既无 `D` 也无 `logD`
5. 某条 record 所属文件无 `figure_or_table`（不可定位）
6. **C4 违反**：商业品/异构体混合物却给了 SMILES
7. `records` 为空却未在 `extraction_problems` 说明原因

**警告 (PASS_WITH_WARNING)** — 不拒绝但必须人工看:

1. `D` 与 `logD` 不自洽（|log10(D) − logD| > 1e-3）
2. `derived_only=true` 但 record 的 note 未标 DERIVED
3. `reported_form` 用了非标准值

> **设计原则：宁缺毋滥。** 一条编造的记录会污染整个下游；
> 一篇 0 条记录的 JSON 是可接受的正确结果。
