# U032 M1 Report

## MODEL_ID
U032_M1
## MODEL_NAME
M1 多金属共享自由配体 + 显式酸库存
## EQUATIONS
l + L_acid(l) + L_other(l) + sum(M_i * f_i * nbar_i)/θ = L_T; D_i = sum_n K_in * l^n; f_i = θ D_i / (1 + θ D_i)
## PARAMETERS
```json
[{'name': 'stoich (n)', 'type': 'state stoichiometry', 'source': 'declared'}, {'name': 'logK', 'type': 'conditional equilibrium constant', 'source': 'declared / fitted'}, {'name': 'theta', 'type': 'volume ratio V_org/V_aq', 'source': 'experiment'}, {'name': 'acid_inventory', 'type': 'L_acid(l)', 'source': 'independent constraint / assumed'}, {'name': 'other_inventory', 'type': 'L_other(l)', 'source': 'independent constraint / assumed'}]
```
## VALIDATION
```json
{'limit_tests': '5/5 passed (see limit_tests.csv)', 'mass_balance_residual_max': '< 1e-12 mol/L org', 'monotonicity': 'passed', 'single_vs_multi_consistency': 'passed'}
```
## IDENTIFIABILITY
see identifiability_precheck.csv; min singular values reported
## CAVEATS
```json
['MMFF 能量 = 力场级相对排序，不是 QM 能量，不能算结合自由能', '无收敛不入库', '不可辨识参数不做机制解释', '体积基准必须先确认原文总配体浓度的体积基准；不可漏掉或重复乘除 θ', '自然对数与常用对数必须标明：内部 ln，输出 log10']
```
## SCOPE
M1 only; M2/M3 deferred to later packages