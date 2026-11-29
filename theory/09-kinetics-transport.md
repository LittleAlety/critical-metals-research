# T09 · 动力学、界面传质与速率

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T09.01 反应速率与平衡的区别

一阶可逆模型 $A\rightleftharpoons B$，$d[B]/dt=k_f[A]-k_b[B]$；若总量固定且同相同计量，$K_c=k_f/k_b$，松弛时间 $\tau=(k_f+k_b)^{-1}$。该关系不可随意推广到复杂多相反应；平衡选择性大并不代表速率快。

## T09.02 Arrhenius 与 Eyring 方程

$$k=A\exp(-E_a/RT),\quad \ln(k_2/k_1)=-\frac{E_a}{R}(1/T_2-1/T_1).$$

恒定 A、Ea 时成立；Ea 为表观活化能也可能含传质。过渡态理论对一阶反应：

$$k=\kappa\frac{k_BT}{h}\exp(-\Delta G^\ddagger/RT).$$

κ 为透射系数，二阶速率需要标准浓度因子。298 K 下活化自由能相差 5.71 kJ/mol，在相同前因子时速率差十倍。不要用反应 ΔG 代替活化 ΔG。

## T09.03 扩散与传质

Fick 定律 $\mathbf J=-D_{diff}\nabla c$，J 为 mol m⁻² s⁻¹；恒定扩散系数且无对流/反应时 $\partial c/\partial t=D_{diff}\nabla^2c$。特征扩散时间尺度 $t_D\sim L^2/D_{diff}$；仅是尺度估计。

双膜模型假定界面瞬时局部平衡 $C_{o,i}=D_M C_{a,i}$、线性浓度驱动力、固定 D：

$$J=k_a(C_{a,b}-C_{a,i})=k_o(C_{o,i}-C_{o,b})=K_a(C_{a,b}-C_{o,b}/D_M),$$

$$1/K_a=1/k_a+1/(D_M k_o).$$

系数 m/s；若有界面反应，需额外动力学项。此处 D_M 是线性界面平衡系数，不应直接使用任意浓度条件的分析 D。

## T09.04 批次两相的接近平衡

固定相体积及界面面积 A，$V_a\dot C_a=-AJ$，$V_o\dot C_o=AJ$，得

$$C_a(t)-C_{a,eq}=(C_a(0)-C_{a,eq})e^{-t/\tau},\quad \tau^{-1}=AK_a(1/V_a+1/(D_MV_o)).$$

若最初有机相为空且模型适用，$e(t)=e_{eq}(1-e^{-t/\tau})$。t=3τ 时约达到平衡转移量的95%，不是所有实验的固定平衡时间。搅拌改变面积及传质系数；用时间曲线、转速、相比例变化辨别限制步骤。

## T09.05 无量纲分析

$$Re=\rho UL/\eta,\quad Sc=\eta/(\rho D_{diff}),\quad Sh=kL/D_{diff},\quad Da=k_{rxn}L^2/D_{diff}.$$

Da 此处仅为一阶反应与扩散的时间尺度比；实际几何及反应级数需重新定义。关联式 Sh(Re,Sc) 依赖装置及流态，不能任意套入。

## Agent 练习

拟合一个人工 e(t) 数据集验证 e_eq 和 τ 可否同时识别，检查短时间数据的参数相关性。查真实 Co/Ni 时间曲线，区分热力学选择性与动力学分离，记录测量条件。

## 阅读依据与边界

R02、R10；TREF01、TREF06；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识12](../knowledge/12-experimental-methods.md)、[T08](08-statistical-mechanics-md.md)。

[返回理论目录](README.md)
