# PLAN U 2.1：U040 数据恢复、CPFE 重建与外部验证执行计划

**状态：PLANNED — 本文件是执行规格，不代表 U042–U049 已执行。**  
**日期：2026-12-07**  
**基线：main @ d592539a8b0f017d63f2a05cf0ceeb90189dd588**  
**工作分支：u040-source-audit-20261206（PR #1；不合并、不改写历史）**  
**研究对象：DOI 10.1039/d2nj05663a，Figure 4，syn-Et-Me-TDDGA 5A**

---

## 0. 计划目的与结论边界

PLAN U 2.1 的目标不是尽快产生一个 RMSE，而是建立一条可复现、可审计、可证伪的流程：

1. 将 U040 的原始来源和图像固定下来；
2. 将 Figure 4 中 14 个镧系元素的 D 值转成有像素坐标、轴标定、误差和来源页码的可复核数据；
3. 判断该来源是否真正独立于现有训练数据和 MolGen 汇编；
4. 修复 CPFE 多金属质量衡算和逐金属预测实现，并证明代码实现符合明确的数学规格；
5. 在接触目标 D 数值前，冻结可执行模型、参数、预处理、基线和评分规则；
6. 只有所有门禁通过后，才对 U040 做一次盲预测；
7. 按实际证据更新 UT01–UT07 和 CEIL-1/2/3，不因工作完成而自动升级结论。

### 0.1 本轮研究问题

- RQ1：U040 Figure 4 是否能形成完整、可靠、逐点可追溯的 14 Ln D 数据集？
- RQ2：U040 是否是与 Liu2022、Flores2022、Gergoric2017 数据层面独立的实验来源？
- RQ3：CPFE 是否存在一个不读取 U040 目标值、且参数可识别的逐金属预测入口？
- RQ4：在固定 7.4 M HNO3、0.1 M syn-Et-Me-TDDGA 5A、n-dodecane 等条件下，冻结模型能否预测 U040 的 Ln 序列？

### 0.2 U040 能检验与不能检验的内容

U040 Figure 4 是固定实验条件下的镧系序列，不是配体浓度扫描，也不是金属进料扰动实验。

| 命题 | U040 的能力 | 解释 |
|---|---|---|
| 14 Ln 的 D 排序 | 可检验 | 比较预测排序与实验排序 |
| 14 Ln 的固定条件曲线形状 | 可检验 | 比较完整预测序列与数字化序列 |
| 绝对 D 预测 | 有条件 | 必须有独立确定的 ligand-specific 参数或可迁移参数映射 |
| 配体浓度平台/饱和 | 不可检验 | Figure 4 只有一个配体浓度 |
| UT07 响应矩阵 rank≤1 | 不可检验 | 没有逐金属进料扰动方向 |
| 跨配体家族泛化 | 不可单独检验 | U040 属于 DGA 家族，不是非 DGA 家族留出 |

**禁止表述：**“14 个元素预测成功，因此 UT07 已验证”“U040 证明 CPFE 跨配体家族泛化”“U040 Figure 4 验证了配体浓度平台”。

### 0.3 U040 的一个先验灵敏度警告

原文条件记录为 14 个 Ln 各 1×10⁻⁵ M、0.1 M 萃取剂、O:A=1:1。若仅作一个 1:3 配位的上限估算：

- 总 Ln 进料浓度 = 14×10⁻⁵ = 1.4×10⁻⁴ M（水相基准）；
- 全部金属完全萃取时，按每个 Ln 消耗 3 个配体，配体需求 = 4.2×10⁻⁴ M（相体积比为 1:1）；
- 0.1 M 配体约为该需求的 238 倍；
- 忽略酸/水/其他配体库存时，金属络合造成的最大配体耗竭约 0.42%。

若 D 对自由配体近似呈三次方依赖，该 0.42% 的耗竭对应的 log10 D 位移量级约 0.0055 dex；原文在 0.01≤D≤100 的 ±5% 测量不确定度约为 0.021–0.022 dex。

这只是“单一 1:3 络合、无其他配体库存”的灵敏度筛查，不是完整平衡计算。它提示：**U040 很可能不是一个强有力的共享自由配体耗竭/UT07 响应实验**。U045 必须先计算真实灵敏度；不得预设该数据能识别共享配体反馈。

