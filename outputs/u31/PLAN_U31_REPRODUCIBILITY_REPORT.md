# PLAN U 3.1 可复现性报告

**生成**：2026-12-08
**原则**：全过程可复现

---

## 一、环境

| 项 | 值 |
|---|---|
| Python | 捆绑运行时（`C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe`）|
| 依赖 | `numpy`、`scipy`（含 `brentq`、`minimize`）、`pymupdf` |
| **无** | `pytest`（因此所有验证用脚本内断言与退出码，不用测试框架）|
| 平台 | Windows |
| 环境变量 | **必须** `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`（否则中文与 `⇒` 等符号在 GBK 控制台报 `UnicodeEncodeError`）|

**★ 关键**：本项目**不使用随机数**（无 `np.random`），所有结果**确定性可复现**。
唯一使用随机性的是 `Nelder-Mead` 的初值网格——但那是**确定性网格**（27 个点），
不是随机采样。

---

## 二、复现全部结果

### 2.1 一键运行全部脚本

```bash
cd Critical-Metals-Research-v0.2
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"

# R1: CPFE 审计
$PY scripts/u051_1/u051_1_lead_audit.py
$PY scripts/u051_1/u051_1_variance_regime.py
$PY scripts/u051_1/u051_1_adjudicate.py
$PY scripts/u051_1/u051_1_true_bug.py
$PY scripts/u051_1/u051_1_fix_and_verify.py
$PY scripts/u051_2/u051_2_varbar_singularity.py

# R2: 秩理论
$PY scripts/u054/u054_ratio_test.py

# R3: Gibbs 框架
$PY scripts/u055/u055_minimal_system.py
$PY scripts/u055/u055_t2_final.py
$PY scripts/u055/u055_grad_decompose.py

# R4: 可辨识性
$PY scripts/u056/u056_verify.py
$PY scripts/u056/u056_info_gain_fix.py

# R6: 分子桥
$PY scripts/u058/u058_verify.py
```

### 2.2 验证核心模型未被破坏

```bash
$PY scripts/cpfe_multimetal.py
```

**预期输出**（冒烟测试）：
```
l = 9.999985110817e-02
residual = 0.000e+00
```

---

## 三、各脚本的预期关键输出

### 3.1 `u051_1_fix_and_verify.py` —— bug 修复的实证

**预期**（`U051_1_FIXED_VERIFICATION.csv`，16 行）：

| `C0` | 修复前误差 | 修复后误差 |
|---|---|---|
| `1e−5` | — | `1.3e−11` |
| `1e−3` | — | `1.2e−11` |
| `1e−2` | — | `1.2e−11` |
| **`5e−2`** | **`1.37e−2`（10.6%）** | **`1.1e−11`** |

**★ 判据**：修复后误差应 `< 1e−10`；修复前在高负载应 `> 1e−3`。

### 3.2 `u054_ratio_test.py` —— 比值检验

**预期**：

| 模型 | `R₁` | `R₂` | 相对差 |
|---|---|---|---|
| **M1** | `−1.07675288` | `−1.07675288` | **`6.1e−11`** |
| **M2** | `−1.22700137` | `−0.99064102` | **`1.9e−1`** |

**★ 判据**：M1 的相对差应 `< 1e−6`（完全相同）；M2 应 `> 1e−2`（明显不同）。

### 3.3 `u055_minimal_system.py` —— Gibbs T1–T4

**预期**：
```
T1: R1 = 0.000e+00 ; R2 = 0.000e+00 ; R3 = 0.000e+00
T2: max|grad| = 1.110e-04 ; ΔG = -1.221e-15 ; max rel = 3.116e-08
T3: D1 rel = 3.751e-16 ; D2 rel = 3.824e-16
T4: dlnD/dln l = 3.0000000000
总判定: T1 PASS ; T2 PASS ; T3 PASS ; T4 PASS
```

**★ 判据**：
- T1 三项都应**精确为 0**（机器精度）；
- T2 的 `max|grad| < 1e−3` 且 `ΔG > −1e−10`；
- T3 的相对差 `< 1e−10`；
- T4 的 `dlnD/dln l` 应**精确等于 ν = 3.0**。

### 3.4 `u056_verify.py` —— FIM 秩

