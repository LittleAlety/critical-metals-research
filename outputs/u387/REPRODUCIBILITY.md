# U387 可复现性（REPRODUCIBILITY）

**计划**：PLAN U3.87
**分支**：`research/u387-nonlinear-thermodynamic-response`
**基线**：U3.86 最终 commit `302ec9d5dc46a839bbf5ca0ad95cc7b73ee02de0`

---

## 1. 环境

| 项 | 值 |
|---|---|
| Python | 3.12.14 |
| 解释器 | `C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe` |
| numpy | 2.3.5 |
| scipy | 1.18.1 |
| pandas | 3.0.1 |
| scikit-learn | 1.9.1 |
| rdkit | 2026.09.2 |
| matplotlib | **未安装** |

**★ 所有脚本必须加前缀**：
```bash
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python <script>
```
否则中文字符与 Unicode 箭头会触发 `UnicodeEncodeError`。

---

## 2. 随机性

| 项 | 值 |
|---|---|
| 主种子 | `20261209` |
| 种子数（秩涌现） | ≥ 30 |
| bootstrap 次数 | 300（U386 CV）/ 400–500（零模型） |

**固定的 RNG**：`np.random.default_rng(20261209)`。
`tests/u387/test_equilibrium.py` 的 4000 组随机测试用同一 RNG。

---

## 3. 关键常数（冻结，不得改动）

| 常数 | 值 | 用途 |
|---|---|---|
| `RT` | **2.478957 kJ/mol** | ΔΔG°′ = −RT·Ω（298.15 K） |
| T | 298.15 K | — |
| 残差容差 | **1e-10**（归一化） | 守恒判据 |
| `Ω_min` | 0.1 | 翻转显著阈值 |
| 噪声地板 `NOISE_FLOOR` | 1e-8 | σ1 低于此值时比值无意义 |
| 对数底 | **自然对数** | 全库统一，无 log10 混用 |

---

## 4. 数据溯源

| 文件 | 说明 | **空间** |
|---|---|---|
| `outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv` | 14 元素 × 15 配体，186/210 观测 | **值已是 log10 D**（含 46 个非正值） |

**★ 强制前置检查（C-09-R / C-14 的教训）**：
```python
from u387.data_load_assert import assert_log_space
space = assert_log_space(M)   # 返回 'LOG' 或 'LINEAR_OR_POSITIVE_LOG'
```
**若列中存在 ≤ 0 的值，该列必然已是对数，禁止再 `np.log()`。**
两次同源错误（C-09、C-09-R2）均源于违反此规则。

---

## 5. 复现全部结果

按顺序执行（每条产出对应表/图）：

```bash
P="PYTHONIOENCODING=utf-8 PYTHONUTF8=1"
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"

# --- 基线 ---
$P $PY scripts/u387/u387_baseline_audit.py          # BASELINE_MANIFEST.json

# --- A: 平衡求解器 ---
$P $PY tests/u387/test_equilibrium.py                # 4000 组 + 对抗 + 解析极限

# --- B: 秩涌现 ---
$P $PY scripts/u387/u387_rank_emergence.py           # U387_B_SINGULAR_VALUES.csv
$P $PY scripts/u387/u387_rank_selftest.py            # rank_analysis 回归

# --- C: 翻转 ---
$P $PY scripts/u387/u387_loading_bound_tight.py      # U387_C_LOADING_BOUNDS.csv
$P $PY scripts/u387/u387_c_consolidate.py            # U387_C_FINAL_FEASIBILITY.csv
$P $PY scripts/u387/u387_bound_fix_verify.py         # 上界修正验证

# --- D: 无量纲相图 ---
$P $PY scripts/u387/u387_dimensionless_diagram.py    # λ-ξ / λ-κ 相图 + SVG
$P $PY scripts/u387/u387_collapse_test.py            # 塌缩检验
$P $PY scripts/u387/u387_rank_nonmonotone.py         # 非单调扫描
$P $PY scripts/u387/u387_analytic_vs_full.py         # 展开 vs 完整
$P $PY scripts/u387/u387_peak_audit.py               # ★ 双峰（最终依据）
$P $PY scripts/u387/u387_peak_sharpen.py             # （已作废，保留为错误记录）

# --- G: 审查 ---
$P $PY scripts/u387/u387_review_verify_A.py          # Case A 核查
$P $PY scripts/u387/u387_null_model_missing.py       # 缺失伪秩 + ALS
$P $PY scripts/u387/u387_sigma_ratio_is_void.py      # ★ 判据失效
$P $PY scripts/u387/u387_rank_metric_resolve.py      # ★ 设计依赖裁决
$P $PY scripts/u387/u387_data_load_assert.py         # ★ 数据空间断言
$P $PY scripts/u387/u387_b_gap_final.py              # gap 最终重算
$P $PY scripts/u387/u387_b_gap_recompute.py          # （已作废，保留）
$P $PY scripts/u387/u387_space_mismatch_audit.py     # （已作废，保留）
$P $PY scripts/u387/u387_same_design_test.py         # （已作废，保留）

# --- 审查者独立复现 ---
$P $PY outputs/u387/review/u387a_independent/independent_solver.py
```

**预期**：所有脚本 exit 0。任何 `[exit code: N]` 都需检查。

---

## 6. 已作废的文件（保留为错误记录，**不得引用其结论**）

| 文件 | 作废原因 |
|---|---|
| `tables/U387_D_PEAK_SHARP.csv` | 黄金分割误用于双峰函数（C-D-02） |
| `tables/U387_SAME_DESIGN_TEST.csv` | 基于错误真实值 0.6317 |
| `tables/U387_SPACE_AUDIT.csv` | 基于 `log10D` 再取 log 的 bug |
| `scripts/u387/u387_space_mismatch_audit.py` | 同上 |
| `scripts/u387/u387_b_gap_recompute.py` | 同上 |
| `tables/U387_C_REAL_PAIR_FEASIBILITY.csv` | 单金属消耗（应为 14 金属共存） |

---

## 7. 已知不可复现项

| 项 | 原因 |
|---|---|
| **PR 创建** | `git ls-remote`/`git fetch` 失败（RPC curl 56 / invalid index-pack）；全部远程操作改用 GitHub API + 重试 |
| **U387-E / F 的交付物** | 成员多次 TIMEOUT，未产出（见 `ACCEPTANCE_CHECKLIST.csv` 的 BLOCKED 行） |
| **成员模型 = step-5-preview** | 切换时触发 `MODEL_SWITCH_COMPACTION_FAILED`，回退到 workbuddy |

---

## 8. 自检清单（提交前必须全过）

- [ ] `tests/u387/test_equilibrium.py` 全部 PASS
- [ ] `scripts/u387/u387_rank_selftest.py` 全部 PASS
- [ ] 20000 组全域守恒扫描最坏残差 < 1e-10
- [ ] 所有数据加载过 `assert_log_space()`
- [ ] 任何 σ₂/σ₁ 引用附尺寸/观测率/中心化法/设计跨度
- [ ] 任何 Ω 引用附 (M,N,L1,L2) 且标 ΔΔG°′
- [ ] 不引用任何 §6 的作废文件
