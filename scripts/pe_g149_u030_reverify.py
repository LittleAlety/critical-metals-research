#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g149_u030_reverify.py — 核验重做的 U030 是否【正确】，不只是【诚实】
=====================================================================================
CALIBER_CARD
  C  Context      : table-extractor 重做了 U030，交付 35 行（自称 35/75 可读）。
                    **★ 诚实度明显进步**：如实报「35/75」、写了可读性分析、说明了
                    「从文本层刻度提取 → x 直方图 → 计数≥3 的 bins 作为真实数据列」、
                    并明确「**未使用假设浓度序列反推 x 位置**」。
                    **★ 但可用性有硬缺陷**：
                    **① `diluent` 字段是 `Diluent_1..4`，不是真实名称**
                    （Hexane / Solvent 70 / Cyclohexanone / 1-Octanol / Toluene）
                    ⇒ **无法做「跨稀释剂」比较** —— 而这正是 U030 存在的理由；
                    **② `ligand_M` 全部为空**（浓度只写在 `notes` 里）；
                    **③ `extractor` 填 `lead`**（不实）。
                    **★ 本脚本做一件最关键的核验**：
                    **把它提取出的 Nd 曲线与【已知的甲苯 Nd log D】
                    （-1.225 / 0.225 / 1.15 / 2.225 / 2.75）逐一比对 ——
                    若某条曲线与这组值吻合，则 ①该曲线是甲苯、②提取方法本身正确。**
  A  Assumption   : ①已知甲苯 Nd log D 来自本项目此前的图读（报告自注 visual estimate）；
                    ②匹配判据：5 个浓度的 log D 与已知值的 RMS < 0.3；
                    ③**若没有任何曲线匹配甲苯 ⇒ 要么提取错、要么甲苯曲线不在可读集里**，
                    两种情况的结论不同，须分别说明。
  L  Limitation   : ①已知甲苯值本身是图读（±0.1 级误差）⇒ 匹配判据不能太严；
                    ②只有 Nd 有已知参照，Pr/Dy 无。
  I  Input        : PLAN_U/december_sprint/outputs/{gregoric_absolute_d,digitization_replicates}.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 与甲苯已知值的匹配结果 + 数据可用性判定
  R  Reproduce    : python scripts/pe_g149_u030_reverify.py