**预期**：
```
单条件有效秩 = 14 / 28
双条件有效秩 = 28 / 28
σ15/σ1 = 6.217e-07 ; σ28/σ1 = 1.540e-07
```

**★ 判据**：单条件秩应为 **14**（恰为金属数）；双条件秩应为 **28**，
但 `σ₂₈/σ₁` 应 `< 1e−6`（极弱）。

### 3.5 `u056_info_gain_fix.py` —— logdet bug

**预期**：
```
Design F: logdet(绝对) = -89.9288 ; logdet(相对) = 127.1915
Design A: 两种阈值下都是 -3.4198（相对增益 -93.66）
```

**★ 判据**：绝对阈值下 Design F 为负（bug 复现）；相对阈值下转正；
**但 Design A 仍为负**（证明问题比阈值更深）。

### 3.6 `u058_verify.py` —— 误差传播

**预期**：
```
RT = 2.478957 kJ/mol
δ(ln K) = 7.9/RT = 3.1868  （报告 3.19）
δ(ln K) = 6.3/RT = 2.5414  （报告 2.54）
```

**★ 判据**：两者与 U058 报告值的差都应 `< 0.01`。

---

## 四、基线冻结

**位置**：`outputs/u31/baseline/`

| 文件 | 内容 |
|---|---|
| `BASELINE.json` | 元数据（时间、git commit、文件列表）|
| `BASELINE_SHA256SUMS` | **11 个文件的校验和** |
| `GIT_STATE.json` | Git 状态快照 |
| `BASELINE_AUDIT.md` | 审计说明 |
| `DELIVERABLE_INVENTORY.csv` | 28 行交付物清单 |

**★ 为什么必须先冻结基线**：
否则「独立重算结果不一致」无法区分是**模型差异**还是**时间滞后**
（Agent 在旧代码上跑，Lead 在新代码上跑）。

**冻结时间**：在任何「独立重算」之前。

---

## 五、交付物完整性校验

```bash
cd Critical-Metals-Research-v0.2
grep -v '^#' outputs/u31/PLAN_U31_SHA256SUMS | grep -v '^$' > /tmp/verify.txt
sha256sum -c /tmp/verify.txt
```

**预期**：`56 / 56 OK`

**★ 注意**：`PLAN_U31_SHA256SUMS` **自身不纳入**（自指问题）。

---

## 六、已知的可复现性陷阱

### 6.1 中文输出崩溃

**症状**：`UnicodeEncodeError: 'gbk' codec can't encode character '\u21d2'`

**原因**：Windows 控制台默认 GBK，脚本含中文与 `⇒`（U+21D2）。

**解决**：**必须**设 `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`。

### 6.2 数值梯度的步长

**症状**：`∂G/∂m1a` 在步长 `1e−15` 时给出 `−0.444`，`1e−9` 时给出 `5.0e+18`。

**原因**：
- 步长太小 ⇒ 舍入噪声主导（`G ≈ −0.744`，分辨率 `1e−16`）；
- 步长太大 ⇒ 越过可行域（`m1o = 7.2e−10` 变负 ⇒ 罚项）。

**解决**：用**相对步长** `1e−7`（落在可用窗口 `1e−13 ~ 1e−9` 内）。

### 6.3 `brentq` 的区间

**症状**：`could not bracket ligand balance`

**原因**：`L_T` 太小时，`resid(hi) > 0` 在扩大 `hi` 的过程中不成立。

**解决**：脚本里用 `for _ in range(400): if resid(hi) > 0: break; hi *= 2`，
并在 `else` 分支抛错（**不要静默返回**）。

### 6.4 `np.linalg.matrix_rank` 的假秩

**症状**：单态、低负载下 `matrix_rank` 返回 **3**（应为 1）。

**原因**：`matrix_rank` 用**相对阈值** `max(M.shape) × eps × σ_max`，
在 `σ₂/σ₁ ≈ 1e−17` 时仍算作「非零」。

**解决**：**用谱比值判据**（`σ_i/σ_1 > 1e−10`），不要用 `matrix_rank` 的返回值。

### 6.5 路径拼写导致假 MISSING

**症状**：`lstrip('./')` 把 `.gitignore` 的前导点剥掉 ⇒ 2 个假 MISSING。

