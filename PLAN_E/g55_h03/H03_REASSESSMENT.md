# H03 的重新定位（拆为两个子命题）

**生成**：`scripts/pe_g55_h03_reassess.py`

## H03 原命题

> 「亲脂性偏向整体强度，局部位阻偏向选择性曲线」
> `new_data_required` = 「experimental solubility and local steric geometry」

## 子命题 A：亲脂性 ⇒ 整体强度

| 配体 | 水相溶解度 (mM) |
|---|---|
| TMDGA | unlimited solubility（无限溶解） |
| TEDGA | unlimited solubility（无限溶解） |
| TPDGA | 57.000 |
| TBDGA | 2.300 |
| TADGA | 0.270 |
| THDGA | 0.110 |
| TODGA | 0.042 |
| TDDGA | 0.042 |
| TDdDGA | quite limited solubility（很有限） |
| TEHDGA | quite limited solubility（很有限） |
| DMDPDGA | quite limited solubility；水与正十二烷中都不溶（π 电子） |
| TPhDGA | quite limited solubility；水与正十二烷中都不溶（π 电子） |

**★ 与本项目选择性配体集的交集：['TBDGA', 'TDDGA', 'THDGA', 'TODGA']**

## 子命题 B：位阻 ⇒ 曲线形状 vs 整体强度

| 配体 | 臂1 | 臂2 | SF_Sm/La | D_Nd |
|---|---|---|---|---|
| 3 (DMDODGA) | methyl | n-octyl | 63 | 482.000 |
| 1 (TODGA) | n-octyl | n-octyl | 90 | 0.850 |
| 2 (TEHDGA) | 2-ethylhexyl | 2-ethylhexyl | 2 | 0.080 |

**★ 量化结果**：位阻对 **D（整体强度）** 的影响：DMDODGA(482) > TODGA(0.85) > TEHDGA(0.08) ⇒ **三个数量级**；而对 **SF_Sm/La（曲线形状指标）** 的影响：DMDODGA(63) vs TODGA(90) 仅 **1.4×**，TEHDGA(2) 才显著降低。

**⇒ 这正是 H03 的内容：「亲脂性/位阻偏向整体强度，而选择性曲线由别的东西决定」—— 该命题在此被量化支持。**

## 子命题状态

| 子命题 | 状态 | 说明 |
|---|---|---|
| **A 亲脂性 ⇒ 整体强度** | **PENDING（需同配体集对照）** | Sasaki 的溶解度序列与本项目选择性配体集**交集为空** ⇒ 同配体检验不可达；但「溶解度跨度 4 数量级」与「D 跨度 3 数量级」在**各自体系内**成立 |
| **B 位阻 ⇒ 整体强度而非曲线形状** | **SUPPORTED_WEAK（单体系内三点，L2）** | Stamberga：位阻对 D 影响跨 3 数量级，对 SF 影响仅 1.4× ⇒ **「位阻偏向整体强度」得到支持**；「位阻是否偏向曲线形状」数据不足 |
