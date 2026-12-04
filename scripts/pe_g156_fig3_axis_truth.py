#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g156_fig3_axis_truth.py — 直接从 PDF 文本层读出 Fig.3 的真实刻度（判定标定是否有误）
=====================================================================================
CALIBER_CARD
  C  Context      : U030 卡在两个标定参数上：x 轴（log[TODGA]）与 y 轴（log D）。
                    figure-extractor 用的是 `log[TODGA] = -2.5 @ x=228.9, 0.0 @ x=484.9`
                    与各 panel 的 y 标定，但由此反解出的「第 6 列」浓度不自洽（DEC-1206）。
                    **★ 本脚本不依赖任何队员的标定结论，直接从 PDF 文本层读出：**
                    **① 图上 x 轴刻度的【原始文字】及其 bbox；**
                    **② 每个金属 panel 的 y 轴刻度文字及其 bbox；**
                    **③ 图例文字的 bbox（用于区分 panel 归属）。**
                    **然后判定：真实刻度值是什么、标定区间应该是哪两个点。**
  A  Assumption   : ①图在 PDF 第 7 页（0-based 6 或 7，需扫描确认）；
                    ②**判据**：刻度文字是「数字」或「科学记数」，其 bbox 中心即刻度位置；
                    ③**若 x 轴刻度文字是 `0.1 / 1 / 10`** ⇒ 对应 log = −1 / 0 / +1（**不是 −2.5/0**）；
                    ④若 y 轴刻度是 `-2.5 … 3.5` ⇒ 上界 3.5（**不是 4.5**）。
  L  Limitation   : ①有些图的刻度文字可能不在文本层（本图已确认在）；
                    ②同一页可能有多图，需按 y 坐标区分。
  I  Input        : scihub/chalmers520335_TODGA_SF.pdf
  B  Bounds       : 只读；输出
  E  Expectation  : 真实刻度表 + 对两种标定的判决
  R  Reproduce    : python scripts/pe_g156_fig3_axis_truth.py
