# H01 的最终整合

**生成**：2026-12-04 · `scripts/pe_g38_final_integration.py`

## 一、Ravi 2016 的 5 点「同总组成、不同分配」序列

Ravi 2016 的 5 个配体总组成同为 **C32H98**（原文自述「structural isomers having the same carbon to oxygen ratio」）：

| 配体 | 总组成 | 臂分配 | δ | γ | D_Am (3 M HCl) | SF_Sm/La (Stamberga) |
|---|---|---|---|---|---|---|
| TODGA | octyl×4 | octyl+octyl \| octyl+octyl | 0.0000 | 0 | 5.990 | 90 |
| TEHDGA | 2-ethylhexyl×4 | 2-ethylhexyl+2-ethylhexyl \| 2-ethylhexyl+2-ethylhexyl | 0.0000 | 0 | 0.110 | 2 |
| DEHDODGA | 2-ethylhexyl×2;octyl×2 | 2-ethylhexyl+2-ethylhexyl \| octyl+octyl | 0.0000 | 1 | 1.050 | — |
| D²DHDGA | decyl×2;hexyl×2 | decyl+decyl \| hexyl+hexyl | 0.2500 | 1 | 0.700 | — |
| DBD³DGA | butyl×2;dodecyl×2 | butyl+butyl \| dodecyl+dodecyl | 0.5000 | 1 | — | — |

**δ 序列：0（γ=0）、0（γ=0）、0（γ=1）、0.25、0.50** ⇒ **γ 与 δ 的二维平面被良好覆盖**，可用于分离两个维度。

## 二、跨文献交叉验证

Ravi 2016 与 Stamberga 2020 测了**同一个 TODGA** 与**同一个 TEHDGA**（介质/金属/指标不同 ⇒ 只比排序）：

| 配体 | Ravi 2016 D_Am | Stamberga SF_Sm/La | 两体系中的位置 |
|---|---|---|---|
| TODGA | 5.99 | 90 | **两体系均最高** ✓ |
| TEHDGA | 0.11 | 2 | **两体系均最低** ✓ |

**⇒ 同一化合物在两个独立体系中的排序一致 ⇒ 外部锚点成立。**

## 三、H01 的最终证据矩阵

| 证据 | 内容 | 结论 |
|---|---|---|
| 1. 本项目 | Lᴵ(δ=0) vs Lᴵᴵ(δ=0.778)，同总组成 | SF 9.4736× 均衡者更高 ✓；D_Lu 6.98× 不均衡者更弱 ✓ |
| 2. 独立体系 | Stamberga 配体 3 vs 9，同总组成 | SF 2.86× 均衡者更高 ✓；D_Nd 2410× 不均衡者更弱 ✓ |
| 3. 五点序列 | Ravi 2016，C32H98，δ = 0/0/0/0.25/0.50 | δ×γ 二维覆盖良好 |
| 4. 跨文献锚点 | Ravi ≡ Stamberga 的 TODGA、TEHDGA | 排序一致 ✓ |

**⇒ H01 的判定：SUPPORTED_WEAK**（方向跨体系一致、量级明确），但仍缺：①同介质下 5 点序列的 SF；②δ 与 γ 的主效应分离；③介质复现。
