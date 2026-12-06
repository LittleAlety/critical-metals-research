# U040 原文与 Figure 4 来源审计

**状态：SOURCE VERIFIED / FIGURE VALUES NOT YET DIGITIZED / U041 PREDICTION BLOCKED**  
**审计日期：2026-12-06**  
**DOI：** `10.1039/d2nj05663a`  
**许可：** 正文为 CC BY 3.0。复用图像/数据时须按原文要求正确署名。

## 1. 本次实际读取的来源

- 正文 PDF（10 个 PDF 页面；印刷页码 4619–4627）：  
  `https://ris.utwente.nl/ws/portalfiles/portal/349808629/d2nj05663a.pdf`
- RSC 正文页面：  
  `https://pubs.rsc.org/en/content/articlelanding/2023/nj/d2nj05663a`
- 补充材料 ESI（8 页）：  
  `https://www.rsc.org/suppdata/d2/nj/d2nj05663a/d2nj05663a1.pdf`
- UTwente 研究输出记录：  
  `https://research.utwente.nl/en/publications/synthesis-and-evaluation-of-new-modified-diglycolamides-with-diff/`

本轮通过可读取的网页 PDF 文本与 PDF 页面渲染检查了正文及 ESI。**PDF 二进制没有成功下载到本地工作目录，因此没有计算正文 PDF 或 ESI 的 SHA256；不能声称已冻结本地原件哈希。** 图像数字化所需的可重复源文件仍需保存本地副本并哈希。

## 2. Figure 4 的身份与数据形态：已核实

正文印刷页 **4622**（PDF 第 5 页，0-based 页索引 4）Figure 4：

- 图题：Ln（不含 Pm）、Am、Cm 的 distribution ratios 随 inverse ionic radius 变化。
- 条件：`7.4 mol L−1 HNO3`；实验条件沿用 Figure 2。
- 横轴：`1/radius / Å−1`。
- 纵轴：distribution ratio `D`，对数刻度。
- 开放符号代表 Ln；实心符号代表 Am/Cm。
- 图例中黄色空心菱形是 **syn-Et-Me-TDDGA 5A**；黑色空心方块是 anti-Et-Me-TODGA 4B；蓝色空心圆及紫色叉号是 dipropyl 对照。
- 目标序列是 14 个 Ln：La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu。Pm 明确排除。
- 正文说明 Et-Me-TDDGA 5A 与 anti-Et-Me-TODGA 4B 可见 octad effect；每个 octad 含 8 个元素，Gd 在两段中重复计入。

**因此，U041 的候选目标确实是 Figure 4 黄色空心菱形的 14 点固定条件序列，而不是 D 随酸度变化的曲线。**

## 3. 实验条件：由正文 Figure 2 caption 与 Methods 交叉核实

| 项目 | 原文可支持的值 |
|---|---|
| 有机相萃取剂 | 0.1 mol L−1 DGA |
| 有机相稀释剂 | n-dodecane |
| 水相金属 | Ln（不含 Pm）及其他筛选金属，各 1 × 10−5 mol L−1 |
| Figure 4 酸度 | 7.4 mol L−1 HNO3 |
| 相体积 | 水相与有机相等体积；Methods 给出各 500 μL |
| 相比 | O:A = 1:1 |
| 接触时间 | 30 min（Figure 2 caption） |
| 温度 | 22 °C |
| 振荡 | 2200 rpm |
| 离心 | 5 min |
| 稳定元素检测 | ICP-MS（PerkinElmer NexION 2000C） |
| D 定义 | `[M]org/[M]aq` |

Figure 4 的酸度来自其图题；其余实验条件由 Figure 2 caption 明确指向并由 Methods 说明。不得将图 6 的 ligand concentration 0.1–0.5 M 误套到 Figure 4。

## 4. 测量次数与不确定度

正文 Results and discussion 明确说明 distribution ratios 来自 **single measurements**。Methods 进一步说明：

- `0.01 ≤ D ≤ 100`：不确定度为 **±5%**；
- 更低或更高的 D：不确定度更大；
- 该描述不是重复实验的标准差，也不是 Figure 4 每个点的独立置信区间。

Figure 4 未见逐点数值表或明确误差棒。数字化误差必须与作者报告的测量不确定度分开记录，不能合并或重复计算。

## 5. ESI 检查：没有 Ln 数值表

