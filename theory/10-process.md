# T10 · 逆流萃取、反萃与相稳定性

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T10.01 逆流理想级的 Kremser 关系

设水相载体流量 F、有机载体流量 S（同一摩尔/质量或体积基准），稀溶质线性平衡 $y=Kx$，x、y 为与流量基准一致的溶质浓度或比值。萃取因子 $\mathcal E=KS/F$。N 个理想平衡级、入口有机相无溶质、流量及 K 恒定：

$$\frac{x_{out}}{x_{in}}=\frac{1}{1+\mathcal E+\cdots+\mathcal E^N}=\frac{\mathcal E-1}{\mathcal E^{N+1}-1}.$$

$\mathcal E=1$ 时极限 $1/(N+1)$。与错流公式不同；高负载、酸耗、非线性等温线、相体积变化需逐级数值求解。

导出方式：第 j 级守恒 $F x_{j-1}+S y_{j+1}=F x_j+S y_j$，$y_j=K x_j$，边界 $x_0=x_{in}, y_{N+1}=0$；相邻浓度差构成几何序列。

## T10.02 反萃、总回收与物料耗用

初始金属在有机相，反萃条件下 $D_{strip}=C_o/C_a$，$r=V_o/V_a$，则水相反萃分数 $e_{strip}=1/(1+D_{strip}r)$。独立后续步骤、无再循环时 $R_{total}=e_{extract}e_{scrub,retained}e_{strip}e_{recovery}$。

单位金属萃取剂净耗 $m_{loss}/m_{product}$；理论酸耗与质子计量相关 $n_{H^+}=\nu_H n_M$（按反应方向区分产酸、耗酸），实际还含中和及副反应。高 D 但 D_strip 也大可能导致流程失败。

## T10.03 有机相负载与等温线

实验负载量 $q=n_{M,o}/V_o$（mol/L）或 $n_M/n_L$（无量纲），不得混用。Langmuir 型经验式 $q=q_{max}Kc/(1+Kc)$ 只在定义的位点和条件下适用，液液萃取不天然等价于固体表面吸附。多金属经验竞争型 $q_i=q_{max}K_i c_i/(1+\sum_jK_jc_j)$ 需要相同位点、相同占用数等假设。使用真实等温线做级数计算优于套用未经验证模型。

## T10.04 混合自由能和分相

$$G_{mix}=RT\sum_i n_i\ln x_i+nG^E.$$ 

二元体系摩尔混合自由能 $g(x)$，局部稳定要求 $g''(x)>0$；$g''=0$ 为旋节线（spinodal）边界，$g''<0$ 时对小涨落不稳定。两相共存需共同切线（两组分化学势同时相等）。正则溶液示例 $g/RT=x\ln x+(1-x)\ln(1-x)+\chi x(1-x)$，二阶导数 $1/x+1/(1-x)-2\chi$。这是教学模型，不是 DGA 第三相预测器；真实水/酸/金属/萃取剂/稀释剂是多元体系。

## T10.05 指标与环境核算

质量强度 $PMI=m_{inputs}/m_{product}$，E-factor $=m_{waste}/m_{product}$；仅当边界一致、所有输入计入且除产品外全为废物时 PMI=E-factor+1。水、再循环溶剂和副产品的核算边界必须明确。单位产品能耗 $\sum_j W_j/m_{product}$；成本 $\sum c_im_i/m_{product}$ 仅为可变物料成本，不含设备/折旧/人工。

## Agent 练习

比较给定相同 D 的错流与逆流级数，验证 E=1 极限；比较两个假想萃取剂的全流程回收。选择性、纯度、回收、第三相、循环损耗和经济性分列，不能用单一指标宣称工业优越性。

## 阅读依据与边界

R03、R17；TREF01、TREF02、TREF10；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识16](../knowledge/16-process-sustainability.md)、[T01](01-material-balance.md)。

[返回理论目录](README.md)
