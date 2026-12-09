# Agent D · U062 多条件辨识与计算设计（高优先级）
先盘点仓库已有同配体浓度梯度、酸度梯度、负载与斜率分析。区分表观 dlnD/dlnLT 与真实 dlnD/dlnaL；检查酸共萃取、活度、自由配体、相比及温度。同一实验组拟合条件常数和有效反应级数；不把连续表观斜率直接当整数化学计量，不把不同配体拼成梯度。报告删失、来源聚类、误差模型、参数区间、profile likelihood、预测区间。使用 J 白化及固定无量纲参数尺度，全谱、容差扫描、条件数和秩；欠定时明确零空间。
比较虚拟 2/3/5/9/27 条件设计：固定参数尺度、共同成本、观测误差、基准和先验，报告可辨识与预测风险，考虑不确定 K、ν、酸结合参数和仪器误差。固定正定先验下仅嵌套信息增量保证非负。严禁要求真实湿实验。
交付 `SCAN_INVENTORY.csv`、`SCAN_NORMALIZED.csv`、`PARAMETER_ESTIMATES.csv`、`FIM_SPECTRUM.csv`、`PROFILE_LIKELIHOOD.csv`、`DESIGN_COMPARISON.csv`、`U062_VERDICT.json`。门禁 G62。
