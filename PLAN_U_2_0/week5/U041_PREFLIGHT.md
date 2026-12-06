# U041 预检更新：U040 原文已恢复，但数字化与模型门槛仍未通过

**状态：SOURCE VERIFIED / DIGITIZATION PENDING / INFERENCE BLOCKED**  
**日期：2026-12-06**

## 1. U040 来源恢复结果

正文 PDF 与 ESI 已通过可读取的网页 PDF 文本及页面渲染检查。Figure 4 已核实为：

- 印刷页 4622（PDF 第 5 页，0-based index 4）
- 黄色空心菱形 = syn-Et-Me-TDDGA 5A
- La–Lu（不含 Pm）14 个 Ln
- D vs inverse ionic radius，固定 7.4 M HNO3
- 实验条件、D 定义、单次测量与 ±5% 适用区间已从正文核实

完整来源审计见 `PLAN_U_2_0/week5/U040_SOURCE_AUDIT.md`（SHA256 `921544983fdd53cd232de9cb3a75bcdaeb0952d81ad0bd35964aa9d34e051602`）。

**重要纠正：Figure 4 是固定酸度下的 14 点镧系序列，不是 D–HNO3 曲线。**

## 2. 当前尚未完成的数据工作

- ESI 的 Table S1 只有 Am/Cm 数据，没有 Ln 的数值表。
- 14 个 Ln 的 D 值只能从正文 Figure 4 数字化。
- 正文/ESI PDF 二进制未成功保存到本地，未计算原件 SHA256；网页读取和页面渲染不等于完成可复现图像提取。
- 尚无可审计的逐点 pixel x/y、轴标定、标定残差、双重数字化差异或数字化不确定度。
- 因此本轮不创建带有推测数值的目标 CSV，也不使用视觉估读值进行模型拟合。

## 3. 来源独立性

U040 作者列表与 Liu2022 作者列表没有共同作者；U040 引用 Liu2022 的背景文献，不等于数据继承。U040 的配体与条件与 Liu2022 表格条件不同。但 Flores2022 的作者/数据谱系比较、14 点数值指纹、MolGen 重叠审计仍未完成。

U040 属于 DGA 家族。即使最终确认其为第三个独立全序列来源，也不能直接宣称跨 ligand-family 泛化。

## 4. CPFE 推理门槛审计

1. `cpfe_m1.py` 是通用 M1 solver，需要外部提供 `stoich`、`logK`、`theta` 与库存函数；未见 Et-Me-TDDGA 5A 的冻结参数。
2. `pe_g218_week4_cpfe_v2.py` 是候选报告生成器，不是推理管线。
3. 现有 LOSO 的 `logD_test = a·logD_train + b` 每折都用完整留出来源的 14 个元素拟合 a/b；这是来源间事后映射，不是第三个配体的锁箱预测器。
4. 现有 frozen split 只有两个全序列来源；U040 虽可能成为第三来源，但仍属 DGA family。

**新增代码阻断：** 静态检查 `cpfe_m1.py` 发现 `feed_aq` 未进入求解/物料衡算，`state()`/`predict_logD()` 返回标量 D，`jacobian()` 将同一标量差广播到所有 feed 行。因此该实现并未提供逐金属 14 维响应预测。尚未运行时复测或修复。

**结论：当前不存在冻结且可用于 U040 的 ligand-specific CPFE 推理资产；现有 M1 实现本身也不能提供 14 金属预测。U041 预测不得执行。**

## 5. 本轮状态

| 工作 | 状态 |
|---|---|
| 原文 PDF / ESI 可读取 | DONE |
| Figure 4 目标曲线身份与 14 Ln 序列 | VERIFIED |
| 实验条件 / D 定义 / 单次测量 / ±5% 适用区间 | VERIFIED |
| SI 无 Ln 数值表 | VERIFIED |
| U040 vs Liu2022 作者层面 | DONE |
| U040 vs Flores2022 / MolGen 数值谱系 | OPEN |
| 本地 PDF / ESI SHA256 | NOT DONE |
| Figure 4 双重数字化 | NOT DONE |
| CPFE ligand-specific 冻结推理管线 | NOT AVAILABLE |
| U041 锁箱预测 | NOT RUN |

## 6. 解锁条件

1. 保存正文 PDF、ESI 与 Figure 4 原图裁剪并计算 SHA256。
2. 两次独立数字化黄色空心菱形 14 点，保留 pixel 坐标、轴标定、残差与不确定度。
3. 与 Liu2022、Flores2022、Gergoric2017、MolGen 做来源谱系与数值指纹审计。
4. 建立并冻结真实的 Et-Me-TDDGA 5A CPFE 输入参数和推理入口。
5. 通过来源独立性、family gate、推理 gate 后，才可进行一次盲预测。
