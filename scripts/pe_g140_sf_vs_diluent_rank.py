#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g140_sf_vs_diluent_rank.py — 用原文「稀释剂效率排序」检验 LOD 钉住假说（不需绝对 D）
=====================================================================================
CALIBER_CARD
  C  Context      : 用户要求检验：「把 5 稀释剂 × 5 浓度的 50 个 SF 值换算回 C_aq，
                    看『SF 开始下降』的浓度是否恰好是『Dy 的 C_aq 跌破 1 ppm』的浓度」。
                    **★ 诚实的限制**：**本项目只从 Fig.3a 图读了【甲苯】的 Nd log D**
                    （报告自注「visual estimates, not exact」），
                    **没有其余 4 种稀释剂的绝对 D** ⇒
                    **无法直接算出 50 个 C_aq。**
                    **★ 但原文提供了一个【我此前漏用】的独立信息**：
                    「The efficiency of the diluents decreases in the following order:
                    **hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol**」
                    ⇒ **各稀释剂的 D 有确定的大小次序**（不需绝对值）。
                    **★★ 由此可做一个【不需要绝对 D、也不需要 LOD 数值】的判决性检验**：
                    若 D_Dy 被同一个上限 D_max 钉住，则
                    **SF = D_Dy/D_Nd = D_max/D_Nd ⇒ SF 与 D_Nd 严格【负相关】**。
                    由于 D_Nd 的次序由原文给定，**我只需检验：
                    同一浓度下，SF 的大小次序是否与 D_Nd 的次序相反（秩相关 < 0）。**
                    **反之，若平台是真实热力学（每个稀释剂有自己的 D_max），
                    则 SF 与稀释剂效率之间没有必然的负相关关系。**
  A  Assumption   : ①**稀释剂效率次序**取原文逐字（hexane 最高、1-octanol 最低）；
                    ②**该次序对 Nd 与 Dy 都成立**（原文：「Distribution ratios of the REEs
                    increased with the concentration… The efficiency of the diluents decreases
                    in the following order」—— 是**对 REEs 整体**的陈述，非单金属）；
                    ③**判据**：Spearman ρ(log SF, 效率秩) —— 若 ρ ≈ −1 且显著 ⇒ 支持 LOD 钉住；
                    若 ρ ≈ 0 ⇒ 不支持。
  L  Limitation   : ①**这是【排序检验】，不是定量检验** —— 它不能给出 C_aq 的数值，
                    只能检验「SF 与稀释剂效率是否反向」；
                    ②效率次序是【定性】的，且原文未给量化误差 ⇒ 秩相关只能在 5 个点上算（幂次低）；
                    ③若「效率次序」本身在不同浓度下改变，则检验失效 ⇒ **必须逐浓度检查一致性**。
  I  Input        : Gergoric 2017 Table 2（本项目 `gergoric_full_matrix.csv`）+ 原文效率次序
  B  Bounds       : 只读；输出
  E  Expectation  : 逐浓度的秩相关 + 判决
  R  Reproduce    : python scripts/pe_g140_sf_vs_diluent_rank.py
"""
import csv
import glob
import os

OUT = 'PLAN_U/v02_finite_loading'
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
# 原文逐字：「The efficiency of the diluents decreases in the following order:
#            hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol」
# ⇒ 效率秩 1 = 最高
EFF_RANK = {'Hexane': 1, 'Cyclohexanone': 2, 'Solvent 70': 3, 'Toluene': 4,
            '1-Octanol': 5}


def spearman(x, y):
    """无 scipy 依赖的 Spearman（含并列取平均秩）"""
    def ranks(v):
        n = len(v)
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = sum((a - mx) ** 2 for a in rx) ** 0.5
    dy = sum((b - my) ** 2 for b in ry) ** 0.5
    return num / (dx * dy) if dx and dy else 0.0


def main():
    os.makedirs(OUT, exist_ok=True)
    src = glob.glob('PLAN_E/**/gergoric_full_matrix.csv', recursive=True)[0]
    # 读 SF(Dy/Nd)
    tab = {}
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        d = r['diluent'].strip()
        c = float(r['c_TODGA_M'])
        tab[(d, c)] = (float(r['SF_Dy_Nd']), float(r['err_Dy_Nd']),
                       float(r['SF_Dy_Pr']), float(r['err_Dy_Pr']))
    print("=" * 100)
    print("★ 数据源：%s（%d 个 SF 点）" % (src.replace('\\', '/'), len(tab)))
    print("=" * 100)

    # ---------- 0) 原文的效率次序（本检验的前提）----------
    print("""
  **★ 原文逐字（本检验的唯一前提）**：
  「The efficiency of the diluents decreases in the following order:
   **hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol**」
  ⇒ 效率秩（1 = 最高）：Hexane 1、Cyclohexanone 2、Solvent 70 3、Toluene 4、1-Octanol 5

  **★ 逻辑**：若 D_Dy 被同一个上限 D_max 钉住 ⇒ `SF = D_Dy/D_Nd = D_max/D_Nd`
  ⇒ **SF 与 D_Nd（即与稀释剂效率）【负相关】**。
  ⇒ **检验 statistic：Spearman(效率秩, SF)** —— 期望 **≈ −1**。