---

## 1. 总体工作包与依赖关系

| 工作包 | 目标 | 依赖 | 估计工作量 | 主要交付 |
|---|---|---|---:|---|
| U042 | 正文、ESI、Figure 4 原始资产冻结 | 无 | 0.5–1 天 | 原件、页面渲染、SHA256 |
| U043 | Figure 4 双重独立数字化 | U042 | 1–3 天 | 两份原始提取、裁决数据、误差 |
| U044 | 来源谱系、数据重叠与家族审计 | U043；可与 U043 并行准备 | 1–3 天 | 独立性判决、重叠矩阵 |
| U045 | CPFE 数学规格、逐金属求解器重建 | 可与 U042–U044 并行 | 3–6 天 | 新求解器、测试、模型可识别性报告 |
| U046 | 预注册、模型/参数/环境冻结 | U043–U045 | 0.5–1 天 | 冻结包、哈希、预测规格 |
| U047 | 一次盲预测、基线比较和解盲评分 | U046 且所有 Gate PASS | 0.5–1 天 | 预测文件、评分报告 |
| U048 | 证据更新、独立审计、结案 | U042–U047 | 1–2 天 | 最终报告、UT 更新 |
| U049（并行探索） | 寻找不同 ligand family 的完整 Ln 序列及金属进料扰动数据 | 无 | 2–5 天，可持续 | 新来源候选注册表 |

**预计周期：** 若原文二进制可保存、图像清晰、数据可访问、模型参数有可迁移来源，约 12–18 个工作日；并行执行可争取在 2–3 周内完成。U045 若发现 CPFE 缺少 ligand-specific 参数，U047 不承诺完成，项目仍可按“模型不可执行”的有效结果结案。

---

## 2. U042：原始来源冻结

### 2.1 输入

- 正文 PDF：University of Twente 文件 349808629，DOI 10.1039/d2nj05663a。
- ESI PDF：RSC supplementary information，文件 d2nj05663a1.pdf。
- 已提交的 U040_SOURCE_AUDIT.md 作为来源定位记录，不代替 PDF 原件。

### 2.2 操作

1. 将正文和 ESI 二进制保存到项目原始数据目录。
2. 对每个文件记录最终 URL、获取时间（含时区）、字节数、MIME、许可、SHA256。
3. 检查 PDF 页数、页面尺寸、文本层和渲染是否正常。
4. 渲染 Figure 4 所在完整页面（PDF page index 4），保存完整页 PNG。
5. 从完整页生成 Figure 4 裁剪图；保存裁剪坐标、图像尺寸、渲染 DPI 和图像哈希。
6. 不修改、压缩、重采样原始 PDF；所有图像处理另存为 derived assets。
7. 再次检查 ESI 的表格和图目录，确认没有 Ln 14 点数值表；不把 Am/Cm 的 Table S1 当作 Ln 数据。

### 2.3 代码

- scripts/u042_freeze_source.py
- scripts/u042_validate_pdf_assets.py
- scripts/u042_render_figure_page.py

### 2.4 输出

- data/raw/U040/10.1039_d2nj05663a/main.pdf
- data/raw/U040/10.1039_d2nj05663a/esi.pdf
- data/derived/U040/figure4/figure4_page.png
- data/derived/U040/figure4/figure4_crop.png
- outputs/U042/SOURCE_LOCK.yaml
- outputs/U042/SOURCE_FREEZE_REPORT.md
- manifests/U040_SHA256SUMS

### 2.5 验收

- 正文和 ESI 二进制真实存在且可读取；
- SHA256 可由第二次独立计算复现；
- Figure 4 crop 可回溯到完整页和原 PDF；
- PDF 页码、印刷页码、图号三者一致；
- 原始来源不被覆盖；
- 许可和引用信息随数据一起保存。

如果 PDF 只能在线读取、不能保存二进制，则 U042 只能标为 PARTIAL；不能声称已完成原件冻结，也不能声称已记录 PDF 哈希。

---

## 3. U043：Figure 4 双重独立数字化

### 3.1 目标对象

