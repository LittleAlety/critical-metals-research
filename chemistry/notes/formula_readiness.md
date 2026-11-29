# 公式就绪度清单（T01–T12）

提交者：chemistry（chem） | 日期：2026-11-28 | 关联任务：CHEM-01（t4）

## 阅读方式与边界

- 本清单只做**公式采用前核查**，不改动 `theory/` 任何已有结论；未运行 DFT/MD/生产计算。
- `theory/VALIDATION.md` 的 13 项数值全部通过，但其输入是**人工构造的教学值**（`theory/VALIDATION.md:3`："非实验，不代表模型验证"），只能证明公式实现自洽，**不能当作实验证据或体系参数**。
- 状态词定义（与 `theory/FORMULA_PROTOCOL.md:3` 的采纳契约对应）：
  - `READY`：公式+极限测试+数值检查齐备，且除可测量外不依赖外部文献数值。
  - `NEEDS_PARAMETERS`：公式与检查可用，但真实参数必须从可定位原文表中提取，目前只有入口无数值。
  - `NEEDS_LIMIT_TEST`：公式概念清楚，但当前文件未给出可独立复核的极限测试。
  - `UNVERIFIED`：无真实数据/标签可核验，公式成立与否未获证据。

## 总览表

| 公式 | 目标量 | 分级 | 极限测试 | 数值检查 | 反例候选 | 真实参数来源现状 | 状态 |
|---|---|---|---|---|---|---|---|
| T01 | 物料守恒、D、e、α、s、错流残留 | IDENTITY | 有（e→0/1、r→∞、N→∞→e^(−Dr_T)） | 有（D 反算×4、错流 0.25） | 有（相体积不等/损失/已负载） | 不需要文献参数，只用实测 D、r、V | READY |
| T02 | ΔG≈RT ln α、相转移、温度效应 | THERMODYNAMIC | 有（K→1 ⇒ ΔG=0） | 有（RT ln10=5.708010） | 有（异计量/异物种不可约） | 无：同条件配对 α 需实测/文献表 | NEEDS_PARAMETERS |
| T03 | 物种分布、结合多项式、条件常数、活度 | THERMODYNAMIC/APPROXIMATION | 有（pH 极限、Davies→极限定律） | 有（竞争求根 L/AL/BL 三项守恒） | 有（高盐、水解/聚核、缺项默认零） | 仅物理常数 A≈0.509；PHREEQC/TREF03 入口已定位，REE-有机覆盖未核 | NEEDS_PARAMETERS |
| T04 | D≈K_c f_M[HA]^(z+m)[H+]^(−z)、二聚、pH50、斜率 | APPROXIMATION | 有（K_d→0 ⇒ x→C_T；D=1/r） | 有（二聚守恒 0.1、pH 交点 0） | 有（多物种/负载/非整数斜率≠配位数） | 无：K_c、K_d、pKa 需原文表（TREF05 入口已定位） | NEEDS_PARAMETERS |
| T05 | 半径/水合、CFSE、预组织、条件电位 | APPROXIMATION | 有（ΔG_sub→∞ 类直觉极限、E=E° 当 Q=1） | 无专项数值 | 有（Born 半径口径、Shannon CN 混用、ECP 4f-in-core） | R12 Shannon 1976 入口已定位，价态/CN/自旋表位未核 | NEEDS_PARAMETERS |
| T06 | pKa/logP→D、溶解度、Stokes–Einstein、V^E | EMPIRICAL/APPROXIMATION | 部分（pKa 处 50% 分布属 T03.02） | 无专项数值 | 有（logP 为条件量、无限稀释外推） | 无：pKa/logP/密度/黏度需实测或原文表（R15 仅有机溶解度） | NEEDS_PARAMETERS |
| T07 | DFT 总能、热校正、标准态、BSSE、相对论 | COMPUTATIONAL | 有（1 atm→1 M 方向、构象简并 −RT ln2） | 有（+7.925870 kJ/mol 转换） | 有（DFT 总能≠轨道和、4f-in-core ECP、xTB 未校验） | 无：须先获批生产计算；TREF07/ORCA 是方法不是参数 | NEEDS_PARAMETERS |
| T08 | MD/RDF/PMF/FEP/界面张力 | COMPUTATIONAL | 缺（T08.04/T08.05 无可独立复核极限） | 无专项数值 | 有（固定电荷、力场迁移、γ 定义依赖） | 无：须先获批 MD 生产计算 | NEEDS_LIMIT_TEST |
| T09 | k_f/k_b=K_c、Arrhenius/Eyring、扩散体积分、Re/Sh/Da | THERMODYNAMIC/EMPIRICAL | 有（Da→0、t≈3τ≈95% 属指导值） | 无专项数值 | 有（表观动力学、界面面积不确定） | 无：k、D、界面参数需实测或原文关联式 | NEEDS_PARAMETERS |
| T10 | Kremser、反萃、负载、G_mix、PMI/E-factor | IDENTITY/EMPIRICAL | 有（E=1 ⇒ 1/(N+1)；D→∞） | 有（三理想级 0.06666666667、E=1 极限 0.25） | 有（操作线非理想、负载上限 C_M,o≤C_L,T/n） | 不需要文献参数；K/E/S/F 来自同条件实测（回溯 T01/T04） | READY |
| T11 | 误差传播、σ_s、删失、模型评价、预测区间 | STATISTICAL | 有（独立 ⇒ σ_s≈0.283） | 有（含协方差 σ_s=0.2） | 有（共同误差抵消方向不定、删失不可半填） | 无：需同条件重复测量误差 | NEEDS_PARAMETERS |
| T12 | 物理一致 s、GP、采集函数、多目标、多保真 | STATISTICAL | 部分（s_AB+s_BC=s_AC 需同条件） | 有（UCB κ=1 教学例选 B） | 有（泄漏、分组、反萃/毒性缺项当零） | 无真实标签池 ⇒ 主动学习"成功"未经验证 | UNVERIFIED |

