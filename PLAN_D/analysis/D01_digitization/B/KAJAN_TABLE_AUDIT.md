# Kajan 2021 Table 3 Audit Report

## Summary
- **XML Table ID**: tab3 (table-wrap-group)
- **CSV Source**: kajan2021_ligand_numbers.csv
- **Total CSV diluents**: 23
- **XML extracted diluents**: 23
- **Matches**: 23
- **Mismatches**: 0

## Verification Status
**PASS**: All 23 diluents from CSV match values in XML Table 3 exactly.

## Method

**独立实现**：使用 Python `xml.etree.ElementTree` 直接解析 JATS XML，提取 `table-wrap id="tab3"` 的单元格内容，与 CSV 逐行比对。

> 注意：此审计使用 ElementTree 而非正则表达式，因此正确识别了 7 个 table-wrap/table-wrap-group 元素（原正则方法报告为 6 个）。

### Diluents and Coordination Numbers

| Diluent | n_Eu (XML) | n_Am (XML) | n_Eu (CSV) | n_Am (CSV) | Match |
|---------|------------|------------|------------|------------|-------|
| 1-Decanol | 2.86 ± 0.01 | 2.33 ± 0.02 | 2.86 ± 0.01 | 2.33 ± 0.02 | PASS |
| 1-Heptanol | 2.74 ± 0.005 | 2.32 ± 0.02 | 2.74 ± 0.005 | 2.32 ± 0.02 | PASS |
| 1-Hexanol | 2.74 ± 0.01 | 2.28 ± 0.02 | 2.74 ± 0.01 | 2.28 ± 0.02 | PASS |
| 1-Nonanol | 2.77 ± 0.01 | 2.31 ± 0.02 | 2.77 ± 0.01 | 2.31 ± 0.02 | PASS |
| 1-Octanol | 2.74 ± 0.005 | 2.25 ± 0.02 | 2.74 ± 0.005 | 2.25 ± 0.02 | PASS |
| 1-Pentanol | 2.80 ± 0.01 | 2.35 ± 0.03 | 2.80 ± 0.01 | 2.35 ± 0.03 | PASS |
| 2-Decanol | 2.82 ± 0.03 | 2.53 ± 0.03 | 2.82 ± 0.03 | 2.53 ± 0.03 | PASS |
| 2-Decanone | 3.00 ± 0.03 | 2.50 ± 0.05 | 3.00 ± 0.03 | 2.50 ± 0.05 | PASS |
| 2-Heptanol | 2.80 ± 0.02 | 2.44 ± 0.03 | 2.80 ± 0.02 | 2.44 ± 0.03 | PASS |
| 2-Heptanone | 2.90 ± 0.05 | 2.40 ± 0.05 | 2.90 ± 0.05 | 2.40 ± 0.05 | PASS |
| 2-Hexanol | 2.81 ± 0.02 | 2.43 ± 0.02 | 2.81 ± 0.02 | 2.43 ± 0.02 | PASS |
| 2-Hexanone | 2.84 ± 0.09 | 2.40 ± 0.05 | 2.84 ± 0.09 | 2.40 ± 0.05 | PASS |
| 2-Nonanol | 2.83 ± 0.05 | 2.46 ± 0.02 | 2.83 ± 0.05 | 2.46 ± 0.02 | PASS |
| 2-Nonanone | 3.00 ± 0.02 | 2.50 ± 0.05 | 3.00 ± 0.02 | 2.50 ± 0.05 | PASS |
| 2-Octanol | 2.80 ± 0.01 | 2.44 ± 0.04 | 2.80 ± 0.01 | 2.44 ± 0.04 | PASS |
| 2-Octanone | 3.00 ± 0.05 | 2.50 ± 0.05 | 3.00 ± 0.05 | 2.50 ± 0.05 | PASS |
| 2-Pentanol | 2.82 ± 0.02 | 2.46 ± 0.02 | 2.82 ± 0.02 | 2.46 ± 0.02 | PASS |
| 2-Pentanone | 2.84 ± 0.01 | 2.40 ± 0.05 | 2.84 ± 0.01 | 2.40 ± 0.05 | PASS |
| Decane | 3.3 ± 0.1 | 3.3 ± 0.1 | 3.3 ± 0.1 | 3.3 ± 0.1 | PASS |
| Heptane | 3.7 ± 0.1 | 3.7 ± 0.1 | 3.7 ± 0.1 | 3.7 ± 0.1 | PASS |
| Hexane | 3.40 ± 0.05 | 3.40 ± 0.05 | 3.40 ± 0.05 | 3.40 ± 0.05 | PASS |
| Nonane | 3.5 ± 0.1 | 3.4 ± 0.1 | 3.5 ± 0.1 | 3.4 ± 0.1 | PASS |
| Octane | 3.7 ± 0.1 | 3.7 ± 0.1 | 3.7 ± 0.1 | 3.7 ± 0.1 | PASS |


## Conclusion

The audit compared CSV extraction against the authoritative XML source (Table 3 from Kajan 2021 paper).

- **Evidence Level**: L2 (Verified against primary source)
- **Result**: PASS

Generated: 2026-12-03T22:00:59.438214
