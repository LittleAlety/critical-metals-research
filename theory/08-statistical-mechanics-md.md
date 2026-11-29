# T08 · 统计力学、分子动力学与自由能方法

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T08.01 配分函数与系综

NVT 正则系综 $Z=\sum_s e^{-\beta E_s}$，$A=-k_BT\ln Z$，$\beta=1/(k_BT)$。NPT 对应 Gibbs 自由能及等温等压配分函数；不能任意混用 A 和 G。若用摩尔能量则指数除以 RT。可观测量 $\langle X\rangle=\sum_s p_sX_s$。采样不足时平均值不可靠。

## T08.02 经典 MD 与力场

$$m_i\ddot{\mathbf r}_i=-\nabla_iU,\quad U=U_{bond}+U_{angle}+U_{torsion}+U_{nb}.$$

常见非键项 $4\epsilon[(\sigma/r)^{12}-(\sigma/r)^6]+q_iq_j/(4\pi\epsilon_0r)$。多价金属力场可能过度或不足结合；非极化固定电荷模型不一定能描述配体交换。配位键合模型会限制交换反应，必须报告力场适用性。周期库仑相互作用需使用适当长程处理。

## T08.03 RDF、水合数与扩散

$$g_{AB}(r)=\rho_B(r)/\rho_B^{bulk},\quad CN_{AB}(r_c)=4\pi\rho_B\int_0^{r_c}g_{AB}(r)r^2dr.$$

均匀各向同性溶液下成立，r_c 常取第一谷；界面及非均匀体系需适当归一化。三维正常扩散的 Einstein 关系：

$$D_{diff}=\lim_{t\to\infty}\frac{\langle|\mathbf r(t)-\mathbf r(0)|^2\rangle}{6t}.$$

需展开周期坐标、去漂移、检查线性时间窗；水交换寿命要定义连续/间断相关函数，不把短程振动当交换。

## T08.04 PMF、反应坐标与势垒

$$F(q)=-k_BT\ln P(q)+C.$$

概率密度依赖坐标度量与 Jacobian；对于均匀稀溶液的径向对关联，$w(r)=-k_BT\ln g(r)+C$，不能直接用未校正的径向直方图等同。Umbrella 偏置 $U_i(q)=\tfrac12k_i(q-q_i)^2$，需用 WHAM/MBAR 等重建无偏分布。配位数、水置换、距离和构型可能需要多维坐标。PMF 势垒不自动等于反应速率。

## T08.05 FEP 与 TI

Zwanzig 公式，在同一系综且相空间重叠充分时：

$$\Delta F_{A\to B}=-k_BT\ln\langle e^{-\beta(U_B-U_A)}\rangle_A.$$

热力学积分 $\Delta F=\int_0^1\langle\partial U/\partial\lambda\rangle_\lambda d\lambda$（NVT；NPT 对应 G）。实际常分多个 λ 窗口，BAR/MBAR 结合双向/多态数据。核查重叠、有效样本量、积分误差、独立重复；改变净电荷时需要电中性策略或有限尺寸修正，不能直接把单离子绝对溶剂化值当观测。

## T08.06 界面与相行为

对于具有两个平面界面的周期液液体系，在适用压力张量约定下：

$$\gamma=\frac{L_z}{2}\left[P_{zz}-\frac{P_{xx}+P_{yy}}2\right].$$

γ 单位 N/m，压力需时间平均。两相需充分平衡；长程修正、有限尺寸、压力涨落及有机相聚集均需审计。简单单离子模拟无法证明第三相稳定性。

## T08.07 自相关与有效样本量

对均匀时间序列，$g=1+2\sum_{k\ge1}\rho_k$（实际截断需说明），$N_{eff}\approx N/g$。$SE\approx s/\sqrt{N_{eff}}$。不可把每个 MD 帧当独立样本。独立重复及块平均是重要检查；未平衡漂移时这些估计也可能无效。

## Agent 练习

为金属第一水置换拟定反应坐标和二维替代方案，列出 RDF、配位数、水合自由能参照、窗口重叠及重复检查。只设计，不运行未经批准的模拟。

## 阅读依据与边界

R10、R16、R17；TREF08、TREF09；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识11](../knowledge/11-molecular-simulation.md)、[T05](05-coordination-hydration.md)。

[返回理论目录](README.md)
