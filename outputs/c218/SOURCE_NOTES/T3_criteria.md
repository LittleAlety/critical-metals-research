# T3 判据 — Single_Mixed_Match

## 定义

**T3（Mixed Feed Single vs Mixed Data）** 要求同一篇论文必须同时报告以下 **四值齐备**：

1. **D_A(single)** — 金属 A 单独存在时的分布系数
2. **D_B(single)** — 金属 B 单独存在时的分布系数
3. **D_A(mixed)** — A、B 同时存在时金属 A 的分布系数
4. **D_B(mixed)** — A、B 同时存在时金属 B 的分布系数

## 为什么需要四值？

**H_competition 假设** 测试的是：
> 竞争离子是否改变萃取选择性（β = D_A/D_B）

要验证这个假设，必须知道：
- 无竞争时的选择性：β_single = D_A(single) / D_B(single)
- 有竞争时的选择性：β_mixed = D_A(mixed) / D_B(mixed)

只有 **β_single ≠ β_mixed** 时，才能得出竞争效应的结论。

## 不满足 T3 的情况

| 情况 | 例子 | 为什么不算 |
|------|------|-----------|
| **只有 SF** | Hanada 2024 (SF_Nd/Dy=4.0) | 不知道单金属 D |
| **只有 E%** | Most DES studies | E% ≠ D；不知道分配平衡 |
| **Precipitation** | SSRN 6838143 | 不是萃取，没有 D |
| **Single only** | Most isotherm papers | 没有 mixed 数据 |
| **Mixed only** | Competition studies without single controls | 没有 baseline |
| **不同条件** | Single at pH 2, mixed at pH 3 | 变量不唯一 |

## 搜索策略

**关键词组合：**
- "competition" + "lanthanide" + "extraction"
- "interference" + "rare earth" + "distribution coefficient"
- "binary mixture" + "solvent extraction" + "D values"
- "multi-component" + "lanthanide" + "selectivity"

**数据库：**
- Web of Science (高级检索: TS=(lanthanide AND extraction AND competition))
- SciFinder (结构检索: 配体骨架 + 金属竞争)
- Thesis databases (ProQuest, 高校学位论文)

## C218 结果

**搜索范围：** 2024-2026 年稀土萃取文献

**候选论文：**
- `10.1039/d4gc01089b` (Hanada 2024): DES, SF only → **NOT_FOUND**
- `10.1021/acs.inorgchem.5c03477` (Shapiro 2026): Coordination chemistry → **NOT_FOUND**

**结论：T3 = NOT_FOUND**

这符合 **C212 预期结果**（现存数据中 T3 = 0 条），不是失败。

---

## 相关文献

- D16 原始数据 (jacsau.2c00122): 未提取 mixed-feed 实验
- C212 验证: 现存数据中无 single_mixed_match
- 工业文献:  mixer-settler 设计数据可能有但未发表
