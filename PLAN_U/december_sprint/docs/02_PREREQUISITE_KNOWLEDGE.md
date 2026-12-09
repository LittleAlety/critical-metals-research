# 02 — 前置知识手册（全员必读）

## A. D、SF和自由能
\[
D_m=C_{m,org}/C_{m,aq},\quad SF_{j/i}=D_j/D_i
\]
\[
\log_{10}SF=\log_{10}D_j-\log_{10}D_i,\quad
\Delta\Delta G=-RT\ln SF
\]
环境交互：
\[
I=\log_{10}(SF_{c2}/SF_{c1}),\quad
\Delta\Delta G_{int}=-RT\ln(10)I
\]
298.15K时 \(RT\ln10\approx5.71\) kJ/mol。必须注明温度、标准态和符号约定。共享同一D的多个SF统计相关。

## B. 活度和条件常数
活度无量纲，例 \(a_i=\gamma_i c_i/c^\circ\)。浓度不能无条件替代活度。高酸/高盐体系尤其要审查活度系数。条件常数只能在定义条件范围内迁移。

## C. 配分和/有效状态
\[
w_{m,s}=K_{m,s}\prod_ka_k^{\nu_{s,k}},\quad Q_m=\sum_sw_{m,s}
\]
简化 \(D_m=\sum_nK_{m,n}a_L^n\) 意味着其他储库活度固定或被吸收到条件常数中。有效状态不自动等于已识别真实物种。

## D. 两相金属物料衡算
令 \(\theta=V_{org}/V_{aq}\)：
\[
f_m=\theta D_m/(1+\theta D_m)
\]
\[
C_{aq}=M_T/(1+\theta D),\quad C_{org}=DC_{aq}
\]
若总配体 \(L_T\) 以有机相为基准：
\[
L_T=l+L_{acid}+L_{other}+\theta^{-1}\sum_mM_{m,T}f_m\bar n_m
\]
若按水相基准定义，公式不同。所有代码必须显式记录基准。

## E. 平均配体占用与单调性
\[
\bar n=\partial\ln D/\partial\ln a_L,\quad
d\bar n/d\ln a_L=Var(n)\geq0
\]
\[
df/d\ln a_L=f(1-f)\bar n
\]
\[
d(f\bar n)/d\ln a_L=fVar(n)+f(1-f)\bar n^2\geq0
\]
在固定储库活度、正权重状态模型及非递减酸库存等假设下，质量衡算右侧随自由配体严格递增，可有唯一正根。活度系数随组成变化、聚集、多核耦合、相分离或其他变量联动时须重新推导。

## F. UT06下界前提
必须列出体积基准、θ、金属进料、nmin/nmax、酸/其他配体库存、活度系数假设和测量不确定性。前提不成立时不得用下界裁决。

## G. UT07响应矩阵
\[
J_{ij}=\partial\ln D_i/\partial M_{j,T}
=-\bar n_i f_j\bar n_j/(\theta\chi)
\]
单一共享配体通道下rank(J)≤1。多共享变量时秩上界由有效变量数约束。要求局部扰动、控制/测量酸度和离子强度。秩不等于物种数；必须考虑矩阵噪声和条件数。

## H. LOD、LOQ与差减法
\[
D=(C_0-C_{aq})/(\theta C_{aq})
\]
\[
\partial\ln D/\partial\ln C_{aq}=-1/(1-f)
\]
高萃取率会放大Caq误差。LOD是检测限，LOQ是定量限，二者不同。“ppm scale”不是正式LOD/LOQ。低于LOQ不等于零；若有明确删失规则才用删失似然。核查基体匹配、稀释倍数、空白、回收率、标准加入和校准范围。

## I. 图像数字化
保存原图、页码、轴像素范围、刻度映射、软件版本；关键曲线至少双人独立提取；保留每次读数；图线宽/误差棒/分辨率进入不确定性。图读值标digitized，不得写成原始仪器读数。

## J. 统计与数据泄漏
同一论文多个条件不是独立来源；同一Dy数据派生的多个SF共享误差。Bootstrap按来源/实验聚类。标准化、特征筛选、调参必须在训练折内部。外部留出以完整来源/配体族/条件区间为单位。

## K. 参数可辨识性
优化器收敛不代表参数可辨识。检查Jacobian SVD、参数相关、profile likelihood、边界解。不可辨识时报告可辨识组合，不强行解释单参数。状态系数趋零不证明物种不存在。

## L. 建议前置文献
- Gergoric et al. 2017, DOI 10.1007/s40831-017-0122-8。
- Nobley et al. 2025, DOI 10.1039/D5RA06672G。
- Nobley & Jensen 2025, DOI 10.1039/D5RA06417A。
- Eurachem 2025 method validation guide。
- 项目既有INTEGRATED_THEORY、THEORY_AND_TESTS、PPM_SCALE_VERDICT及DEC-1164/1165/1166，均须独立复核。
