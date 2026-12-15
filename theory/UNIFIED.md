# 条件依赖竞争配位选择性理论（CDCCS）

Conditional-Dependent Competitive Coordination Selectivity — M1 v0.1, 2026-12-15

**状态：FORMALIZED_DRAFT / NOVELTY_PENDING / EMPIRICAL_VALIDATION_PENDING。** 本文为可证伪候选理论，不是已经证实的普适萃取理论。研究范围为公开文献、理论和计算，不实施湿实验、合成、采购或委托实验。承接 PLAN U 的 T03–T05、T09、CPFE、U391、U395–U401；保留既有反证和数据门禁。

## 0. 目标、创新判据与裁决

有限时间内的交付对象：一个核心命题、一套明确参考态的分解式、一种可计算的带不确定度方向相图、12条预先给出失败条件的命题、独立验证协议。创新不是 -RT ln alpha 恒等式、热力学循环或 logD 回归本身，而是**把可辨识性、符号裕量、条件变化的方向边界、限定域以及事先冻结的失效预言放入同一预测框架**。是否达到可发表创新仍须 M1 深审和 M3 检验。

### 0.1 初步创新性审计（2026-12-15）
实际检索式：
- rare earth solvent extraction thermodynamic cycle aqueous speciation dehydration complexation organic transfer free energy selectivity 2024 2025 2026
- lanthanide separation solvent extraction selectivity reversal acidity phase diagram diglycolamide ether amide thermodynamic mechanism
- lanthanide extraction free energy decomposition dehydration ligand binding phase transfer thermodynamic cycle selectivity
- lanthanide solvent extraction "free energy" "thermodynamic cycle" ligand dehydration transfer selectivity diglycolamide
- lanthanide extraction selectivity reversal acidity diglycolamide ether amide selectivity inversion metal pairs
- lanthanide diglycolamide extraction selectivity free energy decomposition outer sphere hydration preorganization 2025 2026
- solvent extraction metal selectivity thermodynamic cycle aqueous speciation organic phase transfer free energy decomposition conditional distribution ratio

命中近邻（以公开摘要/可访问 HTML 为证据；未声称逐篇全文系统综述）：

| 来源 | 已有内容 | 对本理论的约束 |
|---|---|---|
| Complexation thermodynamics of diglycolamide with f-elements, 2016, PMID 27001244 https://pubmed.ncbi.nlm.nih.gov/27001244/ | Born–Haber 循环、COSMO、实验选择性与计算自由能比较 | 不能主张自由能循环首次提出 |
| Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223 https://pmc.ncbi.nlm.nih.gov/articles/PMC6026780/ | 内层配位与外层水合/反离子共同影响选择性 | 内外层贡献并非新概念 |
| Examining the potential of type V DESs for the solvent extraction of metal ions, 2025, DOI 10.1039/D5GC00489F https://pubs.rsc.org/en/content/articlehtml/2025/gc/d5gc00489f | 转移能与分离因子、络合/限域/溶剂重组自由能分解 | 三项分解的广义构想已有紧邻先例 |
| Molecular insights into aggregate speciation of diglycolamides, 2025, DOI 10.1039/D5RA03801D https://pubs.rsc.org/en/content/articlehtml/2025/ra/d5ra03801d | 酸水组成与聚集稳定性计算 | 聚集必须进入转移系综或显式边界 |
| A kinetic interpretation of the effect of extractant and acid on neodymium(III) extraction by a diglycolamide, 2025, PMCID PMC12624388 https://pmc.ncbi.nlm.nih.gov/articles/PMC12624388/ | 活度、非线性酸度响应、界面两步动力学 | 不声称首次将热力学与动力学并列 |
| Nobley & Jensen 2025, DOI 10.1080/07366299.2025.2511130 | 介质与相修饰剂改变效率、选择性、物种和相稳定性 | 介质不能仅作公共常数 |
| Harnessing Outer-Sphere Hydrogen Bonding Interactions for Enhancing Ln(III) Selectivity with Alcohol Phase Modifiers, 2026, DOI 10.1021/acs.inorgchem.5c05689 | TODGA/醇修饰剂，硝酸与盐酸体系，外层氢键调节 | 直接相关近期竞争理论；需全文与SI比对，未读PDF |
| Experimental and theoretical simulations investigations of La3+/Ce3+ extraction and separation with D2EHPA, 2026, https://www.sciencedirect.com/science/article/pii/S1093326326002445 | 实验、MD、DFT、Born–Haber 萃取自由能及pH响应 | 近期已有自由能循环与条件选择性联合工作；DOI待双渠道核验 |
| Extraction properties of diglycolamide for rare earth: Contribution of N-substituents, DOI 10.1016/j.jre.2024.04.011 | 羰基扭转构象与萃取性质的关联 | 预组织代价本身不是新概念 |