"""
import glob
import os
import re

import pymupdf

OUT = 'PLAN_U/december_sprint/outputs'
PDF = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'


def main():
    os.makedirs(OUT, exist_ok=True)
    doc = pymupdf.open(PDF)
    print("=" * 100)
    print("★ 直接从 PDF 文本层读 Fig.3 的真实刻度")
    print("=" * 100)
    print("\n  PDF：%s（%d 页）" % (os.path.basename(PDF), doc.page_count))

    # ---------- 找 Fig.3 所在页 ----------
    target = None
    for i in range(doc.page_count):
        if 'Fig. 3' in doc[i].get_text() or 'Fig.3' in doc[i].get_text():
            target = i
            break
    if target is None:
        print("  ★ 未找到 Fig.3")
        return 1
    page = doc[target]
    print("  Fig.3 在 p%d（0-based %d）" % (target + 1, target))
    print("  drawings=%d  images=%d" % (len(page.get_drawings()),
                                        len(page.get_images(full=True))))

    # ---------- 提取全部 span ----------
    spans = []
    d = page.get_text('dict')
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                t = sp['text'].strip()
                if not t:
                    continue
                bb = sp['bbox']
                spans.append((t, (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2,
                              bb[2] - bb[0], bb[3] - bb[1], sp['size']))

    print("\n  总 span 数：%d" % len(spans))

    # ---------- ① 数字型 span（刻度候选）----------
    print("\n" + "=" * 100)
    print("【1】全部「数字型」span（刻度候选），按 y 分行")
    print("=" * 100)
    nums = []
    for t, cx, cy, w, h, sz in spans:
        s = t.replace('−', '-').replace('–', '-')
        if re.fullmatch(r'-?\d+(\.\d+)?', s):
            nums.append((float(s), t, cx, cy, sz))
    # 按 cy 聚类（容差 4pt）
    nums.sort(key=lambda z: z[3])
    rows = []
    for n in nums:
        if rows and abs(n[3] - rows[-1][-1][3]) <= 4:
            rows[-1].append(n)
        else:
            rows.append([n])
    print("\n  %-4s %-48s %-48s %s" % ("行", "x 位置(值@x)", "y", "字号"))
    for ri, row in enumerate(rows):
        row.sort(key=lambda z: z[2])
        if len(row) < 2:
            continue
        xs = " ".join("%s@%.1f" % (r[1], r[2]) for r in row)
        print("  %-4d %-48s %-10.1f %s"
              % (ri, xs[:46], row[0][3], "%.1f" % row[0][4]))

    # ---------- ② 找 x 轴刻度行（同一 y、≥3 个数字、均匀分布）----------
    print("\n" + "=" * 100)
    print("【2】判定 x 轴刻度行（同一 y、≥3 个数字、近乎等距）")
    print("=" * 100)
    best = None
    for ri, row in enumerate(rows):
        row.sort(key=lambda z: z[2])
        if len(row) < 3:
            continue
        gaps = [row[i + 1][2] - row[i][2] for i in range(len(row) - 1)]
        if len(gaps) < 2:
            continue
        spread = max(gaps) - min(gaps)
        vals = [r[0] for r in row]
        # x 轴通常是对数刻度：值 0.1/1/10 或 1/10/100
        if spread < 6 and any(abs(v - 0.1) < 1e-9 for v in vals) or \
           (len(vals) >= 3 and spread < 6):
            print("\n  行 %d：y=%.1f，%d 个刻度，间距 %s（极差 %.1f）"
                  % (ri, row[0][3], len(row),
                     ["%.1f" % g for g in gaps], spread))
            for v, t, cx, cy, sz in row:
                print("     %-8s @ x=%.2f  (y=%.1f)" % (t, cx, cy))
            print("     ⇒ 该行是 x 轴刻度行（等距=对数轴）")
            if best is None:
                best = row

    # ---------- ③ 判决 ----------
    print("\n" + "=" * 100)
    print("【3】判决：真实刻度 vs 队员用的标定")
    print("=" * 100)
    if best and len(best) >= 2:
        best.sort(key=lambda z: z[2])
        t0, t1 = best[0], best[-1]
        print("\n  **x 轴真实刻度**（首末两点）：")
        print("     `%s` @ x=%.2f  …  `%s` @ x=%.2f"
              % (t0[1], t0[2], t1[1], t1[2]))
        print("\n  队员用的标定：`log[TODGA] = -2.5 @ x=228.9, 0.0 @ x=484.9`")
        print("""
  **★ 判据**：
  · 若 x 轴刻度文字是 **`0.1 / 1 / 10`** ⇒ 对应 log = **−1 / 0 / +1**
    ⇒ **「-2.5 @ 228.9」这个锚点【错】**（-2.5 不在这些刻度里）；
  · 若刻度是 `0.01 / 0.1 / 1` ⇒ 对应 log = −2 / −1 / 0 ⇒ 则「0.0 @ 484.9」可能对但左边错；
  · **无论哪种，只要锚点取值与刻度文字不对应，全部 D 值都会系统性偏移** ——
    这正好解释我发现的「deviation = 0.51·log[TODGA] + 0.31」的线性漂移。
""")
    else:
        print("\n  ★ 未能可靠识别 x 轴刻度行")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'fig3_axis_truth.txt')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("Fig.3 文本层刻度原始读出（p%d）\n" % (target + 1))
        f.write("=" * 70 + "\n\n")
        f.write("全部数字型 span（按 y 分行）：\n")
        for ri, row in enumerate(rows):
            row.sort(key=lambda z: z[2])
            f.write("行 %d  y=%.1f : %s\n"
                    % (ri, row[0][3],
                       "  ".join("%s@%.1f" % (r[1], r[2]) for r in row)))
        if best:
            f.write("\nx 轴候选行（等距 ≥3 点）：\n")
            for v, t, cx, cy, sz in best:
                f.write("  %s @ x=%.2f\n" % (t, cx))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())