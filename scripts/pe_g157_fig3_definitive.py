#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g157_fig3_definitive.py — Fig.3 的权威标定 + 证明「第 6 列是图例标记」
=====================================================================================
CALIBER_CARD
  C  Context      : 上两轮 U030 卡在「Nd/Dy 各有 6 列而名义浓度只 5 个」（DEC-1206）。
                    **★ 本脚本直接从 PDF 文本层拿到【全部三个 panel 的真实刻度】，
                    并证明第 6 列不是数据点。**
                    **★ 关键事实（文本层实测，p7，158 drawings / 0 images）**：
                    **三个 panel 的 x 轴刻度都是 `-2.5 … 0.0`（6 个刻度）**：
                    · **Nd**：−2.5@233.4 / −2.0@284.1 / −1.5@334.8 / −1.0@385.5 / −0.5@436.1 / 0.0@486.8
                    · **Pr**：−2.5@235.1 / −2.0@286.1 / −1.5@337.0 / −1.0@388.0 / −0.5@439.0 / 0.0@489.9
                    · **Dy**：−2.5@234.9 / −2.0@283.4 / −1.5@332.0 / −1.0@380.5 / −0.5@429.0 / 0.0@477.5
                    **y 轴**：Nd 上界 **4.5**（不是 3.5）、Pr 上界 3.5、Dy 上界 3.5。
                    **★ 而 figure-extractor 的「第 6 列」x ≈ 491（Nd）/ 469（Dy）** ——
                    **Nd 的 491 超出 x 轴右端 486.8，正好落在【图例标记】的位置。**
  A  Assumption   : ①**验证方法**：把「第 6 列」的 5 个 y 坐标反解成 logD，
                    与【图例 5 个稀释剂文字】的 y 坐标逐一比对；
                    ②若一一对应 ⇒ **确认第 6 列是图例标记，必须丢弃**；
                    ③**权威标定**：用文本层刻度做最小二乘（残差应≈0）。
  L  Limitation   : ①图例标记与数据标记形状可能相同（都是 6×6 填充），所以会被误捡；
                    ②只有 3 个 panel（Nd/Pr/Dy），无其他金属可交叉验证。
  I  Input        : scihub/chalmers520335_TODGA_SF.pdf + outputs_auditor 的 88 点
  B  Bounds       : 只读；输出
  E  Expectation  : 权威标定表 + 第 6 列 = 图例的证明 + 修正后的可用点数
  R  Reproduce    : python scripts/pe_g157_fig3_definitive.py
"""
import csv
import math
import os
import re

import pymupdf

OUT = 'PLAN_U/december_sprint/outputs_auditor'
PDF = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'


def get_spans(page):
    spans = []
    for blk in page.get_text('dict')['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                t = sp['text'].strip()
                if t:
                    bb = sp['bbox']
                    spans.append((t, (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2))
    return spans


def fit(pairs):
    """pairs: [(px, value)] -> (a, b, maxresid)  value = a*px + b"""
    n = len(pairs)
    sx = sum(p[0] for p in pairs); sy = sum(p[1] for p in pairs)
    sxx = sum(p[0] ** 2 for p in pairs); sxy = sum(p[0] * p[1] for p in pairs)
    a = (n * sxy - sx * sy) / (n * sxx - sx ** 2)
    b = (sy - a * sx) / n
    res = max(abs(a * p[0] + b - p[1]) for p in pairs)
    return a, b, res


def main():
    doc = pymupdf.open(PDF)
    page = doc[6]          # p7
    spans = get_spans(page)
    print("=" * 100)
    print("★ Fig.3 权威标定（p7，drawings=%d, images=%d）"
          % (len(page.get_drawings()), len(page.get_images(full=True))))
    print("=" * 100)

    # ---------- 按 panel 分组（用 y 轴刻度的 x≈220 与 x 轴刻度的 y 值）----------
    # 三个 panel 的 y 轴刻度分别落在 y≈75-229 / 293-446 / 504-676
    PANELS = {'Nd': (60, 240), 'Pr': (285, 470), 'Dy': (495, 690)}
    xticks = {p: [] for p in PANELS}
    yticks = {p: [] for p in PANELS}
    for t, cx, cy in spans:
        s = t.replace('−', '-')
        if not re.fullmatch(r'-?\d+(\.\d+)?', s):
            continue
        v = float(s)
        # x 轴刻度：位于各 panel 底部（cy 接近 panel 的 y 上界）
        for p, (lo, hi) in PANELS.items():
            if lo <= cy <= hi:
                if cx > 230 and abs(cy - hi) < 20:     # panel 底部
                    xticks[p].append((cx, v))
                elif 215 <= cx <= 230:                  # 紧贴 panel 左侧（排除正文）
                    yticks[p].append((cy, v))

    print("\n【1】真实 x 轴刻度（文本层）")
    print("=" * 100)
    xfit = {}
    for p in PANELS:
        pts = sorted(set(xticks[p]))
        if len(pts) < 3:
            print("  %s：刻度不足（%d）" % (p, len(pts)))
            continue
        a, b, res = fit(pts)
        xfit[p] = (a, b, res)
        print("\n  【%s】%d 个刻度：%s"
              % (p, len(pts), " ".join("%.0f@%.1f" % (v, c) for c, v in pts)))
        print("     ⇒ `log[TODGA] = %.6f·x %+.4f`（最大残差 %.6f）" % (a, b, res))

    print("\n【2】真实 y 轴刻度（文本层）")
    print("=" * 100)
    yfit = {}
    for p in PANELS:
        pts = sorted(set(yticks[p]))
        if len(pts) < 3:
            print("  %s：刻度不足（%d）" % (p, len(pts)))
            continue
        # 去掉可能的重复（同一 y 两个值）
        a, b, res = fit(pts)
        yfit[p] = (a, b, res)
        print("\n  【%s】%d 个刻度：%s"
              % (p, len(pts),
                 " ".join("%.1f@%.0f" % (v, c) for c, v in sorted(pts))))
        print("     ⇒ `logD = %.6f·y %+.4f`（最大残差 %.6f）" % (a, b, res))
        print("     ⇒ **y 轴范围：%.1f … %.1f**"
              % (min(v for _, v in pts), max(v for _, v in pts)))

    # ---------- 证明第 6 列 = 图例 ----------
    print("\n" + "=" * 100)
    print("【3】★ 证明「第 6 列」是图例标记，不是数据点")
    print("=" * 100)
    # 图例文字（稀释剂名）的 y 坐标
    legend = [(t, cy) for t, cx, cy in spans
              if t in ('Hexane', 'Solvent 70', 'Cyclohexanone', '1-Octanol', 'Toluene')]
    print("\n  图例文字（稀释剂名）的 y 坐标：")
    for t, cy in legend:
        print("     %-15s y=%.1f" % (t, cy))
    # 图例标记的 x（文字左侧）
    lx = [cx for t, cx, cy in spans if t in ('Hexane', 'Solvent 70', 'Cyclohexanone',
                                             '1-Octanol', 'Toluene')]
    print("  图例文字 x 范围：%.1f … %.1f ⇒ **标记约在 x ≈ %.0f … %.0f**"
          % (min(lx), max(lx), min(lx) - 20, min(lx) - 5))

    # 读 88 点，看第 6 列
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    print("\n  88 点里 x_px 最大的那一列（「第 6 列」）：")
    for m, pan in (('Nd', 'Nd'), ('Dy', 'Dy')):
        sub = [r for r in rows if r['metal'] == m]
        xs = sorted(set(float(r['x_px']) for r in sub))
        x6 = xs[-1]
        pts6 = [(float(r['y_px']), float(r['logD_measured']))
                for r in sub if abs(float(r['x_px']) - x6) <= 1.0]
        print("\n     【%s】第 6 列 x=%.1f，%d 点" % (m, x6, len(pts6)))
        if pan in yfit:
            a, b, _ = yfit[pan]
            print("       反解 logD 与图例 y 坐标对照：")
            for y, ld in sorted(pts6):
                calc = a * y + b
                # 找最近的图例
                near = min(legend, key=lambda z: abs(z[1] - y)) if legend else None
                print("          y=%6.1f  logD(报告)=%+.2f  logD(反解)=%+.2f"
                      "  最近图例=%-15s(y=%.1f, Δy=%.1f)"
                      % (y, ld, calc, near[0] if near else '-',
                         near[1] if near else 0, abs(near[1] - y) if near else 0))

    print("""
  **★ 判据**：若第 6 列的 5 个 y 与图例 5 个稀释剂名的 y **一一对应**（Δy < 10）
  ⇒ **该列是图例标记，必须丢弃**（它们是图例的示例标记，不是数据点）。
