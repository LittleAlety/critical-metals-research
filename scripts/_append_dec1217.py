import io
import re

DECS = [
    ("DEC-1217",
     "【★★★★★★ ★★★ ★★ **我抓到自己两轮的方法里有循环论证，已修正** —— "
     "「用 SF 定 Dy 标签，再用 SF 验证」是构造性的】 "
     "**★ 循环在哪里**：DEC-1215/1216 我用「Table 2 的 SF 配对」定 Dy 的稀释剂标签，"
     "**然后又用「实测 ΔlogD − logSF 的 SD」来验证分配** —— "
     "**但 ΔlogD 已经被 SF 优化过 ⇒ 残差必然小 ⇒ 验证是构造性的。**"
     "**★ 更硬的矛盾（这是发现循环的线索）**："
     "**我用原文效率顺序检查【Dy 自己的 D 排序】，5 个浓度里只有 2 个符合**"
     "（0.05 与 0.40 M 符合；0.01 是 Solvent 70 > Cyclohexanone；0.10 与 0.20 是 Cyclohexanone > Hexane）"
     "⇒ **若 Dy 标签正确，其 D 排序也应符合效率顺序** ⇒ **SF 配对与效率顺序冲突。**"
     "**★★ 修正方法（DEC-1218）**：**原文效率顺序说的是「diluents 的效率」，对 Nd 与 Dy 都适用** ⇒ "
     "**两者各自按 logD 降序贴同一顺序、配对 i↔i ⇒ 完全不用 SF 做分配** "
     "⇒ **SF 变成真正独立的第三方验证。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_CIRCULARITY_AUDIT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1218",
     "【★★★★★★ ★★★ ★★ **无循环分配的结果：排序自洽（SD 0.139）但有 +0.150 log 的系统偏置** "
     "—— 两个结论必须分开说】 "
     "**★ 方法**：**Nd 与 Dy 各自按 logD 降序贴原文效率顺序、配对 i↔i；SF 只用于事后验证。**"
     "**★ 结果（25 个点：5 浓度 × 5 稀释剂）**："
     "**偏差（实测 ΔlogD − logSF）：均值 +0.150；标准差 0.139；|偏差| 中位 0.134；"
     "最大正偏差 +0.578；最大负偏差 −0.124。**"
     "**★★ 必须分成两个结论**："
     "**① 【排序正确】SD 仅 0.139（远 < 0.3）⇒ 效率顺序与 SF 的【相对结构】高度一致** ⇒ "
     "**「哪个稀释剂的 Dy/Nd 选择性更高」这个排序是可信的**；"
     "**② 【但有系统偏置 +0.150 log】—— 实测 ΔlogD 比 Table 2 的 logSF 系统性【偏大】约 0.15** "
     "（即实测 SF 比 Table 2 高约 10^0.15 = **1.41 倍**）"
     "⇒ **这说明 Dy 的 logD 系统性偏高，或 Nd 的 logD 系统性偏低**，"
     "**是一个【跨 panel 的相对标定偏置】。**"
     "**★ 可能来源**：**Nd panel 的 y 轴步长是 1.0，而 Pr/Dy 是 0.5** —— "
     "**分辨率不同可能导致 Nd 的 logD 被系统性地读低**。"
     "**★★ ⇒ 结论**：**标签（相对排序）可信；但 Nd/Dy 的【绝对 logD 之间存在 +0.15 的相对偏置】"
     "⇒ 用 SF = D_Dy/D_Nd 做分析时，实测 SF 应除以 1.41 才与 Table 2 一致；"
     "或直接使用 Table 2 的 SF，不用图读的。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_CLEAN_ASSIGNMENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1219",
     "【★★★★★★ ★★ **第三次自我纠错：本轮我在同一件事上犯了两次方法错误** —— "
     "先「SF 定标签」的循环，再「效率顺序 vs SF 交叉验证」的伪独立】 "
     "**★ 第一次错（DEC-1215/1216）**：以为「SF 能定稀释剂标签」。"
     "**错因**：SF 只给比率差值，**能定配对、不能定标签**。"
     "**★ 第二次错（DEC-1216 的「交叉验证」）**：我说「效率顺序与 SF 两个独立来源自洽（SD 0.111）」—— "
     "**但那个 0.111 是在【用 SF 定过标签之后】算的 ⇒ 伪独立。**"
     "**★★ ⇒ 这两次错的共同结构**：**我总想把「两个来源」用在同一件事上，"
     "而没有先分清【每个来源能确定什么】。**"
     "**· 效率顺序 → 能定标签（绝对身份）**；"
     "**· Table 2 的 SF → 能定配对（相对关系）**；"
     "**· 两者【信息类型不同】，不能互相替代，只能在【各自独立完成分配后】比较结果。**"
     "**★ ⇒ 纪律（第十四条）：在声称「两个来源独立验证」之前，必须先写出"
     "「来源 A 能确定什么 / 来源 B 能确定什么 / 它们是否被用在同一个环节」。** "
     "**若任一来源参与了构造，它就不能再作为验证。**"
     "**这条是 DEC-1102（检查器须先被负向测试）与 DEC-1212（先怀疑判据）的补充。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_CLEAN_ASSIGNMENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C692",
     "★★★ **抓到自己的循环论证**：用「Table 2 的 SF 配对」定 Dy 标签、又用「ΔlogD − logSF 的 SD」验证 ⇒ "
     "**残差已被优化 ⇒ 构造性**；**线索是：用原文效率顺序检查 Dy 自己的 D 排序，仅 2/5 列符合**"
     "（0.01: Solvent70>Cyclohexanone；0.10/0.20: Cyclohexanone>Hexane）⇒ **SF 配对与效率顺序冲突** ⇒ "
     "**修正：Nd/Dy 各自按 logD 降序贴效率顺序、配对 i↔i，完全不用 SF 分配** ⇒ **SF 变真独立验证**",
     "DERIVED（自我纠错）",
     "PLAN_U/december_sprint/outputs_auditor/U030_CIRCULARITY_AUDIT.md; DEC-1217",
     "★★★ 构造性验证的典型"),
    ("C693",
     "★★★ **无循环分配结果：排序自洽但存在 +0.150 log 系统偏置** —— 25 点（5 浓度×5 稀释剂）"
     "偏差均值 **+0.150**、SD **0.139**、\\|偏差\\| 中位 0.134、最大正 +0.578、最大负 −0.124 ⇒ "
     "**①排序正确（SD 0.139 << 0.3）⇒ 「哪个稀释剂选择性更高」可信**；"
     "**②但实测 ΔlogD 比 logSF 系统性偏大 0.15（实测 SF 高 1.41 倍）⇒ Dy/Nd 存在跨 panel 相对标定偏置**；"
     "**可能来源：Nd panel y 步长 1.0 而 Pr/Dy 是 0.5 ⇒ Nd 的 logD 可能被读低** ⇒ "
     "**用 SF 时应除以 1.41，或直接用 Table 2 的 SF**",
     "DERIVED（无循环检验）",
     "PLAN_U/december_sprint/outputs_auditor/U030_CLEAN_ASSIGNMENT.md; DEC-1218",
     "★★★ 两结论必须分开说"),
    ("C694",
     "★★★ **同一件事上两次方法错误 + 纪律第十四条**：①以为 SF 能定标签（SF 只给比率，能定配对不能定标签）"
     "②说「效率顺序与 SF 两独立来源自洽 SD 0.111」但那是用 SF 定过标签后算的 ⇒ 伪独立；"
     "**共同结构：总想把两个来源用在同一件事上，没先分清每个来源能确定什么**"
     "（效率顺序→定标签；SF→定配对；信息类型不同不能互相替代）⇒ "
     "**纪律第十四条：声称「两来源独立验证」前，必须写出「A 能确定什么 / B 能确定什么 / 是否用在同一环节」；"
     "任一来源参与了构造就不能再作验证**（DEC-1102、DEC-1212 的补充）",
     "DERIVED（纪律建立）",
     "PLAN_U/december_sprint/outputs_auditor/U030_CLEAN_ASSIGNMENT.md; DEC-1219",
     "★★★ 纪律第十四条")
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
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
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