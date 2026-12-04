import io
import re

DECS = [
    ("DEC-1272",
     "【★★★★★★ ★★★ ★★ **G3 达成：从原文找到 4 条观测结构的明确依据，构建了【有依据】的观测模型** "
     "—— 而不是「伪造删失似然」】 "
     "**★ 此前我把 G3 判为「⚠ 部分」，理由是「无正式 LOD/LOQ」。但本轮从 Gergoric 2017 全文中"
     "找到 4 条明确的观测结构信息**："
     "**① 「performed in **triplicates**, uncertainties expressed as **±1 σ**」 ⇒ 误差类型 = 1σ, n=3；**"
     "**② 「**diluted with 0.5 M HNO3** for ICP-OES (**ppm scale**)」 ⇒ 有稀释步骤、量级 ppm、无正式 LOD；**"
     "**③ 「D calculated as **mass balance**, concentration **before and after**」 ⇒ D 由差减法算出；**"
     "**④ 总溶解「sum ... around **95–97%**」 ⇒ 质量分数有 3–5% 未解释缺口。**"
     "**★★ 第 3 条最关键：D 由差减法 ⇒ 误差被放大。本脚本推导出显式形式**："
     "**`σ_D/D = ε · sqrt[1 + (1/(1+D))²] · (1+D)/D ≡ ε · A(D)`** "
     "⇒ **A → 1（D→∞）、A → ∞（D→0）。**"
     "**★ 本项目 73 点的放大因子：范围 1.00–44.2，中位 1.01，>10× 的有 6 个（8%）。**",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1273",
     "【★★★★★★ ★★★ ★★ **一个重要的理论发现：0.01 M 段不可靠的【根本原因】是差减法放大，"
     "不是我读错了图】** "
     "**★★ 此前（DEC-1222/1224）我判定 0.01 M 段「标签不可靠」，"
     "但归因是【图读误差】（「Nd 的 5 个点只跨 0.77 log、排序易被噪声改变」）。**"
     "**★ 本轮的观测模型给出【更根本的解释】**："
     "**· 放大 >10× 的 6 个点，全部落在【0.01–0.05 M 段】；**"
     "**· 最低 D = 0.0325（logD = −1.49）⇒ 放大因子 A = 44.2；**"
     "**· 即：该点的相对误差是单次 ICP 测量的 44 倍。**"
     "**★★ ⇒ 结论**：**「0.01 M 段不可靠不是数字化的问题，而是【差减法在低 D 端固有】的问题」** ——"
     "**即使图形完美、读数精确，该段的数据本身也只有 1/44 的精度。**"
     "**★ ⇒ 这个发现改变了对 UT03 的理解**："
     "**UT03 的峰依赖 0.01 M，而 0.01 M 的差减法放大是 37–44 倍 ⇒ "
     "该点的真实不确定度远大于 Table 2 报告的 ±（1σ, n=3）——"
     "因为原文的 ± 只反映【ICP 重复性】，不含差减法放大。**"
     "**★★ ⇒ 这是 G3 的核心贡献：把「测量误差」与「差减法放大」分开，"
     "而原文的 ± 只报了前者。**",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1274",
     "【★★★★★★ ★★ **G3 的第二个贡献：独立支持「平台不是测量上限」的结论**】 "
     "**★ 差减法的数学性质**：**D 大时 `C_a` 很小，但 `(C_b − C_a) ≈ C_b` ⇒ 相对误差不放大。**"
     "**→ 当 D = 1000 时，A = 1.00（几乎不放大）。**"
     "**★★ ⇒ 这与 DEC-1228 的结论【独立一致】**："
     "**DEC-1228 曾用「饱和点 D 跨 26.7 倍（44–1160）」否证「统一仪器上限」假说；**"
     "**本轮从【误差传播】角度给出第二条独立理由**："
     "**若平台是「D 太大测不准」造成的，则高 D 端的误差应【爆炸】；"
     "而差减法显示高 D 端误差【最小】（A→1）⇒「测不准」这个机制在数学上不成立。**"
     "**★ ⇒ 两条独立证据（饱和点跨度 + 误差单调性）共同支持「平台是物理的，不是测量的」。**"
     "**★ 但必须保留限制**：**差减法误差小 ≠ 没有其他上限**"
     "（如 ICP 的量程上限、稀释后低于定量限）⇒ "
     "**只能说「差减法不是天花板的原因」，不能说「绝对没有天花板」。**",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C747",
     "★★★ **G3 达成：从原文 4 条明确依据建观测模型**（「triplicates + ±1σ」⇒ 1σ,n=3；"
     "「diluted with 0.5M HNO3, ppm scale」⇒ 有稀释无正式 LOD；"
     "「D as mass balance, before and after」⇒ **差减法**；总溶解 95–97% ⇒ 3–5% 缺口）；"
     "**推导出 `σ_D/D = ε·sqrt[1+(1/(1+D))²]·(1+D)/D ≡ ε·A(D)`，A→1(D→∞)、A→∞(D→0)**；"
     "**73 点放大因子 1.00–44.2、中位 1.01、>10× 有 6 个（8%）** ⇒ **有依据的模型而非伪造删失似然**",
     "OBSERVED（原文引用 + 推导）",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md; DEC-1272",
     "★★★ G3 达成"),
    ("C748",
     "★★★ **重要理论发现：0.01 M 段不可靠的根本原因是差减法放大，不是图读误差** —— "
     "**放大 >10× 的 6 个点全部落在 0.01–0.05 M 段；最低 D=0.0325（logD=−1.49）⇒ A=44.2** ⇒ "
     "**0.01 M 段的相对误差是单次 ICP 测量的 44 倍** ⇒ "
     "**即使图形完美、读数精确，该段数据本身只有 1/44 精度** ⇒ "
     "**UT03 的峰依赖 0.01 M，而原文的 ±（1σ,n=3）只反映 ICP 重复性、不含差减法放大 ⇒ 该点真实不确定度远大于报告值** "
     "⇒ **这是 G3 的核心贡献：把「测量误差」与「差减法放大」分开**",
     "DERIVED（根因重定位）",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md; DEC-1273",
     "★★★ 根因在物理不在操作"),
    ("C749",
     "★★ **G3 独立支持「平台非测量上限」**：差减法 D 大时 (C_b−C_a)≈C_b ⇒ 相对误差不放大，"
     "**D=1000 时 A=1.00** ⇒ **若平台是「D 太大测不准」，高 D 端误差应爆炸，但实际最小** ⇒ "
     "**与 DEC-1228（饱和点 D 跨 26.7 倍）构成两条独立证据** ⇒ **平台是物理的**；"
     "**但保留限制：差减法误差小 ≠ 没有其他上限（ICP 量程、稀释后低于定量限）⇒ "
     "只能说「差减法不是天花板的原因」**",
     "DERIVED（交叉验证）",
     "PLAN_U/december_sprint/outputs/G3/OBSERVATION_MODEL.md; DEC-1274",
     "★★ 两条独立证据")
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