- 目标曲线：Figure 4 黄色空心菱形，syn-Et-Me-TDDGA 5A。
- 目标元素：La、Ce、Pr、Nd、Sm、Eu、Gd、Tb、Dy、Ho、Er、Tm、Yb、Lu。
- Pm 不存在于该序列；Y、Am、Cm 等其他符号不得混入。

### 3.2 两条独立提取路径

**Digitizer A：图表数字化工具**

- 使用 WebPlotDigitizer 或等价工具；
- 独立完成横纵轴标定；
- 逐点点击目标曲线；
- 导出原始像素坐标和转换后坐标；
- 在 A 组提交并哈希前，不得读取 B 组结果。

**Digitizer B：图像处理路径**

- 从 Figure 4 crop 独立处理颜色、形状和候选连通区域；
- 以黄色空心菱形为目标，排除图例中的符号和其他曲线；
- 独立完成坐标标定和点位选择；
- 导出像素坐标、候选区域、人工确认记录；
- 在 B 组提交并哈希前，不得读取 A 组结果。

**Adjudicator：独立裁决**

- 在 A/B 两份数据均冻结后进行比较；
- 对不一致点检查原图、轴标定和元素身份；
- 不允许直接取平均掩盖系统差异；
- 每次人工裁决都记录理由、修改前后坐标和审核者。

### 3.3 坐标标定

- 横轴为 inverse ionic radius，单位 Å⁻¹；保留原文引用的半径来源。
- 纵轴 D 为对数刻度；标定时使用 log10(D) 线性坐标。
- 每个轴至少使用 3 个分散标定点；记录像素坐标、已知刻度、拟合方程和残差。
- 若图轴存在透视/旋转，先校正页面几何，再标定。
- 不得用其他论文或 Shannon 半径值替换图中横坐标；引用半径仅用于交叉核验。
- 保留图中原始 x 像素和由轴映射得到的 inverse-radius，不只保存元素标签。

### 3.4 不确定度分层

每个点必须分开记录：

1. 原文测量不确定度：0.01≤D≤100 时作者声明 ±5%；范围外为“更大但未量化”。
2. 图像数字化不确定度：像素定位、标记尺寸、图线重叠和轴标定误差。
3. 元素身份不确定度：若点位和元素标签对应不明确，单独标记。
4. 坐标转换不确定度：由轴标定参数传播到 inverse-radius 与 log10(D)。

±5% 不得写成标准差；没有分布依据时，不擅自假定高斯误差。超出作者声明范围的点不套用 ±5%。

### 3.5 输出数据结构

- digitization_A_raw.csv
- digitization_B_raw.csv
- digitization_adjudicated.csv
- axis_calibration_A.json
- axis_calibration_B.json
- digitization_uncertainty.csv
- digitization_discrepancy_log.csv
- U043_DIGITIZATION_REPORT.md

每行至少含：DOI、figure_id、PDF page index、printed page、metal、pixel_x、pixel_y、inverse_radius_A^-1、D、log10_D、calibration_id、digitizer_id、author_uncertainty、digitization_uncertainty、quality_flag、adjudication_note。

### 3.6 验收

- 14/14 元素身份齐全；
- 14/14 点均有两套独立原始提取；
- A/B 差异均在合并不确定度内，或已逐点裁决；
- 轴标定残差和像素误差可复算；
- 不确定点不插值、不隐藏；
- 原始坐标与最终 D 值可双向追溯。

若任意目标点无法可靠辨识，完整 14 点外部验证暂停；可以交付部分数字化，但不得把它标记为完整外部测试集。

---

## 4. U044：来源独立性、数据继承和泄漏审计

### 4.1 审计对象

- U040：syn-Et-Me-TDDGA 5A，DOI 10.1039/d2nj05663a。
- Liu2022：PLAN_D/normalized/li_lii_table1.csv。
- Flores2022：PLAN_E/g99_osti_dga/fig2_logD.csv。
- Gergoric2017：outputs_auditor/gregoric_absolute_d_B.csv。
- CPFE v1/v2 冻结清单及其全部上游来源。
- MolGen 中相关金属、配体、实验条件和来源记录。
- U040 参考文献中可能的原始实验来源。

### 4.2 审计维度

