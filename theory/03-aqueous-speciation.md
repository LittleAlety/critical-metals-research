# T03 · 多元酸、金属络合与水相物种分布

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T03.01 pH 与水自解离

$pH=-\log_{10}a_{H^+}$；水活度近似1时 $K_w=a_{H^+}a_{OH^-}$。高盐及高酸时检查水活度、温度及 pH 标度；中性 pH 不总是7。

## T03.02 多元酸分布

$H_nL$ 逐级解离常数 $K_1,...,K_n$；理想或固定离子强度浓度型常数下 $h=[H^+]/c^\circ$，$P_j=\prod_{i=1}^jK_i$、$P_0=1$：

$$f_j=\frac{P_j h^{n-j}}{\sum_{k=0}^nP_kh^{n-k}}.$$

j 为失去质子数，$\sum f_j=1$。二元酸完全去质子化比例 $K_1K_2/(h^2+K_1h+K_1K_2)$。这是未络合配体池的分布，不是含金属配合物的总池。

## T03.03 逐级、累积络合常数与平均配位数

$$K_j=\frac{a_{ML_j}}{a_{ML_{j-1}}a_L},\quad \beta_j=\prod_{i=1}^jK_i.$$

固定离子强度浓度常数（浓度统一除以标准浓度）下，结合多项式 $P_M=1+\sum_j\beta_j l^j$：

$$f_M=1/P_M,\quad f_{ML_j}=\beta_jl^j/P_M,\quad \bar n=\partial\ln P_M/\partial\ln l=\sum_jjf_{ML_j}.$$

l 是自由配体无量纲浓度，不能用总浓度代替。平均结合数非整数不说明存在分数个配体。

## T03.04 水解、阴离子及条件常数

$M^{z+}+qH_2O\rightleftharpoons M(OH)_q^{(z-q)+}+qH^+$，水活度近似1时 $a_{M(OH)_q}/a_M=K_q^h/a_H^q$。单核、固定活度系数的浓度型副反应系数：

$$B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j+\cdots,\quad f_{M,free}=1/B_M.$$

混合配位及聚核需要显式加入。若只考虑目标 ML，定义未形成 ML 的金属、配体分析池，$K'_{ML}=K_{ML}f_{M,free}f_{L,free}$（浓度常数定义一致）。该式不是任意多物种体系的通式。

## T03.05 竞争络合与求根

A、B 与 L 形成1:1络合，浓度型 K 单位 L/mol。$[A]=A_T/(1+K_A[L])$、$[B]=B_T/(1+K_B[L])$：

$$L_T=[L]+\frac{A_TK_A[L]}{1+K_A[L]}+\frac{B_TK_B[L]}{1+K_B[L]}.$$

在 [0,L_T] 二分求根，验证金属、配体质量闭合。更复杂体系联立元素守恒 $T_E=\sum_i n_{E,i}c_i$ 与电中性 $\sum_i z_ic_i=0$。固定 pH 时明确外部缓冲及质子库，不施加相冲突约束。

## T03.06 活度修正

质量摩尔浓度尺度（mol/kg）$I=\frac12\sum_i m_i z_i^2$，Debye–Hückel 极限定律 $\log_{10}\gamma_i=-Az_i^2\sqrt I$，Davies 近似：

$$\log_{10}\gamma_i=-Az_i^2\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).$$

25°C 水中 A≈0.509（I以 mol/kg 的数值代入）。极限定律只适合很稀溶液，Davies 用于较低至中等离子强度粗估；高盐用有可靠参数的 SIT/Pitzer。不同标准态的常数不能混合，缺参数不设为零。

## T03.07 沉淀与饱和指数

$M(OH)_z(s)\rightleftharpoons M^{z+}+zOH^-$，$K_{sp}=a_Ma_{OH}^z$，$SI=\log_{10}(IAP/K_{sp})$。SI>0 为过饱和，不保证即时沉淀；SI<0 相对该固相未饱和。水相浓度下降不能直接证明金属被萃取。

## Agent 练习

用合成一元酸 pKa=5 测试 pH4、5、6 下有效配体比例；构建竞争求根及非负/守恒测试。PHREEQC 需核实实际数据库中的常数与适用范围。

## 阅读依据与边界

TREF03、TREF04；原有数据 D05、D06；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识04](../knowledge/04-speciation.md)、[T04](04-extraction-mechanisms.md)。

[返回理论目录](README.md)