**解决**：用 `os.path.relpath` 或 `Path.relative_to`，**不要用 `lstrip`**。

---

## 七、不依赖外部数据

**★ 本项目的所有数值结论都不依赖外部数据文件。**

- R1/R2/R3/R4/R6 全部基于**解析模型 + 自建数值实验**；
- R5 引用 1970 年论文（`scihub/osti_4102449_1970_ternary.pdf`），
  但**只用于扰动分类**（Type ②），**未从中提取定量 `K` 值**。

**⇒ 这意味着**：即使外部数据不可用，R1–R4、R6 的结论仍可完全复现。

---

## 八、Agent 产出的可复现性

**7 个 Agent 的产出**中：

| Agent | 脚本 | 状态 |
|---|---|---|
| Agent 1 | 未提供独立脚本（只给 CSV/JSON）| ⚠️ 由 Lead 的 `u051_1_lead_audit.py` 独立重算确认 |
| Agent 2 | 未提供脚本（纯理论推导）| ✅ 理论可手工验证 |
| Agent 3 | `u055_gibbs_framework.py`、`u055_t2_correct.py`（**均已作废**）| ❌ G 公式有错（7 自由度 + 漏两项）⇒ 由 Lead 完全重做；**两个旧脚本已加墓碑守卫，运行即拒绝并指向正确版本** |
| Agent 4 | `outputs/u056/u056_fim_analysis.py` | ⚠️ 含 `logdet` bug，已由 Lead 修正 |
| Agent 5 | 未提供脚本（文献检索）| ✅ 结论由 `U057_CORRECTION_TESTABILITY.md` 修正 |
| Agent 6 | 未提供脚本（估算）| ⚠️ 算术由 Lead 的 `u058_verify.py` 独立确认 |
| Agent 7 | 未提供脚本（审阅）| ✅ 结论由 Lead 逐条核实 |

**★ 关键**：**每一个 Agent 的核心数字都被 Lead 用独立脚本重算过。**
这是本项目「不允许用不独立的数据制造显著性」原则的具体落实。

---

## 八点五、作废脚本的墓碑约定

**问题**：`scripts/u055/u055_gibbs_framework.py` 与 `scripts/u055/u055_t2_correct.py`
基于**错误的 G 公式**（7 自由度、漏 `−RTΣn_s` 与硝酸根项）。

**为什么不能直接删除**：它们是 U055 三次失败的**一手证据**，
删掉就破坏了「失败可追溯」的证据链。

**为什么也不能修好**：修好只会让它们**能跑但输出错数**——比崩溃更危险。

**⇒ 采用墓碑守卫（tombstone guard）**：

```python
if __name__ == '__main__':
    raise SystemExit(
        "
*** SUPERSEDED ***
"
        "This script's Gibbs formulation is WRONG ...
"
        "Use scripts/u055/u055_minimal_system.py instead (T1-T4 all pass).
")
```

**★ 效果**：
- 代码完整保留（证据链不破）；
- 任何人运行它都会**立即看到作废原因与替代路径**，而不是得到错误数字；
- 文件头另有 `SUPERSEDED` 横幅说明。

**★ 验证**：两个脚本 `exit=1` 且输出含 `SUPERSEDED`；
`u055_minimal_system.py` 仍 T1–T4 全过。

**★ 一般化纪律**：**作废的脚本要么删除（若无证据价值），
要么加墓碑守卫（若有证据价值）——不能留一个「能跑但算错」的版本。**

## 九、复现性等级声明

| 结论 | 可复现性 |
|---|---|
| CPFE bug 与修复 | **完全**（确定性数值，有 CSV 记录）|
| `rank(J) = 1` | **完全**（结构性证明 + 数值验证）|
| 比值检验判据 | **完全**（确定性数值）|
| Gibbs T1–T4 | **完全**（确定性，`Nelder-Mead` 用固定网格初值）|
| FIM 秩 | **完全**（确定性数值微分）|
| 1970 数据的扰动分类 | **完全**（基于论文文本，非数值）|
| 1970 数据的定量使用 | **未做**（因此无复现性问题）|
| 分子尺度误差估计 | **部分**（算术可复现；`δG = 7.9` 的来源是文献综述，非本项目计算）|
