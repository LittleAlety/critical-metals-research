#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1164.py — U030 前置步骤完成：原文「ppm scale」的直接判决（DEC-1164~1166）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 用户要求先查「0.2 M 的原始仪器数据是否可信」（U030 前置），
                    本轮在原文方法学中找到直接答案。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1164.py
"""
import re

DECS = [
    ("DEC-1164",
     "【★★★★★★ ★★★ ★★ **U030 前置步骤完成：原文「ICP-OES (ppm scale)」的直接证据"
     "把 P1（测量限制）从「不可排除」提升为「有正向证据」—— 但只对 Dy】** "
     "**★ 三项原文逐字（Gergoric 2017 方法学）**："
     "**① 「The samples were further diluted with 0.5 M HNO₃ … for measurement with "
     "ICP-OES (ppm scale)」** ⇒ **作者自己声明工作在【ppm 量级】；**"
     "**② 「The distribution ratios were calculated as mass balance, the concentration of "
     "the elements in the aqueous solution before and after the extraction」** ⇒ "
     "**D 是【差减法】：`D = (C₀ − C_aq)/(θ·C_aq)`；**"
     "**③ 原文未给 LOD/LOQ 数值** ⇒ 只能与「作者声明的量程」比较，不能给确切失效阈值。"
     "**★ 逐点换算（ppb = C_aq(mol/L) × 原子量 × 1e6）的结果**："
     "**Nd**：0.01→958,128 / 0.05→378,975 / 0.10→67,119 / **0.20→6,011** / **0.40→1,802 ppb** "
     "⇒ **全程 ≥1 ppm ⇒ 可靠**；"
     "**Pr**：98,573 / 41,187 / 7,653 / **646** / **195 ppb** ⇒ 0.2 M 起略低于 1 ppm；"
     "**Dy**：23,556 / 1,355 / 214 / **34.7** / **34.9 ppb** "
     "⇒ **0.2 M 与 0.4 M 处仅约 35 ppb ≈ 0.035 ppm，远低于 ppm 量级。**"
     "**★★ ⇒ 判决**：**在 0.2 M 处 —— Nd 6.0 ppm（可靠）、Dy 0.035 ppm（不可靠）；"
     "而 Dy 正是唯一「违反下界」的金属。**"
     "**★ 这不是「猜测的 LOD 解释」，而是【作者自己声明的仪器量程】与其【数据点浓度】的直接比较。**",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1165",
     "【★★★★★★ ★★★ ★★ **差减法在高萃取率下的放大因子是【代数必然】："
     "Dy 的 f = 0.9992 ⇒ C_aq 的 1% 误差 ⇒ D 的 1240% 误差**】 "
     "**★ 推导**：`D = (C₀ − C_aq)/(θ·C_aq)` ⇒ "
     "**`∂lnD/∂lnC_aq = −C₀/(C₀ − C_aq) = −1/(1−f)`**"
     "（f = θD/(1+θD) 为萃取分数，θ=1）。"
     "**★ 实测放大因子**："
     "**Nd**：0.20 M → 168.9、0.40 M → 563.3；"
     "**Pr**：0.20 M → 162.3、0.40 M → 538.9；"
     "**Dy**：0.20 M → **1243.3**、0.40 M → **1238.2**。"
     "**★ ⇒ 即使 C_aq 只有 1% 的测量误差，D 也会有 100–1240% 的误差。**"
     "**★★ 关键含义**：**在高萃取率区，差减法的 D【在原理上】就不能区分"
     "「真实平台」与「C_aq 被截断」** —— "
     "**因为二者都以「D 恒定」的形式出现，而差减法对 C_aq 的微小偏差放大超过千倍。**"
     "**★ 这一条比「LOD 数值未知」更强**：它不依赖任何 LOD 的具体数值，"
     "**只依赖「D 由差减法算得」这一事实** ⇒ "
     "**即便 LOD 很低，差减法的误差放大仍然存在。**",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1166",
     "【★★★★★★ ★★ 按新 E 体系定级：Dy 的高浓度平台 = **E2（排除类）+ 部分 E4（机制辨识）**，"
     "**不是 E3**；而低浓度段的 SF 峰**反例地位保留**】 "
     "**★ 五条证据合并（全部为「强」）**："
     "**E-a 原文量程（逐字 ppm scale）；**"
     "**E-b Dy 在 0.2–0.4 M = 35 ppb，低于 ppm（算术）；**"
     "**E-c Nd 在同点 = 6011 ppb，在 ppm 之上（同文对照）；**"
     "**E-d 差减法放大因子 Dy ≈ 1240（代数）；**"
     "**E-e Nd/Dy 斜率比 = −290，远超 [0.5,2] ⇒ 排除全部配体侧机制（DEC-1159）。**"
     "**★ ⇒ 定级**："
     "**对 Dy 的「高浓度平台」：P1（测量限制）获得【直接正向证据】"
     "⇒ 达到 E2（结构性排除配体侧机制）+ 部分 E4（用「ppb vs ppm」这一【独立物理量】辨识机制）；"
     "【但仍不是 E3】** —— **因为它尚未预测一个未参与建模的新数据点。**"
     "**★ 而低浓度段的 SF 峰【不受影响】**：其 Dy 的 C_aq 为 **1,355–23,556 ppb（0.05–0.01 M）**，"
     "**远在 ppm 之上** ⇒ **UT03 的反例地位保留** "
     "⇒ **这与用户第 4 条修正完全一致：「高浓度平台」与「低浓度峰」是两个独立证据问题。**"
     "**★★ ⇒ 本轮最重要的方法学结论**："
     "**「检测限伪影」在本案中【不需要知道 LOD 的具体数值】就能成立** —— "
     "只需三条：(i) 作者声明 ppm 量程、(ii) 该点浓度约 35 ppb、(iii) D 由差减法算得。"
     "**这三条都是原文/代数事实，不是估计。**"
     "**★ 而此前（DEC-1136/1155）我一直在用「ICP-OES 典型 LOD 60–600 nM」这类外部参考值，"
     "那是不必要的弱论证 —— 原文的量程声明比任何外部 LOD 参考都更直接。**",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C639",
     "★★★ **原文直接证据**：「diluted … for measurement with **ICP-OES (ppm scale)**」+ "
     "「D was calculated as **mass balance** … before and after」⇒ D 为差减法；"
     "**逐点 ppb**：Nd 958128/378975/67119/**6011**/**1802**（全程 ≥1 ppm 可靠）、"
     "Pr 98573/41187/7653/646/195、**Dy 23556/1355/214/34.7/34.9** "
     "⇒ **0.2 M 处 Nd 6.0 ppm（可靠）vs Dy 0.035 ppm（不可靠），而 Dy 正是唯一违反下界的金属**",
     "OBSERVED（原文逐字 + 算术换算）",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md; DEC-1164",
     "★★★ 不需外部 LOD 参考，原文量程声明已足够"),
    ("C640",
     "★★★ **差减法放大因子的代数必然**：`∂lnD/∂lnC_aq = −1/(1−f)`；"
     "实测 **A(Nd)=168.9/563.3、A(Pr)=162.3/538.9、A(Dy)=1243.3/1238.2**（0.2/0.4 M）⇒ "
     "**C_aq 的 1% 误差 ⇒ D 的 100–1240% 误差**；"
     "**⇒ 高萃取率区差减法的 D 在原理上无法区分「真实平台」与「C_aq 被截断」；"
     "且此结论【不依赖 LOD 数值】**",
     "DERIVED（代数 + 现算）",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md; DEC-1165",
     "★★ 比「LOD 未知」更强的论断"),
    ("C641",
     "★★ **按 E 体系定级**：Dy 高浓度平台 = **E2（排除配体侧机制）+ 部分 E4（用 ppb-vs-ppm 这一独立物理量辨识）**，"
     "**不是 E3**（未预测未参与建模的新点）；"
     "**低浓度 SF 峰（C_aq 1355–23556 ppb，远在 ppm 之上）反例地位保留** ⇒ "
     "**与修正 4 一致：平台与峰是两个独立证据问题**；"
     "**★ 方法学结论：检测限伪影不需知道 LOD 数值即可确立（只需量程声明 + 该点浓度 + 差减法三项事实）**",
     "DERIVED（定级 + 边界）",
     "PLAN_U/v02_finite_loading/PPM_SCALE_VERDICT.md; DEC-1166",
     "★★ 弱化了此前依赖外部 LOD 参考的论证")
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