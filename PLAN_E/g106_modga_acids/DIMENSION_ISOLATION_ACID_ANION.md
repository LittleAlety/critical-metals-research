# 维度隔离案例：Narita 2013（同一配体 × 三种酸根）

**生成**：`scripts/pe_g106_modga_acids.py` + `pe_g107_modga_extract.py`

## 一、文献与条件（逐字）

**H. Narita & M. Tanaka**, *Solvent Extraction Research and Development, Japan*, **2013, 20, 115–121**
（J-STAGE 开放获取，7 页）

> 「The separation of **Nd(III) and Dy(III)** from Fe(III) and Ni(II) in relatively high
> concentrations of **HNO₃, HCl and H₂SO₄ solutions (0.1 – 7 M)** was investigated using with
> **0.1 M N,N′-dimethyl-N,N′-di-n-octyl-diglycolamide (MODGA)** in
> **80 vol% n-dodecane—20 vol% 2-ethylhexanol**.」

## 二、为什么这是本项目第一个真正的「维度隔离」案例

| 维度 | 本项目既往的跨条件对照 | **本案例** |
|---|---|---|
| 配体 | 变化 | **固定（MODGA = DMDODGA = 本项目 Lᴵ）** |
| 稀释剂 | 变化 | **固定（80% 正十二烷 + 20% 2-乙基己醇）** |
| [L] | 变化 | **固定（0.1 M）** |
| 酸度范围 | 变化 | **固定（0.1–7 M）** |
| **酸根** | 变化 | **变化（HNO₃ / HCl / H₂SO₄）— 唯一放开的一项** |
| 金属 | 变化 | 固定（Nd, Dy）|

**⇒ 这是本项目第一次可以对「酸根」做单维度归因的跨酸对照**（DEC-1112）。

**★ 附加价值**：**Nd 与 Dy 正是本项目 SF(Nd/Dy) 链长序列所用的那一对元素**。

## 三、酸根效应的方向（印刷正文，逐字）

**① 全系统**：
> 「In **all systems**, the extraction percentage (E%) value for **Dy(III) is higher than that
> for Nd(III)**, and the E% values for Nd(III) and Dy(III) **increase with an increase in the
> acid concentration**.」

**② HNO₃ 侧**：
> 「In the studied HNO₃ concentration range, **almost 100% of Dy(III) is extracted**. The E%
> value for Nd(III) increases with increasing HNO₃ concentration and then **attained nearly
> 100% at 0.7 M**.」

**③ 分离可行性**：
> 「The separation of Nd(III) from Dy(III) is **effectively performed** in the forward
> extraction at **~1 M HCl and ~1 M H₂SO₄**.」

## 四、结论（单维度归因成立）

> **在配体、稀释剂、[L]、酸度范围全部固定的条件下，仅改变酸根，
> 就使 Nd/Dy 的可分离性从「HNO₃ 中几乎不可分」变为「HCl / H₂SO₄ 中可有效分离」。**

**⇒ 「萃取能力更高」不等于「分离能力更好」—— 二者可以反向，且该反向由单一维度（酸根）驱动。**

**★ 这为统一结论（DEC-1003/1004：结构/条件 → 选择性不是函数关系、维度间有交互）
提供了第一个「单变量」实例。**

## 五、边界（必须守着）

1. **E%（萃取率）≠ D** ⇒ 不能与本项目的 D 直接比较；
2. 只有 **Nd / Dy** 两个金属；
3. 该文酸为 HCl/HNO₃/H₂SO₄，与本项目的 HNO₃ 同族但稀释剂不同（80% n-DD + 20% 2-EH vs 40-60 辛醇/煤油）。

## 六、被主动放弃的定量提取（DEC-1114）

**尝试**：对 Fig.2A/3A/4A 做矢量提取。**图确实可提取**（443/464/421 drawings，0 位图；
刻度 0/20/40/60/80/100 与 0.1/1/10 均在文本层）。

**两个使提取不可靠的障碍**：
1. **标记被「填充 + 描边」成对绘制** ⇒ 同一数据点产生两个路径 ⇒ 重复计数
   （实心菱形 20 个 + 空心圆 30 个，而 Nd/Dy 各应约 7–8 点）；
2. **形状—图例映射未解**：全部标记为黑色，Nd 与 Dy 靠形状区分，图例配对不可靠。

**⇒ 停止**：该文的印刷陈述已足以支撑结论方向，精确逐点数值非必要
⇒ **不为「更精确」牺牲「可靠」**（DEC-1043 / DEC-1054 原则的第三次应用）。

**已留档可续做**：三图矢量结构、刻度位置、左右双面板几何（A 左 x≈110–240、
B 右 x≈300–430，y 546→648 对应 100%→0%）记录在 `scripts/pe_g107_modga_extract.py`。