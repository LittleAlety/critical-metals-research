#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1000.py — 记录 H16 交叉点分析（DEC-1000~1002）+ 台账 C478-C480
============================================================
CALIBER_CARD
  C  Context      : 首次在本项目做**像素级图像数据提取**（PyMuPDF 渲染 + 颜色分割 +
                    局部密集峰 + Table 1 反标定自校验），用于检验 H16 的
                    「crossover interval in independent isomer pairs」。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1000.py
"""
import re

DECS = [
    ("DEC-1000",
     "【★★★★★★ 首次像素级图像数据提取成功（自校验最大偏差 0.037 log 单位），"
     "且 v1 失败时脚本按设计拒绝输出】 "
     "**方法链**：PyMuPDF 300 dpi 渲染 → ACS 图例色分割 → x 方向元素位聚类 → "
     "簇心/局部密集峰 → **用印刷 Table 1 的已知值反标定 y 轴** → 输出。"
     "**★ 关键：v1 全配体统一提取时自校验最大偏差 2.13 log 单位 ⇒ 脚本拒绝输出**"
     "（DEC-932「读图必须可证伪」的纪律**实际生效**）。"
     "**诊断**：配体 1/9/10 像素簇干净（y 跨度 ≤20 px），**配体 3（灰色）与灰度文字/误差棒同色，"
     "y 跨度达 567 px** ⇒ 改为**分治**：用干净配体反标定 + 配体 3 用期望位置附近的密集峰。"
     "**v2 结果**：配体 1/9/10 **全部通过自校验（最大偏差 0.037 log 单位，"
     "远优于 0.15 阈值）**；**配体 3 仍未通过（0.93）⇒ 如实排除，不输出**。"
     "**★ 另一项工具性发现**：**PyMuPDF（fitz）在本环境现已可用** —— "
     "DEC-881 记录的「无 fitz/PyMuPDF/pdftoppm/gs/mutool」**已过期**（运行环境更新），"
     "**图像级数据提取从此可行**（此前只能渲染整页再目视）。",
     "scripts/pe_g14_extract_fig4d.py",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1001",
     "【★★★★★ ★ H16 得到一个明确的负面结果：异构体对的交叉并非必然，"
     "而是特定配体对的性质】 "
     "**H16 的 `new_data_required` 明确写着「crossover interval in independent isomer pairs」**。"
     "Stamberga 2020 的 Figure 4d 提供两个结构异构体对："
     "**配体 9**（N,N′ = n-octyl+甲基；N′,N′ = n-octyl+甲基）"
     "vs **配体 10**（N,N′ = n-octyl；N′,N′ = n-octyl+甲基）"
     "—— 取代基总数相同，仅分配方式不同。"
     "**★ 提取结果（配体 9 与 10 共有的 La→Sm 五点）**："
     "logSF(9/La) = 0.000 / 0.376 / 0.753 / 1.223 / 2.835；"
     "logSF(10/La) = 0.000 / 0.282 / 0.718 / 0.965 / 1.682"
     "⇒ **差值全程为正，无符号变化 ⇒ 两条选择性曲线不交叉**。"
     "**★ 对照**：本项目的 LI(DMDODGA) vs LII 在 **Ce–Pr 之间交叉**（DEC-958）；"
     "而 Stamberga 的 **TODGA(1) vs 配体 9**（**非**异构体对）反而在 **La–Ce 之间交叉**。"
     "**⇒ ★ 结论：交叉位置由「具体配体对」决定，而非由「对称性 vs 不对称」决定** —— "
     "**H16 的原表述「配体结构决定镧系选择性曲线的交叉位置」过于笼统**，"
     "更准确的说法是「**特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定**」。",
     "PLAN_E/g12_stamberga2020/H16_CROSSOVER_FINDINGS.md",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-1002",
     "【★★★ 一次提取失败带来的方法学收获：抗锯齿会摧毁颜色分割的前提】 "
     "**问题**：配体 9 的橙红色叉号在 300 dpi 渲染后**几乎没有纯色像素**"
     "（实测纯橙色像素仅 15 个/全图），因为抗锯齿把细笔画混成大量浅色。"
     "**原分类器（最近纯色）因此只能提取到 4 个元素位。**"
     "**修复**：改用**色相规则**（r−g > 30 且 g−b > 12 且 r > 170）而非最近纯色"
     "⇒ 配体 9 提取点由 4 增至 5。"
     "**★ 推广教训**：**图像分割的判据必须匹配标记的实际绘制形态** —— "
     "实心圆点可用最近纯色，**细笔画叉号必须用色相/饱和度规则**。"
     "**★ 与 DEC-961 同族**：这次是「判据选错导致静默漏数据」，"
     "**若不是去看「提取点数是否合理」（4 vs 期望 13），就会把严重欠提取的数据当成结果**。"
     "⇒ **追加规则：任何图像提取都必须先检查「提取点数量是否与图面合理预期相符」**。",
     "scripts/pe_g14_extract_fig4d.py",
     "★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C478",
     "★ 异构体对 9 vs 10 的 logSF(金属/La) 序列（图像提取，L1，自校验最大偏差 0.037）："
     "配体 9 = 0.000/0.376/0.753/1.223/2.835；配体 10 = 0.000/0.282/0.718/0.965/1.682"
     "（La/Ce/Pr/Nd/Sm）",
     "OBSERVED（图像提取，经 Table 1 反标定校验，L1）",
     "PLAN_E/g12_stammerga2020/h16_crossover_isomer_pair_9_10.csv; DEC-1001",
     "★ 差值全程为正 ⇒ **不交叉**；对照 TODGA(1) vs 9（非异构体对）反而在 La–Ce 交叉"),
    ("C479",
     "★ Figure 4d 的像素级提取：配体 1/9/10 共 24 个 log D 点，"
     "反标定式 log D = -0.011764·y_px + 5.9093，自校验最大偏差 0.037 log 单位；"
     "配体 3 因灰色污染未通过，已排除",
     "DERIVED（图像提取，L1）",
     "PLAN_E/g12_stamberga2020/FIG4D_EXTRACTION_VALIDATION.md; DEC-1000",
     "★ v1 曾因偏差 2.13 被拒输出 ⇒ 自校验机制实际生效"),
    ("C480",
     "★ PyMuPDF 在本环境现已可用（DEC-881 的「无 fitz/PyMuPDF」限制已过期）⇒ "
     "图像级数据提取可行；抗锯齿使细笔画标记需用色相规则而非最近纯色",
     "OBSERVED（环境与工具事实）",
     "scripts/pe_g14_render_crop.py; DEC-1002",
     "★ 工具能力更新，影响后续所有「读图」类工作的可行性"),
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
    new = """#### 判定更新（PE-G14，2026-12-04，DEC-1000~1002）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H16 交叉位置 Z\\*** | **PENDING（维持；★ 表述须修正，并获得一个负面结果）** | **★ 首次做像素级图像数据提取**（PyMuPDF 渲染 + 颜色分割 + 局部密集峰 + Table 1 反标定，**自校验最大偏差 0.037 log 单位**），检验 H16 指定的「independent isomer pairs」。**结果**：异构体对 **9 vs 10 在 La→Sm 全程不交叉**（差值恒正）；而**非**异构体对的 TODGA(1) vs 9 反而在 La–Ce 交叉 ⇒ **交叉位置由「具体配体对」决定，而非由对称性决定**。**★ H16 原表述「配体结构决定镧系选择性曲线的交叉位置」过于笼统**，更准确是「**特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定**」 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H16 表述修正）")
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
