# P04 文献抽取校验报告

- 校验脚本: `scripts/p04_validate_extract.py`
- 文件数: 0
- 结果: {}
- 通过篇数提取记录总数: 0

| 文件 | 判定 | 记录数 | DOI | 错误 | 警告 |
|---|---|---:|---|---|---|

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