判定：NOVELTY_PENDING，明确既有相似工作，不以“检索未命中”证明空白。M1 终验收要求基于 P01 规范逐篇核验 DOI/全文/模型方程/适用域/可证伪预测，区分已有与新增；若近期论文已有同等边界预测/校准框架，则降级为方法整合或修订贡献，不宣称首创。检索未使用新盲测数值。

## 1. UN-01 核心命题与符号

固定 A/B 次序（首选 Nd/Dy；拓展 La/Lu、Nd/Sm、Eu/Gd，均须固定氧化态）以及条件向量 X：

X = (T,p,水相酸及阴离子化学势/活度,自由配体活度,水活度,有机组成,初始金属总量,配体总量,相比,竞争物种,平衡状态)。

名义配方 X0 与真实平衡状态 X 分开保存，X=S(X0;theta) 由守恒和化学平衡求解，不得以初始浓度替代平衡自由活度。D_i=C_i,o(total)/C_i,a(total)>0，浓度采用相同 mol/L 尺度。定义 alpha_AB=D_A/D_B，S_AB=ln(alpha_AB)，g_AB=-RT S_AB，单位 kJ/mol（R=0.008314462618 kJ mol^-1 K^-1）。g_AB<0 表示 A 优先，g_AB>0 表示 B 优先；g_AB=0 为等分配边界，非等回收率的任意定义。这里的 g 为表观条件选择性自由能，不是任意反应标准 Gibbs 能或瞬时反应亲和力。

**核心可检验假设 H-CDCCS：在指定双相平衡域内，用独立校准的水相物种、置换与有机环境贡献及其联合误差，能在未见目标 D 条件下预测 g_AB 的符号与可认证反转区间；超出可识别域则事先给出不确定/拒答，而非用目标数据倒算残差。**

UN-01 的符号关系是 IDENTITY；H-CDCCS 的预测能力是 HYPOTHESIS。二者不得混同。

## 2. UN-02 三项分解：规定路径，不声称天然唯一

对金属 i，指定参考水相物种 R_i（例如明确定义的水合 Ln3+），固定浓度标准 c°=1 M、活度规范、温度、配体/阴离子/水等储库和电化学参考。令 f_i=c(R_i,a)/C_i,a(total)>0。定义实际有机相条件权重 Q_i=C_i,o(total)/c(R_i,a)>0。选定可复现的**虚拟中间参考系综** I_i，在统一浓度标准下令 B_i 为其相对于 R_i 的无量纲正权重。I_i 不是额外实际相，不计入水相总量；每个模型必须列明组成、计量数、参考介质、束缚/释放的水、配体、反离子与质子、标准态及自由能校准方式。B_i 可由明确的水置换中性循环或受约束系综自由能计算；没有可执行 I_i 时记录 BLOCKED，不暗示已知 B_i。

D_i=f_i Q_i=f_i B_i (Q_i/B_i)。

$$
g_i^{spec}=-RT\ln f_i,\quad
g_i^{sub}=-RT\ln B_i,\quad
g_i^{tr}=-RT\ln(Q_i/B_i).
$$

$$
\boxed{\Delta\Delta G_{A/B}^{extr}(X)=g_{AB}= \Delta_{AB}g^{spec}(X)+\Delta_{AB}g^{sub}(X)+\Delta_{AB}g^{tr}(X)}
$$

