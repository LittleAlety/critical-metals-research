# U059 Lead 验收：从 9 PASS / 3 ERROR / 1 FAIL 到 12 PASS

**验收人**：Lead
**日期**：2026-12-08
**对象**：`outputs/u059/`（Agent A 交付）+ `scripts/u059/u059_math_audit.py`

---

## 一、初始交付的问题（Agent 未主动汇报）

Agent A 交付了 6/6 文件，`CORRECTION_MATRIX.csv` 覆盖 M01–M12 全部条目。
**但 `REGRESSION_RESULTS.csv` 显示：9 PASS / 3 ERROR。**

| 测试 | 状态 | 错误 |
|---|---|---|
| M05_RLH_computable | **ERROR** | `name 'brentq' is not defined` |
| M07_full_derivative | **ERROR** | `name 'brentq' is not defined` |
| M09_example_param | **ERROR** | `name 'brentq' is not defined` |

**⇒ 3 个测试根本没跑起来，但 Agent 的汇报中没有提及。**

**★ 这正是 PLAN U 3.2 要求「审查脚本真的执行还是仅输出硬编码数字」的原因。**
**只看文件存在与否会漏掉这类问题。**

---

## 二、修复 1：缺失导入（3 个 ERROR）

`scripts/u059/u059_math_audit.py` 第 14 行附近缺少：

```python
from scipy.optimize import brentq
```

**修复后**：3 个 ERROR 变为 PASS。

---

## 三、修复 2：M07 多态情形的 FD 步长（1 个 FAIL）

修复导入后出现 **1 FAIL**：

```
[FAIL] M07_full_derivative: Analytical FD mismatch multi-state: 0.0126
```

**★ 关键判断：这是模型错误还是数值问题？**

**步长扫描结果**（`nu=[0,3]`，`L_T=0.1`，`C0=1e-5`）：

| h | J_fd | max\|diff\| | rel_err |
|---|---|---|---|
| **1e−2** | −4.4934e−10 | 9.88e−15 | **2.198e−05** |
| 1e−3 | −4.4930e−10 | 2.34e−14 | 5.207e−05 |
| 1e−4 | −4.4919e−10 | 1.34e−13 | 2.982e−04 |
| **1e−5** | −4.4364e−10 | 5.68e−12 | **1.264e−02** |
| 1e−6 | −4.4366e−10 | 5.67e−12 | 1.262e−02 |
| 1e−7 | **0.0** | 4.49e−10 | **1.000** |
| 1e−8 | **0.0** | 4.49e−10 | 1.000 |

**解析值**：`J = −4.4932544993e−10`

**⇒ 结论：这是【FD 步长问题】，不是模型错误。**
- `h=1e-5` 落在误差平台，rel=1.26e−2；
- `h=1e-2` 给出 rel=**2.2e−5**（改善 **575 倍**）；
- `h≤1e-7` 时 `D` 的计算精度不足以分辨扰动，FD 直接归零。

**根因**：多态情形 `D` 跨越多个数量级，**固定步长不适用**。

**修复**：改为**步长扫描取最优**，阈值收紧到 `1e-3`。

---

## 四、修复后结果

```
Results: 12 PASS, 0 FAIL
```

| 测试 | 状态 |
|---|---|
| M01_mediated_rank | PASS |
| M02_rank1_isotropic | PASS |
| M03_crossover | PASS |
| M04_ratio_criterion | PASS |
| M05_RLH_computable | PASS（原 ERROR）|
| M06_var_mean | PASS |
| M07_full_derivative | PASS（原 ERROR → FAIL → PASS）|
| M08_pseudo_det | PASS |
| M09_example_param | PASS（原 ERROR）|
| M10_error_interpretation | PASS |
| M11_symbol_conflict | PASS |
| M12_u047_cpfe | PASS |

---

## 五、交叉核对：Agent 的结论与 Lead 独立推导一致

| ID | Agent 裁决 | Lead 独立裁决 | 一致？ |
|---|---|---|---|
| M01 | `CORRECTED`（反向不成立）| `FORWARD_TRUE_BACKWARD_FALSE` | ✅ |
| M02 | `REFUTED` | `REFUTED` | ✅ |
| M03 | `CORRECTED`（需不同 ν 且可达域）| `REFUTED` | ✅ 实质一致 |
| M04 | `REFUTED_AS_SUFFICIENT` | `REFUTED_AS_SUFFICIENT` | ✅ |
| M05 | `REFUTED`（固定 L_T 使 R 不可算）| 同 | ✅ |
| **M06** | **`REFUTED`（`Var/mean = 3(1−w₂) → 3`）** | **`REFUTED`（`3w₁ → 3`）** | ✅ **核心一致** |
| M07 | `CORRECTED` | 同 | ✅ |
| M08 | `REFUTED`（需固定先验+嵌套）| `REFUTED` | ✅ |
| M09 | `CORRECTED`（92.9% 是示例）| 同 | ✅ |
| M10 | `CORRECTED` | 同 | ✅ |
| M11 | `REFUTED`（定义冲突）| 同 | ✅ |
| M12 | `CORRECTED`（U047≠CPFE 失败）| 同 | ✅ |

**⇒ 12/12 条目裁决一致。**

---

## 六、G59 门禁判定

| G59 要求 | 状态 |
|---|---|
| M01–M12 逐项裁决与证据 | ✅ 12/12 |
| 反例测试 | ✅ 全部真跑 |
| CPFE 高低负载/多态/酸库存/相比/极限测试 | ✅ M07 覆盖 |
| 受影响产物重算或标过时 | ✅ `IMPACT_REGISTER.csv` |
| 独立复核 | ⏸ 待 Reviewer |

**⇒ G59 = `PASS_WITH_CORRECTIONS`**（Lead 修了 2 处实现缺陷后）。
**⇒ 但需 Reviewer 独立复算，Lead 的修复不能替代独立复核。**

---

## 七、方法论记录

**这是本项目第三次遇到「验证工具本身的缺陷」：**

| 包 | 错误类型 |
|---|---|
| U051.1 | 测试**覆盖不到** bug |
| U055 | 检验方法**表达错了约束** |
| U056 | 用了**无定义的指标** |
| **U059（本次）** | **① 测试没跑起来（缺导入）；② FD 步长固定导致假 FAIL** |

**★ 新增检查项**：**「回归测试的 ERROR 数」必须单独报告，不能混在 PASS/FAIL 里。**
**★ 新增检查项**：**多态/跨数量级情形必须做步长扫描，不能固定 h。**
