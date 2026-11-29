# 物种图与金属对分离证据图（speciation map）

提交者：chemistry（chem） | 日期：2026-11-28 | 关联任务：CHEM-01（t4）

## 边界与证据分级（务必先读）

- 本文件只整理**水相/有机相主要物种类型**与**配位偏好差异的可能来源**，不给出任何未经原文核数的常数。
- 每条"物种类型"都来自项目内种子知识（`knowledge/`）或理论文件（`theory/`）。**种子知识是"基础理论与研究导向整理，v0.1；非新实验结果"**（`knowledge/02-distribution-selectivity.md:19` 边界段格式一致），按 `standards/EVIDENCE_STANDARDS.md` 属 `DERIVED/REVIEW` 类，不能当作实验观测。
- **目前没有任何一个金属对拿到过原文表/图/页级别的定位数值。** 下面每条都按"已定位入口（DOI 级）/未取数"标出。
- `UNRESOLVED` = 预期属性能写，但无任何已核证据支撑其方向与大小；不得以此为据写 pilot。

## 1 稀土（La–Lu、Y、Sc，Pm 除外）

**目标金属对候选**（`knowledge/07-lanthanides.md:11`）：Pr/Nd（轻）、Tb/Dy（重）、Nd/Dy（非相邻，工业意义）。首轮排除 Pm（放射性，`:5`）。

### 1.1 已知物种类型
- 水相：Ln³⁺ 水合离子 \([Ln(H_2O)_n]^{3+}\)；可水解生成羟基物种；可形成氯/硝/硫/碳酸配合物；高 pH 可沉淀氢氧化物（`knowledge/04-speciation.md:5,13`；`theory/03-aqueous-speciation.md:27-53`）。
- 有机相：与酸性有机磷/螯合萃取剂形成的电中性 \(ML_n\) 型配合物；阴离子交换型需定义 \(Q^+[ML_{z+1}]^-\)（`theory/04-extraction-mechanisms.md:5-23`）。
- 需单独处理非 +3 价态：Ce(IV)、Eu(II)、Yb(II)（`knowledge/07-lanthanides.md:5`；`theory/05-coordination-hydration.md:47`）。**价态不同即不可与 Ln³⁺ 直接配对**，否则配对标签无效。

### 1.2 配位偏好差异的来源
- 镧系收缩：同一配位数下离子半径单调减小，但**可能伴随配位数变化或非单调效应**，单调半径趋势不能直接外推到相邻对（`knowledge/07-lanthanides.md:7,9`）。
- 半径、水合、萃合物构型与熵差异共同作用（`:9`）。
- Shannon 半径只能统一"价态+配位数+自旋+半径定义"后使用；晶体半径不等于水合半径（`:7`；`references/REFERENCES.md:18` R12；`theory/05-coordination-hydration.md:15-21`）。
- 相邻对的选择性来自细微差异（`:9`）→ 教学公式层的 \(s=\log D_A-\log D_B\) 可用，但数值必须同条件实测（`theory/01-material-balance.md:23-27`）。

### 1.3 可定位文献入口（DOI 级，未取数）
- R03 Xie 等，*Miner. Eng.* 2014，稀土萃取综述（`references/REFERENCES.md:9`）。
- R04 JPCA 2017，重稀土+有机磷：**二聚解离、酸电离、配位三者贡献的量子化学研究**（`:10`）——直接对 T04.01–T04.02 的物种假设提供机制侧入口。
- R05 JACS Au 2025，构型搜索对镧系选择性预测的重要性（`:11`）。
- R11 JACS 2026，holdback agent + D2EHPA，Nd/Eu/Dy/Ho（`:17`）。
- R12 Shannon 1976 离子半径表（`:18`）——**这是当前最接近"可取表位"的任务**。

### 1.4 状态
**UNRESOLVED（除半径表任务外）**：具体 Pr/Nd、Tb/Dy、Nd/Dy 的同条件 D、s、pH50 与真实物种数均无已核数值。半径方向（Pr>Nd>Tb>Dy 半径单调变小）本身是教科书级陈述，可作为**假设**而非观测。

## 2 Co/Ni

