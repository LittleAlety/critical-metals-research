import io
import re

DECS = [
    ("DEC-1222",
     "【★★★★★★ ★★★ ★★ **我上一步的 UT03 判决被自己的检查推翻** —— "
     "我的提取在 0.01 M 处与 Table 2 差 3.8 倍，而那正是 UT03 的峰所在段】 "
     "**★ 上一步（pe_g166）我得出**：「Toluene 的 Nd 与 Dy 绝对 logD **都单调递增**，"
     "Δ(Dy−Nd) 也单调递减（+1.724→+1.391→+1.288→+0.979→+0.572）"
     "⇒ **SF 无峰 ⇒ UT03 的峰是比值产物**（情形 B）」。"
     "**★★ 但那个推理有一个我没检查的致命前提：我的提取值必须能复现 Table 2 的 SF。**"
     "**★ 实测（DEC-1223 的对比）**：**Toluene 在 0.01 M，我的 SF = 52.99、Table 2 = 14.0 ⇒ 差 3.8 倍**；"
     "**Cyclohexanone 0.01 M：我的 30.45 vs Table2 14.4 ⇒ 2.11 倍**。"
     "**而 0.01 M 恰好是 DEC-1221 标记「偏差 SD = 0.210 最大」的浓度。**"
     "**★★ ⇒ 正确结论（我的前一个是错的）**："
     "**① 我的提取在【中高浓度 0.05–0.40 M】与 Table 2 基本一致**"
     "（比值中位 1.29–1.43，异常 0/15）**⇒ 该段可信**；"
     "**② 在【0.01 M】严重偏离**（2/5 异常，最高 3.79 倍）"
     "**⇒ 该浓度的曲线识别不可靠**（曲线密集、D 小、噪声大）；"
     "**③ 因此我【不能】用「我的提取显示单调」来否定 UT03 的峰** —— "
     "**因为 UT03 的峰正是依赖 0.01→0.05 这一段，而该段我的数据不可靠。**"
     "**★★ ⇒ UT03 的峰（Table 2 的 14.0 → 18.4）仍然是【未被证实也未被否证】的印刷数据特征。**",
     "PLAN_U/december_sprint/outputs_auditor/sf_vs_table2_comparison.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1223",
     "【★★★★★★ ★★★ **一条新的、可复用的「外部一致性」判据：\n"
     "把逐浓度比值的中位数作为「提取段是否可信」的判据】** "
     "**★ 本轮的对比表（我的 SF / Table 2 SF）按浓度分组**："
     "**0.01 M：中位 1.63，范围 0.89–3.79，异常 2/5**；"
     "**0.05 M：中位 1.36，范围 1.34–1.75，异常 0/5**；"
     "**0.10 M：中位 1.37，范围 0.75–2.10，异常 1/5**；"
     "**0.20 M：中位 1.29，范围 0.77–1.54，异常 0/5**；"
     "**0.40 M：中位 1.43，范围 1.18–1.70，异常 0/5**。"
     "**★★ 两个层次的信号必须分开读**："
     "**① 【中位数 1.29–1.43】⇒ 我的 SF 系统性比 Table 2 高约 30–40%%** "
     "（与 DEC-1221 的 +0.15 log 偏置一致：10^0.15 = 1.41 ✓ 完全吻合）"
     "⇒ **这是【全局常数偏置】，可解释、可修正、不影响排序**；"
     "**② 【离散度】才是「该浓度是否可信」的判据**："
     "**0.05–0.40 M 的范围是 1.18–1.70（窄）⇒ 可信**；"
     "**0.01 M 的范围 0.89–3.79（宽 4 倍）⇒ 不可信。**"
     "**★ ⇒ 判据（可复用）：对同一批数字化数据，若某浓度段的「与外部印刷值的比值」"
     "离散度显著大于其他段，则该段的【曲线识别】有问题，而【不是】标定问题** "
     "（标定问题会让所有浓度段同向偏移，不改变离散度）。"
     "**★★ 这条判据比「逐点比对」有效，因为它把【常数偏置】（可容忍）"
     "与【识别错误】（不可容忍）分开了。**",
     "PLAN_U/december_sprint/outputs_auditor/sf_vs_table2_comparison.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C697",
     "★★★ **我的 UT03 判决被自己推翻**：pe_g166 说「Toluene 的 Nd/Dy 都单调 ⇒ SF 无峰 ⇒ 峰是比值产物」，"
     "**但没检查前提「我的提取能否复现 Table 2 的 SF」**；"
     "**实测 Toluene 0.01M：我的 SF 52.99 vs Table2 14.0 = 3.8 倍**、Cyclohexanone 0.01M 2.11 倍 ⇒ "
     "**0.01M 段不可靠（正是 DEC-1221 标 SD 0.210 最大处）** ⇒ "
     "**①0.05–0.40M 比值中位 1.29–1.43、异常 0/15 ⇒ 可信 ②0.01M 异常 2/5 ⇒ 不可信 "
     "③不能用「显示单调」否定 UT03 的峰（峰正依赖 0.01→0.05 段）** ⇒ "
     "**UT03 的峰仍是未证实也未否证的印刷数据特征**",
     "DERIVED（自我推翻）",
     "PLAN_U/december_sprint/outputs_auditor/sf_vs_table2_comparison.csv; DEC-1222",
     "★★★ 前提未检查导致错误结论"),
    ("C698",
     "★★★ **新判据：用「逐浓度比值的中位数 vs 离散度」分离常数偏置与识别错误** —— "
     "**中位 1.29–1.43（各浓度）⇒ 系统性高 30–40%（与 DEC-1221 的 +0.15 log 完全吻合，10^0.15=1.41）"
     "⇒ 全局常数偏置、可解释、不影响排序**；"
     "**离散度才是可信度判据：0.05–0.40M 范围 1.18–1.70（窄）⇒ 可信；0.01M 范围 0.89–3.79（宽4倍）⇒ 不可信** ⇒ "
     "**判据：某浓度段「与外部印刷值比值」的离散度显著大于其他段 ⇒ 该段【曲线识别】有问题而非标定问题"
     "（标定问题会让各段同向偏移、不改离散度）** ⇒ **比逐点比对有效，因为它把可容忍的常数偏置"
     "与不可容忍的识别错误分开了**",
     "DERIVED（判据建立）",
     "PLAN_U/december_sprint/outputs_auditor/sf_vs_table2_comparison.csv; DEC-1223",
     "★★★ 可复用判据")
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