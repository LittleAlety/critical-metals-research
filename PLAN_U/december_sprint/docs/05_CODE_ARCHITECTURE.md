# 05 — 代码架构与必须实现模块

## 设计原则
纯函数优先；原始数据只读；派生数据另存；所有浓度/体积基准显式；所有模型运行记录run_id、配置、随机种子、输入哈希、commit和环境。自然对数/常用对数必须标明。拟合结果必须包含参数、边界、收敛状态、Jacobian和输入数据清单。

## 目标代码树
```text
src/cpfe/
  constants.py units.py provenance.py schemas.py
  data_audit.py digitization.py uncertainty.py
  speciation.py mass_balance.py thermo.py
  observation.py likelihood.py fitting.py
  identifiability.py response_matrix.py low_rank.py
  validation.py metrics.py reporting.py
scripts/
  validate_tables.py hash_manifest.py digitize_compare.py
  run_m0.py run_m1.py run_m2.py
  run_ut01.py run_ut02.py run_ut03.py run_ut06.py run_ut07.py
  run_external_validation.py
tests/
  test_units.py test_mass_balance.py test_thermo_limits.py
  test_observation.py test_response_matrix.py test_no_leakage.py
```

## 模块职责
- `units.py`：mol/L、mmol/L、mg/L、µg/L、ppm、ppb；必须声明质量/体积基准、密度和原子量假设。
- `provenance.py`：DOI、source_id、experiment_id、page、figure/table、提取者、复核者、SHA256、重复数据关系。
- `digitization.py`：轴校准、像素坐标、双人差异、误差棒和图线宽不确定性。
- `speciation.py`：正权重、配分和、D、平均配体数、方差；有效状态不自动命名真实物种。
- `mass_balance.py`：两相金属衡算、共享配体、酸库存接口、自由配体求根、残差。
- `observation.py/likelihood.py`：稀释、校准、基体、LOD/LOQ、删失和差减法误差；未知报告规则时不得编造删失模型。
- `identifiability.py`：Jacobian SVD、参数相关、profile likelihood、边界解。
- `response_matrix.py`：局部扰动、中心差分、rank、奇异值、二阶子式、协方差传播。
- `validation.py`：按source_id分组留出；所有预处理和调参仅在训练折。
- `metrics.py`：D/SF的logRMSE、MAE、Bias、覆盖率、来源级增益、质量守恒残差。

## 依赖
基础：numpy、scipy、pandas；开发：pytest、ruff；可选：scikit-learn、statsmodels、matplotlib、lmfit、jax。大型量化/MD依赖不是初始必需项。

## 模块完成定义
文档字符串、输入输出单位、参数验证、正常/边界/失败测试、最小示例、可复现日志和代码审查全部齐备。