其中 Delta_AB g = g_A-g_B。注意 T05.03 原示例用 B−A；本文件统一 A−B，转换后再引用。所有项允许随 X 变化，冻结条件才可近似常数。spec = -RT ln(f_A/f_B)；sub = -RT ln(B_A/B_B)；tr = -RT ln[(Q_A/B_A)/(Q_B/B_B)]。三项代数闭合不等于实验支持。仅在固定参考路径和参数化下分项定义确定；B_i -> B_i exp(t_i) 会使 sub 减 RT t_i、tr 加 RT t_i，总量不变。因此仅 D 与 f 不足以分离 sub/tr。独立测量或有依据的计算用于识别，绝不能将 tr 从待预测 D 回算后再声称预测成功。单离子转移规范存在时使用电中性循环或显式电化学势；同电荷差也须保持一致规范。

### 2.1 物种项与 CPFE

根据 T03 水相物种平衡求 f_i，包含水解、阴离子络合、质子化、混合配位、必要时聚核/电中性。CPFE 的有限负载求解用于求平衡自由配体、总量和 D 的条件响应，**并不自动给出真实 f_i**；须接入独立水相常数和有效活度模型，禁止重复计算 f_i。U045 历史 10/10 是软件测试，U051.1 后续修复 Jacobian，U391 证明特定正系数模型唯一性与尺度退化；都不是水相参数的实验验收。高酸/高盐不可外推 Davies。

### 2.2 置换项与预组织

示例电荷守恒反应（中性 L）：

[M(H2O)_n]^{3+}_a + mL_ref + 3X^-_a ⇌ [MX3 L_m(H2O)_{n-k}]_I + k H2O_a.

水与配体储库、I 介质及物种必须逐体系明确；不能假定 X^- 在内层或 k、m 恒定。G_sub = G_I + k mu_W - G_R - m mu_L - 3 mu_X（依明确化学势规范），对参考浓度权重换算到 B_i 时须计入相应活度/标准态。若有多个 I_i 状态，B_i 为其非重复、带简并的正权重和，禁止取最低电子能代表全部 Gibbs 能。

T05.06：快速平衡且 ready 子系综定义与后续受限结合自由能相同，G_prep=-RT ln p_ready。298.15 K、p=0.01，代价约 11.416 kJ/mol（教学数值）；A/B 差取实际两者 p_ready 比值；多个配体独立时才可简单相加。若结合自由能已对全部构象充分积分，不能再加 G_prep。醚氧影响供体碱性、有效齿数、构象和溶剂化只是待检验机制；不直接等同于某个 f_i 或单一能量项。配体的水相质子化影响 f_i 仅当相关水相物种确实参与；有机自由配体活度则进入置换/转移条件。

### 2.3 转移项与外层系综

可用 G_tr=-RT ln(Q_i/B_i) 表示 I 到实际有机总金属系综的条件自由能；包含反离子、溶剂化、酸水伴随、聚集和标准态变换中尚未计入前项的部分。若采用 U401 外层系综，Q_i=sum_s w_i,s^inner Z_i,s^outer，Z_i,s^outer=sum_{h,n} k_i,s,h,n a_W^h a_H^n（仅在物种/计量和活动规范成立时）。水浓度不是 a_W。若 tr 无独立估计或保守有限界，方向结论为 UNKNOWN，而非设零。不得在三项中重复计入脱水、预组织、酸水配位或活度修正。

## 3. UN-03 方向裕量、反转边界与醚方向规则

### 3.1 方向裕量定理（条件数学推论）

各独立校准贡献区间 I_spec, I_sub, I_tr 可为联合样本/联合置信集合。保守矩形和 I_g=[sum lower,sum upper]；误差相关时保留联合集合，矩形和仅为保守外包络。给定预注册实际分离阈值 epsilon_g>=0：

- upper(I_g)<-epsilon_g：认证 A 优先；
- lower(I_g)>epsilon_g：认证 B 优先；
- 其余：AMBIGUOUS；若某项无有限界，NOT_IDENTIFIABLE/BLOCKED。

