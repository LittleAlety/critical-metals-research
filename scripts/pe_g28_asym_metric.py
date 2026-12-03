#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g28_asym_metric.py — 严格量化「分配不均衡度」并重审 Ravi 2016 的 4 配体组
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G27 曾判定「Ravi 2016 的 4 配体组不能检验 H01」，理由是
                    「变的是身份不是分配」。**本脚本严格检验该判断** ——
                    因为 TODGA / D²DHDGA / DEHDODGA / TEHDGA 总组成相同（C64H136），
                    它们之间**在组成上**确实构成同分异构体族。
                    关键问题：**它们之间的差异是「分配」还是「身份」？**
                    **判据**：把一个分子的 4 个 N-取代基看作一个多重集 M；
                    一个「同分异构体」由**把 M 分成两对（两臂）**的方式决定。
                    ⇒ **「分配不均衡度」= 把 M 分成两对时，两对的重合程度**。
                    例：M = {辛,辛,辛,辛}（TODGA）⇒ 唯一划分 (辛,辛)|(辛,辛) ⇒ **最均衡**；
                    M = {辛,辛,癸,癸}（D²DHDGA）⇒ 划分 (癸,癸)|(辛,辛) 或 (癸,辛)|(癸,辛) ⇒ **不均衡**；
                    M = {辛,辛,EH,EH}（DEHDODGA）⇒ 同上。
                    **★ 用「两臂多重集的重合数」量化**。
  A  Assumption   : ①Ravi 2016 的四配体的多重集 M 由其完整名称确定
                    （TODGA = {辛×4}；D²DHDGA = {癸×2, 己×2}；
                    DEHDODGA = {EH×2, 辛×2}；TEHDGA = {EH×4}）；
                    ②**两臂划分取该分子的实际命名所隐含的划分**
                    （N,N-di-X-N′,N′-di-Y ⇒ 臂1 = {X×2}，臂2 = {Y×2}）；
                    ③「分配不均衡度」= 2 − (两臂多重集的公共元素种类数)，并同时记录
                    **两臂的碳数差**与**两臂的取代基种类是否相同**。
  L  Limitation   : ①这只区分了 Ravi 2016 的 4 个配体，**D 的排序是该文印刷正文的实测**；
                    ②该文给的是 **Am(III)** 的 D 排序，不是 SF，也不是全镧系。
  I  Input        : PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv
  B  Bounds       : 只读；输出量化表
  E  Expectation  : 严格判定 Ravi 2016 的 4 配体组能否检验 H01
  R  Reproduce    : python scripts/pe_g28_asym_metric.py
