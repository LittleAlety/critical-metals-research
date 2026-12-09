#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g104_dual_media.py — DMDODGA（= 本项目 Lᴵ）的双介质对照（HNO₃ vs HCl）
=====================================================================================
CALIBER_CARD
  C  Context      : **本项目首次拥有同一配体（DMDODGA）在两套介质中的全镧系数据**：
                    **① 本项目（Liu 2020/2022）**：3 M HNO₃ / 40-60 辛醇-煤油 /
                    [L]=0.024 M / 3 mM Ln / 25 °C —— **14 镧系（La–Lu，无 Pm）**；
                    **② OSTI 2022（Flores）**：3 M HCl / 0.1 M DGA /
                    Isopar-L + 30 vol% Exxal-13 / 0.5 mM each / O:A=1:1 / 1 h ——
                    **15 元素（含 Pm）**。
                    **★ 这构成一次真正的「同配体 × 双介质」对照**，可定量回答：
                    **「换介质是否改变 DMDODGA 的镧系选择性形状？」**
                    —— 这正是统一结论（多维依赖）的一个直接检验点。
  A  Assumption   : ①**口径核对（DEC-921，逐项）**：配体同（DMDODGA）、酸度同（3 M）、
                    温度同；**不同项**：酸根（NO₃⁻ vs Cl⁻）、稀释剂（辛醇-煤油 vs
                    Isopar+Exxal）、配体浓度（0.024 vs 0.1 M）、进料（3 mM vs 0.5 mM each）；
                    ②**因此只能比较「形状」与「相对量 SF」，不比较绝对 D**（DEC-921）；
                    ③**SF 定义**：SF(A/B) = D(A)/D(B)；
                    ④**形状判据**：logD 的逐元素增量、SF_Lu/La、以及 logD 对 Z 的
                    单调性/平台位置。
  L  Limitation   : ①配体浓度差 4× ⇒ **可能改变物种分布**（n 与聚集）；
                    ②稀释剂差异可能改变外球环境；
                    ③因此**若形状不同，不能唯一归因于「酸根」** —— 必须如实列出
                    多重差异（这是 DEC-921 的核心要求）。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv（本项目 Lᴵ）
                    + PLAN_E/g99_osti_dga/fig2_logD.csv（OSTI DMDODGA）
  B  Bounds       : 只读；输出
  E  Expectation  : 双介质形状对照 + SF 对照 + 归因边界
  R  Reproduce    : python scripts/pe_g104_dual_media.py
