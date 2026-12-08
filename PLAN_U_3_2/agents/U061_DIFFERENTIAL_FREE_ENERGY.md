# Agent C · U061 差分自由能与误差结构（高优先级）
先追溯 U058 的 7.9/6.3 kJ/mol 是什么误差、适用哪些金属和溶剂；无来源则标假设。建立 e_i=b_common+b_metal+b_ligand+b_method+交互+残差；共同项的抵消仅在同一反应与条件下成立。差分方差 σi²+σj²−2Cov(ei,ej)，同时考虑差分偏差。若边际标准差确为7.9且相等，目标 lnK 比值标准差≤1（298.15K）需ρ≥0.9508；这只是敏感性阈值，不是实测。用可比实验/高等级独立基准，按金属、配体和来源分组估计残差、协方差、差分 MAE、方向准确率、区间覆盖；多个方法相互一致只反映方法离散，不证明准确。金属对共享端点，不独立计数。
候选 La/Nd/Gd/Dy/Lu、TODGA/D2EHPA，从小面板开始；先按 U063 定义物种、配平交换循环、电荷与质子/阴离子、水合和标准态。预检相对论/ECP/4f、自旋、构象、溶剂化与误差传播。优先公开实验相对常数/同条件选择性基准；仅在计量/物种/活度可比时将 K 比值与 D 比值关联。不得用不同反应硬比较。先核查 HPC 和软件授权，再提交少量有明确科学目的的作业，记录失败。若误差不可校准，产出假设敏感性而非证据升级。
交付 `ERROR_SOURCE_AUDIT.csv`、`BENCHMARK_PAIRS.csv`、`ERROR_COVARIANCE.csv`、`ERROR_BUDGET.md`、`REACTION_CYCLES.csv`、`COMPUTE_PREFLIGHT.md`、`JOB_REGISTRY.csv`、`U061_VERDICT.json`。门禁 G61。