1. 作者和机构：共同作者、通讯作者、课题组、实验室和仪器平台。
2. 化学身份：配体骨架、取代基、立体化学、纯度、批次、配体缩写。
3. 条件键：酸种类/浓度、稀释剂、配体浓度、金属进料、相比、温度、接触时间。
4. 引用链：U040 引用哪些原始数据；引用关系不能自动判为继承，也不能自动判为独立。
5. 数值指纹：按元素顺序比较 D、logD、相邻差值、曲线形状和可能的舍入/图像数字化误差。
6. 元数据来源：每条数据是否为直接实验、二次汇编、模型估计或从图中数字化。

### 4.3 重叠判定

- CONFIRMED_OVERLAP：原始实验或数据记录确认相同。
- POSSIBLE_REUSE：作者/条件/数值指纹提示复用，但缺少原始记录。
- PROBABLY_INDEPENDENT：作者和实验条件独立，未发现复用迹象，但原始谱系不完整。
- INDEPENDENT：来源链和实验记录支持独立。
- UNRESOLVED：信息不足。

数值相似本身不能单独判定重复；必须结合实验条件、数据精度、引用链和来源记录。

### 4.4 输出与验收

- outputs/U044/SOURCE_LINEAGE_MATRIX.csv
- outputs/U044/VALUE_FINGERPRINT_AUDIT.csv
- outputs/U044/LIGAND_FAMILY_MAP.csv
- outputs/U044/OVERLAP_DECISION_LOG.md
- outputs/U044/U044_VERDICT.md

必须分别报告“作者层面独立”“实验层面独立”“数据层面无继承”三个层级。不得用作者不重合替代数据独立性证明。

**关键边界：** 即使 U040 通过独立性审计，它仍属于 DGA 家族；不能据此宣称跨 ligand-family 泛化。

---

## 5. U045：CPFE 数学规格和逐金属求解器重建

### 5.1 当前代码阻断

静态审计发现，历史文件 PLAN_U/december_sprint/outputs/U032/cpfe_m1.py 存在以下问题：

1. solve() 接收 feed_aq，但 feed_aq 没有进入平衡求解和物料衡算；
2. state() 汇总一组状态后返回标量 D，不是每种金属各自的 D_i；
3. predict_logD() 因而不能返回真实的 14 维金属预测；
4. jacobian() 将标量差分广播到多行，不能代表金属特异响应；
5. balance() 的注释包含 M_i，但实际 metal_term 没有乘入每个金属的进料浓度。

这是静态代码审计结论；运行时测试和修复仍未完成。**不得直接在历史文件上覆盖修补。**

### 5.2 先写数学规格，再写代码

对金属 i 和其络合状态 s，候选状态权重可写为：

\[
w_{is}=K_{is}^{\mathrm{cond}}l^{\nu_{is}}
\]

\[
D_i(l)=\sum_s w_{is},\qquad
p_{is}=\frac{w_{is}}{D_i(l)},\qquad
\bar{\nu}_i=\sum_s p_{is}\nu_{is}
\]

其中 K_cond 是在指定酸度、稀释剂、温度和介质条件下的条件常数。若酸活度显式进入状态表达式，则必须明确酸/硝酸根指数，且不能再把同一酸效应重复计入条件常数。

若 D_i 定义为 C_org/C_aq，且 θ=V_org/V_aq，则：

\[
f_i=\frac{\theta D_i}{1+\theta D_i}
\]

在配体总浓度以有机相为基准、金属进料浓度以水相为基准的约定下，候选共享配体衡算为：

\[
L_T=l+L_{\mathrm{acid}}(l)+L_{\mathrm{other}}(l)
+\frac{1}{\theta}\sum_i C_{i,0}f_i\bar{\nu}_i
\]

以上是待由理论负责人核对单位、状态定义和相体积基准的数学规格，不是未经验证就直接采用的最终物理模型。尤其要防止把酸络合、反应配体库存和自由配体耗竭重复计数。

### 5.3 新代码结构

- PLAN_U_2_0/week6/code/cpfe/species.py
- PLAN_U_2_0/week6/code/cpfe/multimetal_solver.py
- PLAN_U_2_0/week6/code/cpfe/mass_balance.py
- PLAN_U_2_0/week6/code/cpfe/response_jacobian.py
- PLAN_U_2_0/week6/code/cpfe/parameter_registry.py
- PLAN_U_2_0/week6/code/cpfe/predict.py

