# T02 · 化学势、平衡常数与萃取自由能

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T02.01 化学势与反应自由能

$$\mu_i=\mu_i^\circ+RT\ln a_i,\quad \Delta_rG=\sum_i\nu_i\mu_i=\Delta_rG^\circ+RT\ln Q,\quad Q=\prod_i a_i^{\nu_i}.$$

产物计量数正，反应物负。活度无量纲，浓度尺度 $a_i=\gamma_i c_i/c^\circ$。平衡时 Q=K：

$$\Delta_rG^\circ=-RT\ln K=-RT\ln10\log_{10}K.$$

R=8.314462618 J mol⁻¹ K⁻¹；298.15 K 时 RT ln10≈5.708 kJ/mol。反向反应的 ΔG° 变号、K 取倒数。

## T02.02 相转移

同一中性物种 X：$X_a\rightleftharpoons X_o$，$K_{tr}=a_{X,o}/a_{X,a}$，$\Delta G_{tr}^\circ=\mu_{X,o}^\circ-\mu_{X,a}^\circ$。相同浓度标准态时 $K_{tr}=(\gamma_o/\gamma_a)D_X$，这里 D_X 是特定物种浓度比而非总分析金属 D。带电物种相转移涉及电化学势 $\tilde\mu_i=\mu_i+z_iF\phi$ 及单离子参考约定，优先使用电中性循环。

## T02.03 金属交换循环

同价态、同计量简化反应：$AL_n(o)+B(a)\rightleftharpoons BL_n(o)+A(a)$。

$$\Delta G_{ex}^\circ=G^\circ(BL_n,o)+G^\circ(A,a)-G^\circ(AL_n,o)-G^\circ(B,a).$$

若配体、质子、阴离子计量相同且主物种与活度近似成立，$K_{ex}=K_B/K_A\approx D_B/D_A$，故

$$\Delta G_{ex}^\circ\approx RT\ln\alpha_{A/B}.$$

符号：A 优先，交换成 B 不利，ΔG 为正。不同计量不能直接抵消，必须补齐配体、水、质子及阴离子。不是一般总分析 D 的恒等式。

## T02.04 热力学循环

$$\Delta G_{rxn,sol}^\circ=\Delta G_{rxn,gas}^\circ+\sum_i\nu_i\Delta G_{solv,i}^\circ+\Delta G_{std}^\circ.$$

仅当溶剂化自由能定义未包含标准态转换时加最后一项。各物种必须对应实际所在相。去质子化、二聚解离、水置换、配位和相转移必须定义平衡反应；闭合循环不能重复计能。裸结合能缺失溶液化学与熵，不等于萃取自由能。

## T02.05 温度效应

$$\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ,\quad \frac{d\ln K}{dT}=\frac{\Delta H^\circ}{RT^2}.$$

ΔH 恒定时 $\ln(K_2/K_1)=-\Delta H^\circ/R(1/T_2-1/T_1)$。条件 D 拟合通常只能得到表观焓。若 ΔCp 近似常量：$\Delta H(T)=\Delta H(T_0)+\Delta C_p(T-T_0)$，$\Delta S(T)=\Delta S(T_0)+\Delta C_p\ln(T/T_0)$。

## T02.06 能量尺度

298.15 K 时 α=2、10、100 对应约1.72、5.71、11.42 kJ/mol 的交换自由能（限T02.03条件）。误差5 kJ/mol 已可产生约7.5倍的 α 乘性差异，不能把计算小数位当真实精度。

## Agent 练习

为同价态金属对写出两条萃取反应和净交换反应，审计相、原子、电荷、标准态、符号及自由能误差传播；列出导致 α 换算失效的条件。

## 阅读依据与边界

R01、R02、R04、R05；TREF03；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识03](../knowledge/03-thermodynamics.md)、[T07](07-quantum-chemistry.md)。

[返回理论目录](README.md)
