#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec962.py — 记录 PE-G03/G04 的成果（DEC-962~966）+ 台账 C438-C442
============================================================
CALIBER_CARD
  C  Context      : 本轮通过 scihub 沿参考文献链找到 3 篇关键文献：
                    Swami 2018（含 Nd(III)，直接证据 H12/H14）、Tokheim 2020
                    （不对称 DGA，H01/H07/H12）、Sasaki 2015（溶解度+分配比，H03/H17）。
                    需记录数据、证据等级与判定影响。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 五条 DEC + 五条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec962.py
"""
import re

DECS = [
    ("DEC-962",
     "【★★★★★ 沿参考文献链找到 Swami 2018（IECR，含 Nd(III)）：H12 聚集非单调在镧系中的直接证据】 "
     "经 Swami 2020 的 ref [24] 定位到 **Swami, Venkatesan, Antony, 「Aggregation Behavior of "
     "Alkyldiglycolamides in n-Dodecane Medium during the Extraction of Nd(III) and Nitric Acid」, "
     "*Ind. Eng. Chem. Res.* 2018, 57, 13490–13497, DOI `10.1021/acs.iecr.8b02396`**"
     "（Just Accepted 全文，scihub 获取）。**体系：0.2 M 对称 DGA（THDGA C6 / TODGA C8 / "
     "TDDGA C10 / TDdDGA C12）/ n-十二烷，HNO₃ 1–16 M，Nd(III) 1–7 g/L；DLS 重复 ≥5 次、σ=±5%**。"
     "**★ 核心发现：同一链长序列上，两类聚集给出完全相反的排序**（原文用 \"In contrast to this\"）："
     "**自聚集倾向 THDGA < TODGA < TDDGA < TDdDGA**（短链聚集更强）；"
     "**载 Nd/酸后的聚集尺寸 TDdDGA < TDDGA < TODGA < THDGA**（短链聚集**更大**）；"
     "载金属后分散性 THDGA < TODGA < TDDGA < TDdDGA；"
     "**Nd(III) 装载量 TDdDGA < TDDGA < TODGA < THDGA**（短链装载更多）；"
     "**三相倾向 TDdDGA < TDDGA < TODGA < THDGA**（短链更易三相）。"
     "**⇒ 聚集行为不是配体链长的单调函数 ⇒ H12「聚集非单调」在镧系体系中的直接证据**"
     "（此前只有 ORNL 的 HDEHP 类比与 Swami 2020 的硝酸体系）。"
     "**★ 三相数据（镧系 Nd(III) 体系，本项目此前完全缺失的类型）**："
     "THDGA 在 1 M HNO₃+2 g/L Nd 即三相、TODGA 在 1 M+7 g/L 三相、"
     "**TDDGA/TDdDGA 在 1 M+7 g/L 不三相**；TDDGA 在 7 g/L Nd+8 M HNO₃ 才三相、"
     "TDdDGA 在 7 g/L Nd+10 M 仍不三相",
     "PLAN_E/g04_swami2018/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-963",
     "【★★★★★ 找到 Tokheim 2020：不对称 DGA 的 D_Eu 表 + 酸度依赖斜率，H07 获得新维度】 "
     "**Tokheim, Kelly, Ronald, Nash, 「Synthesis and characterization of new unsymmetrical "
     "diglycolamide extractants for lanthanide ion partitioning: part one—straight-chain alkyl "
     "derivatives」, *J. Radioanal. Nucl. Chem.* 2020, DOI `10.1007/s10967-020-07368-2`**"
     "（WSU/Nash 组，scihub 获取）。**六个新的不对称 DGA**（DHpyrDGA/DHpipDGA/DHmorDGA 为二己基，"
     "DOpyrDGA/DOpipDGA/DOmorDGA 为二辛基）。"
     "**Table 1（L2，印刷表格逐格读取）**：D_Eu at [HNO₃]=0.01/0.1/1.0 M —— "
     "DHpyrDGA **0.94±0.01 / 16±2 / 1000±600**；DHpipDGA **1.02±0.08 / 2.53±0.06 / 150±10**；"
     "DHmorDGA **0.04±0.02 / 6.1±0.5 / 2000±1000**。"
     "**★ Figure 8 的酸度依赖斜率（L1，图内拟合方程）**："
     "**DOpyrDGA 1.9±0.1、DOpipDGA 2.7±0.2、DOmorDGA 5.9±0.7**（高酸度段）。"
     "**三个配体只有酰胺环不同（吡咯烷/哌啶/吗啉），斜率却 1.9→2.7→5.9**"
     "⇒ **酰胺环的约束程度控制聚集程度**；原文把 5.9±0.7 归因于"
     "「a nitric acid-induced structural change in the extractant (aggregation)」。"
     "**★ 对 H07 的重要修正**：表观斜率 **>1（超化学计量）意味着斜率本身含聚集贡献**，"
     "⇒ **「n = 配位数」这一解读在高酸度下不成立** ⇒ 「平台位置」的表述需要修正。",
     "PLAN_E/g04_tokheim2020/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-964",
     "【★★★★★ Sasaki 2015 定位成功：同时含「水溶解度」与「镧系分配比」，H03/H17 的关键文献】 "
     "**Sasaki, Sugo, Morita, Nash, 「The Effect of Alkyl Substituents on Actinide and Lanthanide "
     "Extraction by Diglycolamide Compounds」, *Solvent Extr. Ion Exch.* 2015, 33(7), 625–641, "
     "DOI `10.1080/07366299.2015.1087209`**（scihub 获取，17.3 MB）。"
     "**摘要明示内容**：「The soly. in **water** and **n-dodecane**, **lanthanide loading capacity**, "
     "and **distribution ratios (D) of lanthanides and actinides** for various DGA compds. are reported」"
     "，且「**短いアルキル基を修飾したDGA化合物は水への溶解性が高く**、"
     "一方**長いアルキル基を修飾したものはドデカンへの溶解性が高い**」。"
     "**★ 这是本项目 H03（亲脂性 vs 位阻）与 H17（溶解度）的理想文献**："
     "同一批 DGA 上同时测「水/有机相溶解度」与「镧系分配比」⇒ 可直接检验"
     "「溶解度是否驱动分配比」，而这正是本项目此前完全没有的配对数据。"
     "**★ 尚未逐格提取数值**，故当前只作线索登记。",
     "PLAN_E/g04_sasaki2015/ (待提取)",
     "★★★★ 已记录（2026-12-04）"),
    ("DEC-965",
     "【★★★ 方法学：本项目的口径纪律再次发挥作用——三篇新文献均不可直接并入数据集】 "
     "本轮新得的 3 篇文献与本项目数据逐项核对后，**四项口径全不同**："
     "**Tokheim 2020**：有机相含 5% v/v 1-辛醇（相改性剂，本项目无）、"
     "仅 Eu 一个元素（本项目全镧系 14 个）、[HNO₃] 0.01–3 M（本项目 3 M 主）、"
     "配体 C6/C8 不对称（本项目 C8/C10/C12 对称）。"
     "**Swami 2018/2020**：测硝酸与单个 Nd（本项目为镧系 SF 与多金属）、"
     "无相改性剂但用 n-十二烷（本项目为 1-辛醇-煤油）。"
     "**⇒ 三篇均只能作独立参照，不得并入本项目数据集**。"
     "**★ 这正是 DEC-921 口径规则的价值**："
     "若不核口径而直接合并，会把「含辛醇」「仅 Eu」「不同稀释剂」的数值"
     "混进主数据集，产生看似定量实则不可比的结论。"
     "**★ 本轮的实际做法**：每篇都单独成表（`PLAN_E/g04_*`），"
     "并在每张表中写明其体系与证据等级，"
     "**同时在判定表中只更新「依据」而非「数值」**",
     "scripts/pe_g04_swami2018.py; scripts/pe_g04_tokheim.py",
     "★★★ 已记录（2026-12-04）"),
    ("DEC-966",
     "【★★★ 证据等级分层再确认：印刷表格 L2 vs 图内拟合方程 L1 vs 正文排序 L2】 "
     "本轮三篇文献的数据分三类，**必须分开标注**："
     "**① 印刷表格逐格读取 = L2**（Tokheim Table 1 的 D_Eu；Swami 2020 Table 2 的 LOC/CAC）；"
     "**② 图内拟合方程标注 = L1**（Tokheim Figure 8 的斜率 1.9/2.7/5.9；"
     "Swami 2020 图 2 的 SAXS 峰位）；"
     "**③ 原文结论段的定性排序 = L2**（Swami 2018 的五条排序，"
     "属作者明示的实验结论，非读图）。"
     "**★ 规则追加**：**「原文写出的排序」与「原文图里的拟合值」证据等级不同**，"
     "前者是作者的实验结论（L2），后者是读图（L1）——"
     "本轮若把 Swami 2018 的五条排序也标成 L1，会低估其可靠性；"
     "反之把 Tokheim 的斜率标成 L2，则会高估。"
     "**★ 与 DEC-932（R²>0.999 判据）同族**：读图与读表必须分开判级",
     "PLAN_E/g04_swami2018/; PLAN_E/g04_tokheim2020/",
     "★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C438",
     "★ Swami 2018 的五条方向排序（同一链长序列 C6/C8/C10/C12）：自聚集 THDGA<TODGA<TDDGA<TDdDGA；"
     "载 Nd/酸后聚集尺寸 TDdDGA<TDDGA<TODGA<THDGA；Nd 装载量 TDdDGA<TDDGA<TODGA<THDGA；"
     "三相倾向 TDdDGA<TDDGA<TODGA<THDGA",
     "OBSERVED（原文结论段明示，L2）",
     "PLAN_E/g04_swami2018/swami2018_qualitative_orders.csv; DEC-962",
     "★ 自聚集与载金属后聚集**方向相反** ⇒ 聚集非链长的单调函数 ⇒ H12 直接证据（镧系）"),
    ("C439",
     "★ 镧系 Nd(III) 体系的三相观察 10 条：THDGA 1M HNO3+2 g/L Nd 三相；TODGA 1M+7 g/L 三相；"
     "TDDGA/TDdDGA 1M+7 g/L 不三相；TDDGA 7 g/L Nd+8M 三相；TDdDGA 7 g/L Nd+10M 仍不三相",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g04_swami2018/swami2018_third_phase_observations.csv; DEC-962",
     "★ 补上本项目此前完全缺失的「镧系三相数据」类型"),
    ("C440",
     "★ 不对称 DGA 的 D_Eu 酸度序列（3 配体 × 3 酸度）：DHpyrDGA 0.94/16/1000；"
     "DHpipDGA 1.02/2.53/150；DHmorDGA 0.04/6.1/2000（[HNO3]=0.01/0.1/1.0 M）",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g04_tokheim2020/tokheim2020_table1_DEu.csv; DEC-963",
     "★ 有机相含 5% v/v 1-辛醇（相改性剂），与本项目条件不同 ⇒ 不可合并"),
    ("C441",
     "★ 酸度依赖斜率随酰胺环单调上升：DOpyrDGA 1.9±0.1 / DOpipDGA 2.7±0.2 / "
     "DOmorDGA 5.9±0.7（三个配体仅酰胺环不同）",
     "OBSERVED（图内拟合方程标注，L1）",
     "PLAN_E/g04_tokheim2020/tokheim2020_acidity_slopes.csv; DEC-963",
     "⇒ 酰胺环约束程度控制聚集程度；★ 斜率>1 意味表观斜率含聚集贡献 ⇒ "
     "「n=配位数」在高酸度下不成立（H07 表述需修正）"),
    ("C442",
     "★ 六个新不对称 DGA 的身份：DHpyrDGA/DHpipDGA/DHmorDGA（二己基）与 "
     "DOpyrDGA/DOpipDGA/DOmorDGA（二辛基）",
     "OBSERVED（原文命名，L2）",
     "PLAN_E/g04_tokheim2020/tokheim2020_ligands.csv; DEC-963",
     "⇒ 本项目此前只有 1 对 LI/LII 的不对称对照，现获 6 个配体的独立参照"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G03/G04，2026-12-04，DEC-962~965）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H12 聚集非单调** | **NOT_IDENTIFIABLE（维持）** | **★ 获得镧系体系中的直接机制证据**：Swami 2018 在同一链长序列（C6/C8/C10/C12）上给出**方向相反的两类聚集**——自聚集 THDGA<TODGA<TDDGA<TDdDGA，载 Nd/酸后聚集尺寸 TDdDGA<TDDGA<TODGA<THDGA ⇒ **聚集行为不是链长的单调函数**。另：Tokheim 2020 的酸度依赖斜率随酰胺环 1.9→2.7→5.9，斜率本身即聚集程度的代理量。**但仍 NOT_IDENTIFIABLE**：只测 Nd 一个镧系元素，且「非单调」是在**聚集尺寸/倾向**上，尚未在**分离因子**上检验 |
| **H07 平台位置** | **NOT_IDENTIFIABLE（维持）** | **★ 「平台位置」的表述需修正**：Tokheim 2020 测得酸度依赖斜率可达 **5.9 ± 0.7（超化学计量）**，原文归因于硝酸诱导的萃取剂结构变化（聚集）⇒ **表观斜率本身含聚集贡献，「n = 配位数」的解读在高酸度下不成立** |
| **H14 三相** | **NOT_IDENTIFIABLE（维持）** | **★ 获得镧系三相数据 10 条**（Swami 2018，Nd(III) 体系，含 4 处有据的「未观察到三相」）⇒ **本项目 H14 的缺口从「无任何镧系三相数据」收窄为「缺与本项目配体（LI/LII）同体系的三相数据」** |
| **H01 两端取代基均衡** | **PENDING（维持）** | 获得 **6 个不对称 DGA** 的直接分配比参照（Tokheim 2020，含 Table 1 的 D_Eu 酸度序列）⇒ 证据缺口精确化为「需在**本项目条件**（3 M HNO₃、无辛醇）下测**全镧系** SF」 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H12/H07/H14/H01 依据）")
    else:
        print("[警告] 判定表锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
