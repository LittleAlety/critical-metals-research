# U033 的独立复核：端点最大值不是峰

**生成**：`scripts/pe_g146_ut03_verify.py`

## 一、错误

U033 把「最左端点的最大值」标为 `SIGNIFICANT` 峰（`peak_position=leftmost`）。

**峰的定义要求内部点同时大于左右两侧。端点没有一侧 ⇒ 不是峰。**

例：Solvent 70 Dy/Nd = 39.0 → 6.2 → 4.8 → 4.4 → 2.5，**严格单调递减**。

## 二、复核结果

| 稀释剂 | SF 对 | 序列 | 最大值位置 | 内部峰 | 保守 P | 判定 |
|---|---|---|---|---|---|---|
| Solvent 70 | SF_Dy_Nd | 39.0 → 6.2 → 4.8 → 4.4 → 2.5 | leftmost | 0 | — | NOT_SIGNIFICANT |
| Solvent 70 | SF_Dy_Pr | 51.7 → 9.0 → 5.0 → 5.0 → 2.7 | leftmost | 0 | — | NOT_SIGNIFICANT |
| Hexane | SF_Dy_Nd | 30.8 → 9.2 → 3.6 → 1.4 → 1.5 | leftmost | 0 | — | NOT_SIGNIFICANT |
| Hexane | SF_Dy_Pr | 37.7 → 10.4 → 4.2 → 1.5 → 1.6 | leftmost | 0 | — | NOT_SIGNIFICANT |
| 1-Octanol | SF_Dy_Nd | 30.0 → 11.7 → 4.2 → 2.5 → 2.5 | leftmost | 0 | — | NOT_SIGNIFICANT |
| 1-Octanol | SF_Dy_Pr | 26.3 → 12.9 → 3.9 → 2.6 → 2.3 | leftmost | 0 | — | NOT_SIGNIFICANT |
| Cyclohexanone | SF_Dy_Nd | 14.4 → 11.8 → 12.1 → 3.8 → 1.8 | leftmost | 1 | -0.022 | NOT_SIGNIFICANT |
| Cyclohexanone | SF_Dy_Pr | 14.2 → 7.3 → 4.9 → 1.8 → 1.4 | leftmost | 0 | — | NOT_SIGNIFICANT |
| Toluene | SF_Dy_Nd | 14.0 → 18.4 → 14.2 → 7.4 → 2.2 | internal | 1 | 0.090 | SIGNIFICANT |
| Toluene | SF_Dy_Pr | 13.2 → 20.0 → 15.8 → 7.7 → 2.3 | internal | 1 | 0.068 | SIGNIFICANT |

**10 个系列中：内部峰 2 个；其中保守 P>0 的 **2 个**；端点最大值（非峰）8 个。**

## 三、对 UT03 的影响

U033 报 7/10 SIGNIFICANT；正确结果是 **2/10**。

**⇒ UT03 的支持证据比报告弱得多，但「存在至少一个显著内部峰」若成立仍足以否定「所有系列都单调」的强命题。**

**★ 与检测限问题的联合**：Toluene 峰在 0.05 M、Cyclohexanone 峰在 0.10 M，这两个浓度的 C_aq 都在 µM 以上（远高于仪器量程问题区）⇒ **这两个峰不可能是检测限伪影**。