ESI 共 8 页。其目录及正文显示：

- Table S1：Am(III)、Cm(III) 的 D 与 SF；
- Fig. S1：Am/Cm 随 HNO3 的 D，且数据在 Table S1；
- Fig. S2–S4：Zr、Mo、Ru 随 HNO3 的分配比；
- 其余内容主要为新化合物表征数据。

**ESI 没有给出 Figure 4 的 14 个 Ln 目标 D 数值表。** 所以 14 点数值只能由正文 Figure 4 图像数字化，不能从 Table S1 或其他 SI 图表替代。

## 6. 来源独立性与训练数据重叠：部分核实

### 已核实

- U040 论文作者：Laura Diaz Gomez、Andreas Wilden、Dimitri Schneider、Zaina Paparigas、Giuseppe Modolo、Maria Chiara Gullo、Jurriaan Huskens、Willem Verboom。
- Liu2022 的训练 CSV 作者/来源说明对应 Y. Y. Liu、C. Zhao、Z. B. Liu 等；与 U040 作者列表没有共同作者。
- U040 参考文献 18 确实引用 Liu et al., RSC Advances 2022；该引用在正文引言中用于背景讨论。**引用关系本身不等于数据继承，也不能单独证明无数据重叠。**
- U040 的目标配体是 Et-Me-TDDGA syn（5A），是 DGA 骨架上的 ethyl-methyl 取代、特定立体异构体。
- U040 体系条件（0.1 M DGA / n-dodecane / 7.4 M HNO3）与 Liu2022 CSV 所记录的 LI/LII 条件（3 M HNO3、40/60 n-octanol/kerosene、0.024 M ligand、3 mM Ln）不同。
- U040 属于 **DGA 家族**。它不是一个新的非 DGA 配体家族留出。

### 尚未核实

- 与 Flores2022 全部作者/原始数据的逐项核对尚未完成。
- 未对 U040 Figure 4 数字化后的 14 个 D 值执行数值指纹比对。
- 未取得完整训练文件的本地快照及其所有上游原始来源，因此不能作“无数据继承”的最终裁定。
- 作者层面独立不能替代实验记录、数值指纹与上游来源核验。

**当前判定：作者层面对 Liu2022 独立；数据层面未完成；与 CPFE 训练源的记录级重叠审计仍 OPEN。**

## 7. CPFE 执行资产审计：U041 当前不能合法执行锁箱预测

已检查以下仓库资产：

- `PLAN_U/december_sprint/outputs/U032/cpfe_m1.py`
- `scripts/pe_g218_week4_cpfe_v2.py`
- `PLAN_U/december_sprint/outputs/U039/CPFE_V1_CANDIDATE.md`
- `PLAN_U_2_0/week4/CPFE_V2_CANDIDATE.md`
- `PLAN_U_2_0/week4/FROZEN_SPLIT_DECLARED.md`
- `PLAN_U_2_0/week4/frozen_split.csv`
- `PLAN_U/december_sprint/outputs/U038/LOSO_ROUND_DONE.md`

发现：

1. `cpfe_m1.py` 是通用 M1 数值求解器，调用时必须外部提供 `stoich`、`logK`、`theta` 及酸/其他库存函数。它本身没有定义 Et-Me-TDDGA 5A 的 ligand-specific 参数。
2. `pe_g218_week4_cpfe_v2.py` 是 CPFE v2 候选报告/证据矩阵生成器，不是训练或推理管线。
3. 当前已报告的 LOSO 是 `logD_test = a·logD_train + b` 的两参数来源间映射。每折的 `a,b` 都用整个被留出来源的 14 个元素拟合，故它是事后来源映射/可迁移性诊断，不能作为对第三个来源的预先锁定预测器。
4. 当前冻结切分只有两个独立全序列来源（Liu2022、Flores2022），严格外部预测门槛要求至少三个独立全序列来源，且优先不同 ligand family。
5. U040 是候选第三个全序列来源，但仍属 DGA family；即使确认其数据独立，也不能据此宣称跨 ligand-family 泛化。

**结论：当前没有经冻结、可直接用于 U040 的 CPFE v2 推理参数包/预测管线。禁止把通用 M1 求解器或双来源 LOSO 拟合包装成 U041 外部预测。**


## 7A. M1 求解器的逐金属响应实现审计（新增阻断）