默认 M3 实际意义阈值 epsilon_g=RT ln(1.1)（分离因子离1至少10%，不是实验精度或95% CI），并报告 epsilon_g=0 结果。若主导项 S 的中心符号固定且其最小绝对裕量大于其余项联合最大抵消量+epsilon_g，则方向在该域内保持。证明：三角不等式；可由各项区间直接计算。

### 3.2 反转定理及可计算边界

在同一稳定双相分支上 g_AB(X) 连续；若路径 X(t) 两端 g 异号，介值定理保证至少一个 g=0。预测真实反转需要两端的方向裕量均认证且相反；不存在保证所有条件必有反转的定理。若 d g/dt 在整个区间严格同号，根唯一。若相变、滞后或氧化态跳变，不能直接应用连续性。令 x=ln a_k，其他自由活动变量固定：

d g_AB/dx = -RT (R_Ak - R_Bk)，R_ik=partial ln D_i/partial x.

单/多物种权重和（固定条件系数）给 R 的计量期望差；Hessian 是两相协方差之差；沿实验名义条件路径须用完整隐式导数（U394–U395）而非把回归斜率当局部响应。参考 x0 下局部线性根

$$
x^*=x_0+\frac{g_{AB}(x_0)}{RT(R_{Ak}-R_{Bk})}.
$$

仅用于斜率差非零且该区间内响应近似常数时。一般根由 g(x0)-RT integral(R_Ak-R_Bk)dx=0 数值求解；沿真实 X(t) 则积分 total derivative。给定 ghat 与有界误差 E(x)，反转候选带 {|ghat|<=E+epsilon_g}；在 monotone 且 |g'|>=m>0 的区间根误差 <=sup E/m（端点保证根存在，epsilon 另计）。不可把单点斜率或外推直线视为已证实的反转。交互双差可消去共同偏移，但两来源同时换酸/溶剂不能归因于单独酸度。

### 3.3 醚规则的限定特例（UN-H-ETHER，非定理）

定义配体干预 L0→L1 的差 d_e=g_AB(L1,X)-g_AB(L0,X)，即两个金属、两个配体的四格自由能双差；与 g_AB 自身的金属选择性方向不同。冻结 v0.3 原命题的配体映射、金属对及符号后才允许对照。拟议狭域特例：在同一 O-给体酰胺骨架、匹配取代基/有效齿数/真实活动和相态、已知 f 与 tr 差的情况下，若醚引起的置换双差严格超过物种和转移双差的反向裕量，则 d_e 的符号由置换贡献主导。若裕量耗尽，则进入可反转/不确定域。该条件不证明额外醚一定给正或负方向，方向必须来自独立参数。历史 C225/C226/C227 发现 DOI 异质性与完全共线（8/9）；C230/C232 仅支持整体镧系趋势的源内描述，具体 Nd/Sm、Eu/Gd 可翻转。当前醚独立因果效应 NOT_IDENTIFIABLE；不能直接将吡啶二酰胺对 DGA 的跨源差当纯醚效应。M2 如无严格匹配配体，只报告类别/齿数变化包，不能声称验证醚规则。

## 4. UN-04 双尺度定理：平衡与有限时间

平衡 alpha=exp(-g_AB/RT)，方向和幅度均由 g_AB 确定。绝对萃取强度 D_A、D_B 还需要共同背景项；回收率 e_i=phi D_i/(1+phi D_i)，phi=Vo/Va。g_AB 单独不能确定单个回收率及工艺产率。

在 T09.04 两膜/单指数、初始有机相空、固定 D_i、相体积、界面面积、独立松弛的特例下：
e_i(t)=e_i,eq (1-exp(-t/tau_i)),
D_i(t)=e_i(t)/[phi(1-e_i(t))].
因此 alpha(t)=D_A(t)/D_B(t) 与 alpha_eq 不同；t→0+ 时 alpha(t)→(e_A,eq/tau_A)/(e_B,eq/tau_B)（同一相比），t→infty 时恢复平衡。即便 alpha_eq>1，tau_A 足够大时早期可 alpha(t)<1；这是真正可计算的双尺度反转。等 tau 不保证有限时间 alpha(t)=alpha_eq，但保证该受限模型方向不反转。多物种动态竞争、界面反应和传质须扩展，不把动力学主导作为无条件结论。平衡实验不允许使用动力学项吸收任意残差。v0.3 的幅度预测失败须回查原任务定义与时间条件，暂不归因为已证实动力学主导。

