# P04 校验器自检报告

- 结果: **12/12 通过**
- 脚本: `scripts/p04_selftest_validator.py`
- 被校验的脚本: `scripts/p04_validate_extract.py`

## 为什么需要自检

校验器如果永远返回 PASS, 它就等于不存在。本自检用 **7 个反例 + 3 个正例**
证明每一条拒绝规则都会真的触发。特别是 c4 —— 它对应 P03 的硬约束 C4
（商业品/异构体混合物永不赋 SMILES），这是本项目最容易出错的地方之一。

| 用例 | 期望 | 实际 | 结果 | 说明 | 命中信息 |
|---|---|---|---|---|---|
| c1_valid.json | PASS | PASS | ✅ | 正例: 字段齐全, D 与 logD 自洽 |  |
| c2_missing_field.json | REJECT | REJECT | ✅ | 反例: 缺必填字段 confidence | 缺字段 confidence |
| c3_count_mismatch.json | REJECT | REJECT | ✅ | 反例: records_count=5 但 records 只有 1 条 | records_count=5 与 records 长度 1 不一致 |
| c4_proprietary_smiles.json | REJECT | REJECT | ✅ | 反例: 商业品 Cyanex 272 给了 SMILES (违反 P03 约束 C4) | C4 违反: Cyanex 272 是商业品/异构体混合物却给了 SMILES |
| c5_no_dvalue.json | REJECT | REJECT | ✅ | 反例: record 无 D、无 logD、无 SF —— 该行没有任何量化结果 | records[0] 既无 D/logD 也无 SF |
| c5b_sf_without_pair.json | REJECT | REJECT | ✅ | 反例: 有 SF=27 但未指明与哪个金属成对 (违反 P03 约束 C2) | records[0] 有 SF 但缺 SF_with (违反 P03 约束 C2: separation_factor NOT NULL => separation_factor_with NOT NULL) |
| c5c_sf_with_pair.json | PASS | PASS | ✅ | 正例: SF=18.55 且指明 SF_with=Pr —— 这是合法记录 (只有 SF 没有 D 也可以) |  |
| c6_empty_no_reason.json | REJECT | REJECT | ✅ | 反例: records 为空却没说明原因 | records 为空却未在 extraction_problems 说明原因 |
| c7_empty_with_reason.json | PASS | PASS | ✅ | 正例: records 为空但明确说明了原因 (这是可接受的正确结果) |  |
| c8_inconsistent.json | PASS_WITH_WARNING | PASS_WITH_WARNING | ✅ | 反例(警告级): D=0.1 但 logD=-2.0, log10(0.1)=-1.0 不自洽 | records[0] D=0.1 与 logD=-2.0 不自洽 (log10(D)=-1.0000) |
| c9_no_locate.json | REJECT | REJECT | ✅ | 反例: 无 figure_or_table, 记录不可定位 | records[0] 所属文件无 figure_or_table, 不可定位 |
| c10_derived_unmarked.json | PASS_WITH_WARNING | PASS_WITH_WARNING | ✅ | 反例(警告级): derived_only=true 但 note 未标 DERIVED | records[0] 文件标 derived_only=true 但 note 未标 DERIVED |

## 关键设计点

- **c7 是正例**：`records: []` + 明确理由 = PASS。
  这与「宁可空着也不要编」的纪律一致 —— 0 条记录不是失败。
- **c5 是重点反例**：只有 SF=27 没有逐金属 D，必须 REJECT。
  这正是 P01 发现的 `10.1021/acsomega.6c06153` 的情况（摘要报 SF=27，
  但正文没有对应的两金属 D 值）。
- **c8/c10 是警告级**：不拒绝但必须人工看，因为它们是「可能对但需核」而非「明显错」。
