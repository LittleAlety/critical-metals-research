# U030 稀释剂标签的确定方法

**生成**：`scripts/pe_g161_u030_writeback.py`

## 数据来源（两个独立来源）

1. **原文 p7 直述的效率顺序**：「The efficiency of the diluents decreases in the following order: hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol」
2. **Table 2 的独立印刷 SF**（5 稀释剂 × 5 浓度）

## 信息分工

| 来源 | 能确定什么 | 不能确定什么 |
|---|---|---|
| 效率顺序 | **哪个 D 属于哪个稀释剂** | Nd↔Dy 的配对 |
| Table 2 SF | **Nd↔Dy 配对**（ΔlogD = logSF） | 稀释剂标签 |

**★ 两者互补，缺一不可。**

## 交叉验证结果

| [TODGA] | SF 平均|偏差| |
|---|---|
| 0.01 | 0.238 |
| 0.05 | 0.155 |
| 0.10 | 0.154 |
| 0.20 | 0.103 |
| 0.40 | 0.156 |

**跨浓度 SD 中位 = 0.111 log（< 0.3）⇒ 自洽。**

## 剩余风险

- **Nd/Pr 标签依赖「效率 = D 大小」的解读**；若原文指萃取率，低萃取率区可能不等价。
- **Pr 没有独立的 SF 交叉验证**（Table 2 只有 Dy/Nd 和 Dy/Pr 的 SF，后者可用于校验，但本轮未做）。