## 5. 适用域 D0 / D1 / OUT

| 层级 | 进入条件（事先判定，不按残差重划） | 可做主张 |
|---|---|---|
| D0 平衡形式域 | 两稳定液相；明确分析总D；无沉淀/第三相/不可控乳化、氧化态固定；质量守恒与相体积可核；平衡/接触时间证据；金属同条件比较 | UN-01/02恒等式；若连续可用UN-03 |
| D1 首轮预测域 | Ln(III)；结构与取代位置核实的中性O给体酰胺，首先 TODGA类；同一硝酸根介质块及固定稀释剂；298.15K附近但每源用实际温度；自由活动与库存可求、有独立误差界；目标先 Nd/Dy，再预注册其他对 | 只能预测预先声明的实际范围内符号/反转 |
| D1-L 低负载特例 | 在 D1 且求得金属结合配体耗竭比例<=1%，其他酸水/聚集耗竭单独处理；1%为预注册工程容差，非普适物理常数 | 可近似忽略金属竞争耗竭；须检查灵敏度 |
| D1-E 醚配对特例 | D1 且配体干预化学身份与匹配条件满足§3.3；有效齿数变化明确记录，不能混作纯电子效应 | 条件优势项/双差检验 |
| OUT / 未识别 | 高酸但无可靠活动常数、配体身份存疑、第三相、氧化还原、非平衡、跨源条件不明、无 tr 界等 | 可作描述或理论扩展，不作认证预测 |

名义 3–7.4 M HNO3 的 U040/旧DGA数据不自动满足 D1；D1 的实际活动/浓度数值上下限由 M2 在独立常数覆盖上冻结，而不是先任意选区间宣称已验证。R06 覆盖与结构缺失须审计；U040 14 点已见数据，不能作为新 M3 盲测；其共享配体耗竭约4.924e-6，只能考察低负载，不能检验强竞争。Baldwin旧图D隔离；Stamberga #3/#9/#10/#11 身份问题保留 U400 门禁。

## 6. 可测对应量与参数台账

| 项 | 可观测/可计算对象 | 仓库入口 | 当前等级与行动 |
|---|---|---|---|
| alpha、g_AB | 两相金属总浓度、D、T、相比与误差/检出限 | T01、R06、U040 | SOURCE_OBSERVED 或 DIGITIZED_PROVISIONAL；重新核对定义 |
| f_i | 水相自由金属分数、阴离子络合/水解/混合物种常数、谱学 | T03、CPFE/U391/U394 | 部分常数待定位；未知不可设为1；BORROWED_CONSTANT须带条件和区间 |
| a_H,a_X,a_W, gamma | 活度/渗透系数、标准态、离子强度与组成 | U394–395 | 高酸混合校准缺失，BLOCKED；Davies不适用 |
| L_f,a_L | 自由配体、酸水负载、聚集及金属总量 | T04、U391、Woodhead/U401 | 有条件求解；gamma/q尺度规范，分离需独立标定 |
| B_i / G_sub | 平衡置换常数、同一反应循环计算、结构/谱学 | T05.03、T07 | 无普适数值，按反应/中间态配平；计算误差、标准态 |
| p_ready | 独立游离构象布居、溶剂、温度、构象选择规则 | T05.06、T07 | 需要外部测量/系综计算；教学值不能作真实参数 |
| G_tr | 中性络合物条件转移能、外层自由能/聚集、差分独立界 | U395、U398、U401 | 目前 NOT_IDENTIFIABLE；不得取零或从测试目标反演 |
| tau_i | 多时间点独立动力学/传质数据 | T09、Nobley 2025 | 未校准，不能从平衡D拟合 tau |
| 结构身份 | 真实结构、立体/位置异构、InChIKey、原图 | U400 | 歧义隔离；不能用名称自动匹配 |

