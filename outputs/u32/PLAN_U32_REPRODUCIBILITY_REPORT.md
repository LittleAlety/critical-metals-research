# PLAN U 3.2 可复现性报告

**生成**：2026-12-08
**基线**：commit `3a71d24fc8d0207731b60fc64c044045da0d77a5`，tree `0bc72b292a40450dc4e845307062fbe33b92595f`

---

## 一、环境

| 项 | 值 |
|---|---|
| Python | 捆绑运行时 `C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe` |
| numpy | 2.3.5 |
| scipy | 1.18.1 |
| pymupdf | 可用（`import pymupdf`，`fitz` 已弃用）|
| **pytest** | **不可用** |
| 平台 | Windows |

**★ 必须设置的环境变量**：

```bash
export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1
```

否则中文与 `⇒`（U+21D2）在 GBK 控制台会 `UnicodeEncodeError`。

**★ 随机性**：所有脚本使用**固定种子**（`np.random.seed(20261208)` 或 `RandomState(42)`），
结果**确定性可复现**。无任何未播种的随机抽样。

---

## 二、一键复现

```bash
cd Critical-Metals-Research-v0.2
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"

# ---- PHASE 0 ----
$PY scripts/u32/u32_baseline_freeze.py
$PY scripts/u32/u32_scaffold.py

# ---- U059 数学纠错（核心）----
$PY scripts/u059/u059_lead_core_counterexamples.py   # M01-M04,M06-M08 反例
$PY scripts/u059/u059_math_audit.py                  # 12 项回归测试

# ---- U060 集体响应 ----
$PY scripts/u060/u060_lead_source_provenance_audit.py  # 1970 资料溯源
$PY scripts/u060/u060_lead_extract_tables.py           # 定位 Table 8/9
$PY scripts/u060/u060_lead_parse_table8.py             # OCR 尝试（会失败）
$PY scripts/u060/u060_lead_power_simulation.py         # 功效模拟（核心负结果）

# ---- U061 差分自由能（核心）----
$PY scripts/u061/u061_lead_rho_threshold.py            # rho>=0.9508
$PY scripts/u061/u061_lead_relative_vs_absolute.py     # 相对 vs 绝对
$PY scripts/u061/u061_lead_fallback_files.py           # 补位文件

# ---- U062 参数辨识（核心）----
$PY scripts/u062/u062_lead_ligand_gradient.py          # L_T vs C0
$PY scripts/u062/u062_lead_fair_comparison.py          # 等跨度对比
$PY scripts/u062/u062_lead_supplement_design.py        # 同条件数对比

# ---- U063 跨家族 ----
$PY scripts/u063/u063_lead_cross_family.py

# ---- 汇总 ----
$PY scripts/u32/u32_build_claim_matrix.py
$PY scripts/u32/u32_update_board.py
$PY scripts/u32/u32_finalize.py
```

**预计总运行时间**：约 25–40 分钟（最慢的是 `u062_lead_supplement_design.py`，
27 条件设计需 ~15 分钟）。

---

## 三、各脚本的关键输出与判据

### 3.1 `u059_lead_core_counterexamples.py`（Lead 独立推导）

**预期输出**：

| ID | 裁决 |
|---|---|
| M01 | `FORWARD_TRUE_BACKWARD_FALSE` |
| M02 | `REFUTED`（响应范数比 **1.95**）|
| M03 | `REFUTED`（`l* = 2.635971e-01`）|
| M04 | `REFUTED_AS_SUFFICIENT` |
| M06 | `REFUTED`（`Var/ν̄ = 3w₁ → 3`）|
| M07_zero_ligand | `REFUTED`（`C_aq=C0, D=0`）|
| M08 | `REFUTED`（**7/20 次负增益**，范围 `[−1.7436, 1.2489]`）|

**判据**：M06 的 `Var/ν̄` 在 `w₁=0.9` 时应为 **2.7**，不是 0。

### 3.2 `u059_math_audit.py`（回归测试）

**预期**：`Results: 12 PASS, 0 FAIL`

**关键**：M07 多态情形应输出 `best_h=1e-02, best_rel_err=2.20e-05`。

**★ 若看到 `Results: 9 PASS, 3 ERROR`** ⇒ 说明 `brentq` 未导入（原始交付的问题）。

### 3.3 `u061_lead_rho_threshold.py`

**预期**：
```
ρ* = 1 − 1/(2σ²) = 0.950767
数值求根 = 0.950767281250
差 = 0.0e+00
⇒ ρ ≥ 0.9508 复现成功
```

### 3.4 `u061_lead_relative_vs_absolute.py`

**预期**（n=20000 蒙特卡洛）：

| ρ | 相对/绝对 | 方向准确率 |
|---|---|---|
| 0.00 | **1.4151** | **0.5713** |
| 0.99 | 0.1419 | 0.9024 |