"""
import csv
import math
import os
import statistics

OUT_DIR = 'PLAN_E/g104_dual_media'
LN = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
      "Tm", "Yb", "Lu"]
Z = {e: 57 + i for i, e in enumerate(LN)}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 本项目 Lᴵ（HNO₃）
    proj = {}
    for r in csv.DictReader(open('PLAN_D/normalized/li_lii_table1.csv',
                                 encoding='utf-8-sig')):
        proj[r['metal']] = float(r['D_LI'])

    # OSTI DMDODGA（HCl）
    osti = {}
    for r in csv.DictReader(open('PLAN_E/g99_osti_dga/fig2_logD.csv',
                                 encoding='utf-8-sig')):
        if r['ligand'] == 'DMDODGA':
            osti[r['element']] = 10 ** float(r['logD'])

    print("=" * 98)
    print("★ DMDODGA（= 本项目 Lᴵ）的双介质对照")
    print("=" * 98)
    print("""
  【口径核对（DEC-921 逐项）】
  | 项 | 本项目（Liu 2020/2022）| OSTI 2022（Flores）| 是否相同 |
  |---|---|---|---|
  | 配体 | DMDODGA | DMDODGA | **相同 ✓** |
  | 酸度 | 3 M | 3 M | **相同 ✓** |
  | 温度 | 25 °C | 25 °C | **相同 ✓** |
  | 酸根 | **HNO₃** | **HCl** | **不同** |
  | 稀释剂 | **40-60 辛醇/煤油** | **Isopar-L + 30% Exxal-13** | **不同** |
  | [L] | **0.024 M** | **0.1 M** | **不同（4×）** |
  | 进料 | **3 mM** | **0.5 mM each（共 7 mM）** | **不同** |

  **★ ⇒ 至少四项不同 ⇒ 只能比较「形状」与「相对量（SF）」，不比较绝对 D。**""")

    common = [e for e in LN if e in proj and e in osti]
    print("\n【共同元素】%d 个：%s" % (len(common), " ".join(common)))

    # 逐元素对照
    print("\n" + "=" * 98)
    print("★ 逐元素 D 与 logD")
    print("=" * 98)
    print("  %-4s %12s %12s %10s %12s %10s" %
          ("元素", "D(HNO₃)", "D(HCl)", "D比", "logD(HNO₃)", "logD(HCl)"))
    for e in common:
        dp, do = proj[e], osti[e]
        print("  %-4s %12.4g %12.4g %10.3f %12.3f %10.3f"
              % (e, dp, do, dp / do, math.log10(dp), math.log10(do)))

    # SF 对照
    print("\n" + "=" * 98)
    print("★ 选择性的相对量（SF，以 La 或指定轻端为基准）")
    print("=" * 98)
    if 'La' in common:
        print("  %-10s %14s %14s %10s" % ("轻重对", "SF(HNO₃)", "SF(HCl)", "比"))
        for heavy in ("Yb", "Lu", "Er", "Tm", "Dy", "Gd", "Eu", "Nd"):
            if heavy not in common:
                continue
            sp = proj[heavy] / proj['La']
            so = osti[heavy] / osti['La']
            print("  %-10s %14.4g %14.4g %10.3f"
                  % ("%s/La" % heavy, sp, so, sp / so))

    # 形状：逐元素增量
    print("\n" + "=" * 98)
    print("★ 形状对照：logD 的逐元素增量（每 1 个 Z）")
    print("=" * 98)
    shapes = {}
    for tag, d in (("HNO₃（本项目）", proj), ("HCl（OSTI）", osti)):
        els = [e for e in common]
        inc = [(els[i], els[i + 1],
                (math.log10(d[els[i + 1]]) - math.log10(d[els[i]]))
                / (Z[els[i + 1]] - Z[els[i]]))
               for i in range(len(els) - 1)]
        shapes[tag] = inc
        print("\n  【%s】" % tag)
        for a, b, v in inc:
            print("     %-12s %+8.3f" % ("%s→%s" % (a, b), v))
        vals = [v for _, _, v in inc]
        print("     中位增量 %+.3f ；总跨度 %.2f log"
              % (statistics.median(vals),
                 math.log10(max(d[e] for e in common)) -
                 math.log10(min(d[e] for e in common))))

    # 形状相似性：增量的秩相关
    a_inc = [v for _, _, v in shapes["HNO₃（本项目）"]]
    b_inc = [v for _, _, v in shapes["HCl（OSTI）"]]
    if len(a_inc) == len(b_inc) and len(a_inc) >= 4:
        def ranks(v):
            order = sorted(range(len(v)), key=lambda i: v[i])
            r = [0.0] * len(v)
            i = 0
            while i < len(v):
                j = i
                while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                    j += 1
                avg = (i + j) / 2 + 1
                for k in range(i, j + 1):
                    r[order[k]] = avg
                i = j + 1
            return r
        ra, rb = ranks(a_inc), ranks(b_inc)
        n = len(ra)
        ma, mb = sum(ra) / n, sum(rb) / n
        num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
        da = math.sqrt(sum((x - ma) ** 2 for x in ra))
        db = math.sqrt(sum((y - mb) ** 2 for y in rb))
        rho = num / (da * db) if da and db else 0
        print("\n  ★ 两种介质的「增量序列」Spearman（n=%d）：**ρ = %+.3f**" % (n, rho))
        print("  ⇒ %s" % ("形状高度相似" if rho > 0.7 else
                         ("形状部分相似" if rho > 0.3 else "形状不同")))

    print("""
  **★ 判读边界（必须写清）**
  · 两种介质的**绝对 D 不可比**（四项条件不同）；
  · **可比的只有**：①增量形状（ρ）；②SF 的相对大小与方向；
  · **★ 若形状不同，不能唯一归因于「酸根（NO₃⁻ vs Cl⁻）」** ——
    同时还有稀释剂（辛醇-煤油 vs Isopar/Exxal）、配体浓度（4×）、进料量三处差异；
  · ⇒ **本对照能回答的是「换整套条件后形状变了没有」，不能回答「是哪一个因素造成的」。**""")

    md = os.path.join(OUT_DIR, 'DUAL_MEDIA_DMDODGA.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# DMDODGA（= 本项目 Lᴵ）的双介质对照\n\n")
        f.write("**生成**：`scripts/pe_g104_dual_media.py`\n\n")
        f.write("## 一、口径核对（DEC-921）\n\n")
        f.write("| 项 | 本项目（Liu 2020/2022）| OSTI 2022 | 相同 |\n|---|---|---|---|\n")
        f.write("| 配体 | DMDODGA | DMDODGA | **✓** |\n")
        f.write("| 酸度 | 3 M | 3 M | **✓** |\n")
        f.write("| 温度 | 25 °C | 25 °C | **✓** |\n")
        f.write("| 酸根 | **HNO₃** | **HCl** | 不同 |\n")
        f.write("| 稀释剂 | **40-60 辛醇/煤油** | **Isopar-L + 30% Exxal-13** | 不同 |\n")
        f.write("| [L] | **0.024 M** | **0.1 M** | 不同（4×）|\n")
        f.write("| 进料 | **3 mM** | **0.5 mM each（共 7 mM）** | 不同 |\n\n")
        f.write("**⇒ 至少四项不同 ⇒ 只比较形状与相对量（SF），不比较绝对 D。**\n\n")
        f.write("## 二、逐元素对照\n\n")
        f.write("| 元素 | D(HNO₃) | D(HCl) | D比 | logD(HNO₃) | logD(HCl) |\n")
        f.write("|---|---|---|---|---|---|\n")
        for e in common:
            dp, do = proj[e], osti[e]
            f.write("| %s | %.4g | %.4g | %.3f | %.3f | %.3f |\n"
                    % (e, dp, do, dp / do, math.log10(dp), math.log10(do)))
        f.write("\n## 三、SF 对照\n\n")
        if 'La' in common:
            f.write("| 轻重对 | SF(HNO₃) | SF(HCl) | 比 |\n|---|---|---|---|\n")
            for heavy in ("Yb", "Lu", "Er", "Tm", "Dy", "Gd", "Eu", "Nd"):
                if heavy not in common:
                    continue
                sp = proj[heavy] / proj['La']
                so = osti[heavy] / osti['La']
                f.write("| %s/La | %.4g | %.4g | %.3f |\n" % (heavy, sp, so, sp / so))
        f.write("\n## 四、形状对照\n\n")
        for tag, inc in shapes.items():
            f.write("### %s\n\n| 区间 | 增量 (log/step) |\n|---|---|\n" % tag)
            for a, b, v in inc:
                f.write("| %s→%s | %+.3f |\n" % (a, b, v))
            f.write("\n")
        if len(a_inc) == len(b_inc) and len(a_inc) >= 4:
            f.write("\n**增量序列的 Spearman ρ = %+.3f**\n\n" % rho)
        f.write("""## 五、判读边界

- 两种介质的**绝对 D 不可比**（四项条件不同）
- **可比的只有**：①增量形状（ρ）；②SF 的相对大小与方向
- **★ 若形状不同，不能唯一归因于「酸根」** —— 同时有稀释剂、配体浓度（4×）、进料量三处差异
- ⇒ 本对照回答的是「**换整套条件后形状变了没有**」，**不能回答「是哪个因素造成的」**
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())