每条参数记录至少包含 parameter_id、reaction_id、phase、standard_state、unit、T、medium、activity_scale、DOI/页表、value/interval、uncertainty_type、evidence_grade、independence、validity_domain、input_hash、fit_split。SOURCE_MEASURED / SOURCE_DERIVED / COMPUTED_VALIDATED / BORROWED_CONSTANT / ASSUMED_SENSITIVITY / NOT_IDENTIFIABLE / BLOCKED。借用常数必须写明来源与目标差、显式范围和对符号/反转带影响；无依据区间则不能认证方向。相关误差不得默认独立。任何用目标D补出的项标 TARGET_DERIVED，禁止作为该目标的预测特征。

## 7. 十二条可证伪预言与验收

以下 P01–P12 中，A类为限定公式/数值一致性，B类为经验可证伪假设；A类失败提示实现、测量或假设域问题，不算新理论独立支持。每条须先冻结条件、估计与误差再看目标数据。表中的“观测”指已有公开数据或未来文献的对照，不是实验执行计划。除明确数值阈值外，比较以事先登记的观测不确定区间及模型区间为准；无可用误差者只能描述。

| ID / 类型 | 预言及观测设计 | 具体失败判据 |
|---|---|---|
| P01 A | 同一配平循环，独立 spec/sub/tr 校准之和与实测 -RT ln alpha 一致 | 联合预测区间与观测区间不相交；若三项由同一D反算则 NOT_TESTED |
| P02 B | D1 内已冻结的主导项裕量足以认证 Nd/Dy 方向；至少独立两条件 | 任何质量与条件合格的观测区间严格位于相反方向，反证该参数化 |
| P03 B | 仅改水相酸/阴离子活动、独立 f 与其余项变化界已知，预测有符号方向变化及数量范围 | 实测双差的区间与预测区间不相交；酸与介质共变则不计 |
| P04 B | 预先指定某条连续活动路径、两端认证异号，预言反转区间和根顺序 | 两端观测均同一认证符号，或在密集且精度合格的扫描中根区间不相交；无法观测根则 BLOCKED |
| P05 B | 预先认证无根的条件窗，g区间全程离零超过epsilon | 在窗内任一合格点观测到相反认证方向；不能事后改域 |
| P06 A/B | 同一机制单核条件权重下局部自由配体响应等于计量均值之差；若独立物种权重已知，可算斜率差及曲率 | 在固定其他活动且独立光谱/物种定量下局部斜率区间不交；名义总浓度斜率不算直接检验 |
| P07 B | 严格同骨架醚配对、独立置换双差符号裕量压倒其他贡献，则 d_e 符合预注册符号 | 四格同条件数据得反向认证双差；齿数同时变只能测结构包而非纯醚效应 |
| P08 B | 同一结合构型、仅 ready 布居不同且其余结合/溶剂贡献有独立界时，预组织差预测 d_e 或 g_AB 变化 | 充分采样的构象布居和真实选择性与预注册区间冲突；已包含构象贡献不能重复计入 |
| P09 A/B | D1-L 中由 CPFE 预测金属库存变化造成的选择性差小于预注册上界（以实际导数积分求界，不能仅由1%耗竭断定） | 固定自由活动且观测到超界的金属负载响应，排除误差后否定受限模型；强耗竭另立域 |
| P10 B | 同内层配位条件，独立有机环境转移双差可预测相修饰剂导致的 selectivity 双差 | 独立转移能区间与实测四格双差不交；无转移能校准则不是验证 |
| P11 A/B | 单指数动力学且独立 e_eq,tau 校准时，预测有限时间方向与早期/平衡反转窗口 | 合格时间序列超出预测带，或预言早期反向但独立观测相反；动力学模型被拒绝而非平衡恒等式 |
| P12 B | 在真正未见来源、固定预测域及参数条件下，方向裕量预测相对训练目标基线改善且具有覆盖；事先标定的风险区具有更高失败率 | M3 认证预测覆盖<60%，有任一强方向反证而未解释测量定义问题，或方向正确率不高于基线/风险区不能区分失败；小样本只报告探索性，不能以零错误宣称普适 |