### 2.1 已知物种类型
- 水相：Co²⁺/Ni²⁺ 水合离子（八面体近似）；不同自旋态（Ni²⁺ 常高自旋 S=1，Co²⁺ 可高/低自旋）；可水解及形成卤/硫配配合物（`knowledge/08-critical-metal-pairs.md:9`；`theory/05-coordination-hydration.md:5-13`）。
- 有机相：酸性有机磷（D2EHPA、Cyanex 272 家族）或螯合萃取剂的电中性二价配合物（`knowledge/08-critical-metal-pairs.md:9`；`theory/04-extraction-mechanisms.md:5-11`）。
- 关注氧化态：Co(II)/Co(III) 在实际体系需确认，不可默认二价（`theory/05-coordination-hydration.md:47`）。

### 2.2 配位偏好差异来源
- d 电子数、自旋态、CFSE 差（Co²⁺ d⁷ 高自旋 CFSE≈8 Dq vs Ni²⁺ d⁸ ≈12 Dq）→ **这是理论层的差异来源假设**（`theory/05-coordination-hydration.md:5-13`）。
- 第一水置换步骤已有人用 Cyanex 272 与 D2EHPA 做过计算（R10），但**明确不得泛化到其他体系**；"BTP/BEP"系本项目早期误述，已由 Lead 于 2026-11-27 更正并撤回，引用时请以此为准（`knowledge/06-coordination-hydration.md:11`；`references/REFERENCES.md:16`）。
- 开壳层、动力学与混合竞争被列为主要不确定性（`knowledge/08-critical-metal-pairs.md:9`）。

### 2.3 可定位文献入口
- R10 PCCP 2026，Cyanex 272 与 D2EHPA 的 Co²⁺/Ni²⁺ 逐步水置换热力学（`references/REFERENCES.md:16`）。
- R02 CSR 2014 机制综述（阳/阴离子与盐转移，`:8`）。

### 2.4 状态
**UNRESOLVED**：Co/Ni 的真实 D/s 数值、CFSE 对选择性的定量贡献均无已核数据；R10 的结论不可跨萃取剂家族移植。

## 3 Li/Mg

### 3.1 已知物种类型
- 水相：Li⁺、Mg²⁺ 水合离子；盐湖高离子强度介质（Cl⁻、SO₄²⁻ 共存）（`knowledge/08-critical-metal-pairs.md:10`；`theory/05-coordination-hydration.md:15-21`）。
- 有机相：Li/Mg 与螯合或 Crown/离子载体类萃取剂的配合物；**竞争"识别与竞争传输"是目标而非既定结论**（`knowledge/08-critical-metal-pairs.md:10`）。
- 主要难点是不同价态（1 vs 2）导致的计量不可通约（`:10`；`theory/02-thermodynamic-foundations.md:19-29`）。

### 3.2 配位偏好差异来源
- 电荷密度与脱水代价差异（Li 脱水代价高，静电占优；Mg 更倾向多齿/氧供体）（`knowledge/08-critical-metal-pairs.md:10`）。
- **高离子强度下活度模型适用性存疑**：Davies 仅低至中等 I 粗估，须 SIT/Pitzer 且有参数（`theory/03-aqueous-speciation.md:43-49`；`knowledge/04-speciation.md:11`）。

### 3.3 可定位文献入口
- R02 CSR 2014（盐湖体系的相转移机制综述入口，`references/REFERENCES.md:8`）。
- 无 Li/Mg 专属检索条目 ⇒ 见 `references/REFERENCES.md:32-35` 的补充检索队列，需新建检索任务。

### 3.4 状态
**UNRESOLVED**：无任何 Li/Mg 同条件 D/s 已核数值。该对差异**化学上有理由**，但文献覆盖尚未建立。

## 4 Cu/Ni

### 4.1 已知物种类型
- 水相：Cu²⁺（d⁹，强 Jahn–Teller 畸变八面体/四方配位）与 Ni²⁺（d⁸，近八面体）；两者价态相同为二价，但**几何状态差异是主要混淆源**（`knowledge/08-critical-metal-pairs.md:11`；`theory/05-coordination-hydration.md:5-13,41`）。
- 有 Cu(I)/Cu(II) 情形时须先确认氧化还原环境与配位环境，Nernst 电位不等于萃取自由能（`theory/05-coordination-hydration.md:47`）。

### 4.2 配位偏好差异来源
- Jahn–Teller 使 Cu²⁺ 偏好四方/畸变几何，Ni²⁺ 保持较高对称性；配体结构-选择性关系可能被氧化态/几何差异解释掉，不能归因于单一"配体-金属"效应（`knowledge/08-critical-metal-pairs.md:11`）。
- 需排除"配体结构 vs 选择性"混淆：同条件、同几何假设才有意义。

