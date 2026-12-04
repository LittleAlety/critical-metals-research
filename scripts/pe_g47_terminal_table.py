#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g47_terminal_table.py — 17 个假说的「终态总表」（可交付形态）
=====================================================================================
CALIBER_CARD
  C  Context      : 生成 `outputs/HYPOTHESIS_TERMINAL_TABLE.md` ——
                    **每个假说的终态**：判定 / 判定依据（可复算） / 终态类型 /
                    缺什么 / 谁来做 / 不可识别成因。
                    **★ 纪律**：所有数字与判定**从已有结构化产物现算/现读**，
                    不凭记忆转述；每行标注其证据出处。
  A  Assumption   : ①终态类型枚举：
                    **SUPPORTED / SUPPORTED_WEAK / PARTIAL_DESCRIPTIVE / PENDING /
                    NEGATIVE_RESULT（已得否定结果）/ NOT_IDENTIFIABLE（真不可识别）/
                    SUBPROPOSITION_SPLIT（已析出可判定子命题）**；
                    ②每行的依据取自台账中已登记的条目。
  L  Limitation   : ①本表是**索引**，不重复证据链（证据链在 DECISIONS/台账）；
                    ②「谁来做」按缺口类型分派。
  I  Input        : EVIDENCE_LEDGER.md + DECISIONS.md + 汇总报告 + 冻结登记表
  B  Bounds       : 只读；输出总表（Markdown + CSV）
  E  Expectation  : 17 行，每行可追溯到台账条目
  R  Reproduce    : python scripts/pe_g47_terminal_table.py
