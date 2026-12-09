import io
import re

DECS = [
    ("DEC-1220",
     "【★★★★★★ ★★★ **三角定位：+0.15 log 偏置的【主源是 Dy panel】** —— 用 Pr 作第三把尺分离三个 panel】 "
     "**★ 方法**：设各 panel 相对偏置 δ_Nd、δ_Dy、δ_Pr，则 "
     "`偏差(Dy/Nd) = δ_Dy − δ_Nd`、`偏差(Dy/Pr) = δ_Dy − δ_Pr` "
     "⇒ **两者相减 = δ_Pr − δ_Nd ⇒ 可分离 Nd 与 Pr 的相对偏置。**"
     "**★ 实测（无循环分配，DEC-1218 方法）**："
     "**偏差(Dy/Nd)：均值 +0.176，SD 0.157，n=15**；"
     "**偏差(Dy/Pr)：均值 +0.103，SD 0.125，n=25**；"
     "**两者之差 = δ_Pr − δ_Nd = −0.073（< 0.1）** "
     "⇒ **Nd 与 Pr 的相对偏置基本一致 ⇒ 偏置主源是 Dy panel**"
     "（因为 Dy 同时出现在两个差值中，若 δ_Nd ≈ δ_Pr 则两个偏差都反映 δ_Dy）。"
     "**★ ⇒ 这是一个【可局部修正】的问题**：只需对 Dy panel 的 logD 做一个平移，"
     "**不需要重做 Nd 或 Pr 的提取。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_BIAS_DIAGNOSIS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1221",
     "【★★★★★★ ★★ **偏置的性质是「常数偏移」而非「尺度错」⇒ 可修正，但修正值不宜硬套**】 "
     "**★ 回归结果**：`偏差 = −0.0504 · logD_Dy + 0.2562`（r = −0.345，RMS = 0.130，n=25）"
     "⇒ **斜率 a = −0.050 接近 0（|a| < 0.05）⇒ 主要是【零点错】**，"
     "**截距 b = +0.256 但实测均值只有 +0.15**（因 logD_Dy 均值约 2.1，代回得 −0.106+0.256 = +0.150 ✓ 自洽）。"
     "**★ 按浓度的偏差**："
     "**0.01 M：+0.238（SD 0.210，散最大）**；"
     "**0.05 M：+0.155（SD 0.044）**；"
     "**0.10 M：+0.135（SD 0.147）**；"
     "**0.20 M：+0.067（SD 0.104）**；"
     "**0.40 M：+0.156（SD 0.054）。**"
     "**★★ ⇒ 两个关键观察**："
     "**① 偏差在各浓度都是正的（+0.07 … +0.24）⇒ 系统性同向，不是随机误差；**"
     "**② 但 0.01 M 处 SD 高达 0.210 ⇒ 低浓度区曲线识别的**不确定性**远大于偏置本身** "
     "⇒ **在低浓度做跨稀释剂比较时，主要误差不是 +0.15 的偏置，而是 ±0.2 的识别噪声。**"
     "**★ ⇒ 建议（不硬套修正）**："
     "**· 若分析只关心【排序/趋势】（如 UT03 的峰值），+0.15 常数偏置不影响 ⇒ 无需修正；**"
     "**· 若分析需要【绝对 SF 值】，应直接用 Table 2 的印刷 SF，不要用图读 D 现算** "
     "（现算会把 +0.15 偏置带进去，使 SF 高 1.41 倍）；"
     "**· 不要简单「减去 0.15」** —— 因为 0.01 M 处 SD 0.21 > 偏置 0.15，减了反而引入更大的相对误差。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_BIAS_DIAGNOSIS.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C695",
     "★★★ **三角定位：+0.15 偏置主源是 Dy panel**：设 δ_Nd/δ_Dy/δ_Pr，"
     "则偏差(Dy/Nd)=δ_Dy−δ_Nd、偏差(Dy/Pr)=δ_Dy−δ_Pr，相减=δ_Pr−δ_Nd；"
     "**实测偏差(Dy/Nd)=+0.176（SD 0.157，n=15）、偏差(Dy/Pr)=+0.103（SD 0.125，n=25）、差 −0.073<0.1** ⇒ "
     "**Nd 与 Pr 相对偏置一致 ⇒ 主源 Dy panel** ⇒ **只需平移 Dy 的 logD，不必重做 Nd/Pr 提取**",
     "DERIVED（三点定位）",
     "PLAN_U/december_sprint/outputs_auditor/U030_BIAS_DIAGNOSIS.md; DEC-1220",
     "★★★ 可局部修正"),
    ("C696",
     "★★ **偏置性质=常数偏移（非尺度错），但不宜硬套修正**：`偏差 = −0.050·logD_Dy + 0.256`"
     "（r=−0.345，RMS 0.130）⇒ **a≈0 ⇒ 零点错**；按浓度：0.01M +0.238(SD **0.210**)、"
     "0.05M +0.155(0.044)、0.10M +0.135(0.147)、0.20M +0.067(0.104)、0.40M +0.156(0.054)；"
     "**①偏差全为正（+0.07~+0.24）⇒ 系统性同向 ②但 0.01M 处 SD 0.210 ≫ 偏置** ⇒ "
     "**低浓度主要误差是识别噪声不是偏置** ⇒ **排序/趋势分析无需修正；绝对 SF 应用 Table 2 印刷值；"
     "不要简单减 0.15（0.01M 会引入更大相对误差）**",
     "DERIVED（回归诊断）",
     "PLAN_U/december_sprint/outputs_auditor/U030_BIAS_DIAGNOSIS.md; DEC-1221",
     "★★ 修正建议要分层")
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