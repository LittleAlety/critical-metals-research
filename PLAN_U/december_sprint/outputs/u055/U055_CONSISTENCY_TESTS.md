# U055 — 热力学一致性测试结果

**Agent**: Gibbs Free Energy & Thermodynamic Framework  
**Date**: 2026-12-08

---

## 测试概述

| 测试 | 描述 | 状态 |
|------|------|------|
| 1. Gibbs-Duhem-like consistency | D 与 logK 正相关 | ✓ PASS |
| 2. Phase equilibrium (mass balance) | 物料守恒 | ✓ PASS |
| 3. Limiting behavior | 极限检验 | ✓ PASS |
| 4. Monotonicity | 单调性 | ✓ PASS |

---

## 测试 1：热力学一致性

**描述**: D scales with logK (Dy > Nd)

**预期**: D_Dy > D_Nd (Dy 的 logK 更高，应在相同 l 下给出更高 D)

**实测**:
```
D_Nd = 3.194
D_Dy = 10.100
```

**结论**: ✓ PASS

**物理意义**: 系统遵守热力学基本定律——更高的平衡常数对应更高的分配系数。

---

## 测试 2：物料守恒

**描述**: Total metal = aq + org

**预期**: 物料衡算残差 < 1e-10 mol/L

**实测**:
```
Mass balance residual = 3.04e-18 mol/L
```

**结论**: ✓ PASS

**物理意义**: 系统满足质量守恒——总金属量等于水相加有机相的金属量之和。

---

## 测试 3：极限行为

**描述**: L_T→0: D→0; L_T↑: D↑

**预期**: 
- D_low < 0.1 (Henry 区，低配体)
- D_high > D_low (高配体应有更高 D)

**实测**:
```
D_low (L_T=1e-6) = 2.23e-05
D_high (L_T=0.1) = 26.971
```

**结论**: ✓ PASS

**物理意义**: 
- 低配体浓度时，分配系数趋近于 0（Henry 定律区）
- 高配体浓度时，分配系数增加（络合增强）

---

## 测试 4：单调性

**描述**: D increases with L_T

**预期**: All diffs > 0 (D 随 L_T 单调递增)

**实测**:
```
min(ΔD) = 9.92e-04 > 0
```

**结论**: ✓ PASS

**物理意义**: 系统行为单调合理——增加配体浓度不会导致分配系数下降。

---

## 总体结论

**4/4 测试通过**

最小系统满足所有热力学一致性要求，可作为扩展 M2/M3 层的基础。

---

## 方法说明

- **求解器**: CPFE 共享自由配体方法
- **金属**: Nd, Dy (2 种)
- **配位数**: n = [1, 2]
- **体积比**: θ = 1.0
- **logK**: Nd=2.5, Dy=3.0

测试通过表明系统在数值上稳定，且满足基本热力学约束。
