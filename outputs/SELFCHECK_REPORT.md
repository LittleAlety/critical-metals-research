# 本项目交叉引用一致性自检报告

**生成**：`scripts/selfcheck.py --write`

| 结果 | 检查项 | 说明 |
|---|---|---|
| ✔ PASS | DEC 编号连续性 | 1037 条（DEC-001..DEC-1037），无缺口 |
| ✔ PASS | 台账编号连续性 | 516 条（C001..C516），无缺口 |
| ✔ PASS | 台账撤销标记 | 2 条标记 WITHDRAWN（≤6 为正常） |
| ✔ PASS | PROJECT_STATE 版本号 | DEC-1037 ✓ |
| ✔ PASS | PROJECT_STATE 覆盖最近 DEC | 最近 12 条（DEC-1026..DEC-1037）全部提及 ✓ |
| ✔ PASS | 汇总报告覆盖全部假说 | 17/17 ✓ |
| ✔ PASS | 汇总报告判定计数行 | 与实际条目分布一致 {'SUPPORTED_WEAK': 3, 'NOT_IDENTIFIABLE': 6, 'PENDING': 7, 'PARTIAL_DESCRIPTIVE': 1} |
| ✔ PASS | 判定表最新更新块 | #### 判定更新（PE-G39，2026-12-04，DEC-1033~1035） |
| ✔ PASS | DEC 引用的路径存在 | 317 条可机械判定的路径全部存在 ✓（另有 43 条含通配符/多路径/说明文字，跳过） |
| ✔ PASS | 判定表覆盖全部假说 | 17/17 ✓ |
| ✔ PASS | 关键纪律已登记 | DEC-1016（总组成判据）与 DEC-1029（结构图核验）均在册 ✓ |

**合计：PASS 11 / WARN 0 / FAIL 0**

## 统计

```
{'DECISIONS.md': 379743, 'EVIDENCE_LEDGER.md': 104257, 'PROJECT_STATE.md': 51837, 'outputs/H01_H17_CONSOLIDATED_REVIEW.md': 32206, 'PLAN_C/PLAN_C_COMPLETION_REPORT.md': 28107, 'DEC_count': 1037, 'DEC_max': 1037, 'C_count': 516, 'C_withdrawn': 2, 'PS_DEC': 1037, 'PS_missing_recent': 0, 'n_hypotheses': 17, 'rev_status_count': 17, 'rev_status_dist': {'SUPPORTED_WEAK': 3, 'NOT_IDENTIFIABLE': 6, 'PENDING': 7, 'PARTIAL_DESCRIPTIVE': 1}, 'pcr_update_blocks': 25, 'DEC_paths_skipped_undecidable': 43, 'DEC_paths_raw': 378, 'DEC_paths': 360, 'DEC_paths_missing': 0}
```

## 说明

- 本检查只覆盖**可机械判定**的一致性（编号连续、计数一致、条目对应、路径存在），**不覆盖语义正确性**。
- 语义正确性仍依赖：①各提取脚本的**自校验**（反标定残差、Table 1 复现）；②`check_doc_links.py`；③本脚本。
- **任何 FAIL 都必须修复后才允许提交。**