P04、P05、P07、P12 为主要创新目标。若 P04 无任何独立可认证候选，则主目标未达到，即使其他项目通过；若失败出现在事先冻结的风险区，只能算**失效识别预言**的证据，不能自动算方向预测正确。预测理论的负结果仍记 REFUTED、NOT_IDENTIFIABLE 或 BLOCKED。

## 8. M1–M3 时间盒、盲测与止损

从 2026-12-15 起建议不超过 9 周（建议最终科学裁决 2027-02-16；非承诺异步交付；用户可压缩）。
- M1（截至 2027-01-05，3周上限）：本稿为首版；完成独立公式检查、P01式近邻逐篇核验、醚规则冻结原文与条件、D1 数值域及 P01–P12 可执行输入表。验收 12/12 有观测与失败判据，公式闭合/符号/规范变换/边界/动力学反例通过；新颖性至少明确差异而不是“无命中”；未核验项如实保留。优先核心命题+反转裕量。
- M2（截至 2027-02-02，4周上限）：冻结 R06+U040 及其他已见来源为回溯集，输出逐行 g/spec/sub/tr 状态、CPFE 守恒和参数敏感性；在合格连续活动路径计算根或 NO_ROOT/NOT_IDENTIFIABLE。至少一个真正可计算的 P04 候选才晋级；无匹配醚配对则 P07 BLOCKED，不补猜常数。比较固定符号/训练目标均值、局部斜率、无转移界模型等公平基线。回溯不算盲测。
- M3（截至 2027-02-16，2周）：选 5–10 个尚未见目标值的预注册金属对/配体/条件对照（至少3个独立 DOI/实验来源族，不能把同一图的多个点当独立来源）；先仅查条件及数据可用性，冻结预测、参数版本、域、区间、失败阈值、基线和答案访问隔离；由独立执行者或封存文件后解封提取数值，记录时间戳与SHA256。已经看过的 Kajan、Turanov、Baldwin、Woodhead、Mowafy、Stamberga、U040 等已使用观测不能充当新盲样本，复用同论文新表也需检查实验批次与信息泄漏。报告全部 N、覆盖率、错判/弃权/区间覆盖、根预测及来源聚类；小样本用精确区间，不追求虚假显著性。若5–10 条无法满足来源独立性或缺失转移能界，则按期限交付边界理论及 BLOCKED 证据，不延长时间盒以挑成功案例。
- 方向预测晋级：预注册至少5个有效对照，覆盖>=60%（认证方向数/合格对照总数），与训练基线同一预测子集比较，同时报告全样本带弃权结果，不能靠多弃权胜出；认证反向观测必须为0方可称此次未被反证（非证明）；P04 至少一个独立反转区间命中、P05 至少一个无反转区间预测不被反证，方可提出初步边界支持。若未满足，仅交付形式框架和限制。真正普适理论仍需扩大独立验证。
- 停止规则：日期或证据门槛达到即出具明确科学裁决，不再无期限增加数据或调参。任何新模型改版先登记并另设未见验证集。形式完成不等于物理理论成立；用户要求有限时间产出，故可交付严谨的条件框架+负面结果，不强行产生正结论。

## 9. 既有证据与本稿差距

已有：T03、T04、T05、T09；U391 可辨识性与唯一根的限制；U395 响应/转移规范；U398 条件介质差；U399–U400 迁移失败及身份审查；U401 有限水合容量、酸分配竞争的条件反证。R06 与 U040 尚未在本稿重新复算。U047 历史盲预测净负面（4–58倍高估、Spearman 0.222），不得改写为边界支持。C225/C226/C232 对醚命题的否定/限定保留。M1 首版不得声称“CPFE 实验验证”“三项已唯一恢复”“醚效应独立存在”“热力学不决定平衡幅度”“失败必然支持理论”。
理论数值检查见 scripts/u402/u402_unified_checks.mjs；合成测试不等于 M2 数据验证。本文是候选框架的第一次冻结，之后按版本修改，不改写历史。 