旧版 U032 代码保留不动，作为历史审计对象。

### 5.4 必须通过的测试

- 单金属极限：与独立解析解/高精度数值解一致。
- 双金属耦合：改变一个金属进料后，共享配体变量和其他金属响应符合模型方程。
- 零进料：C_i,0=0 时该金属不消耗配体。
- 进料缩放：统一缩放所有进料时，物料衡算变化符合解析预期。
- 14 金属维度：输出 D、f、nbar 均为 14 维，不允许标量广播。
- 质量守恒：每种金属水相+有机相物料闭合；配体库存闭合。
- 单位测试：M、L_org、L_aq、θ、D 的定义和转换一致。
- Jacobian：有限差分与独立导数实现一致。
- 金属排列不变性：重新排列输入金属后，输出按相同排列变换。
- 边界测试：L_T→0、feed→0、D→0、D→∞、θ→0/∞。
- 条件固定性：U040 的酸度、稀释剂、温度、相比必须作为显式输入或明确的固定条件。
- 参数可识别性：报告灵敏度矩阵奇异值、参数相关性、profile likelihood 或等价诊断。

### 5.5 UT07 的实现级检验

单一共享自由配体变量下，若所有金属 D_i 仅通过同一个 l 耦合，则：

\[
J_{ij}=
\frac{\partial\log D_i}{\partial\log C_{j,0}}
=
\frac{\partial\log D_i}{\partial\log l}
\frac{\partial\log l}{\partial\log C_{j,0}}
\]

该矩阵具有外积结构，故 rank≤1。代码应通过有限差分构造 J，并验证该结构在“单共享变量、其他库存固定”的假设下成立。

**这只是模型数学/代码测试，不是 U040 的实验性 UT07 证据。** U040 没有逐金属进料扰动数据，不能从单个 14 Ln 序列估计该响应矩阵。

### 5.6 参数化停止条件

CPFE 必须能在不读取 U040 目标 D 值的情况下，给出 Et-Me-TDDGA 5A 的预测参数或有依据的参数映射。

如果需要从 U040 的 14 个 D 值反拟合 K_i、状态数、指数或校准偏置，则这属于拟合/校准，不是外部预测。此时 U047 必须 BLOCKED；可以报告“数据已恢复、模型尚无独立参数化能力”。

---

## 6. U046：模型冻结与预注册

### 6.1 冻结内容

- 模型数学规格及版本；
- 代码 commit 和文件 SHA256；
- 训练数据、来源清单及哈希；
- 所有特征定义、单位、转换和缺失值处理；
- 参数表、参数来源、参数估计方法；
- U040 ligand-specific 映射；
- 酸度、稀释剂、温度、相比和浓度输入；
- 优化器、边界、容差、随机种子、软件环境；
- 基线模型及其训练数据；
- 主要和次要评分指标；
- 允许的异常处理规则；
- 盲预测输出 schema。

### 6.2 双轨盲测

- Data custodian 保管 adjudicated target CSV；
- Model team 只拿到 DOI、图号、实验条件和允许使用的配体结构信息；
- Model team 先输出 14 个预测值、预测文件哈希和运行日志；
- 预测文件提交并冻结后，才由 Data custodian 解盲；
- 任何解盲后的改参数、改特征或偏置校正都必须另列为 exploratory，不能覆盖正式预测。

### 6.3 冻结输出

- outputs/U046/MODEL_CARD.md
- outputs/U046/PREDICTION_PREREGISTRATION.md
- outputs/U046/FROZEN_PARAMETERS.csv
- outputs/U046/TRAINING_DATA_LOCK.csv
- outputs/U046/ENVIRONMENT_LOCK.txt
- outputs/U046/MODEL_LOCK_SHA256SUMS

---

## 7. U047：一次盲预测与评分

### 7.1 运行门槛

必须同时满足：

- U042 原始文件冻结；
- U043 14/14 数字化通过；
- U044 没有 CONFIRMED_OVERLAP，且独立性等级满足预注册要求；
- U045 逐金属求解器全部关键测试通过；
- ligand-specific 参数不依赖 U040 目标值；
- U046 冻结哈希通过；
- 独立审计员确认预测流程没有读取目标 D。

任何一项不满足，保持 U047 = BLOCKED / NOT RUN。