""")

    # ---------- 1) 逐浓度秩相关 ----------
    print("=" * 100)
    print("★ 逐浓度的秩相关检验")
    print("=" * 100)
    results = {}
    for c in CONC:
        dil = [d for d in EFF_RANK if (d, c) in tab]
        dil.sort(key=lambda d: EFF_RANK[d])
        eff = [EFF_RANK[d] for d in dil]
        sf = [tab[(d, c)][0] for d in dil]
        err = [tab[(d, c)][1] for d in dil]
        rho = spearman(eff, sf)
        results[c] = (dil, eff, sf, err, rho)
        print("\n  [TODGA] = %.2f M" % c)
        print("     %-14s %8s %10s %10s" % ("稀释剂", "效率秩", "SF(Dy/Nd)", "±"))
        for d, e, s, er in zip(dil, eff, sf, err):
            print("     %-14s %8d %10.1f %10.1f" % (d, e, s, er))
        # 按 SF 降序排
        sf_order = sorted(dil, key=lambda d: -tab[(d, c)][0])
        print("     ⇒ SF 降序：%s" % " > ".join(
            "%s(%.1f)" % (d, tab[(d, c)][0]) for d in sf_order))
        print("     ⇒ **Spearman(效率秩, SF) = %+.3f** %s"
              % (rho, "**（强负相关 ⇒ 支持 LOD 钉住）**" if rho <= -0.8 else
                 ("（负相关，中等）" if rho <= -0.4 else
                  ("（无相关）" if abs(rho) < 0.4 else "（正相关 ⇒ 与 LOD 钉住相反）"))))

    # ---------- 2) 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    rhos = [results[c][4] for c in CONC]
    print("\n  逐浓度 ρ：%s" % "  ".join("%.2fM:%+.3f" % (c, results[c][4])
                                        for c in CONC))
    print("  ⇒ 平均 ρ = **%+.3f**" % (sum(rhos) / len(rhos)))
    n_neg = sum(1 for r in rhos if r <= -0.4)
    print("  ⇒ %d/%d 个浓度的 ρ ≤ −0.4" % (n_neg, len(rhos)))
    # 高浓度段单独看（LOD 应主要影响这里）
    hi = [results[c][4] for c in (0.20, 0.40)]
    print("  ⇒ **高浓度段（0.20/0.40 M）的 ρ = %s（平均 %+.3f）**"
          % ("  ".join("%+.3f" % r for r in hi), sum(hi) / len(hi)))

    print("""
  **★ 该怎么读这个结果（必须分清两件事）**
  · **若全部浓度的 ρ 都强负** ⇒ 说明「SF 与稀释剂效率负相关」是**贯穿全程**的性质，
    而不是在高浓度突然出现的 ⇒ **这更像「稀释剂本身的化学」而不是 LOD 截断**
    （因为低浓度段 C_aq 远在 ppm 之上、LOD 不生效）。
  · **若 ρ 只在 0.20/0.40 M 变强负、而低浓度段接近 0** ⇒
    这才是「LOD 钉住在高浓度段接管」的**指纹**。
  ⇒ **因此关键不是 ρ 的绝对值，而是 ρ 随浓度的【变化模式】。**