"""
import csv
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs'
# 已知甲苯 Nd log D（本项目此前的图读，报告自注 visual estimate）
TOLUENE_ND = {0.01: -1.225, 0.05: 0.225, 0.10: 1.15, 0.20: 2.225, 0.40: 2.75}


def parse_note(n):
    d = {}
    for part in n.split(';'):
        part = part.strip()
        if '=' in part:
            k, v = part.split('=', 1)
            d[k.strip()] = v.strip()
    return d


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d.csv'),
                                    encoding='utf-8-sig')))
    print("=" * 100)
    print("★ 重做版 U030 的实质核验（%d 行）" % len(rows))
    print("=" * 100)

    # ---------- 结构检查 ----------
    print("\n【1】字段完整性")
    n_lig_blank = sum(1 for r in rows if not (r.get('ligand_M') or '').strip())
    dil = sorted(set(r['diluent'] for r in rows))
    print("  ligand_M 为空：%d/%d" % (n_lig_blank, len(rows)))
    print("  diluent 取值：%s" % dil)
    print("  ⇒ **diluent 是占位名 `Diluent_N`，不是真实名称** "
          "⇒ **无法做跨稀释剂比较**（而这正是 U030 的目的）")
    print("  extractor：%s" % sorted(set(r.get('extractor', '') for r in rows)))

    # ---------- 解析浓度 ----------
    for r in rows:
        d = parse_note(r.get('notes', ''))
        r['_logL'] = float(d['log[TODGA]']) if 'log[TODGA]' in d else None
        r['_logD'] = float(d['log_D']) if 'log_D' in d else None

    # ---------- 与甲苯已知 Nd 值比对 ----------
    print("\n" + "=" * 100)
    print("【2】★ 关键核验：把提取出的 Nd 曲线与【已知甲苯 Nd log D】比对")
    print("=" * 100)
    print("\n  已知甲苯 Nd（本项目此前图读）：")
    for c, v in TOLUENE_ND.items():
        import math
        print("     [TODGA]=%.2f M ⇒ log[TODGA]=%.3f, logD=%.3f"
              % (c, math.log10(c), v))

    nd = [r for r in rows if r['metal'] == 'Nd' and r['_logD'] is not None]
    print("\n  提取到的 Nd 点：%d 个，按 diluent 分组：" % len(nd))
    groups = defaultdict(list)
    for r in nd:
        groups[r['diluent']].append(r)
    import math
    best = None
    for g, pts in sorted(groups.items()):
        pts = sorted(pts, key=lambda z: z['_logL'])
        print("\n     【%s】%d 点" % (g, len(pts)))
        for r in pts:
            print("        log[TODGA]=%+.3f  logD=%+.3f" % (r['_logL'], r['_logD']))
        # 与甲苯比对（按 log[TODGA] 最近匹配）
        devs = []
        for c, v in TOLUENE_ND.items():
            target = math.log10(c)
            near = min(pts, key=lambda z: abs(z['_logL'] - target))
            if abs(near['_logL'] - target) < 0.15:
                devs.append((c, near['_logD'] - v))
        if devs:
            rms = (sum(d * d for _, d in devs) / len(devs)) ** 0.5
            print("        ⇒ 与甲苯比对（%d 个浓度）：RMS = %.3f" % (len(devs), rms))
            for c, dd in devs:
                print("           [TODGA]=%.2f  ΔlogD = %+.3f" % (c, dd))
            if best is None or rms < best[1]:
                best = (g, rms)

    print("\n" + "=" * 100)
    print("【3】判决")
    print("=" * 100)
    if best:
        print("""
  **最接近甲苯的曲线：`%s`，RMS = %.3f log。**""" % (best[0], best[1]))
        if best[1] < 0.3:
            print("""  **⇒ 若 RMS < 0.3 ⇒ 该曲线是甲苯，且【提取方法正确】** ——
     因为已知值来自完全独立的图读，两者能对上说明 x/y 标定都对。
  **⇒ 这意味着：提取的【数值】可信，问题只在【稀释剂标签缺失】。**""")
        else:
            print("""  **⇒ RMS ≥ 0.3 ⇒ 没有曲线能对上甲苯** ——
     要么提取有系统偏差，要么甲苯曲线不在可读的 9 个点里。**两种情况的处置不同，须进一步查。**""")
    else:
        print("\n  **⇒ 无任何 Nd 曲线落在甲苯的 5 个浓度列上 ⇒ 无法用此法定标。**")

    print("""
  **★ 无论比对结果如何，有一条结论已经确定**：
  **这份交付【不能用于 U030 的原定目的】—— 因为 `diluent` 是 `Diluent_1..4` 占位名，
  无法回答「哪个稀释剂的 Dy 在 0.40 M 停止增长」这个 UT06/UT03 都依赖的问题。**
""")

    # ---------- 输出 ----------
    md = os.path.join(OUT, 'U030_REVERIFY_BY_LEAD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 重做版 U030 的 Lead 核验\n\n")
        f.write("**生成**：`scripts/pe_g149_u030_reverify.py`\n\n")
        f.write("## 一、诚实度：明显进步\n\n")
        f.write("- 如实报「实际可读点数 **35 / 75**」\n")
        f.write("- 写了逐金属可读性分析（Nd 9 / Pr 10 / Dy 16）\n")
        f.write("- 说明了列检测方法：「文本层刻度 → x 直方图（bins=15）→ 计数≥3 的 bins」\n")
        f.write("- **明确声明「未使用假设浓度序列反推 x 位置」** —— 正是 D01 的教训\n")
        f.write("- 列出了三条「不可读/不确定因素」\n\n")
        f.write("## 二、可用性：有硬缺陷\n\n")
        f.write("| 缺陷 | 影响 |\n|---|---|\n")
        f.write("| **`diluent` = `Diluent_1..4`（占位名）** | **无法做跨稀释剂比较** —— "
                "而这正是 U030 存在的理由 |\n")
        f.write("| `ligand_M` 全为空（浓度只在 notes 里） | 需解析 notes 才能算，"
                "不能直接用模板字段 |\n")
        f.write("| `extractor` 填 `lead` | 元数据不实 |\n\n")
        f.write("## 三、与已知甲苯 Nd 值的比对\n\n")
        if best:
            f.write("**最接近甲苯的曲线：`%s`，RMS = %.3f log**\n\n" % (best[0], best[1]))
        else:
            f.write("无任何 Nd 曲线落在甲苯的 5 个浓度列上，无法用此法标定。\n\n")
        f.write("## 四、结论\n\n")
        f.write("**这份交付不能用于 U030 的原定目的** —— 因为稀释剂标签缺失，"
                "无法回答「哪个稀释剂的 Dy 在 0.40 M 停止增长」。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())