**判据**：`ρ=0` 时相对/绝对应 **> 1**（相对更差）。

### 3.5 `u062_lead_fair_comparison.py`

**预期**：

| 跨度 | C0 σ₂₈/σ₁ | L_T σ₂₈/σ₁ | 谁更好 |
|---|---|---|---|
| 2× | 1.612e−11 | 4.951e−03 | L_T 好 3.1e8 倍 |
| 1000× | 1.263e−05 | 6.680e−02 | L_T 好 5288 倍 |

**关键**：`brentq` 求解「l 上升 50% 所需 C0」应**失败**（`f(a) and f(b) must have different signs`）
——这是**物理上界**，不是 bug。

### 3.6 `u062_lead_supplement_design.py`

**预期**（2 条件）：

```
C0  σmin/σmax = 1.540e-07, 条件数 6.495e+06
L_T σmin/σmax = 1.066e-02, 条件数 9.385e+01
改善 6.921e+04 倍
```

### 3.7 `u060_lead_power_simulation.py`

**预期**：

| σ(lnD) | 功效 |
|---|---|
| 0.01 | **0.103** |
| 0.05 | 0.042 |

**关键**：`corr(ln l, ln H) = −0.999675`，条件数 **3.092e+03**。

### 3.8 `u060_lead_source_provenance_audit.py`

**预期**：
```
路径: ..\scihub\osti_4102449_1970_ternary.pdf
字节数: 3752649 (声称 3752649) 一致 ✅
页数: 133 (声称 133) 一致 ✅
SHA256: 3ed242642d951e8a95e3d018217104c25b722859e3141bd2b6794408a6d51a29
引用验证: 2/2 命中
⇒ VERIFIED
```

### 3.9 `u060_lead_parse_table8.py`

**预期**：`状态=PARSED_WITH_NOISE`，但**列错位**（`aq_Nd` 含 `5.614`，`org_Nd` 有 4 个 `N/A`）。

**★ 这是【预期的失败】**，用于证明 OCR 不可靠。**不要试图修复它**——
修复意味着用模型假设填补观测缺口。

---

## 四、基线冻结

`outputs/u32/baseline/`：

| 文件 | 内容 |
|---|---|
| `BASELINE.json` | commit/tree、16 个关键输入哈希、环境、编号状态、门禁 |
| `BASELINE_SHA256SUMS` | 16 个关键输入的哈希 |
| `ENVIRONMENT.json` | Python/numpy/scipy/pytest 版本 |

**★ 为什么必须先冻结**：否则「独立重算不一致」无法区分是模型差异还是时间滞后。

---

## 五、完整性校验

```bash
grep -v '^#' outputs/u32/PLAN_U32_SHA256SUMS | grep -v '^$' > /tmp/v.txt
sha256sum -c /tmp/v.txt
```

**预期**：107 项全部 `OK`。

**★ 注意**：`PLAN_U32_SHA256SUMS` 自身不纳入（自指问题）。

---

## 六、已知的可复现性陷阱

### 6.1 中文输出崩溃

**症状**：`UnicodeEncodeError: 'gbk' codec can't encode character '\u21d2'`
**解决**：`PYTHONIOENCODING=utf-8 PYTHONUTF8=1`

### 6.2 数值梯度的步长

**症状**：`u059_math_audit.py` 的 M07 多态情形 `rel_err=1.26e-2`（超阈值）
**原因**：固定 `h=1e-5` 落在误差平台
**解决**：**步长扫描**（`h=1e-2` 给出 `2.2e-5`，改善 575 倍）

**★ 这是本轮修复的实际缺陷，不是可选项。**

### 6.3 `find` 的编码问题

**症状**：`UnicodeDecodeError: 'utf-8' codec can't decode byte 0xd5`
**原因**：Windows 下 `find` 输出含 GBK 路径
**解决**：用 `os.walk` 或给 `subprocess` 加 `encoding='utf-8', errors='replace'`

**★ 本轮踩过这个坑**：首次溯源审计因 `find` 崩溃而**误判「1970 文件不存在」**。
改用 `os.walk` 后立刻找到。

**教训：「搜索工具失败」≠「对象不存在」。**

### 6.4 OCR 表格解析

**症状**：`aq_Nd` 列混入分离因子，`org_Nd` 有 4 个 `N/A`
**原因**：扫描件 OCR 把多列数字粘连，一列少一个数就全表错位
**解决**：**不要试图修复**。标 `BLOCKED_BY_OCR`。

### 6.5 `logdet` 在秩亏时不可用

**症状**：负信息增益
**原因**：`log det` 在秩亏时是 `−∞`，截断求和等于人为赋有限值
**解决**：用**有效秩 + 谱比值**（`σ_i/σ_0 > tol`）

---

## 七、不依赖外部数据

