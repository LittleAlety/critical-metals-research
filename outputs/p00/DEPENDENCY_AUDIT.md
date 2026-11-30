# P00 依赖审计

## 口径卡

```
1. 量      ：脚本 import 的顶层模块
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：所有 .py 的 import 语句
6. 独立 n  ：1 模块 = 1 条
7. 阈值    ：可 import 成功 = 可用
```

## 实测环境

- 解释器：`C:\Users\Little Alety\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`

## 模块可用性

| 模块 | 可 import | 类型 |
|---|---|---|
| `ast` | ✅ | stdlib |
| `base64` | ✅ | stdlib |
| `collections` | ✅ | stdlib |
| `csv` | ✅ | stdlib |
| `hashlib` | ✅ | stdlib |
| `io` | ✅ | stdlib |
| `itertools` | ✅ | stdlib |
| `json` | ✅ | stdlib |
| `math` | ✅ | stdlib |
| `numpy` | ✅ | third-party |
| `openpyxl` | ✅ | third-party |
| `os` | ✅ | stdlib |
| `pathlib` | ✅ | stdlib |
| `random` | ✅ | stdlib |
| `re` | ✅ | stdlib |
| `statistics` | ✅ | stdlib |
| `subprocess` | ✅ | stdlib |
| `sys` | ✅ | stdlib |
| `time` | ✅ | stdlib |
| `urllib` | ✅ | stdlib |

## 缺失模块

**当前脚本用到的模块全部可 import。**

### 计划需要但环境没有的包（P06–P09 阻塞项）

| 包 | 用途 | 阻塞的阶段 |
|---|---|---|
| `rdkit` | 分子描述符、构象生成、子结构匹配 | **P07 完全阻塞**；P10 候选生成阻塞 |
| `scipy` | 数值求根、优化、积分 | **P06 平衡求解器**需替代实现 |
| `sklearn` | 基线模型、交叉验证、指标 | **P09** 需手写或改路线 |
| `pymatgen` / `ase` | 结构处理（若做 DFT） | P08 |
| `pyscf` / `orca` | 量子化学 | P08 |

## 每文件 import 明细（前 40 个脚本）

- `datasets/audit/check_w37.py` → openpyxl, os
- `datasets/audit/check_w40_loro_detail.py` → openpyxl, os
- `datasets/audit/check_w40_ref_dist.py` → openpyxl, os
- `datasets/audit/check_w50.py` → openpyxl, os
- `datasets/audit/check_w50_full.py` → openpyxl, os
- `datasets/audit/d01_stats.py` → collections, csv, os, statistics, sys
- `datasets/audit/d16_stats.py` → collections, csv, hashlib, itertools, openpyxl, os, statistics, sys
- `datasets/audit/g2_direction_a_pilot.py` → collections, math, numpy, openpyxl, os, statistics
- `datasets/audit/g2_direction_perm.py` → math, numpy, openpyxl, os
- `datasets/audit/g2_direction_test.py` → collections, math, numpy, openpyxl, os, statistics
- `datasets/audit/g2_direction_vs_magnitude.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g2_ligand_confound.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g2_ligand_loo.py` → collections, itertools, numpy, openpyxl, os, statistics, sys
- `datasets/audit/g2_ligand_perm.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g2_ligand_structure.py` → ast, collections, csv, itertools, numpy, openpyxl, os, statistics, sys
- `datasets/audit/g3_condition_baseline.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g3_effect_hypothesis.py` → collections, itertools, numpy, openpyxl, os, statistics
- `datasets/audit/g3_leave_one_condition.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g3_multiple_testing.py` → collections, math, numpy, openpyxl, os, statistics
- `datasets/audit/g3_sample_size_confound.py` → collections, itertools, numpy, openpyxl, os, statistics
- `datasets/audit/g4_cross_condition.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g4_cross_condition_control.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g4_d20_audit.py` → itertools, openpyxl, os, re, statistics
- `datasets/audit/g4_pair_table.py` → collections, itertools, math, numpy, openpyxl, os, statistics
- `datasets/audit/g5_d20_acid_effect.py` → collections, itertools, math, openpyxl, os, re, statistics
- `datasets/audit/g5_d20_variance.py` → collections, itertools, math, openpyxl, os, re, statistics
- `datasets/audit/g5_joint_cross_condition.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g5_monotonicity.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/g5_r06_sensitivity.py` → collections, itertools, openpyxl, os, statistics
- `datasets/audit/p00_collect.py` → os, pathlib, subprocess
- `datasets/audit/push_via_api.py` → base64, json, os, subprocess, sys, time, urllib
- `datasets/audit/ree_direction.py` → collections, json, openpyxl, os, statistics, sys
- `datasets/audit/w11_extractant_direction.py` → csv, itertools, os
- `datasets/audit/w12_reconcile.py` → collections, numpy, openpyxl, os, statistics
- `datasets/audit/w15_ligand_class_direction.py` → itertools
- `datasets/audit/w18_adjacent_pairs.py` → （无）
- `datasets/audit/w19_tbp_peak.py` → （无）
- `datasets/audit/w1c_time_series.py` → math, statistics
- `datasets/audit/w20_dga_order.py` → （无）
- `datasets/audit/w21_donor_hypothesis.py` → （无）

## 结论

1. **当前分析脚本只用 stdlib + numpy/openpyxl**，全部可运行。
2. **P06/P07/P09 存在硬依赖缺失**（rdkit/scipy/sklearn）。这不是本轮能解决的，必须在进入那些阶段前决定：安装 / 换实现 / 换路线。
3. **无 `requirements.txt`** ⇒ 环境无法从仓库复现。