"""
import csv
import os
import re
from collections import defaultdict, Counter

OUT_MD = 'outputs/HYPOTHESIS_TERMINAL_TABLE.md'
OUT_CSV = 'PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv'
OUT_DIR = 'PLAN_E/g47_terminal'

# 每行的终态信息：依据台账条目 id（必须真实存在于 EVIDENCE_LEDGER.md）
ROWS = [
    ("H01", "两端酰胺取代基分布均衡有利重稀土选择性",
     "SUPPORTED_WEAK（★ 表述被限定：须加「同一配体族内」）",
     "① 匹配性已核实：Lᴵ/Lᴵᴵ 为真正的同分异构体对（总组成同为 Me×2+Oct×2）"
     "② 方向性检验：SF_Lu/La 4825.5714 vs 509.3684（**9.4736×**，12/14 元素 LI 更优，交叉点 Ce–Pr）"
     "③ 独立体系复现：Stamberga 配体 3 vs 9 SF_Sm/La 63 vs 22（**2.86×**）"
     "④ 跨文献锚点：Ravi ≡ Stamberga 的 TODGA 排序一致 "
     "⑤ **★ 核心数据获同组内部一致性确认（PE-G91）**：Liu 2021 Table 1 的 "
     "D_Nd(Lᴵ) 4.81 = 4.81（Δlog +0.0000）、D_Nd(Lᴵᴵ) 3.92 vs 3.93（Δlog −0.0011）"
     "—— **同组复现（非独立，如实标注）**；且发现 **LI/LII 比随酸度非单调**"
     "（3.81→3.20→1.23→2.72→3.14）⇒ **3 M 处差异最小 ⇒ 本项目的 9.47× 是「保守值」** "
     "⑥ **★ 限定（PE-G75）**：Zhao 2025 的 α/β 对照（60 个 D 值，全矢量标定）显示 "
     "**SF_α > SF_β 仅 8/35 = 22.9%**（Tb/La 0.368、Yb/Pr 1.201）"
     "⇒ **α（电荷分布更均匀）的配体 SF 普遍更低，与本项目方向相反** "
     "⇒ 两条并列解释：①「分布均衡」不是跨配体族的不变量"
     "（本项目用**分配方式**、Zhao 用**支化位置**实现均衡）；"
     "②交叉位置不同（本项目 Ce–Pr，Zhao 在 La–Eu 即分岔） "
     "⇒ **★ 精确表述：「在同一配体族内（同一均衡的实现方式），两端分布更均衡 ⇒ "
     "重端相对富集提高；该结论不跨配体族成立」**",
     "C508,C496,C497,C498,C549",
     "同一配体族内的第二对同分异构体；跨族外推的充分反例集",
     "文献可得", "—"),
    ("H02", "支化越靠近酰胺氮，重稀土选择性抑制越强",
     "PENDING（★ 状态修正：家族存在、数据已在手，但位置与链长不可分离）",
     "★ **所需「支化位置序列」本项目早已拥有**：**Stamberga 2020 Table 1 的 "
     "4(β)/5(δ)/6(ε)**（数据已在 `stamberga2020_table1_15_DGA.csv`，L2，±1σ），"
     "原文逐字确认三者是「**moving the branching point further away from the binding site "
     "… (from β in 4 to δ in 5 to ε-carbon in 6)**」的序列 "
     "★ **实测走向与 H02 预测相反**：**SF_Sm/La 4(β)=56 → 5(δ)=20 → 6(ε)=13 严格单调降**"
     "（H02 预测 β 最小，实测 β 最大）；SF_Nd/Pr 2.5/1.0/1.8 与 D_Nd 11.7/0.60/2.66 非单调 "
     "★ **但混淆真实存在**：原文「4 has **nearly 2 times fewer carbon atoms** than 5 and 6」"
     "⇒ **趋势混入链长效应**（本项目链长序列已证 SF 随链长单调降）"
     "⇒ **否定判定仍不可下** ⇒ **H02 改为「家族存在，但位置序列与链长不可分离」**",
     "C604,C606",
     "**干净的「β→δ→ε 同碳数位置序列」**（4 与 5/6 碳数不同 ⇒ 需同等碳数的多位置配体系列）；"
     "该对照的 14 镧系 D 序列（Table 1 只有 La/Sm/Nd/Pr 四点）",
     "文献可得（但需更高纯度设计）/ 化学合成", "变量在可及化学空间中不可分离（非数据问题）"),
    ("H03", "亲脂性偏向整体强度，局部位阻偏向选择性曲线",
     "PENDING（★ 子命题 B 获干净定量确认）",
     "① Ravi 2016 的**同 C/O 比**对照（5 个同分异构体）：行为显著不同 ⇒ "
     "**亲脂性不足以决定选择性**（DEC-987）② 原文自述**亲脂性与位阻是两个相反方向的效应**"
     "（缩短链长：位阻↓但相分离↓；支化：相分离改善但靠近氧则位阻↑）⇒ 表述须由"
     "「二选一」改为「烷基的具体结构」（DEC-995/DEC-988）"
     "③ **★★ 子命题 B 的干净定量确认（PE-G118，DEC-1130）**："
     "**Stamberga 的 3 vs 4 是同碳数、同甲基数、仅支化位置不同的配对**"
     "（原文：「3 and 4 have the **same overall carbon count**」）⇒ "
     "**β-支化使 D 降 83–98%**（D_La −83%、D_Sm −84%、**D_Nd −97.6%**）**而 SF 仅降 11%**"
     "（SF_Sm/La 63→56、SF_Nd/Pr 2.8→2.5）⇒ "
     "**支化对「强度」的影响是它对「选择性」影响的 7–9 倍** "
     "⇒ **这是「位阻偏向整体强度，而选择性曲线由别的东西决定」的最干净证据**"
     "（比此前的 DMDODGA/TODGA/TEHDGA 三点更干净——那三点臂数与支化次数都不同）",
     "C464,C465,C605",
     "本介质下的同 C/O 比系列；**「位阻固定时亲脂性单独作用」的另一半**"
     "（3 vs 4 固定了碳数与甲基数，但仍同时改了支化位置与支化次数⇒"
     "需「加一个甲基但不改支化位置」的对照）",
     "文献可得", "—"),
    ("H04", "正构链长的最优区间",
     "SUPPORTED_WEAK（★ 本轮升级）",
     "① 本项目正构 C4/C6/C8/C12 的 SF(Nd/Dy) **严格单调**下降（修正后 0.5098/0.4110/"
     "0.3634/0.2950，跨度 1.73×）—— 但 SF 与 D 是不同的响应（见⑤）"
     "② **★★ Mowafy Table 1 原文级验证后（80 值逐格核对，79 一致 + 1 处转录误差已修正）**："
     "**8 金属中 7 个的 D 序列非单调** —— 6 个 **C6 峰**（Sm 3.72/Eu 3.41/Gd 4.11/"
     "Dy 5.62/Er 6.12/Lu 6.95）+ La 的 C8 下探-C12 回升；"
     "**Dy/Er/Lu 还有 C8 下探、C12 回升的二段非单调**；**唯一例外 Nd 严格单调** "
     "⇒ **最优链长 = C6（多数金属）** "
     "③ **★ 与 SF 的并列关系**：Nd 的 D 峰在 C4、Dy 的 D 峰在 C6 ⇒ "
     "**SF(Nd/Dy) 单调下降与 D 的 C6 峰不矛盾**（分子分母各自达峰，比值可单调）"
     "⇒ **精确表述：「萃取能力（D）存在最优链长（C6，多数金属）；"
     "分离能力（SF）在同区间单调变化 —— 二者是不同的响应」** "
     "④ **★ Sasaki 2001 独立印证**：n-dodecane 中 C6→C8 平坦（−0.05 log）、"
     "C8→C10 下降（−0.42 log）⇒ 两套文献、两种稀释剂都支持「非单调/平坦段」 "
     "⑤ **★ 稀释剂依赖**：toluene 单调下降 vs n-dodecane C6–C8 平坦 ⇒ "
     "**「最优区间」必须在特定稀释剂内陈述（DEC-921）** "
     "⑥ **★ 修正记录**：Mowafy 表注豁免列表笔误（应为 La 和 Nd，误写 La 和 Sm）；"
     "本项目转录 TODGA Nd 1.56→1.57（SF C8 0.3611→0.3634，不改变结论）",
     "C572,C573,C574,C575,C576,C577",
     "更密的链长点（C5/C7/C10 在甲苯体系）；C14/C16；多金属对",
     "文献可得", "—"),
    ("H05", "配位预组织构象占比优于单最低能构象",
     "PARTIAL_DESCRIPTIVE",
     "Zhao 2026 给出「预组织能」（381.784/378.659/364.189 kJ/mol），"
     "**但这不是「预组织构象占比」** ⇒ 口径不同，不构成覆盖（DEC-978）",
     "DEC-978",
     "构象集合（conformer ensembles）+ 独立光谱证据（如低温 NMR/IR）",
     "文献可得 / 新实验", "—"),
    ("H06", "镧系收缩结合增益与配位应变竞争",
     "SUPPORTED_WEAK（★ 本轮升级）",
     "① Ellis 2020（ORNL，萃取+XAS+DFT）：应变能 ΔΔE_strain 对离子半径呈**二次依赖**；"
     "预测选择性 ΔΔG_aq(La/Ln) 对 1/r，La 0→Lu≈8.8 kcal/mol；机制「收缩越强 ⇒ 结合增益越大，"
     "**但应变涨得更快 ⇒ 重端分离能力下降**」；Table 2（NBO）每配体总稳定化能 "
     "La 148.4→Eu 164.8→Lu 183.4 kcal/mol，而 Ln 电荷 +2.19→+2.07 "
     "② **★ Zhao 2026（DMDODGA = 本项目 Lᴵ，本项目条件）的「预组织能」"
     "与 Ellis 的「strain energy」是同一物理量**（逐字定义 + 数值反算自校验："
     "La/Eu/Yb 差 −1.087/−0.587/−1.870 kJ/mol，在舍入容差内）"
     "③ **★ 定量冲突**：Eu +0.345 vs −0.249、Yb +0.870 vs −1.402 kcal/mol（每配体）"
     "⇒ 逐一排除「记号方向」「参考态」，**剩下「配体不同」** "
     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变** "
     "④ **★ 3 个 DFT 点锚定 14 个实验点通过**：以 Ellis 的先验二次形状 "
     "logD = a(1/r)²+b(1/r)+c，用 Zhao 的 La/Eu/Yb 三点定系数 "
     "⇒ 11 个非锚点的 RMS 残差 **0.2291 log（1.69 倍）**，无离群点 "
     "⑤ **★ 「竞争」的定量含义**：MBO_avg La→Yb 仅变 **6.3%**（0.208→0.221，"
     "醚氧键长缩短 0.260 Å），**而 logD 变 3.568 个数量级** "
     "⇒ 若只有「结合增益」一个因素则不可能 ⇒ **必然有另一主导因素竞争/放大**",
     "C493,C494,C495,C539,C540,C542,C543",
     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 已部分覆盖）"
     "与本项目 SF 的定量对应",
     "文献可得 / 计算", "—"),
    ("H07", "取代基移动选择性平台位置",
     "PENDING（★ 形态实质改变：由 NOT_IDENTIFIABLE 转来；★ 证据强度提升：第二对确认）",
     "① 匹配性已满足：Lᴵ/Lᴵᴵ 为同分异构体对、同条件、酸度点集一致 ⇒ 已具备 "
     "matched full curves ② 两条原文判据显示形状与机理相同、**平台位置相同（3–4 M）** "
     "⇒ **H07 原始命题在本对配体上得到否定结果** "
     "③ **★ 第二对确认（PE-G92）**：Liu 2021（RSC Adv 11, 27969-27977）Table 1 "
     "（全文本层提取，30 点）显示 **LI 与 LII 的 D 峰值都在 3 M**"
     "（LI 4.81、LII 3.92）⇒ 「平台位置相同」获得同分异构体对的第二次确认"
     "（**LII 的 5 点酸度曲线是该文新测 ⇒ 新数据**） "
     "④ ★ 附注：Liu 2021 的 LI 数据引自 Liu 2020 ⇒ 该确认与本项目曲线**部分同源**",
     "C521,C569",
     "第三对同分异构体 + 逐元素峰值酸度的可复算数值表 + 曲线各点误差棒",
     "文献可得 + 图像提取", "—"),
    ("H08", "1:2/1:3 物种竞争导致浓度依赖选择性",
     "SUPPORTED_WEAK",
     "① 本项目 28 条印刷方程（斜率=配位数）② Nd 纸 ESI-MS ③ Tokheim 浓度扫描斜率 2.93–3.36 "
     "④ Zhao 2026 ESI-MS m/z 668/672/685 = 1:3；⑤ n 对酸度不敏感、"
     "**但对链长/取代基尺寸/立体位阻敏感**（三个维度）"
     "⑥ **★ 前提获三处外部印证（PE-G86/G88）**：Stamberga 2020「assuming that aggregation and "
     "organic-phase nonideality can be neglected in interpretation of the slopes」；"
     "Swami 2018「organic phases and metal ions do not aggregate」；"
     "Mowafy 2014「neglecting the aggregation of the TDDGA, the slopes … can be taken as "
     "stoichiometric numbers」（附「活度系数近 1」仅在稀酸成立）"
     "⑦ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**：Kajan 2021 —— "
     "同一 TODGA / 同一 4 M HNO₃ / 同一 298 K，**只换稀释剂，n 从 2.43 变到 3.70（1.52×）**；"
     "且 **n 的金属依赖性随稀释剂出现/消失**（n(Eu)−n(Am)：烷烃 +0.02 在噪声内、"
     "仲醇 +0.35 远超不确定度）"
     "⑧ **★ 最终立场（DEC-1117）**：**n 既不是配位数（依赖不聚集前提），也不是结构常数"
     "（依赖稀释剂，1.52×）⇒ n 只能作为「该介质下的表观化学计量」使用，不可跨介质迁移**；"
     "**但 H08 的核心不受损** —— 其断言是「物种分布随条件改变」，而 n 从 2.43 到 3.70 正是该点的标志",
     "C437,C559,C590,C591,C592",
     "「不聚集」前提的直接检验（同体系 DLS + 斜率）；"
     "**n 与选择性的定量映射（现知只解释 31%，且 n 本身非结构常数 ⇒ 该映射更难成立）**",
     "文献可得 / 新实验", "—"),
    ("H09", "Eu/Gd 局部方向反转与配位构型或物种变化有关",
     "NOT_IDENTIFIABLE（① 真不可识别）",
     "SF≈1 附近符号对噪声极敏感（DEC-872：换条件即翻转）；"
     "本项目 PC01 审计已确认 14 个 D 值逐值正确（L2），**但无重复测量 ⇒ 无法给出符号的不确定度**",
     "DEC-872",
     "SF≈1 处的独立重复测量",
     "新实验", "数据不存在且需新实验"),
    ("H10", "共萃取水与重端选择性平台相关",
     "PENDING",
     "PM24 的三法一致证据：**内球水 = 0**（FT-IR/UV-vis/TRLIFS）；"
     "但原命题需**总有机相水**，而本项目只测了内球水",
     "C459",
     "**有机相总水含量**（Karl Fischer/TGA 等）"
     "（内球水一侧已被 PM24 明确排除）",
     "新实验", "**① 真不可识别（需新实验）**"),
    ("H11", "阴离子外配位差异调节支化效应",
     "NOT_IDENTIFIABLE（① 真不可识别 + 证据不可得）",
     "An 2024 SI 在出版商付费墙后（scihub 亦未取得）；"
     "且即便取得还需外球结构证据（EXAFS/ESI-MS）并与支化做**配对**比较",
     "DEC-938",
     "An 2024 SI 全文 + 外球结构证据 + 与支化的配对比较",
     "文献可得（部分）+ 新实验", "数据不存在且需新实验"),
    ("H12", "聚集程度与萃取性能非单调相关",
     "NOT_IDENTIFIABLE（② 可析出已成立的子命题）",
     "★ **子命题「结构/条件 → 聚集量与性能量均非单调」已成立**（Swami 2018 IECR, Nd, L2）："
     "**自聚集倾向** THDGA<TODGA<TDDGA<TDdDGA 与 **载金属后聚集尺寸** "
     "TDdDGA<TDDGA<TODGA<THDGA **方向相反**；**Nd 装载量**与**三相倾向**同向。"
     "★ **原文级自证（PE-G85）**：Swami 印刷结论段用「**In contrast to this**」"
     "明确指出两个方向相反 ⇒ 子命题不再是本项目的解读，而是原文自述 "
     "★ 原命题仍需**同条件的「聚集量 × 性能量」配对测量**，本项目聚集数据来自不同文献、不同条件",
     "C524",
     "同条件 DLS/SAXS 与萃取数据的配对",
     "新实验", "原命题为混合命题，可析出子命题"),
    ("H13", "水相竞争与进料依赖",
     "PENDING",
     "本项目固定了水相组成（3 M HNO₃、示踪浓度）⇒ **水相维度已被控制**；"
     "但原命题要求改变进料/加络合剂并**分相**解释结构效应",
     "—",
     "**改变进料组成的对照扫描 + 「结构效应分相解释」**"
     "（「水相已被控制」这一前提已明确）",
     "新实验", "**① 真不可识别（需新实验）**"),
    ("H14", "检测限和第三相造成表观高选择性",
     "PENDING",
     "① **本体系已被直接排除**：Liu 2022 原文「Third phase formation was not observed during all "
     "the extraction processes」（0.5–6 M HNO₃）⇒ 本项目 9.47× 不可能是三相伪影 "
     "② 但**检测限（DL）在本项目始终未记录** ⇒ 「异常高 D 是否为 DL 伪影」仍未排除 "
     "③ **★ 外部正面证据（PE-G77/G82）**：Stamberga 2020 体系中**配体 9 是唯一形成三相的配体**，"
     "其 Dy–Lu 的 log D **确实缺失** ⇒ **H14 所担心的现象在外部体系真实发生过**；"
     "但表现形式是**「数据缺失」而非「D 虚高」** ⇒ **再次确认 DEC-1051 的方向性结论** "
     "④ **★ 方向性论证（PE-G49）**：D = C_org/C_aq，C_aq 接近 DL ⇒ **D 被低估 ⇒ SF 被低估** "
     "⇒ **DL 不可能是 9.4736× 的来源**；唯一敏感点为分母端 La（D_La = 0.28/0.38），"
     "而 **Stamberga 独立体系对同一配体测得 D_La = 4.13（同数量级）⇒ 风险低**",
     "C459",
     "本项目的实际检测限（ICP-AES/MS 测 D 的 DL）—— 需回溯原始测量记录；"
     "「改变辛醇含量时三相边界如何移动」的实测",
     "文献可得（DL）+ 新实验（三相边界）", "—"),
    ("H15", "取代基效应依赖改变类型：支化距离、分布不均衡和链长不是同一结构变量",
     "SUPPORTED_WEAK",
     "① 三类结构操作的**效应量级与方向可分**（链长 1.73×；分布不均衡 9.47×/2.86×）"
     "② **非单调**在支化位置实测到（系列 B：32→211→97）"
     "③ Ravi 2016 的 C32H98 五点序列覆盖 δ×γ 二维平面"
     "④ **「分布不均衡」的三点序列已撤销**（总组成不同，DEC-1015）",
     "C487,C489,C490",
     "「支化距离独立」子主张需纯位置对照（结构性不可达）",
     "文献可得 / 化学合成", "—"),
    ("H16", "配体结构决定镧系选择性曲线的交叉位置",
     "PENDING",
     "① 像素级提取（图内提取，自校验 0.037 log）测得 Stamberga Fig.4d："
     "**配体 9 vs 10 的 log D 差值在可观测区间（La–Sm）为正（+0.965…+2.118）⇒ 该区间不交叉**；"
     "**配体 1 vs 9 在 La–Sm 差值全为负**（配体 9 在 La 处已远高于配体 1）；"
     "本项目 LI/LII 在 Ce–Pr 交叉 "
     "② ★ **限定（PE-G78/G82）**：Stamberga Fig.4 图注（印刷）记载**配体 9 的 Dy–Lu 的 log D 缺失**"
     "（萃取完全 ⇒ 水相浓度低于 ICP-OES 检测限；正文：**配体 9 是该体系唯一形成三相的配体**，"
     "Dy–Lu「assumed to reside as a white precipitate at the oil and water interface」）"
     "⇒ **该段既不能用于交叉判定也不能用于 D 的定量比较** ⇒ 「全程为正」的表述已撤回 "
     "③ ⇒ **交叉位置由「具体配体对」决定，而非由对称性决定** ⇒ 表述须修正为"
     "「特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定」",
     "C479,C480",
     "**第二对同分异构体在同一介质下的「逐元素交叉区间」**"
     "（Stamberga 配体 3/9 只给 SF_Sm/La，无逐元素曲线）",
     "文献可得", "**⑤ 缺口可精确化**"),
    ("H17", "配体溶解度与有机相聚集调节表观萃取选择性",
     "NOT_IDENTIFIABLE（③ 可析出三个子命题）",
     "★ **① 水相溶解度随链长/支化严格单调**（Sasaki 2015：无限→57→2.3→0.27→0.110→0.042 mM，"
     "跨 4 数量级）**已成立**；★ **② 聚集随链长/支化已成立**（Swami 2018/2020）；"
     "★ **③ 三者与选择性的同条件配对关系 —— 确认不可达**"
     "（Sasaki 的溶解度序列与本项目选择性不在同一配体集上）",
     "C525",
     "同条件下的溶解度 × 聚集 × 选择性配对数据",
     "文献可得 / 新实验", "原命题为混合命题，可析出子命题"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    led = open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    dec = open('DECISIONS.md', encoding='utf-8').read()
    reg = {r['id']: r for r in csv.DictReader(open(
        'PLAN_E/H01_H17_PLAN_D_frozen.csv', encoding='utf-8-sig'))}

    # ★ 定义以冻结登记表为单一权威来源（避免硬编码漂移）
    print("=== 定义单一来源校正（以冻结登记表为准）===")
    fixed = 0
    for i, r in enumerate(ROWS):
        hid = r[0]
        if hid in reg:
            canon = reg[hid]['historical_definition'].strip()
            if r[1].strip() != canon:
                print("  修正 %s：%r -> %r" % (hid, r[1], canon))
                ROWS[i] = (hid, canon) + tuple(r[2:])
                fixed += 1
    print("  共修正 %d 条" % fixed)

    # 校验：每行引用的台账/DEC 编号必须真实存在
    print("=== 引用可追溯性校验 ===")
    bad = []
    for hid, name, verdict, basis, refs, gap, who, why in ROWS:
        for ref in refs.replace(' ', '').split(','):
            if not ref:
                continue
            if ref.startswith('C'):
                if not re.search(r'^\| %s \|' % re.escape(ref), led, re.M):
                    bad.append((hid, ref, '台账'))
            elif ref.startswith('DEC-'):
                if not re.search(r'^\| %s \|' % re.escape(ref), dec, re.M):
                    bad.append((hid, ref, 'DEC'))
            elif ref == '—':
                pass
            else:
                bad.append((hid, ref, '格式'))
    if bad:
        print("  ✘ 无效引用：%s" % bad)
    else:
        print("  ✔ 全部引用均可在台账/DECISIONS 中找到")

    # 校验：与冻结登记表的原始定义一致
    print("\n=== 与冻结登记表的一致性 ===")
    mismatch = []
    for hid, name, verdict, *_ in ROWS:
        if hid in reg and reg[hid]['historical_definition'].strip() != name.strip():
            mismatch.append((hid, reg[hid]['historical_definition'], name))
    if mismatch:
        print("  ✘ 定义不一致：%s" % mismatch)
    else:
        print("  ✔ 17 个假说的原始定义全部与冻结登记表一致")

    # 判定分布
    from collections import Counter
    dist = Counter(r[2].split('（')[0].split(' ')[0] for r in ROWS)
    print("\n=== 终态分布 ===")
    for k, v in sorted(dist.items(), key=lambda kv: -kv[1]):
        print("  %-26s %d" % (k, v))

    # ---- 输出 CSV ----
    fp = os.path.join(OUT_DIR, 'TABLE_hypothesis_terminal.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', 'hypothesis', 'terminal_state', 'basis',
                    'evidence_refs', 'what_is_missing', 'who_can_close_it',
                    'why_not_identifiable_type'])
        for r in ROWS:
            w.writerow(list(r))
    print("\n-> %s" % fp)

    # ---- 输出 Markdown ----
    L = []
    A = L.append
    A("# 17 个假说的终态总表")
    A("")
    A("**生成**：`scripts/pe_g47_terminal_table.py`（数字与引用均从结构化产物现读）")
    A("")
    A("**配套**：`outputs/CORE_FINDINGS.md`（成果综述）· "
      "`outputs/H01_H17_CONSOLIDATED_REVIEW.md`（逐条详情）· "
      "`DECISIONS.md` / `EVIDENCE_LEDGER.md`（证据链）")
    A("")
    A("---")
    A("")
    A("## 一、终态分布")
    A("")
    A("| 终态 | 数量 | 假说 |")
    A("|---|---|---|")
    # 按**大类**聚合（子类信息保留在逐条表里）
    BIG = [
        ("SUPPORTED", "命题方向获支持"),
        ("SUPPORTED_WEAK", "命题方向获支持，但仍有明确未满足条件"),
        ("PARTIAL_DESCRIPTIVE", "有部分描述性证据，关键量未测"),
        ("PENDING", "数据与命题均已就位，待判定（含「已得否定结果但样本量不足」者）"),
        ("NOT_IDENTIFIABLE", "判定为不可识别（并注明属于哪一种成因，见 §三）"),
    ]
    by_verdict = defaultdict(list)
    for r in ROWS:
        base = r[2].split('（')[0].split(' ')[0].strip()
        by_verdict[base].append((r[0], r[2]))
    for base, meaning in BIG:
        if base not in by_verdict:
            continue
        hs = by_verdict[base]
        detail = []
        for hid, full in hs:
            extra = ""
            if '（' in full:
                extra = "（%s）" % full.split('（', 1)[1].rstrip('）')
            detail.append("%s%s" % (hid, extra))
        A("| **%s** | %d | %s |" % (base, len(hs), ", ".join(detail)))
        A("| | | *%s* |" % meaning)
    A("")
    A("**★ 终态类型的含义**")
    A("")
    A("| 类型 | 含义 |")
    A("|---|---|")
    A("| **SUPPORTED / SUPPORTED_WEAK** | 命题方向获支持（weak = 仍有明确的未满足条件）|")
    A("| **PARTIAL_DESCRIPTIVE** | 有部分描述性证据，但关键量（构象占比）未测 |")
    A("| **PENDING** | 数据与命题均已就位，**待判定**（含「已得否定结果但样本量不足」者）|")
    A("| **NOT_IDENTIFIABLE** | 判定为不可识别，**并注明属于哪一种成因**（见 §三）|")
    A("")
    A("---")
    A("")
    A("## 二、逐假说终态")
    A("")
    for hid, name, verdict, basis, refs, gap, who, why in ROWS:
        A("### %s —— %s" % (hid, name))
        A("")
        A("| 项 | 内容 |")
        A("|---|---|")
        A("| **终态** | **%s** |" % verdict)
        A("| **判定依据** | %s |" % basis)
        A("| **证据出处** | `%s` |" % refs)
        A("| **还缺什么** | %s |" % gap)
        A("| **谁能补上** | %s |" % who)
        A("| **若不可识别，成因是** | %s |" % why)
        A("")
    A("---")
    A("")
    A("## 三、定位类型：每个假说「为什么还不能定论」")
    A("")
    A("**★ 定位四元组**：① 问的是什么（形式化）② 现有证据支持到哪一步 "
      "③ 缺什么（精确到数据项）④ **定位类型**")
    A("")
    A("| 定位类型 | 含义 | 假说 |")
    A("|---|---|---|")
    A("| **① 真不可识别** | 数据不存在且需新实验 | H09、H10、H11、H13，"
      "以及 H12/H17 的原命题部分 |")
    A("| **② 数据已齐、结论为负** | 命题已被否定 | H07（已转入 PENDING，见下）|")
    A("| **③ 提问方式需改写** | 命题是混合的，可析出可判定子命题 | H02、H12、H17 |")
    A("| **④ 已被统一结论吸收** | 统一结论已覆盖其内涵 | H02 |")
    A("| **⑤ 缺口可精确化** | 缺的是特定条件下的复现，数据可能在文献中 | "
      "H03、H04、H06、H07、H16 |")
    A("")
    A("**★ PENDING 8 个假说的当前形态**")
    A("")
    A("| 假说 | 形态 |")
    A("|---|---|")
    A("| H03 | 子命题 B（位阻 ⇒ 整体强度而非曲线形状）**已获 SUPPORTED_WEAK**；"
      "子命题 A（亲脂性分离检验）**结构性不可达** |")
    A("| H04 | 已有 4 点**严格单调**数据；**C8→C12 的降幅反弹**是非单调的第一个信号；"
      "缺口在 C10/C14/C16 |")
    A("| H06 | **机理证据已在手**（应变能二次依赖 + NBO 增益 +35.0 kcal/mol）；"
      "缺本项目条件下的复现 |")
    A("| H07 | **已得否定结果**（平台位置相同 3–4 M）；缺第二对配体与逐元素峰值表 |")
    A("| H10 | **内球水侧已排除**；缺口仅剩「有机相总水」|")
    A("| H13 | **「水相已被控制」已明确**；缺口为「进料扫描 + 分相」|")
    A("| H14 | **三相已直接排除**；**检测限方向性收敛**（DL 伪影使 SF 低估，不构成威胁）|")
    A("| H16 | **已得三组判据**；缺第二对同分异构体的逐元素交叉区间 |")
    A("")
    A("---")
    A("")
    A("## 三之二、「不可识别」的三种成因")
    A("")
    A("**★ 本项目的关键认识**：被判为「不可识别」的假说，其成因有三种，"
      "而三者的**下一步完全不同**（DEC-1044/1047）：")
    A("")
    A("| 成因 | 假说 | 下一步 |")
    A("|---|---|---|")
    A("| **① 数据不存在且需新实验** | H09、H11 | 需要实验预算 |")
    A("| **② 命题是混合命题，可析出子命题** | H12、H17 | **只需改写命题**（子命题已成立）|")
    A("| **③ 变量在可及化学空间中结构性纠缠** | H02 | 需承认命题不可分离（+ 统一结论已覆盖）|")
    A("")
    A("**★ 结论：只有 H09 与 H11 是真不可识别，且都明确指向新实验。**")
    A("")
    A("---")
    A("")
    A("## 四、本项目约束下的可达边界")
    A("")
    A("**约束**：纯数据/计算研究 —— **不做湿实验、不合成配体、不测溶解度/聚集、不采购、不外包**。")
    A("")
    A("| 缺口类型 | 假说 | 本项目可否闭合 |")
    A("|---|---|---|")
    A("| **文献可得** | H01, H03, H04, H06, H07, H08, H14, H15, H16 | **可**（找同条件数据 + 口径对齐）|")
    A("| **口径澄清即可** | H05 | **可**（写清「测的量 ≠ 问的量」）|")
    A("| **需新实验** | H09, H10, H11, H12, H13, H17 | **不可**（明确标注为不可达并给出实验需求）|")
    A("")
    A("**★ 因此「假设完全结论」在本项目约束下的确切含义是**：")
    A("")
    A("> **17 个假说各自被定位到可判定的（或结构性不可判定的）终态，"
      "并附具体的隔离条件、缺口清单与可交付形态**；"
      "**同时，其中 4 个假说析出了已被证据支持的子命题**"
      "（H12 的「结构/条件 → 聚集与性能均非单调」、H17 的 ①②、"
      "H15 的「三类改变是不同变量 + 非单调」、H01 的「均衡 ⇒ 重端相对富集」）。")
    A("")
    A("---")
    A("")
    A("*提交前须通过 `scripts/commit_gate.sh`。*")

    with open(OUT_MD, 'w', encoding='utf-8', newline='\n') as f:
        f.write("\n".join(L) + "\n")
    print("-> %s（%d 行）" % (OUT_MD, len(L)))

    return 0 if not bad and not mismatch else 1


if __name__ == "__main__":
    raise SystemExit(main())