对 `PLAN_U/december_sprint/outputs/U032/cpfe_m1.py` 进行静态代码检查后，发现：

1. `M1Solver.solve()` 将 `feed_aq` 转为数组，但之后没有在求解、物料衡算或状态计算中使用它。
2. `state()` 通过 `logsumexp(logK + stoich * ln(l))` 汇总状态，返回单一标量 D；`predict_logD()` 对该标量取 log10，并不返回逐金属的 14 维 D 向量。
3. `jacobian()` 以 `feed_aq.shape[0]` 创建多行矩阵，但由于基准与扰动预测都是标量，差值被广播到各行；这不是金属特异的响应 Jacobian。
4. 因此当前实现不能支持其注释所暗示的逐金属共享配体响应矩阵；至少在这份已审查实现中，不能把 `feed_aq` 当作 14 个 Ln 的独立进料并声称得到 14 个金属预测。

**这是静态代码审计发现，尚未执行运行时回归测试。** 本轮没有修改求解器，也没有尝试以补丁掩盖该结构问题。需要先明确模型的状态/金属双重索引、每个金属的平衡常数与进料质量衡算，再添加 1 金属解析基准、2 金属耦合测试、14 金属向量维度测试、有限差分 Jacobian 对照和质量守恒测试。

## 8. 本轮交付状态

| 工作 | 状态 |
|---|---|
| 正文 PDF 可读取、Figure 4 页面渲染 | DONE |
| SI 可读取并检查其表/图目录 | DONE |
| Figure 4 曲线身份、14 个 Ln、坐标轴、酸度 | VERIFIED |
| Figure 2 / Methods 实验条件 | VERIFIED |
| D 定义、单次测量、测量不确定度 | VERIFIED |
| SI 中不存在 Ln 数值表 | VERIFIED |
| U040 与 Liu2022 作者层面比较 | DONE |
| 与 Flores2022 作者/数据逐项审计 | OPEN |
| 正文 PDF/ESI 本地保存与 SHA256 | NOT DONE |
| Figure 4 14 点可复现数字化、双人复核 | NOT DONE |
| 14 点数值指纹与冻结训练源/MolGen 比对 | NOT DONE |
| Et-Me-TDDGA 5A 的 CPFE 参数化/冻结推理管线 | NOT AVAILABLE |
| U041 锁箱预测 | **NOT RUN** |

## 9. 解锁步骤

1. 将正文 PDF 和 ESI 二进制保存到项目的原始来源目录，记录下载 URL、访问时间、许可、文件字节数和 SHA256；不得覆盖原 U040 检索记录。
2. 从正文 PDF 提取 Figure 4 原始图像，记录 PDF 页索引 4 / 印刷页 4622 / 图号 4，并保存 crop 的 SHA256。
3. 由两次独立数字化提取黄色空心菱形的 La–Lu（不含 Pm）点，保存原始 pixel x/y、轴标定点、标定残差、D/logD、数字化差异与不确定度；图上 Am/Cm/Y 不纳入目标序列。
4. 核实横轴 inverse-radius 的引用数据（正文 ref. 38/39），保留图上坐标和引用半径两种表述，不擅自替换成 Shannon 半径。
5. 将数字化值与 Liu2022、Flores2022、Gergoric2017、MolGen 及 CPFE frozen split 执行作者、配体、条件、来源谱系与数值指纹分层审计。
6. 建立真正冻结的 ligand-specific CPFE 参数与推理入口（或承认模型尚不具备外部预测能力）；锁定参数/代码/预处理哈希后，才考虑单次盲预测。
7. 只有数据独立性、family gate、模型推理 gate 全部通过，才能报告 U041 预测分数；否则只报告来源数字化数据与适用边界。

## 10. 主要原文定位

- 正文 PDF：Figure 4，印刷页 4622；PDF page index 4。
- 正文 PDF：Figure 2 caption，印刷页 4621–4622。
- 正文 PDF：Results and discussion 的单次测量说明，印刷页 4621。
- 正文 PDF：Solvent extraction / Procedures and analytics，印刷页 4625–4626。
- 正文 PDF：不确定度说明，印刷页 4626。
- ESI：Table of Contents 与 Table S1 / Fig. S1–S4，ESI PDF pages 2–6。

**审计边界：本报告仅确认来源和实验元数据、指出模型执行门槛；不含 Figure 4 的 14 点 D 数值，不含 U041 预测结果。**
