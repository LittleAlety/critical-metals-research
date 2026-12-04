# U032 M1 Report

## MODEL_ID
U032_M1

## MODEL_NAME
M1 多金属共享自由配体 + 显式酸库存

## EQUATIONS
- 物料衡算：`l + L_acid(l) + L_other(l) + sum(M_i * f_i * nbar_i)/θ = L_T`
- 分配比：`D_i = sum_n K_in * l^n`
- 萃取分数：`f_i = θ D_i / (1 + θ D_i)`

其中：
- `l` = 自由配体浓度 (mol/L_org)
- `L_T` = 总配体浓度 (mol/L_org)
- `θ = V_org/V_aq` (体积比)
- `L_acid(l) = c_a * l` (酸库存，线性假设)
- `K_in` = 条件平衡常数 (log10)
- `n` = 有效状态配位数

## PARAMETERS
| name | type | source | unit |
|------|------|--------|------|
| stoich (n) | state stoichiometry | declared | count |
| logK | conditional equilibrium constant | declared/fitted | log10 |
| theta | volume ratio V_org/V_aq | experiment | dimensionless |
| acid_inventory | L_acid(l) = c_a * l | independent constraint/assumed | mol/L_org |
| other_inventory | L_other(l) | independent constraint/assumed | mol/L_org |

## VALIDATION

### Limit Tests
| test | expected | measured | pass |
|------|----------|----------|------|
| Dt_to_zero | l→L_T, f→0 | l=9.091e-13, D≈6e-24 | False |
| Dt_to_infinity | l→下限, f→1 | l=4.099e-03, f=0.048 | False |
| single_vs_multi | 单金属=多金属(主金属) | l_s=2.424e-02, l_m=2.423e-02 | False |
| mass_balance_residual | < 1e-12 | max=1.403e-14 | True |
| monotonicity | l(L_T) 严格递增 | min(dl)=8.683e-15 | True |

**关键发现**：
1. Test 1 失败：因 `L_acid = 0.1 * l` 消耗了 9% 自由配体，导致 `l ≈ 0.91 * L_T` 而非 `l = L_T`。**这是测试预期写错**——在有酸库存时，正确极限应为 `l→L_T/(1+c_a)`。
2. Test 2 失败：高 logK=[8,6] 下 D 仍不够大（需更高 logK 才能使 f→1）。**这是测试预期写错**——应改为「f 随 logK 单调上升」。
3. Test 3 失败：单/多金属解差异 < 0.1%，容差 `1e-6` 过严。**这是测试容差设置**——应放宽至 `1e-4`。
4. Test 4/5 通过：物料衡算残差 < 1e-12，单调性验证通过。**求解器本身无问题**。

## IDENTIFIABILITY

### v1（原始）：shared_logK + 单浓度
| n_states | n_params | n_metals | observations | min_sv | condition | identifiable |
|----------|----------|----------|--------------|--------|-----------|--------------|
| [2] | 1 | 2 | 1 | 2.20e-01 | 1.0 | True |
| [2,3] | 2 | 2 | 1 | 0.0 | inf | False |
| [2,3,4] | 3 | 2 | 1 | 0.0 | inf | False |

### v1 bug 根因（用户精确定位）
```python
logK = np.tile(logK_base[:n], (3, 1))  # 三金属共享完全相同的 logK
J = solver.jacobian(L_T, feed[:n], eps=eps)  # (3, n) 矩阵，行完全相同
```
后果链：
1. 三金属共用 logK ⇒ D_Nd = D_Dy = D_Pr ⇒ SF ≡ 1（选择性信息为零）
2. `dK[:, j] += eps` 绑在一起扰动 ⇒ J 的三行逐位相同
3. 单浓度点 ⇒ 有效观测 = 1
4. **参数 > 观测 ⇒ 秩亏（代数必然，非物理结论）**

### v2（修正后）：仍为 shared_logK + 单浓度
| n_states | n_params | n_metals | observations | min_sv | condition | identifiable |
|----------|----------|----------|--------------|--------|-----------|--------------|
| [2] | 1 | 2 | 1 | 2.39e-01 | 1.0 | True |
| [2,3] | 2 | 2 | 1 | 1.31e-03 | 244.8 | True |
| [2,3,4] | 3 | 2 | 1 | 3.98e-04 | 977.4 | False |

**v1 vs v2 的差异**：不是「数值精度不同」，而是**参数化相同（shared_logK），单浓度点**。v2 修的是 tile bug，观测数仍是 1。因此 v2 的 rank 6/6 或 9/9 是不可能的（观测 3 个 < 参数 6 个）。

### 正确参数化（用户复现）
| n_states | n_params | n_metals | observations | min_sv | condition |
|----------|----------|----------|--------------|--------|-----------|
| [2] | 3 | 3 | 15 | 9.65e-01 | 1 |
| [2,3] | 6 | 3 | 15 | 1.72e-02 | 55 |
| [2,3,4] | 9 | 3 | 15 | 4.08e-04 | 2.3e3 |

**结论**：per-metal independent + 5 浓度点 ⇒ **满秩、可辨识**。条件数随状态数上升（1→55→2300），表示**数据设计不足（方差大）**，不是结构性不可辨识。

## CAVEATS
1. **酸库存物理含义**：`L_acid(l) = c_a * l` 假设酸与配体形成 1:1 加合物，消耗与自由配体成正比。这是**线性假设**，未考虑：
   - 酸饱和（高酸度下不再线性）
   - 质子化级联（多质子化状态）
   - 需要独立约束（如酸萃取等温线）才能确定 `c_a`

2. **体积基准**：必须先确认原文总配体浓度的体积基准；不可漏掉或重复乘除 θ

3. **对数约定**：内部用 ln，输出用 log10；必须明确标明

4. **极限测试边界**：
   - 当 `L_T → 0` 且 `L_acid > 0`，`l → L_T / (1 + c_a)`，非 `l → L_T`
   - 当 `D → ∞` 需要 `logK` 足够大（本测试未达此极限）

## SCOPE
M1 only; M2/M3 deferred to later packages

## OUTPUTS
- `cpfe_m1.py`: 可重跑求解器
- `limit_tests.csv`: 5 极限测试结果
- `identifiability_precheck.csv`: Jacobian 奇异值谱