### 7.2 基线

至少比较：

1. 训练来源均值/常数基线；
2. 仅由训练数据拟合的 inverse-radius 简单趋势基线；
3. 不做目标来源拟合的直接迁移基线；
4. 冻结 CPFE。

所有基线都必须只使用允许的训练数据和输入。不得用 U040 的 D 值确定基线斜率、偏置或平滑参数。

### 7.3 主要评价

- MAE(log10D)
- RMSE(log10D)
- Bias(log10D)
- 逐金属残差
- 预测排序：Spearman ρ、Kendall τ
- 预测-观测斜率和截距（仅作为诊断，不允许据此回调正式预测）
- 与各基线的误差差值
- 数字化不确定度和作者测量不确定度敏感性分析

### 7.4 解释边界

14 个镧系元素属于同一条化学序列、同一来源和同一实验条件，不是 14 个独立实验来源。不能把 14 个元素当成 14 个独立文献样本进行来源层面的统计推断。

可以对数字化/测量误差做误差传播或敏感性分析；不能用元素 bootstrap 冒充来源 bootstrap。

形状评价可以另报中心化曲线残差，但中心化使用了测试序列的均值，只能作为形状诊断，不能替代绝对预测结果。

### 7.5 输出

- outputs/U047/prediction_locked.csv
- outputs/U047/prediction_run_log.json
- outputs/U047/metrics.csv
- outputs/U047/residuals_by_metal.csv
- outputs/U047/baseline_comparison.csv
- outputs/U047/uncertainty_sensitivity.csv
- outputs/U047/U047_BLIND_PREDICTION_REPORT.md

---

## 8. U048：证据更新与结案

更新以下项目：

- UT01–UT07 判定矩阵；
- CEIL-1：UT07 的金属进料扰动数据是否仍缺失；
- CEIL-2：独立完整序列来源数、数据独立性和 ligand-family 覆盖；
- CEIL-3：浓度平台与结构/水共萃取是否仍无法在同一体系中辨识；
- CPFE v1/v2/v2.1 的模型差异；
- 预测与基线结果；
- 数据质量和不确定度；
- 被撤回、被否证、未能检验的命题；
- 可复现运行说明和完整哈希。

**U040 成功预测只允许支持其实际检验的命题。** 不得因 U047 通过就把 UT07、UT04 或跨家族泛化升级。

输出：

- outputs/U048/FINAL_REPORT.md
- outputs/U048/PLAIN_REPORT.md
- outputs/U048/UPDATED_EVIDENCE_MATRIX.csv
- outputs/U048/DECISION_LOG.md
- outputs/U048/REPRODUCIBILITY_CHECKLIST.md
- manifests/PLAN_U_2_1_SHA256SUMS

---

## 9. U049 并行探索：真正解除证据天花板的数据

U049 不阻塞 U040 的数字化和模型重建，但决定 PLAN U 后续能否达到更强证据。

### A. 不同 ligand family 的全 Ln 序列

目标是找至少一个非 DGA 家族的完整 La–Lu（或尽可能完整 Ln）实验 D 序列。搜索时必须覆盖：

- 正文表格；
- 正文图；
- Supplementary Information；
- 正文数值陈述；
- 作者仓储、机构仓储和公开数据附件。

不得只因为没有 D 表就判定“没有 D 数据”。图中曲线应作为可数字化候选登记。

### B. UT07 的交叉金属进料扰动

检索数据形态必须满足：

- 混合金属体系；
- 一次只改变一个金属进料；
- 其他金属进料、配体、酸度、相比和温度固定；
- 每次扰动都测量全部金属 D；
- 至少三个独立扰动方向。

只有“不同金属分别单独萃取”“改变总金属浓度”“改变配体浓度”都不等价于 UT07 的局部进料扰动。

### U049 输出

- outputs/U049/CROSS_FAMILY_FULL_SERIES_CANDIDATES.csv
- outputs/U049/UT07_FEED_PERTURBATION_CANDIDATES.csv
- outputs/U049/SEARCH_COVERAGE_LOG.md
- outputs/U049/KNOWN_UNKNOWN_REGISTER.md

---

## 10. Agent team 分工与信息隔离

