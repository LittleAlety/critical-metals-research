# H16 核心证据的「缺失值」修正

**生成**：`scripts/pe_g78_h16_missing.py`

## 一、印刷图注（逐字，L2）

> 「The log D value for **europium(III) using 3** is missing due to **analytically complete extraction** (i.e., the aqueous-phase Eu³⁺ concentration is **below the detection limit** by ICP-OES). The same is true for **dysprosium(III) and erbium(III)−lutetium(III) using 9**」

## 二、各配体的数据覆盖

| 配体 | 已转录元素 | 原文声明缺失 |
|---|---|---|
| 1 | La Ce Pr Nd Sm Dy Ho Er Tm Yb | — |
| 10 | La Ce Pr Nd Sm Ho Er Tm Yb | — |
| 9 | La Ce Pr Nd Sm | Dy Er Tm Yb Lu |

## 三、配体 9 vs 10 的差值

| 元素 | logD(9) | logD(10) | 差 (9−10) |
|---|---|---|---|
| La | 0.557 | -0.408 | +0.965 |
| Ce | 0.933 | -0.126 | +1.059 |
| Pr | 1.310 | 0.310 | +1.000 |
| Nd | 1.780 | 0.557 | +1.223 |
| Sm | 3.392 | 1.274 | +2.118 |

**⇒ 差值在 La–Sm 段为正；配体 9 的 Dy–Lu 缺失 ⇒ 该段不能用于判断交叉。**

## 四、修正

**★ 修正前**：「配体 9 vs 10 差值**全程为正 ⇒ 不交叉**」
**★ 修正后**：「配体 9 vs 10 的 log D 差值在 **La–Sm 段**为正
⇒ **在该区间不交叉**；配体 9 的 Dy–Lu 因「分析完全萃取」缺失，
**缺失段不能用于判断交叉**。」

**★ 对 H16 的影响**：结论方向不变（交叉位置由具体配体对决定，不由对称性决定），
**但判据①须加限定「在可观测区间（La–Sm）内」**，证据强度削弱一档 ⇒
缺口清单中「≥2 对独立同分异构体」更加必要。

**★ 附带：对 H14 的正面证据** ——
该体系**确实出现过「D 缺失」**，且缺失 = **D 极大**（萃取太完全）
⇒ **缺失 = 高 D 的标志**，与 DEC-1051 的方向性论证一致
⇒ **★ H14 所担心的现象确实出现过，但表现为「值缺失」而非「值虚高」**
⇒ 再次确认 H14 的核心担忧方向相反。
