# U405 §6 载荷基线（LOADING BASELINE）

**状态**：`PASS`（两项检验通过）
**上游**：`outputs/u405/U405_P6_METAL_CONDITIONED_ENSEMBLE.md` §6（双重计数防护）
**脚本**：`scripts/u405/u405_loading_baseline.py`
**产物**：`outputs/u405/loading_baseline/LOADING_BASELINE_CHECKS.csv`

---

## CALIBER_CARD

| 项 | 内容 |
|---|---|
| **C** Context | U405 §6 要求：U405-F 必须声明"节点是否已含游离配体丰度"，以决定是否加 `Ω_loading` |
| **A** Assumption | 单物种为主；U387 的 `Ω_loading` 公式已由独立审查验证（C-11/C-22/C-33） |
| **L** Limitation | 只覆盖"载荷"一项；不覆盖介质/活度/物种混合 |
| **I** Input | `src/u387/equilibrium.py`（直接调用，不重复实现） |
| **B** Bounds | `outputs/u405/loading_baseline/` |
| **E** Expectation | λ→0 时 `Ω_loading`→0；与 U387 量级一致 |
| **R** Reproduce | `python scripts/u405/u405_loading_baseline.py` |

---

## 1. 模块提供什么

| 函数 | 作用 |
|---|---|
| `omega_loading_numeric(KM, KN, n, LT1, LT2, C0, phi)` | 数值算 `Ω_loading`（调用 U387 求解器） |
| `check_lambda_to_zero()` | 检验 (a)：λ→0 时 `Ω_loading`→0 |
| `check_u387_consistency()` | 检验 (b)：与 U387 的 `Ω` 量级一致 |
| `double_count_guard(node_contains_free_ligand)` | 返回应/不应加 `Ω_loading` 及理由 |

**★ 不重复实现求解器**：直接 `from u387 import equilibrium`。

---

## 2. 检验 (a)：λ → 0 时 Ω_loading → 0

条件：`L_T1=0.05, L_T2=0.2, n=3, φ=1, K_M=1e3, K_N=1e1`。

| λ | Ω_loading | \|Ω\| | 相对 λ=1e−2 |
|---|---|---|---|
| 1e−2 | −8.541e−03 | 8.541e−03 | 1.000 |
| 1e−4 | −8.447e−05 | 8.447e−05 | 9.889e−03 |
| 1e−6 | −8.446e−07 | 8.446e−07 | 9.888e−05 |
| 1e−8 | −8.446e−09 | 8.446e−09 | 9.888e−07 |
| 1e−10 | −8.441e−11 | 8.441e−11 | 9.883e−09 |

**⇒ 判据 `|Ω(λ=1e−10)| < 1e−6`：PASS（值 8.44e−11）。**

**⇒ Ω_loading 随 λ 线性趋零**（每降 2 个数量级，|Ω| 降 2 个数量级）。

---

## 3. 检验 (b)：与 U387 的量级一致

**Stamberga 条件**：`C0_total=0.007 M, L_T=0.1 M, φ=1, n=3 ⇒ λ=0.07`。

**载荷上界**（第 2 代公式）：`B = 2n·[−ln(1−nλ)] = 1.4143`。

与 U387 五对 `|Ω|` 对照：

| 金属对 | \|Ω\| | ≤B (1.4143) | ≤B_c (1.3623) |
|---|---|---|---|
| Nd–Gd | 1.5542 | ❌ | ❌ |
| Sm–Gd | 1.3033 | ✅ | ✅ |
| Eu–Gd | 1.2273 | ✅ | ✅ |
| La–Lu | 1.8904 | ❌ | ❌ |
| Nd–Dy | 2.2105 | ❌ | ❌ |

**⇒ `≤B` 的有 2 对，与 U387-C 的 `2/5 POSSIBLE` 一致。**

**★ 注意**：U387 的 `Ω` 是**实测双差**（含 `lnK` 与载荷），本模块的 `Ω_loading` 只是**载荷项**
⇒ 只能比**量级**，不能逐位比。
**★ 并须记住 C-31**：U387-C 的逐对判定依赖未经实测的 `φ=1`，已降级为 `DESCRIPTIVE_ONLY`。

---

## 4. ★ 双重计数防护（U405 §6 的核心）

| 节点类型 | 是否加 `Ω_loading` | 理由 |
|---|---|---|
| **已显式包含游离配体丰度** | **不得加** | 统计力学上已含消耗 ⇒ 再加会双计 |
| **单分子 / 隐式溶剂（不含浓度）** | **必须加** | 否则漏掉载荷 |

**⇒ U405-F 必须**：
1. 声明节点属于哪一类；
2. 按上表加或不加 `Ω_loading`；
3. 做检验 (a)(b) 作为一致性检查。

**★ 若两者都做或都不做，则 F 不可解释。**

---

## 5. 交付物

| 文件 | 内容 |
|---|---|
| `outputs/u405/loading_baseline/README.md` | 本文件 |
| `outputs/u405/loading_baseline/LOADING_BASELINE_CHECKS.csv` | 6 行（检验 a/b 的数据） |
| `scripts/u405/u405_loading_baseline.py` | 模块（含 CALIBER_CARD） |
| `outputs/u405/loading_baseline/SHA256SUMS.txt` | 校验和 |
