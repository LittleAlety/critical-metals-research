# P01 最终自检报告

- 脚本: `scripts/p01_selfcheck.py`
- **结果: 17/17 PASS**

| 检查项 | 结果 | 细节 |
|---|---|---|
| T-LITERATURE_DATABASE.csv 列数一致 | ✅ PASS | 30 列 × 42 行 |
| T-DEEP_REVIEW.csv 列数一致 | ✅ PASS | 15 列 × 25 行 |
| T-LITERATURE_MATRIX.csv 列数一致 | ✅ PASS | 13 列 × 42 行 |
| T-P01_CORE_CANDIDATES.csv 列数一致 | ✅ PASS | 16 列 × 213 行 |
| T-LITERATURE_CANDIDATES.csv 列数一致 | ✅ PASS | 11 列 × 317 行 |
| T-DEEP_REVIEW_EXTRACT.csv 列数一致 | ✅ PASS | 25 列 × 55 行 |
| T-LITERATURE_VERIFIED.csv 列数一致 | ✅ PASS | 19 列 × 36 行 |
| T-unique paper_id | ✅ PASS | 42 行 |
| T-unique doi | ✅ PASS | 42 行, 重复 [] |
| T-consistency DEEP_REVIEW ⊂ DATABASE | ✅ PASS | DEEP 25 条, 孤儿 0 |
| T-consistency MATRIX ⊂ DATABASE | ✅ PASS | MATRIX 42 条, 孤儿 0 |
| T-初筛 ≥40 | ✅ PASS | 候选池 317 篇 |
| T-深审 ≥20 | ✅ PASS | DEEP_REVIEW 25 篇 |
| T-结构化 ≥20 | ✅ PASS | DATABASE 42 篇 |
| T-真实性 DATABASE doi 均有出处 | ✅ PASS | 无出处 0: []; OpenAlex 实测确认 6 条 |
| T-书目字段完整度 ≥80% | ✅ PASS | 85.4% |
| T-深审字段完整度(信息项，不设门槛) | ✅ PASS | 64.3% |

## 完整度口径说明

P01 产出的是**文献索引**，不是逐篇数据抽取表。30 个字段分三类：

| 类别 | 字段 | 合理完整度 | 实测 |
|---|---|---|---|
| 书目（8） | paper_id/doi/title/authors/journal/year/research_type/access_status | ≥80% | 85.4% |
| 深审（4） | mechanism/limitations/key_conditions/raw_data_downloadable | 视篇数 | 64.3% |
| 条件（18） | pH_range/temperature/phase_ratio/… | 索引阶段本就没有 | — |

条件类字段必须逐篇读全文才能填，属 P04/C213 的职责，不应在 P01 索引阶段强求。