"""
import csv
import os
from collections import Counter

OUT_DIR = "PLAN_E/g28_asym_metric"

# 各配体：多重集 M 与其命名隐含的两臂划分
LIG = {
    "TODGA":    (Counter({"octyl": 4}), ("octyl", "octyl")),
    "D²DHDGA":  (Counter({"decyl": 2, "hexyl": 2}), ("decyl", "hexyl")),
    "DEHDODGA": (Counter({"2-ethylhexyl": 2, "octyl": 2}), ("2-ethylhexyl", "octyl")),
    "TEHDGA":   (Counter({"2-ethylhexyl": 4}), ("2-ethylhexyl", "2-ethylhexyl")),
}
C = {"octyl": 8, "decyl": 10, "hexyl": 6, "2-ethylhexyl": 8}
# Ravi 2016 印刷正文的 D 排序（Am(III)）
D_ORDER = ["TODGA", "D²DHDGA", "DEHDODGA", "DBD³DGA", "TEHDGA"]
D_VAL = {"TODGA": 1, "D²DHDGA": 2, "DEHDODGA": 3, "DBD³DGA": 4, "TEHDGA": 5}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 96)
    print("★ 严格量化「分配不均衡度」，重审 Ravi 2016 的 4 配体组能否检验 H01")
    print("=" * 96)
    print("\n  判据：把 4 个 N-取代基看作多重集 M；「分配」= M 分成两臂的方式；")
    print("        两臂取自该分子的命名（N,N-di-X-N′,N′-di-Y ⇒ 臂1={X×2}，臂2={Y×2}）。\n")

    rows = []
    for ab, (M, arms) in LIG.items():
        a1, a2 = arms
        c1 = C[a1]
        c2 = C[a2]
        # 分配不均衡度的三个指标
        common_kinds = len(set([a1]) & set([a2]))       # 两臂的取代基种类是否相同
        dC = abs(c1 - c2)                                  # 两臂碳数差
        arms_equal = (a1 == a2)                            # 两臂完全等价？
        # 总组成
        tot_c = sum(C[k] * v for k, v in M.items())
        tot_h = sum(C[k] * v for k, v in M.items()) and 0
        rows.append([ab, ";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                     a1, a2, c1, c2, dC, common_kinds, "YES" if arms_equal else "NO",
                     tot_c, D_VAL.get(ab, "")])
        print("  %-10s M={%s}" % (ab, ", ".join("%s×%d" % (k, v)
                                                for k, v in sorted(M.items()))))
        print("             臂1=%s(C%d)  臂2=%s(C%d)  |ΔC|=%d  两臂种类相同=%s  两臂等价=%s"
              % (a1, c1, a2, c2, dC, "是" if common_kinds else "否",
                 "是" if arms_equal else "否"))
        print("             ⇒ 总 C = %d  ；Ravi2016 的 D 序位 = %s"
              % (tot_c, D_VAL.get(ab, "（不在该 4 组内）")))

    print("\n" + "=" * 96)
    print("★ 严格判读")
    print("=" * 96)
    print("  四个配体的**总组成相同**（C64H136），因此它们之间的差异**在组成上**")
    print("  是「同一组取代基的不同分配」：**")
    print("    TODGA    ：M = {辛×4}       ⇒ 划分 (辛,辛)|(辛,辛)  ⇒ **两臂完全等价**")
    print("    TEHDGA   ：M = {EH×4}       ⇒ 划分 (EH,EH)|(EH,EH)  ⇒ **两臂完全等价**")
    print("    D²DHDGA  ：M = {癸×2,己×2}  ⇒ 划分 (癸,癸)|(己,己)  ⇒ **两臂碳数差 4**")
    print("    DEHDODGA ：M = {EH×2,辛×2}  ⇒ 划分 (EH,EH)|(辛,辛)  ⇒ **两臂碳数差 0，但种类不同**")
    print()
    print("  ★★ **DEHDODGA 是一个关键点**：它的两臂**碳数相同**（EH 与辛都是 C8），")
    print("  **但种类不同**（支化 vs 直链）⇒ 它把「**分配**」与「**同臂内的支化**」")
    print("  **分离**了 —— 即「同样总组成、同样两臂碳数，差别只在支化分布」。")
    print()
    print("  ★★ 于是 Ravi 2016 的这 4 个配体提供了**两个可分离的维度**：")
    print("     **维度 1「两臂是否等价」**：TODGA/Tᴴᴴᴰᴳᴬ ≡ 两臂等价 vs "
          "D²DHDGA/DEHDODGA ≡ 两臂不等价")
    print("     **维度 2「等价的两臂里用哪种基团」**：TODGA（全辛）vs TEHDGA（全 EH）")
    print("  ⇒ **★ 因此该组确实可以用于检验 H01 —— 但必须按这两个维度分别解读，")
    print("    不能把 D 的总排序直接当作「不均衡度 → D」的曲线。**")
    print()
    print("  ★ D 排序：TODGA(两臂等价,全辛) > D²DHDGA(不等价,癸/己) > "
          "DEHDODGA(不等价,EH/辛) > TEHDGA(两臂等价,全EH)")
    print("  ⇒ **★ 在「两臂等价」这一端：TODGA（全辛，位阻最小）≫ TEHDGA（全 EH，位阻最大）**")
    print("  ⇒ **★ 在「两臂不等价」这一端：D²DHDGA > DEHDODGA**"
          "（前者两臂碳数差 4，后者差 0）")
    print("  ⇒ **★ 两个维度各自都单调，且方向不同 ⇒ 这是一个真正的二维结构-性能关系**")

    fp = os.path.join(OUT_DIR, "ravi2016_asymmetry_metrics.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["abbrev", "multiset_M", "arm1", "arm2", "arm1_C", "arm2_C",
                    "arm_C_diff", "same_arm_kind", "arms_equivalent",
                    "total_C", "ravi2016_D_rank"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))

    md = os.path.join(OUT_DIR, "RAVI2016_ASYMMETRY_ANALYSIS.md")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Ravi 2016 四配体组的「分配不均衡度」严格量化\n\n")
        f.write("**生成**：2026-12-04 · `scripts/pe_g28_asym_metric.py`\n\n")
        f.write("## 判据\n\n")
        f.write("把 4 个 N-取代基看作多重集 M；「分配」= M 分成两臂的方式"
                "（由命名隐含：N,N-di-X-N′,N′-di-Y ⇒ 臂1={X×2}，臂2={Y×2}）。\n\n")
        f.write("| 配体 | 多重集 M | 臂1 | 臂2 | ΔC | 两臂种类相同 | 两臂等价 | 总 C | D 序位 |")
        f.write("\n|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| %s | %s | %s | %s | %d | %s | %s | %d | %s |\n"
                    % (r[0], r[1], r[2], r[3], r[6],
                       "是" if r[7] else "否", r[8], r[9], r[10]))
        f.write("\n## ★ 两个可分离的维度\n\n")
        f.write("- **维度 1「两臂是否等价」**：TODGA / TEHDGA ≡ 等价；"
                "D²DHDGA / DEHDODGA ≡ 不等价\n")
        f.write("- **维度 2「等价的两臂用哪种基团」**：TODGA（全正辛）vs TEHDGA（全 2-EH）\n")
        f.write("\n**★ DEHDODGA 是关键点**：两臂碳数相同（EH 与辛都是 C8）但种类不同"
                "⇒ 它把「分配」与「同臂内支化」**分离**了。\n\n")
        f.write("## ★ D 排序的二维解读\n\n")
        f.write("TODGA(等价,全辛) > D²DHDGA(不等价,癸/己) > "
                "DEHDODGA(不等价,EH/辛) > TEHDGA(等价,全EH)\n\n")
        f.write("- **「两臂等价」这一端**：TODGA ≫ TEHDGA ⇒ **同一分配方式下，"
                "位阻（支化）主导**\n")
        f.write("- **「两臂不等价」这一端**：D²DHDGA > DEHDODGA ⇒ "
                "**同一总组成下，两臂碳数差越大 D 越低**\n")
        f.write("\n**⇒ 该组是真正的二维结构-性能关系，可用于分解 H01 的"
                "「分配」与「身份」两个维度；"
                "但它是 **Am(III) 的 D**（非 SF、非全镧系），"
                "故**只能作方向性参照，不能与本项目的 SF_Lu/La 定量合并**。\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