## 分项说明（每条附证据定位）

### T01 `theory/01-material-balance.md`
- 恒等式：`D=e/[r(1−e)]`、`C_a=n/(V_a+D V_o)`（`:21`）；方向性 `s=logD_A−logD_B`，反对称与 proxy≠竞争选择性（`:27`）。
- 极限：`f_{a,N}=(1+Dr_T/N)^(−N)→e^(−Dr_T)`（`:49`），D=2、总比 1、两级残留 1/4（`:51`）。
- 数值：`theory/VALIDATION.md:7-15`（D 反算 0.1/1/10/100，错流两级 0.25）。
- 反例：金属初始不全在水相、有机相已负载、固相/第三相损失（`:11,:21`）。
- 结论：公式层 READY；D 本身仍归 T04/T03，不可倒签。

### T02 `theory/02-thermodynamic-foundations.md`
- ΔG=−RT ln K（`:11`）、`K_tr=(γ_o/γ_a)D_X`（`:17`）、`ΔG≈RT ln α` 仅限同价态同计量（`:27-29`）。
- 尺度：α=2/10/100 ↔ 1.72/5.71/11.42 kJ/mol，5 kJ/mol 误差≈7.5 倍 α 乘差（`:45`）；数值见 `theory/VALIDATION.md:21`。
- 反例：不同计量、阴离子/质子/水未补齐、以总分析 D 当代入量（`:29,:35`）。
- 参数缺口：任何具体金属对的同条件 α 都还没有原文表位。

### T03 `theory/03-aqueous-speciation.md`
- 结合多项式 `P_M`、`f_M=1/P_M`、`n̄`（`:23`）；条件常数 `K′=K f_M f_L` 且非任意多体系通式（`:33`）；竞争 1:1 求根+守恒核验（`:37-41`）；Davies `A≈0.509`、高盐须 SIT/Pitzer、缺参数不得设零（`:45-49`）；SI>0 不保证即时沉淀（`:53`）。
- 数值：`theory/VALIDATION.md:21`（自由 L=0.00188334 M、AL=0.00653180 M、BL=0.00158486 M）。
- 参数缺口：`theory/REFERENCES.md` TREF03 的 PHREEQC 数据库（DOI 10.3133/tm6A43）入口已定位，但其 REE/有机萃取剂常数覆盖未核（`knowledge/04-speciation.md` 已警示"缺项不可默认零"）。

### T04 `theory/04-extraction-mechanisms.md`
- 通式 `D_M≈K_c f_M[HA]^(z+m)[H+]^(−z)`，计量可变（`:11`）；二聚求根（`:17`）；logD=b+ν_H pH+n log a_L 与 pH50（`:29-33`）；多物种有效斜率（`:39`）；负载上界与二聚守恒（`:47-49`）。
- 数值：`theory/VALIDATION.md:19`（二聚守恒 0.1）、`:18`（pH 交点 0）。
- 反例：非整数斜率不唯一证明配位构型（`:33,:41`）；混合剂 D 升高不等于协同（`:45`）。
- 参数缺口：K_c/K_d/pKa 无实测；`theory/REFERENCES.md` TREF05（organophosphorus, D2EHPA/Ionquest 290）入口已定位，表位未核。

### T05 `theory/05-coordination-hydration.md`
- d 计数/自旋/CFSE（`theory/05-coordination-hydration.md:5-13`）；离子半径与水合（`:15-21`）；水置换（`:23-29`）；预组织 ΔG_prep（`:41`）；Nernst 与条件电位、Ce(IV)/Ce(III)、Eu(III)/Eu(II) 不可默认价态（`:47`）。
- 无专项数值检查；半径表 `references/REFERENCES.md:18`（R12 Shannon 1976）入口已定位，但**价态+配位数+自旋的具体表行未读**，`knowledge/07-lanthanides.md` 要求不得混用 CN。

