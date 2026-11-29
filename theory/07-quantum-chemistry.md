# T07 · 量子化学、标准态与构象系综

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T07.01 基本方程

Born–Oppenheimer 近似下 $\hat H_e\Psi=E_e\Psi$；Kohn–Sham 方程（原子单位）

$$[-\tfrac12\nabla^2+v_{ext}+v_H+v_{xc}]\phi_i=\varepsilon_i\phi_i,\quad \rho(\mathbf r)=\sum_i f_i|\phi_i|^2.$$

DFT 的总能量不是轨道能简单相加。金属体系须检查电子态、相对论处理、ECP/基组配对、积分网格、SCF 收敛和稳定性；不同 ECP 芯大小的裸总能不能直接比较。金属离子/配体的电荷与多重度必须由化学计量和电子计数确定。

## T07.02 反应能与热校正

$$\Delta E=\sum_i\nu_iE_i,\quad G=E_{elec}+E_{ZPE}+\Delta H_{thermal}-TS.$$

以软件输出定义为准，避免 ZPE 被加两次。$E_{ZPE}=\frac12\sum_jh\nu_j$（每分子，乘 N_A 转每摩尔）；频率 $\nu_j$ 为 Hz，若使用波数则 $h c\tilde\nu_j$。非线性 N 原子分子理想有 3N−6 个振动模式。频率确认局部极小值，柔性低频模须比较 RRHO 与 quasi-RRHO 处理。

## T07.03 振动统计力学

$u=h\nu/(k_BT)$，谐振子每摩尔振动熵：

$$S_{vib}=R\sum_j[u_j/(e^{u_j}-1)-\ln(1-e^{-u_j})].$$

低频极限会出现过大熵；自由转子/受阻转子近似需记录阈值、软件版本。溶液的平移熵与理想气体 RRHO 不完全等价。

## T07.04 标准态转换

理想气体 $c=p/(RT)$，从 1 atm 到 1 mol/L，每个溶质：

$$G^\circ_{1M}-G^\circ_{1atm}=RT\ln(c^\circ RT/p^\circ).$$

298.15 K、1 atm 时约 +7.93 kJ/mol；反应修正乘 $\Delta\nu=\sum_i\nu_i$，如 A+B→AB 为 −7.93 kJ/mol。若溶剂化模型已经包含转换，则禁止重复加。水为溶剂时使用对应化学势，而非机械加 55.5 M 修正。

## T07.05 构象系综与统计权重

$$G_{ens}=G_{min}-RT\ln\sum_i g_i e^{-(G_i-G_{min})/(RT)},\quad p_i=\frac{g_i e^{-(G_i-G_{min})/(RT)}}{\sum_jg_j e^{-(G_j-G_{min})/(RT)}}.$$

$g_i$ 是未重复计数的简并度。系综仅能合并相同组成、电荷、参考态且热力学可比较的状态。不同配体数或水合数须经反应循环或固定化学势的半巨正则权重比较。两等能独立构型的自由能比单构型低 $RT\ln2\approx1.72$ kJ/mol（298K）。性质系综平均 $\langle X\rangle=\sum p_iX_i$；不能把 logD 直接当线性可加属性。

## T07.06 BSSE 与方法审计

Counterpoise 形式 $E_{int}^{CP}=E_{AB}^{AB}-E_A^{AB}-E_B^{AB}$，上标指使用整个复合物基组（ghost），片段保持复合物几何。对金属、不同碎片电荷和自旋须核查可比性。CP 不是所有方法必需，也不是完整基组误差的替代。

差分模型误差应按配对反应评估：$\delta_i=\Delta G_i^{high}-\Delta G_i^{low}$，报告平均偏差、分布及方法敏感性。不同方法差值不自动等于概率标准差，尤其不能从同一差值构造自证的稳定性阈值。

## T07.07 相对论和电子态

区分标量相对论与自旋轨道耦合；4f-in-core ECP 不能用于直接解释被冻结的 4f 电子性质。开放壳层比较可行多重度及几何；$\langle S^2\rangle$ 只是诊断之一，不能自动选择物理基态。xTB 适合候选生成，必须用代表性 DFT/实验校验对金属、配位数和水合结构的可靠性。

## Agent 练习

先做纸面反应审计：原子数、电荷、标准态、显式水、阴离子、多重度、构象简并；核验 1 atm→1 M 的方向。设计小型 pilot 的输入矩阵、失败统计和方法对照。没有用户批准，不运行 DFT/MD 生产任务。

## 阅读依据与边界

R04、R05、R13；TREF07；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识10](../knowledge/10-quantum-chemistry.md)、[T02](02-thermodynamic-foundations.md)。

[返回理论目录](README.md)
