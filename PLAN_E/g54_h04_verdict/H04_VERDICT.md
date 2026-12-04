# H04 的正式判定

**生成**：`scripts/pe_g54_h04_verdict.py`

## 一、本项目的正构链长序列（现算，L2）

| 链长 | 配体 | D_Nd | D_Dy | SF(Nd/Dy) |
|---|---|---|---|---|
| C4 | TBDGA | 2.6100 | 5.1200 | **0.5098** |
| C6 | THDGA | 2.3100 | 5.6200 | **0.4110** |
| C8 | TODGA | 1.5600 | 4.3200 | **0.3611** |
| C12 | TDDGA | 1.4100 | 4.7800 | **0.2950** |

**严格单调下降，跨度 1.728×；未观察到「最优区间」。**

逐段降幅：C4→C6 −19.4%、C6→C8 −12.1%、**C8→C12 −18.3%（反弹）**

**单调外推**：C14 ≈ 0.241、C16 ≈ 0.197 ⇒ 持续下降 ⇒ 不存在最优区间（**外推，非数据**）

## 二、Ravi 2016 的印刷判据（L2，外部对照）

- **链长共识（对称 DGA）**：「The previous studies on symmetrical DGAs revealed that the distribution ratio of trivalent metal ions increased upon decreasing the chain length of alkyl group, and the tendency of third phase formation increased with decrease of chain length.」
- **本系列的 D 排序**：「However, the distribution ratio of Am(III) decreased in the order TODGA > D2DHDGA > DEHDODGA > DBD3DGA > TEHDGA.」
- **正构子系列的 D 排序**：「In case of DGAs having the n-alkyl group (no branching) substituents, the present study shows that the distribution ratio of Am(III) decreases in the order TODGA > D2DHDGA > DBD3DGA.」
- **★ Am 与 Eu 同序（支化序列）**：「The distribution ratio of Am(III) and Eu(III) are decreased in the order TODGA > DEHDODGA > TEHDGA, which is the increasing order of branching.」
- **★ Am 与 Eu 的相对高低**：「Usually the distribution ratio of Eu(III) is higher than Am(III) in all DGA systems investigated so far.」
- **同 C/O 比但行为不同**：「Our results revealed that despite having the same carbon to oxygen ratio in these DGAs, the third phase formation behavior and extractions achieved in these DGAs are significantly different.」

## 三、判定

**H04 的原命题含两半**：①存在最优区间；②而非无条件单调。

- **② 在本项目数据与外部共识上均不成立**（本项目 SF 严格单调；外部共识亦单调）
- **① 无法判定** —— 缺口在 **C10、C14、C16**；
  **C8→C12 的降幅（−18.3%）大于 C6→C8（−12.1%）**，
  这是「降幅非单调」的第一个信号，但 4 点无法与随机波动区分

⇒ **维持 PENDING，但性质改变**：从「缺数据」变为
「**已有数据给出单调趋势，而可能的非单调信号出现在 C8→C12 的降幅反弹上**」

**★ 缺口精确化**：同一介质/同一配体浓度/同一金属对下的
**正构 C10、C14、C16** 的 D 值或 SF。