### 4.3 可定位文献入口
- R02 CSR 2014（`:8`）；R10 PCCP 2026 是 Co/Ni 类似物家族的方法学参考（`:16`）。
- 无 Cu/Ni 专属检索条目 ⇒ 补充检索队列（`references/REFERENCES.md:32-35`）。

### 4.4 状态
**UNRESOLVED**：无 Cu/Ni 同条件 D/s 已核数值。优先级建议低于其他对（概念清晰但数据更缺）。

## 5 Ga/In

### 5.1 已知物种类型
- 水相：三价 Ga/In；酸性介质下水解；**氯络合是关键**（\(GaCl_4^-\)、\(InCl_4^-\) 等类型，`theory/03-aqueous-speciation.md:27-33`；`theory/04-extraction-mechanisms.md:21-23`）。
- 有机相：氯络阴离子与有机阳离子 \(Q^+\) 的离子对萃取，或螯合型电中性物种（`theory/04-extraction-mechanisms.md:21-23`）。
- 主要不确定性就是**水相物种差异 vs 有机相分配差异的归因**（`knowledge/08-critical-metal-pairs.md:12`）。

### 5.2 配位偏好差异来源
- 同为 +3 但半径与软硬度不同（Ga 较小较硬，In 较软较大）；酸度/氯浓度改变主物种分布。
- 必须显式建模 \(B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j\)，否则 D 的条件常数不可比（`theory/03-aqueous-speciation.md:27-33`）。

### 5.3 可定位文献入口
- R02 CSR 2014（阴离子/离子对机制，`references/REFERENCES.md:8`）。
- 无 Ga/In 专属检索条目 ⇒ 补充检索队列（`references/REFERENCES.md:32-35`）。

### 5.4 状态
**UNRESOLVED**：无 Ga/In 已核数值。同价态使它比 Li/Mg 更适做恒等式级配对测试，但缺数据。

## 6 Pd/Pt

### 6.1 已知物种类型
- 水相：\(PdCl_4^{2-}\)、\(PtCl_6^{2-}\) 等氯络阴离子（酸性氯化物介质）；氰/硫/胺体系另计（`theory/04-extraction-mechanisms.md:21-23`）。
- 有机相：阴离子交换（\(QX_o+[MX_{z+1}]^-_a⇌Q[MX_{z+1}]_o+X^-\)）（同上）。
- 价态：Pd(II)/Pd(IV)，Pt(II)/Pt(IV) 都可能，须按实际络合物定义 Nernst 电位，不可默认（`theory/05-coordination-hydration.md:47`）。

### 6.2 配位偏好差异来源
- Pd/Pt 偏软，硫供体值得考虑，但 **HSAB 只给定性倾向，不能单独预测选择性**（`knowledge/06-coordination-hydration.md:7`）。
- 动力学慢、络阴离子种类多，平衡未必在实验时标内达到（`knowledge/08-critical-metal-pairs.md:13`）→ 与 T09 的动力学判据直接相关。

### 6.3 可定位文献入口
- R02 CSR 2014（`:8`）。无 Pd/Pt 专属检索条目 ⇒ 补充检索队列。

### 6.4 状态
**UNRESOLVED**：无 Pd/Pt 已核数值。该对主要风险是"动力学未达平衡"造成假选择性。

## 7 跨对通用提示（写 pilot 前必读）

1. **同条件是前提**：金属/配体/酸度/离子强度/温度/相体积比六项必须一致（`theory/01-material-balance.md:23-27`；`knowledge/02-distribution-selectivity.md:11`）。
2. **单金属实验只给 proxy**，不等于混合竞争选择性（`theory/01-material-balance.md:27`）。
3. **物种归类只影响假设，不影响可用性判定**：本文件所有"物种类型"都来自种子知识与理论推导，属假设层，不可引作已观测物种。
4. **优先补表位**：R12 Shannon 半径表（配位数/价态/自旋三要素齐全）是最先可取数的文献目标。
5. 本文件未写入任何 DOI 的表/图/页级摘录，因此任何 metal-pair 结论在校审后仍应为 `UNRESOLVED`，直到 `literature/` 报告落地。

[返回工作目录](../../README.md)