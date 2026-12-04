#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1106.py — 记录 OSTI 1831687 的获取、提取与跨文献验证（DEC-1106~1109）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 文献检索命中开放获取全文（OSTI 1831687），用「矢量 + 文本层刻度」
                    做了本项目迄今最干净的一次提取，并由此获得两项重大验证。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1106.py
"""
import re

DECS = [
    ("DEC-1106",
     "【★★★★★★ ★★ 新增数据源：OSTI 1831687（Flores et al., *Solv. Extr. Ion Exch.* 2022,"
     "40(1/4), 6–27）—— 含 **DMDODGA（= 本项目 Lᴵ）与 TODGA 的全镧系序列**，"
     "且**液-液条件与 Stamberga 2020 逐项相同**】 "
     "**★ 获取路径**：`web_search` 命中 OSTI 开放获取（39 页 PDF，1.49 MB，无需 scihub）。"
     "**★ 该文同时含两类实验**："
     "**① 液-液萃取**（Figure 2）：**3 M HCl / 0.1 M DGA / Isopar-L + 30 vol% Exxal-13 / "
     "25 °C / O:A=1:1 / 1 h / 0.5 mM each Ln** —— **与 Stamberga 2020 逐项相同**；"
     "**② 萃取色谱（树脂）**（Table 1/2，Dw 而非 D）⇒ **口径不同，不与本项目合并**。"
     "**★ 三配体**：TODGA、**DMDODGA（= 本项目 Lᴵ，供应商 Marshallton）**、DEHPDGA（新型环化酰胺）。"
     "**★ 原文结论（逐字）**：「Extraction trends indicate the following order of affinity: "
     "**DMDODGA > DEHPDGA > TODGA**. However, 30 DEHPDGA and TODGA affinities indicate "
     "**comparable or slightly reversed affinities depending on loading conditions and acid "
     "media**」；「Lanthanides were observed to be **more strongly extracted from nitric acid "
     "media than hydrochloric acid media**」。",
     "PLAN_E/g99_osti_dga/CROSS_LAB_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1107",
     "【★★★★★★ ★★★ ★★ 提取方法的又一次升级：**「文本层刻度 + 矢量标记」法** —— "
     "标定残差 **1e-6**，是本项目迄今最干净的一次图像提取】 "
     "**★ 为什么这次特别干净**：该图的 **y 轴 12 个刻度数字与 x 轴 15 个元素符号"
     "都在 PDF 文本层**（有精确 bbox）⇒ **刻度不需要靠像素识别**，"
     "只要用文字 bbox 中心做最小二乘即可："
     "**实测 `logD = −0.021882·y_px + 8.4488`，12 个刻度的最大残差 1e-6**；"
     "x 轴 15 个元素符号等距 19.5 px。"
     "**★ 数据点**：三个系列各为**6×6 填充标记**（按描边/填充颜色区分）："
     "蓝 (0.357,0.608,0.835) 15 个、绿 (0,0.69,0.314) 15 个、红 (1,0,0) 14 个。"
     "**★ 归属判定**：按各系列**平均 logD** 排序 ⇒ "
     "**DMDODGA(红) 2.127 > DEHPDGA(绿) 2.051 > TODGA(蓝) 1.014** "
     "⇒ **与原文「DMDODGA > DEHPDGA > TODGA」一致 ✓**（归属得到原文自证）。"
     "**★ 方法学定位（补充 DEC-1073 的 §6.4）**："
     "**矢量图提取的最优路径是「文本层刻度 + 矢量标记」** —— "
     "**比「矢量刻度线」更精确（残差 1e-6 vs 0.02 级），更是远胜位图法**。"
     "**⇒ 今后对任何 PDF 先查三件事：图是否矢量、刻度是否在文本层、标记是否有独立路径。**",
     "PLAN_E/g99_osti_dga/fig2_logD.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1108",
     "【★★★★★★ ★★★ ★★ 跨文献验证成功：**OSTI 的 TODGA 与 Stamberga 的 TODGA "
     "平均绝对偏差仅 0.035 log（最大 0.082）** ⇒ 同时验证了两件事】 "
     "**★ 条件（两文逐项相同）**：3 M HCl / 0.1 M DGA / Isopar-L + 30 vol% Exxal-13 / "
     "25 °C / O:A=1:1 / 1 h / 0.5 mM each Ln。"
     "**★ 逐元素对照（10 个共同元素）**：La −1.080 vs −1.032（Δ−0.048）、Ce −0.408 vs −0.396、"
     "Pr −0.448 vs −0.432、Nd −0.043 vs −0.055、Sm 0.803 vs 0.757、Dy 1.714 vs 1.721、"
     "Ho 1.816 vs 1.898（Δ−0.082，最大）、Er 1.771 vs 1.851、Tm 1.948 vs 1.909、Yb 2.014 vs 2.004。"
     "**★ ⇒ 验证①（对本项目此前的工作）**：Stamberga 的 TODGA 序列原先**只有本项目自己的"
     "像素提取**（DEC-1014，L1，自校验 0.037 log）；现在有了**另一个实验室、"
     "另一种提取方法（矢量+文本层，残差 1e-6）**的独立数值，**MAD 0.035 log（约 8%）** "
     "⇒ **此前的像素提取被独立确认** —— 这是本项目图像提取方法**第一次获得外部验证**。"
     "**★ ⇒ 验证②（实验可复现性）**：同一条件、同一供应商配体，两实验室的 logD 一致 "
     "⇒ **该体系的实验可复现性良好** ⇒ **增强了本项目使用外部文献数值的合法性**。"
     "**★ 缺口如实记录**：DMDODGA（Stamberga 配体 3）**此前从未被本项目提取**"
     "（只提取了配体 1/9/10）⇒ **无法做该配体的跨文献对照**；"
     "**但 OSTI 现在提供了 DMDODGA 的全 15 元素序列** ⇒ **该配体首次有了完整外部数据**。",
     "PLAN_E/g99_osti_dga/CROSS_LAB_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1109",
     "【★★★★★★ ★★ 两项定量结论：①DMDODGA vs TODGA **无交叉但收敛**；"
     "②原文「plateau onset at about Gd」**过强**，但定性结构成立】 "
     "**★ ① 交叉分析（15 元素，3 M HCl）**："
     "**DMDODGA vs TODGA：无交叉** —— Δ 从 **+1.75（Nd）单调收敛到 +0.61（Tm/Yb）**；"
     "**DMDODGA vs DEHPDGA：3 处交叉**（Ce–Pr、Er–Tm、Yb–Lu）但 **|Δ| ≤ 0.1（噪声级）**；"
     "**DEHPDGA vs TODGA：无交叉**（Δ +2.01→+0.57）。"
     "**★ ⇒ 对本项目 H16 的意义**：「交叉位置由具体配体对决定」获得**又一体系的支持**"
     "（同一介质、同一条件下的三对中，一对无交叉、一对有 3 处近噪声交叉）"
     "**但本轮的三对都不同分子式** ⇒ **H16 所需的「同分异构体对」缺口仍未闭合**。"
     "**★ ② 平台检验（把定性表述数值化）**："
     "**原文断言**：「steep upward slope for light REEs … for mid and heavy Ln, the trend "
     "starts to plateau」；「This crowding-in ceases midway through the series **at about Gd**」。"
     "**实测两段平均增量**：TODGA 轻段 +0.337 vs 重段 +0.120（**比 2.82**）；"
     "DEHPDGA +0.183 vs +0.090（**2.05**）；DMDODGA +0.246 vs +0.072（**3.41**）"
     "⇒ **「轻段陡、重段平」在 3/3 个配体上成立 ✓（定性结构获支持）**。"
     "**但「趋平起点」**：首个低于中位增量的区间 —— TODGA **Ce→Pr**、DEHPDGA **Pr→Nd**、"
     "DMDODGA **Sm→Gd** ⇒ **仅 1/3 含 Gd** ⇒ **原文的「about Gd」过强，须弱化为"
     "「中重稀土段」，且各配体的起点不同**。"
     "**★ ⇒ 这一检验是 H04「最优区间」与 H16「曲线形状」的共用结构特征**："
     "**「平台」是真实存在的，但其位置随配体而变、不是固定在某一个元素上。**",
     "PLAN_E/g99_osti_dga/PLATEAU_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C582",
     "★ **新增数据源**：OSTI 1831687（Flores et al. 2022, *Solv. Extr. Ion Exch.* 40(1/4), 6–27，"
     "开放获取）：含 **DMDODGA（= 本项目 Lᴵ）与 TODGA 的全镧系液-液序列**，"
     "条件与 Stamberga 2020 逐项相同（3 M HCl / 0.1 M DGA / Isopar-L+30% Exxal-13 / 25 °C / "
     "O:A=1:1 / 1 h / 0.5 mM each）；另含树脂体系（Dw，口径不同不合并）",
     "OBSERVED（PDF 获取 + 图注逐字）",
     "PLAN_E/g99_osti_dga/CROSS_LAB_CHECK.md; DEC-1106",
     "★★ 原文自证归属：DMDODGA > DEHPDGA > TODGA"),
    ("C583",
     "★★ **跨文献验证成功**：OSTI 的 TODGA 与 Stamberga 的 TODGA "
     "**MAD 0.035 log、MAX 0.082**（10 元素）⇒ ①**本项目此前的像素提取首次获得外部验证**；"
     "②两实验室实验可复现性良好；"
     "**★ 缺口**：Stamberga 配体 3（DMDODGA）此前从未被提取 ⇒ 无该配体的跨文献对照，"
     "但 OSTI 现提供其全 15 元素序列",
     "OBSERVED（逐元素对照）+ DERIVED（判定）",
     "PLAN_E/g99_osti_dga/CROSS_LAB_CHECK.md; DEC-1108",
     "★★★ **提取方法首次获外部确认**；★★ 实验可复现性获支持"),
    ("C584",
     "★ 两项定量结论：①**DMDODGA vs TODGA 无交叉但收敛**（Δ +1.75→+0.61）；"
     "vs DEHPDGA 3 处近噪声交叉（|Δ|≤0.1）⇒ H16 获又一体系支持但同分异构体对缺口未闭合；"
     "②**原文「plateau onset at about Gd」过强** —— 「轻段陡、重段平」3/3 成立"
     "（比 2.05–3.41），但平台起点各配体不同（TODGA Ce→Pr、DEHPDGA Pr→Nd、DMDODGA Sm→Gd），"
     "**仅 1/3 含 Gd** ⇒ 须弱化为「中重稀土段」",
     "DERIVED（现算增量 + 两段对比）",
     "PLAN_E/g99_osti_dga/PLATEAU_CHECK.md; DEC-1109",
     "★★ 「平台」真实存在但位置随配体而变（H04/H16 共用结构特征）"),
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

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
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