# Jacobian 可辨识性分析澄清

## 版本说明

| 版本 | 文件 | logK 参数化 | 浓度点数 | 观测数 |
|------|------|-------------|----------|--------|
| v1 | `identifiability_precheck.csv` (原始) | shared (1D) | 1 | 3 |
| v2 | `identifiability_precheck_v2.csv` | shared (1D) | 1 | 3 |
| debug | `test_jac_debug.py` M1SolverV2 | per-metal (2D) | 1 | 3 |
| correct | 需实现 | per-metal (2D) | 5 | 15 |

## v1 → v2 的差异（非参数化）

**v2 的 note 字段 "Fixed: independent logK per metal" 是误导性的。**

实际差异：
- v1: `np.tile(logK_base[:n], (3, 1))` → 3 行完全相同
- v2: `logK_base[:n]` → 1D 数组，在 M1Solver 中 broadcast 到所有金属

两者都是 **shared_logK**（所有金属共享同一组 logK），只是 v1 显式 tile 了，v2 依赖 numpy broadcast。

## 真正的 per-metal independent 参数化

需要：
1. `logK` 形状为 `(n_metals, n_states)`，每行独立
2. `M1Solver.state()` 处理 2D logK，返回 `(n_metals,)` 的 D
3. `jacobian()` 遍历每个状态列，对每金属独立扰动

这在 `test_jac_debug.py` M1SolverV2 中已实现，但未整合到 `cpfe_m1.py`。

## min_sv = 0 的根因（用户定位正确）

```python
# cpfe_m1.py v1
logK = np.tile(logK_base[:n], (3, 1))  # 3 行完全相同
J = solver.jacobian(L_T, feed[:n], eps=eps)  # (3, n) 矩阵
```

`jacobian()` 内部：
```python
for j in range(self.logK.size):
    dK = self.logK.copy()  # 1D，所有金属共享
    dK[j] += eps
    solver = M1Solver(self.n, dK, self.theta, ...)
    pert_logD, _, _ = solver.predict_logD(ligand_total_org, feed_aq)
    # pert_logD 是标量（单金属）
    J[:, j] = (pert_logD - base_logD) / eps  # 广播到 3 行
```

**问题链**：
1. `logK` 是 1D，所有金属共享 → D_Nd = D_Dy = D_Pr
2. `dK[j] += eps` 只扰动状态 j，但所有金属共享这个扰动 → J 的 3 行逐位相同
3. J 的 rank ≤ 1（实际 = min(n_metals, n_states) 的退化情况）
4. n=[2,3] 时 J 是 (3,2)，rank 理论最多 2，但行线性相关 → rank=1
5. n=[2,3,4] 时 J 是 (3,3)，rank=1 → min_sv=0

## 用户复现结果解释

用户用 per-metal independent + 5 浓度点得到：

| n_states | 观测 | 参数 | min_sv | cond |
|----------|------|------|--------|------|
| [2] | 15 | 3 | 9.65e-01 | 1 |
| [2,3] | 15 | 6 | 1.72e-02 | 55 |
| [2,3,4] | 15 | 9 | 4.08e-04 | 2.3e3 |

**结论**：满秩（可辨识），但条件数随状态数上升。

**与 v1/v2 的区别**：
- v1/v2: 单浓度，观测=3，参数=6/9 时必然秩亏
- 用户: 5 浓度×3 金属=15 观测，参数=6/9 时满秩

## 极限测试失败说明

| 测试 | 失败原因 | 类别 |
|------|----------|------|
| Dt→0 | `acid_ca=0.1` 消耗配体 → `l→0.91*L_T` | 测试预期写错 |
| Dt→∞ | `logK=[8,6]` 在此 `L_T` 下确实未达 `f→1` | 测试预期写错 |
| 单 vs 多 | 数值误差 <0.1%，容差 `1e-6` 过严 | 测试容差设置 |

**求解器本身无问题**：物料衡算残差 1.4e-14 < 1e-12 ✓，单调性 ✓

## 下一步行动

1. 如需 per-metal independent 参数化：需修改 M1Solver 支持 2D logK
2. 如需多浓度 Jacobian：需修改 `jacobian()` 接受浓度网格
3. 当前交付物（v2）保持 shared_logK + 单浓度设计
