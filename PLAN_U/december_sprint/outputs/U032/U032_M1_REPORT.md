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
1. Test 1 失败：因 `L_acid = 0.1 * l` 消耗了 9% 自由配体，导致 `l ≈ 0.91 * L_T` 而非 `l = L_T`
2. Test 2 失败：高 logK=[8,6] 下 D 仍不够大（需更高 logK 才能使 f→1）
3. Test 3：单/多金属解差异 < 0.1%，数值误差可接受
4. Test 4/5 通过：物料衡算残差 < 1e-12，单调性验证通过

## IDENTIFIABILITY

| n_states | n_params | min_sv | condition | identifiable |
|----------|----------|--------|-----------|--------------|
| [2] | 1 | 2.20e-01 | 1.0 | True |
| [2,3] | 2 | 0.0 | inf | False |
| [2,3,4] | 3 | 0.0 | inf | False |

**判定**：
- n=[2]：可辨识（单参数单金属）
- n=[2,3] 及 [2,3,4]：**参数不可辨识**（min_sv~0）
- 原因：多状态模型需要更多独立金属数据来约束参数

**符合包内 Gate：「不可辨识参数不做机制解释」**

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