""")

    # ---------- 3) ρ 随浓度的趋势 ----------
    print("=" * 100)
    print("★ 关键判据：ρ 随浓度的变化模式")
    print("=" * 100)
    print("\n  %8s %10s %14s" % ("[TODGA]", "ρ", "SF 的极差"))
    for c in CONC:
        v = [tab[(d, c)][0] for d in EFF_RANK if (d, c) in tab]
        print("  %8.2f %+10.3f %14.2f×" % (c, results[c][4], max(v) / min(v)))
    print("""
  **★ 判读（这是本轮真正的检验结果）**
  · 上表给出两个量：**ρ（SF 与稀释剂效率的秩相关）** 与 **SF 的极差（5 个稀释剂之间）**。
  · **LOD 钉住假说的预言**：在**高浓度段**，
    各稀释剂的 D_Dy 都被钉到同一个 D_max ⇒ SF = D_max/D_Nd ⇒
    **① ρ 应变强负（趋于 −1）；② SF 的极差应【扩大】**（因为 D_Nd 的差异被 1/D_Nd 放大），
    而**不是缩小**。
  · **若实测是「ρ 全程都负、极差随浓度缩小」** ⇒
    **这两条都不符合 LOD 钉住的预言** ⇒ **LOD 钉住不能解释整张表**，
    只能解释**个别金属在高浓度端的个别点**（本项目的 ppb 换算已定位为 Dy 的 0.2/0.4 M）。
""")

    # ---------- 4) 输出 ----------
    with open(os.path.join(OUT, 'sf_rank_test.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        f.write('c_TODGA_M,diluent,eff_rank,SF_Dy_Nd,err,SF_Dy_Pr,err_Pr\n')
        for c in CONC:
            for d in EFF_RANK:
                if (d, c) in tab:
                    s, e, p, ep = tab[(d, c)]
                    f.write('%.2f,%s,%d,%.1f,%.1f,%.1f,%.1f\n'
                            % (c, d, EFF_RANK[d], s, e, p, ep))
    print("\n-> %s/sf_rank_test.csv" % OUT)

    md = os.path.join(OUT, 'SF_RANK_TEST.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 用「稀释剂效率排序」检验 LOD 钉住假说\n\n")
        f.write("**生成**：`scripts/pe_g140_sf_vs_diluent_rank.py`\n\n")
        f.write("## 〇、诚实限制\n\n")
        f.write("本项目**只从 Fig.3a 图读了【甲苯】的 Nd log D**，"
                "**没有其余 4 种稀释剂的绝对 D** ⇒ **无法直接算 50 个 C_aq**。\n\n")
        f.write("**替代方案**：原文给出稀释剂效率次序 "
                "「**hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol**」"
                "⇒ 做**排序检验**（不需绝对 D、不需 LOD 数值）。\n\n")
        f.write("**逻辑**：若 D_Dy 被同一上限钉住 ⇒ `SF = D_max/D_Nd` ⇒ "
                "**SF 与稀释剂效率负相关（ρ → −1）**。\n\n")
        f.write("## 一、逐浓度 Spearman(效率秩, SF)\n\n")
        f.write("| [TODGA] | ρ | SF 极差 |\n|---|---|---|\n")
        for c in CONC:
            v = [tab[(d, c)][0] for d in EFF_RANK if (d, c) in tab]
            f.write("| %.2f M | %+.3f | %.2f× |\n"
                    % (c, results[c][4], max(v) / min(v)))
        f.write("\n## 二、判决逻辑\n\n")
        f.write("**LOD 钉住的预言（高浓度段）**：①ρ → −1；②**SF 极差应【扩大】**"
                "（D_Nd 的差异被 1/D_Nd 放大），而**不是缩小**。\n\n")
        f.write("**若实测「ρ 全程都负、极差随浓度缩小」⇒ 两条都不符合 LOD 钉住 ⇒ "
                "LOD 只能解释个别金属在高浓度端的个别点（Dy 的 0.2/0.4 M），"
                "不能解释整张表。**\n")
    print("\n-> %s/SF_RANK_TEST.md" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())