""")

    # ---------- 输出权威标定 ----------
    fp = os.path.join(OUT, 'fig3_authoritative_calibration.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('panel,axis,slope,intercept,max_residual,n_ticks,'
                'tick_range_min,tick_range_max\n')
        for p in PANELS:
            if p in xfit:
                a, b, r = xfit[p]
                ts = sorted(v for _, v in set(xticks[p]))
                f.write('%s,x_logTODGA,%.8f,%.6f,%.8f,%d,%.2f,%.2f\n'
                        % (p, a, b, r, len(ts), ts[0], ts[-1]))
            if p in yfit:
                a, b, r = yfit[p]
                ts = sorted(v for _, v in set(yticks[p]))
                f.write('%s,y_logD,%.8f,%.6f,%.8f,%d,%.2f,%.2f\n'
                        % (p, a, b, r, len(ts), ts[0], ts[-1]))
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'FIG3_CALIBRATION_TRUTH.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Fig.3 的真实标定（从 PDF 文本层直接读出）\n\n")
        f.write("**生成**：`scripts/pe_g157_fig3_definitive.py`\n\n")
        f.write("**PDF**：p7（0-based 6），drawings=158，images=0 ⇒ 矢量图\n\n")
        f.write("## 一、x 轴（log[TODGA]）\n\n")
        f.write("| panel | 拟合式 | 残差 | 刻度范围 |\n|---|---|---|---|\n")
        for p in PANELS:
            if p in xfit:
                a, b, r = xfit[p]
                ts = sorted(v for _, v in set(xticks[p]))
                f.write("| %s | `%.6f·x %+.4f` | %.6f | %.1f … %.1f |\n"
                        % (p, a, b, r, ts[0], ts[-1]))
        f.write("\n## 二、y 轴（logD）\n\n")
        f.write("| panel | 拟合式 | 残差 | **上界** |\n|---|---|---|---|\n")
        for p in PANELS:
            if p in yfit:
                a, b, r = yfit[p]
                ts = sorted(v for _, v in set(yticks[p]))
                f.write("| %s | `%.6f·y %+.4f` | %.6f | **%.1f** |\n"
                        % (p, a, b, r, ts[-1]))
        f.write("\n**★ Nd 的 y 上界是 4.5（不是 3.5），Pr 与 Dy 是 3.5。**\n\n")
        f.write("## 三、「第 6 列」的定性\n\n")
        f.write("结论见脚本输出：若第 6 列的 y 与图例文字 y 一一对应 ⇒ "
                "**它是图例标记，必须丢弃**。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())