| 角色 | 任务 | 禁止事项 |
|---|---|---|
| Lead / PI | 研究定义、门禁、裁决、最终报告 | 不得在解盲后改写预注册 |
| Source curator | U042 原件、许可、元数据、页码 | 不提取或猜测目标数值 |
| Digitizer A | U043 独立人工数字化 | 不看 B 组结果 |
| Digitizer B | U043 独立图像处理 | 不看 A 组结果 |
| Provenance auditor | U044 作者、机构、条件、数据继承 | 不凭曲线相似单独判重复 |
| Thermodynamic theorist | U045 数学推导、单位、状态定义 | 不直接改历史代码和数据 |
| Software engineer | 新求解器、测试和运行入口 | 不把旧版静态审计当成已修复 |
| Statistician | U046 预注册、U047 评分和误差传播 | 不使用测试值选模型 |
| Independent auditor | 独立复算、复核代码和数据链 | 不以 Lead 报告替代原始来源 |

团队执行规则：

- Digitizer A/B 先各自冻结结果，再交换；
- 理论负责人先提交数学规格，软件负责人据此实现；
- 独立审计员应尽可能不读取 Lead 的最终判定；
- 所有争议进入 decision log，不在聊天中口头覆盖；
- 除 Lead 外的 subagents 按项目既定要求使用 AICLUB DeepSeek V4.1 Flash；Lead 负责统一定义、审查和最终裁决；
- 初期工作以本地 CPU 为主；只有灵敏度分析、蒙特卡洛误差传播等实际负载需要时再申请超算资源。

---

## 11. 建议目录和代码清单

### 11.1 数据目录

- data/raw/U040/10.1039_d2nj05663a/
- data/derived/U040/figure4/
- data/derived/U040/digitization/
- data/curated/U040/
- manifests/

### 11.2 脚本

- scripts/u042_freeze_source.py
- scripts/u042_validate_pdf_assets.py
- scripts/u042_render_figure_page.py
- scripts/u043_digitize_qc.py
- scripts/u043_merge_adjudicated_points.py
- scripts/u044_lineage_audit.py
- scripts/u044_value_fingerprint.py
- scripts/u045_validate_model_contract.py
- scripts/u045_run_m1_vector_solver.py
- scripts/u045_jacobian_finite_difference.py
- scripts/u045_identifiability_audit.py
- scripts/u046_lock_model.py
- scripts/u047_predict_u040.py
- scripts/u047_score_holdout.py
- scripts/u048_build_evidence_report.py
- scripts/u049_search_candidate_registry.py

### 11.3 测试

- tests/test_u042_pdf_hash_and_page.py
- tests/test_u043_axis_calibration.py
- tests/test_u043_14_metal_identity.py
- tests/test_u043_digitizer_agreement.py
- tests/test_u044_overlap_classification.py
- tests/test_cpfe_single_metal_limit.py
- tests/test_cpfe_two_metal_coupling.py
- tests/test_cpfe_zero_feed.py
- tests/test_cpfe_feed_scaling.py
- tests/test_cpfe_14_metal_vector.py
- tests/test_cpfe_mass_balance.py
- tests/test_cpfe_jacobian_finite_difference.py
- tests/test_cpfe_permutation_invariance.py
- tests/test_cpfe_parameter_identifiability.py
- tests/test_u046_model_lock.py
- tests/test_u047_no_target_access.py
- tests/test_u047_prediction_schema.py

---

## 12. 时间安排与并行关系

| 时间 | 主任务 | 并行任务 | 交付检查点 |
|---|---|---|---|
| Day 1–2 | U042 来源冻结 | U044 建立来源清单 | 原件哈希和 Figure 4 crop |
| Day 2–4 | U043 A/B 独立数字化 | U045 数学规格审查 | 14 点双提取 |
| Day 3–6 | U044 重叠审计 | U045 求解器实现 | 来源独立性初判、单/双金属测试 |
| Day 6–10 | U045 14 金属与 Jacobian 测试 | U049 文献搜寻 | 模型可执行性裁决 |
| Day 10–11 | U046 预注册和冻结 | 独立审计 | MODEL_LOCK |
| Day 12 | U047 单次预测 | Data custodian 保管目标 | 预测先锁定 |
| Day 13–15 | U047 解盲评分、U048 结案 | U049 更新 | 最终证据矩阵 |