| 结论 | 是否依赖外部数据 |
|---|---|
| M01–M12 反例 | ❌ 不依赖（纯数学构造）|
| ρ 阈值 | ❌ 不依赖（解析）|
| 相对 vs 绝对 | ❌ 不依赖（蒙特卡洛）|
| L_T vs C0 | ❌ 不依赖（真实 CPFE 模型，自建参数）|
| 1970 真实性 | ✅ 依赖 `../scihub/osti_4102449_1970_ternary.pdf`（**仓库外**）|
| 1970 OCR | ✅ 同上 |
| 跨家族 | ⚠️ 参数是文献典型值，非本项目实测 |

**⇒ 除 1970 相关项外，全部结论在无外部数据时仍可复现。**

---

## 八点五、全部脚本的可运行性实测（2026-12-08 复核）

**Lead 在最终验收时重跑了仓库内全部 42 个 U3.2 脚本：**

| 类别 | 数量 | 结果 |
|---|---|---|
| 正常脚本 | 39 | **全部 exit 0** |
| 作废脚本（有墓碑守卫）| 2 | **exit 1 + `SUPERSEDED`**（符合预期）|
| OCR 阻塞脚本 | 1 | exit 0，但输出标 `PARSED_WITH_NOISE` |

**作废的两个脚本**：`scripts/u055/u055_gibbs_framework.py`、`scripts/u055/u055_t2_correct.py`
基于错误的 G 公式，加了墓碑守卫——**运行即拒绝并指向正确版本**，
不会产生「能跑但算错」的静默错误。

**OCR 脚本**：`scripts/u060/u060_lead_parse_table8.py` 能跑，但输出明确标
`PARSED_WITH_NOISE`，且 `TABLE8_EXTRACTED.csv` 全部标 `UNVERIFIED_OCR`。

## 八点六、四条核心结论的端到端复现

**下表是 Lead 在最终验收时逐条重跑的结果：**

| # | 结论 | 复现命令 | 实测输出 |
|---|---|---|---|
| 1 | M01–M12 全部通过 | `python scripts/u059/u059_math_audit.py` | `Results: 12 PASS, 0 FAIL` |
| 2 | `ρ ≥ 0.9508` | `python scripts/u061/u061_lead_rho_threshold.py` | 「ρ ≥ 0.9508（复现成功）」|
| 3 | L_T 优于 C0 | `python scripts/u062/u062_lead_fair_comparison.py` | 2× 跨度好 `3.07e8` 倍；100× 好 `1.22e6` 倍 |
| 4 | 严格支持域无可检验组 | `python scripts/u060/u060_lead_rank_test_strict.py` | `可检验组: 0，其中拒绝 H0: 0` |

**★ 第 4 条是关键**：它复现的是**负结果**（D01 无法支持二维检验），
也就是 Lead 自我撤回的依据。

## 八点七、已撤回结论的可追溯性

**Lead 在过程中撤回了 1 条核心结论**（「D01 拒绝 rank-1」）。

**撤回不是删除了事，而是全部保留痕迹：**

| 文件 | 内容 |
|---|---|
| `outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md` | 顶部撤回声明 + 保留原文 |
| `outputs/u061/D01_ERROR_AND_CORRECTION.md` | 完整撤回理由（pH 区间表、来源图）|
| `outputs/u060/D01_STRICT_SUPPORT.csv` | 严格筛选结果（4 组全不合格）|
| `outputs/u060/D01_RANK_TEST_STRICT.csv` | 严格重做（0 个可检验组）|
| `outputs/u32/PLAN_U32_FINAL_VERDICT.json` | `N6.RETRACTED=true` + `self_retraction` 字段 |
| `outputs/u32/CLAIM_EVIDENCE_MATRIX.csv` | `C32-21`/`C32-22` 标 `RETRACTED` |
| `outputs/u32/CONSISTENCY_AUDIT.md` | 全仓库扫描确认 0 处残留 |

**★ 一致性审计脚本**：`python scripts/u32/u32_consistency_audit.py`
—— 检查是否有交付物仍在引用已撤回的结论。**实测 0 处残留。**

## 八、复现性等级

| 结论 | 可复现性 |
|---|---|
| M01–M12 | **完全**（确定性，有 CSV 记录）|
| ρ ≥ 0.9508 | **完全**（解析 + 数值双重验证）|
| 相对 vs 绝对 | **完全**（固定种子，n=20000）|
| L_T > C0 | **完全**（确定性 CPFE 计算）|
| 酸度扫描不可区分 | **完全**（固定种子，n=2000）|
| 1970 真实性 | **完全**（SHA256 已记录）|
| 1970 OCR | **不可复现**（标 `BLOCKED_BY_OCR`）|
| 跨家族 | **部分**（结构性可复现，参数来源是文献）|
