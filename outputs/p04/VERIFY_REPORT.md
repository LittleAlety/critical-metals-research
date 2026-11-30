# P04 独立核验报告

- 生成时间: 2026-11-30
- 核验脚本: `scripts/p04_verify.py`
- **结果: 14/14 PASS**

| 编号 | 检查项 | 结果 | 细节 |
|---|---|---|---|
| T1 | D01 行数一致 | ✅ PASS | raw=764 db=764 |
| T2 | D01 logD 逐行一致 | ✅ PASS | mismatch=0 |
| T3 | D01 金属集合一致 | ✅ PASS | only_raw=[] only_db=[] |
| T4 | D16 行数一致 | ✅ PASS | xlsx=1202 db=1202 |
| T5 | D16 logD 极值一致 | ✅ PASS | raw=[-4.0000,3.5925] db=[-4.0000,3.5925] |
| T6 | 无自配对 (C2) | ✅ PASS | self=0 |
| T7 | 配对必须同 condition (抽查200) | ✅ PASS | bad=0 |
| T8 | logα = logD_A - logD_B (抽查200, tol 2e-6) | ✅ PASS | bad=0 max_dev=1.00e-06 |
| T9 | 配对不跨源 | ✅ PASS | prefixes=['D16'] |
| T10 | 商业品/异构体混合物无 SMILES (C4) | ✅ PASS | viol=[] |
| T11 | FK 完整性 (C1) | ✅ PASS | bad=0 |
| T12 | raw 文件零修改 | ✅ PASS | changed=[] n=0 |
| T13 | Evidence/Measurement 一一对应 | ✅ PASS | ev=1966 meas=1966 |
| T14 | D01 每 subgroup 单金属 (解释严格层0对) | ✅ PASS | multi_metal_subgroups=0 |

## 核验设计说明

核验**不复用**建库脚本的任何中间结果, 全部从 `datasets/raw/` 原始文件重算:

1. **行数/极值** (T1/T4/T5): 直接读 raw, 与 db 比对。
2. **逐行一致** (T2): 764 行 D01 logD 全部逐行比对, 不是抽样。
3. **约束落地** (T6/T9/T10/T11): 对应 P03 Schema 的 C1/C2/C4 硬约束。
4. **可复算** (T8): logα 必须等于 logD_A − logD_B, 抽查 200 条。
5. **零修改** (T12): 17 个 raw 文件全部重算 SHA-256。
6. **结构性事实** (T14): 验证 D01 严格层 0 对是源结构而非建库错误 ——
   每个 subgroup 内部只有单一金属, 跨金属配对必然跨 subgroup。