若 U045 的 ligand-specific 参数不可得，Day 10 的决策点直接将 U047 标记为 BLOCKED，不通过 U040 目标值反拟合来“救活”预测。

---

## 13. 备案与不同预期

| 情形 | 判定 | 后续动作 |
|---|---|---|
| 正文/ESI 二进制保存成功，哈希通过 | U042 PASS | 进入数字化 |
| 只能在线读取，不能保存原件 | U042 PARTIAL | 保留来源核实，不宣称哈希冻结 |
| 14 点均可清楚识别，A/B 一致 | U043 PASS | 进入来源审计和模型冻结 |
| 部分点重叠、模糊或元素身份不明 | U043 BLOCKED | 获取更高分辨率图或作者数据；不插值伪造 |
| 发现原始数据继承/重复 | U044 FAIL | 从外部验证集排除，保留文献比较用途 |
| 仅作者独立、数据链不明 | U044 PARTIAL | 不宣称完全独立 |
| M1 逐金属质量衡算和测试通过 | U045 CODE PASS | 继续参数可识别性审查 |
| 数学实现通过但参数不可识别 | U045 MODEL BLOCKED | 报告模型尚不能作 U040 盲预测 |
| 需要用 U040 D 值拟合 K_i 或偏置 | U046 FAIL | 只能作为拟合案例，不是外部预测 |
| 所有门禁通过且 CPFE 胜过预注册基线 | U047 PREDICTIVE SUPPORT | 只支持固定条件、DGA 家族内的该来源级测试 |
| 所有门禁通过但 CPFE 输给基线 | U047 NEGATIVE RESULT | 保留失败结果，不在解盲后调参 |
| 数字化误差与测量误差大到无法区分模型差异 | U047 INCONCLUSIVE | 不升级证据，优先改善来源数据 |
| U040 通过但仍无非 DGA 全序列 | CEIL-2 PARTIAL | 仍不能声称跨家族泛化 |
| U040 通过但没有进料扰动 | UT07 NOT_TESTED | 继续寻找真正的扰动数据 |

---

## 14. 最终成功标准

PLAN U 2.1 的成功不是“必须预测正确”，而是以下流程完整且可复核：

1. 原文与 ESI 有本地原件和哈希；
2. Figure 4 形成 14/14 双重独立数字化数据；
3. 每个值有来源、坐标、标定和误差记录；
4. U040 数据独立性判定有明确证据和边界；
5. 新 M1 求解器通过逐金属、物料衡算、Jacobian 和可识别性测试；
6. 若可预测，模型参数和预测流程在解盲前冻结；
7. 若不可预测，明确记录阻断原因，不用目标数据拟合来伪造外部预测；
8. U047 只执行一次正式盲预测；
9. 独立审计员可从原始 PDF、数据和代码复现关键结果；
10. UT01–UT07、CEIL-1/2/3 仅按实际检验内容更新。

### 强证据的长期门槛

- U040 若独立，可成为第三个完整 Ln 来源候选，但它仍是 DGA 家族。
- 形成跨 ligand-family 证据，还需要独立非 DGA 家族的全 Ln 数据，并完成同样的盲预测审计。
- 验证 UT07，仍需要至少三个独立金属进料扰动方向，并在每个方向测量所有金属 D。
- 分离 C1/C2，仍需要同一化学体系中同时测浓度平台和结构/水共萃取。

**因此，U040 是一次重要的来源级外部验证机会，不是整个 CPFE 理论的终局实验。**

---

## 15. 执行纪律

- 不覆盖 U032、U039、U040 和 U041 的历史文件。
- 不改写既有 SHA256 记录来掩盖变化；新版本新增哈希。
- 不把单次测量误差当成重复实验标准差。
- 不把数字化点当成原始仪器读数。
- 不把作者独立当成数据独立。
- 不在模型看到目标值后改参数，再称为盲预测。
- 不将一个 14 元素序列误当成 14 个独立来源。
- 所有负结果、阻断和未解决问题都进入报告。
- 只有通过相应 Gate 才允许推进下一工作包。

**当前状态：U042–U049 均为 PLANNED；U040 来源审计 PR #1 仍独立存在，未在本计划中被合并或覆盖。**
