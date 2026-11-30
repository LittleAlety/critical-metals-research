# P04 文献抽取校验报告

- 校验脚本: `scripts/p04_validate_extract.py`
- 文件数: 22
- 结果: {'PASS': 22}
- 通过篇数提取记录总数: 18

| 文件 | 判定 | 记录数 | DOI | 错误 | 警告 |
|---|---|---:|---|---|---|
| R01_10.1007_s44211-026-00889-y.json | PASS | 0 | 10.1007/s44211-026-00889-y |  |  |
| R02_10.1021_acs.est.5c16688.json | PASS | 0 | 10.1021/acs.est.5c16688 |  |  |
| R03_10.1021_acs.iecr.5c02137.json | PASS | 0 | 10.1021/acs.iecr.5c02137 |  |  |
| R04_10.1021_acsomega.4c06091.json | PASS | 0 | 10.1021/acsomega.4c06091 |  |  |
| R05_10.1021_acsomega.6c06153.json | PASS | 0 | 10.1021/acsomega.6c06153 |  |  |
| R06_10.1021_acsomega.6c07482.json | PASS | 0 | 10.1021/acsomega.6c07482 |  |  |
| R07_10.1021_acsomega.6c07645.json | PASS | 0 | 10.1021/acsomega.6c07645 |  |  |
| R08_10.1021_acssuschemeng.5c11109.json | PASS | 0 | 10.1021/acssuschemeng.5c11109 |  |  |
| R09_10.1038_s41598-026-48985-3.json | PASS | 0 | 10.1038/s41598-026-48985-3 |  |  |
| R10_10.1038_s42004-025-01565-4.json | PASS | 0 | 10.1038/s42004-025-01565-4 |  |  |
| R11_10.1038_s42004-025-01668-y.json | PASS | 0 | 10.1038/s42004-025-01668-y |  |  |
| R12_10.1039_d4gc01089b.json | PASS | 0 | 10.1039/d4gc01089b |  |  |
| R13_10.1039_d4ra08474h.json | PASS | 12 | 10.1039/d4ra08474h |  |  |
| R14_10.1039_d4sc05061d.json | PASS | 0 | 10.1039/d4sc05061d |  |  |
| R15_10.1039_d6sc00975a.json | PASS | 0 | 10.1039/d6sc00975a |  |  |
| R16_10.1039_d6sc03531k.json | PASS | 0 | 10.1039/d6sc03531k |  |  |
| R17_10.3390_ma17112648.json | PASS | 6 | 10.3390/ma17112648 |  |  |
| R18_10.3390_membranes15070188.json | PASS | 0 | 10.3390/membranes15070188 |  |  |
| R19_10.3390_membranes16020069.json | PASS | 0 | 10.3390/membranes16020069 |  |  |
| R20_10.3390_membranes16080268.json | PASS | 0 | 10.3390/membranes16080268 |  |  |
| R21_10.3390_polym18141742.json | PASS | 0 | 10.3390/polym18141742 |  |  |
| R22_10.55730_1300-0527.3745.json | PASS | 0 | 10.55730/1300-0527.3745 |  |  |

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