### T06 `theory/06-molecular-properties.md`
- pKa/亲脂性→D_oct/w（`:5-11`）；水溶解度与溶损（`:13-19`）；Stokes–Einstein（`:21-25`）；Clausius–Mossotti（`:29-35`）；V^E 与非理想（`:37-39`）。
- 无专项数值；`references/REFERENCES.md:21`（R15 AqSolDB，9982 有机化合物）**不是金属 logD**，不能当参数源。

### T07 `theory/07-quantum-chemistry.md`
- E_elec 与 G 的关系（`:5-17`）、标准态 +7.93 kJ/mol（`:29-33`）、构象系综权重（`:35-39`）；BSSE counterpoise（`:43`）；4f-in-core ECP 与自旋轨道（`:49`）；xTB 需代表性 DFT/实验校验（`:49,:57`）。
- 数值：`theory/VALIDATION.md:21`（1 atm→1 M=7.925870 kJ/mol）。
- 门禁：无用户批准不运行 DFT 生产任务（`:53`；见 `standards/SAFETY_AND_BUDGET.md`）。

### T08 `theory/08-statistical-mechanics-md.md`
- 概念条目：力场与固定电荷限制（`:9-13`）、RDF/CN 与 Einstein 扩散（`:15-23`）、PMF/WHAM-MBAR（`:25-29`）、FEP/Umbrella（`:31-37`）、界面张力定义（`:39-45`）、自相关与有效样本量（`:47`）。
- 缺独立可复核的极限测试验证（为何给 `NEEDS_LIMIT_TEST`）；且全部依赖尚未获批的 MD 生产计算（`:57` 阅读边界）。

### T09 `theory/09-kinetics-transport.md`
- k_f/k_b=K_c（`:5-7`）；Arrhenius/Eyring（`:9-17`）；Fick 与双膜 `1/K_a=1/k_a+1/(D_Mk_o)`（`:19-29`）；批次趋近平衡 τ 与 3τ≈95%（`:31-37`）；无量纲判据（`:39-43`）。
- 极限测试可写（Da→0、界面阻力→0），参数 k/D/A 全缺，MD 与实验均未做。

### T10 `theory/10-process.md`
- Kremser `E=KS/F`（`:5-13`）；E=1 极限 `1/(N+1)`、反萃 `e_strip=1/(1+D_strip r)`（`:15-19`）；负载与等温线（`:21-23`）；G_mix 与分相（`:25-29`）；PMI/E-factor（`:31`）。
- 数值：`theory/VALIDATION.md:15-16`（0.06666666667、0.25）。
- READY 指公式层；E/K 仍须同条件实测并回溯 T01/T04。

### T11 `theory/11-statistics-uncertainty.md`
- Var(logD) 传播含协方差（`:7-11`）；σ_s 公式与配对必须同条件（`:15-19`）；独立误差估计缺失时只做敏感性分析（`:19`）；删失给上下界而非半填（`:27`）。
- 数值：`theory/VALIDATION.md:17`（含协方差 σ_s=0.2；独立 0.283 见 `:19` 教学例）。

### T12 `theory/12-screening-active-learning.md`
- 循环恒等式须同条件（`:7`）；GP 不确定性不保证 OOD 校准（`:21`）；UCB κ=1 教学例选 B（`:27-29`）；多目标"不要把缺失反萃/毒性指标设为零"（`:31-35`）；多保真与冻结池、"未获得真实标签池前不宣称主动学习成功"（`:37`）。
- 因无任何真实标签池，统计层判 `UNVERIFIED`。

## 结论

1. **公式层已就绪**：T01、T10（恒等/工艺守恒，检查齐备）、T11（误差传播，检查齐备）。
2. **全部 T02–T09、T11 的真正瓶颈是参数**：入口已定位（`references/REFERENCES.md` R01–R18、`theory/REFERENCES.md` TREF01–TREF13），但**没有任何一个体系数值被取自原文表/图/页**。
3. **目前唯一可用的"真实"数值是物理常数与 Davies A≈0.509**（`theory/03-aqueous-speciation.md:47`、`theory/02-thermodynamic-foundations.md:13`），与 `theory/VALIDATION.md:21` 的 RT ln10 等，它们不属于任何金属对的实验证据。
4. **下一步（交 Lead 分派）**：按 `theory/FORMULA_PROTOCOL.md:9-11` 逐条补"原始文献表位+数值+不确定度"，优先 T03/T04（直接决定 D 与选择性的可验证性），再 T05（R12 半径表）。
5. 本清单未写入任何自造数值；无表位处一律标入口已定位/未取数。

[返回工作目录](../../README.md)