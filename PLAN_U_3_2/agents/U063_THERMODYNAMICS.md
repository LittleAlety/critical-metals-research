# Agent E · U063 跨家族热力学
建立反应/物种/相和守恒矩阵。DGA（中性配体、硝酸根共萃取候选）与 D2EHPA（酸性配体、质子释放、二聚/聚集候选）分别依据文献定义反应，明确物种未知时不指定唯一反应。用无量纲活度、正确标准态、元素与电荷平衡，区分全封闭体系与固定化学势储库的热力学势。G_ex 与活度系数由一致的势导出；不重复添加。核对相体积和分析总浓度 D，建立同一核心求解接口、不同家族反应注册。先做理想稀释极限和 CPFE 退化，再逐步启用可辨识的非理想参数。92.9% 仅为模拟例，不是实验结论。验证 KKT/守恒、边界、极限、独立求解和稳定性（不能将局部最优称全局）。给 U061 提供配平交换反应和参数来源。
交付 `SPECIES_REGISTRY.csv`、`REACTION_REGISTRY.csv`、`THERMO_SPEC.md`、`FREE_ENERGY_ACCOUNTING.md`、`MODEL_LIMITS.md`、`CONSISTENCY_TESTS.csv`、`U063_VERDICT.json`。门禁 G63。
