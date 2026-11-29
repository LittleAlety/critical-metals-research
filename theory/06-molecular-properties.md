# T06 · 分子物性、溶液性质与描述符

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T06.01 pKa、亲脂性与物种分布

对 HA 解离 $\Delta G_a^\circ=RT\ln10\,pK_a$。pKa 必须注明溶剂、温度、离子强度及实验/计算来源。辛醇水分配系数：$P=[HA]_{oct}/[HA]_w$（特定中性物种），$\log P=\log_{10}P$。理想且离子不进入辛醇、酸不聚集时：

$$D_{oct/w}=\frac{P}{1+10^{pH-pK_a}},\quad \log D_{oct/w}=\log P-\log_{10}(1+10^{pH-pK_a}).$$

这与金属萃取 D 完全不同。单质子碱 B 则在对应近似下 $D=P/(1+10^{pK_a(BH^+)-pH})$。对多元配体、离子对、多相聚集需显式物种模型。

## T06.02 水溶解度及溶损

$$S_{mol/L}=\frac{S_{g/L}}{M_{g/mol}},\quad \log S=\log_{10}(S_{mol/L}/1\,\mathrm{mol/L}).$$

一元酸的理想表观溶解度 $S=S_0(1+10^{pH-pK_a})$（同一中性固相控制、无盐析或其他固相）。碱对应 $S=S_0(1+10^{pK_a-pH})$。对液态萃取剂/混合相不能把该固相公式直接用于真实水相溶损。

若已知自由萃取剂在两相总分析浓度比 $D_L$，无损耗且两相体积比 r，则水相残留比例 $1/(1+rD_L)$。需把化学降解、夹带和机械损耗分开测量。

## T06.03 密度、黏度及传质

$$\rho=m/V,\quad \eta=\tau/\dot\gamma,\quad \nu=\eta/\rho.$$

动态黏度 η 单位 Pa·s，运动黏度 ν 单位 m²/s；1 mPa·s=1 cP。非牛顿流体需要剪切速率。Stokes–Einstein 模型 $D_{diff}=k_BT/(6\pi\eta r_h)$ 只适于连续介质、近似球形及稀溶液布朗扩散；r_h 是水动力半径而非晶体半径。D_diff 与萃取分配比 D 的符号相同但量纲不同。

## T06.04 偶极、极化率和介电响应

$$\boldsymbol\mu=\sum_iq_i\mathbf r_i,\quad \mu_i^{ind}=\sum_j\alpha_{ij}E_j,\quad \bar\alpha=\mathrm{Tr}(\boldsymbol\alpha)/3.$$

偶极的点电荷形式为近似；带电体系偶极依赖原点，须统一定义。极化率 SI 与常见 Å³ 极化率体积不同，$\alpha_{vol}=\alpha_{SI}/(4\pi\epsilon_0)$。Clausius–Mossotti 理想化关系：

$$\frac{\epsilon_r-1}{\epsilon_r+2}=\frac{N\alpha_{SI}}{3\epsilon_0}.$$

N 为数密度；永久偶极、关联和离子导电令静态介电响应复杂。不能用单分子偶极直接推断混合萃取相 ε。若无磁且透明频段，$n^2\approx\epsilon_r(\omega)$，非静态值。

## T06.05 混合物与非理想性

理想混合体积近似 $V=\sum_i n_i V_i^*$，因此 $\rho=(\sum n_iM_i)/V$。实际偏离用过量摩尔体积 $V^E=V_m-\sum_i x_i V_i^*$。过量 Gibbs 能满足 $RT\ln\gamma_i=\partial(nG^E)/\partial n_i$（固定 T,P,其他 n）。对于真实混合剂必须记录组成尺度、温度和含水量。

## T06.06 结构相似性

二值指纹 Tanimoto $T=c/(a+b-c)$，a、b 为置位数，c 为公共置位数。必须固定指纹半径、长度、手性及标准化，T 不是物理相互作用强度。供体原子计数不等于可接近供体数；配体质子化状态、混合商品及同分异构体独立登记。

## Agent 练习

选择 10 个结构明确的萃取剂，逐个查实验 pKa、logP、logS、黏度或密度。记录条件和来源，区分实测/估算/缺失；不能用 RDKit logP 冒充实验值。对不同性质做单位和量纲测试。

## 阅读依据与边界

R12、R15；数据 D05、D07–D13；TREF06；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[性质地图](../knowledge/09-properties.md)、[数据资源](../datasets/DATASETS.md)。

[返回理论目录](README.md)
