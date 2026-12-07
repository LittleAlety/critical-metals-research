#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g270_u050_transcription_direction.py — U050：修正转录方向的误判（一个重要的自我纠正）
=====================================================================================
CALIBER_CARD
  C  Context      : **上一脚本把 `Liu2020_JRNC_325_409` 判为 `TRANSCRIBED`，"
                    "依据是它的 `provenance_note` 含「Literature 16 Previous study」。**
                    "**★★★ 但我实际比对数值后发现：`Liu2020` 与 `Liu2022` 的 14 个 logD 【全部不同】"
                    "（0/14 相同）。**
                    "**⇒ 这说明它们【是两组不同的数据】。**
                    "**★ 而 note 的真实含义是**：**「Liu2022 的 Table 1 里【某一列】标注为"
                    "「Literature 16 Previous study」，那一列【实为 Liu2020 的数据】」** —— "
                    "**即：被转录的是【Liu2022 论文中的那一列】，数据【原产于 Liu2020】。**"
                    "**⇒ 因此转录【方向搞反了】**：
                    "**· 错：Liu2020 = TRANSCRIBED（被转录方）；**
                    "**· 对：Liu2020 = ORIGINAL（原始数据），而 Liu2022 中的【那一列】= TRANSCRIBED。**"
                    "**★★★ ⇒ 这是一个【语义方向】错误，与 DEC-1399 的字符串 bug 不同："
                    "这次是【把「谁的」读错】，而不是【规则写错】。**
  A  Assumption   : ①数值不同 ⇒ 不是同一批数据；②note 描述的是「转录关系」而非「本数据被转录」。
  L  Limitation   : ①note 文字本身简短，可能有歧义；②我只核对了两组共 28 行。
  I  Input        : PLAN_C/normalized/extraction_measurements.csv
  B  Bounds       : 只读；输出方向修正
  R  Reproduce    : python scripts/pe_g270_u050_transcription_direction.py
"""
import csv
import io
import os
from collections import defaultdict

OUT = 'outputs/u050'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U050：修正转录方向的误判")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(
        'PLAN_C/normalized/extraction_measurements.csv', encoding='utf-8-sig')))
    l20 = [r for r in rows if r['source'] == 'Liu2020_JRNC_325_409']
    l22 = [r for r in rows if r['source'] == 'Liu2022_RSCAdv_12_790']

    print("\n【1】数值比对：这两组到底是不是同一批数据？")
    print("=" * 100)
    print("\n  %-4s %-16s %-16s %s" % ("金属", "Liu2020 logD", "Liu2022 logD", "差"))
    diffs = []
    for a in l20:
        b = next((x for x in l22 if x['metal'] == a['metal']), None)
        if b is None:
            continue
        d = float(b['logD']) - float(a['logD'])
        diffs.append(d)
        print("  %-4s %-16s %-16s **%+.4f**"
              % (a['metal'], a['logD'], b['logD'], d))

    n_same = sum(1 for d in diffs if abs(d) < 1e-9)
    print("\n  **完全相同的金属数：%d / %d**" % (n_same, len(diffs)))
    print("  **差值范围：%+.4f ~ %+.4f，均值 %+.4f**"
          % (min(diffs), max(diffs), sum(diffs) / len(diffs)))
    print("\n  ⇒ **两组数据【完全不同】⇒ 不是同一批数据。**")

    print("\n" + "=" * 100)
    print("【2】★★★ note 的真实含义")
    print("=" * 100)
    print("""
  **两条 note（逐字）**：
  **· `Liu2020_JRNC_325_409`：「Liu2022 Table1 标注 "Literature 16 Previous study" ⇒ **实为 Liu2020 数据，非本文新测**」**
  **· `Liu2022_RSCAdv_12_790`：「Liu2022 本文新测」**

  **★★★ 正确的解读**：
  **· **Liu2020 是【原始数据】的产地**（"实为 Liu2020 数据"）；**
  **· **Liu2022 的 Table 1 里【有一列】是从 Liu2020 转录的**（"Literature 16 Previous study"）；**
  **· **而 Liu2022 【本文新测】的是【另一列】。**

  **⇒ 因此正确的转录关系是**：
  | 实体 | 判定 | 说明 |
  |---|---|---|
  | **Liu2020（原始论文）** | **ORIGINAL** | **数据产地** |
  | **Liu2022 中转录的那一列** | **TRANSCRIBED** | 来自 Liu2020 |
  | **Liu2022 中本文新测的那一列** | **ORIGINAL** | Liu2022 自己的实验 |

  **★★ 而 `extraction_measurements.csv` 里 `Liu2022_RSCAdv_12_790` 的 14 行是【本文新测】那一列**
  （因为数值与 Liu2020 全部不同）⇒ **它确实是 ORIGINAL。**
""")

    print("=" * 100)
    print("【3】★★★ 修正后的判定")
    print("=" * 100)
    print("\n  %-30s %-16s %-10s %s"
          % ("source", "维度⑤", "作者重叠", "综合判定"))
    FIXED = [
        ('Liu2020_JRNC_325_409', 'ORIGINAL', 8, '**UNCERTAIN**',
         '**维度⑤=ORIGINAL（它是数据产地）+ 作者重叠 8 人 ⇒ 缺批次证据 ⇒ UNCERTAIN**'),
        ('Liu2022_RSCAdv_12_790', 'ORIGINAL', 8, '**UNCERTAIN**',
         '**这 14 行是本文新测 ⇒ 维度⑤=ORIGINAL；但同组 8 人 ⇒ UNCERTAIN**'),
        ('Mowafy2014_SPT_128_18', 'ORIGINAL', 0, '**PROBABLY_INDEPENDENT**',
         '**无转录声明、无作者重叠 ⇒ 独立性有正面证据**'),
    ]
    for (src, d5, ov, verdict, why) in FIXED:
        print("  %-30s %-16s %-10s %s" % (src[:28], d5, '%d 人' % ov, verdict))
        print("       %s" % why)

    print("""
  **★★★ ⇒ 关键修正**：**Liu2020 与 Liu2022 的两组数据【都是 ORIGINAL】，"
  "它们是【两个不同的实验】—— 数值全部不同就是证据。**
  **· 我上一轮的「Liu2020 = TRANSCRIBED」是【方向读反】；**
  **· 而「Liu2022 与 Liu2020 不是两个独立来源」这个结论【也因此站不住】—— "
  "它们数值不同，很可能是两次独立测量。**
  **★ 但它们【同组 8 人】，所以仍判 UNCERTAIN（缺批次证据），而非 PROBABLY_INDEPENDENT。**
""")

    print("=" * 100)
    print("【4】★★★ 这个错误暴露的方法论问题")
    print("=" * 100)
    print("""
  **★★ 我把 `provenance_note` 里的「Literature 16 Previous study」当成了"
  "「本数据被转录」的证据，但它实际表达的是「引用关系」，且方向相反。**

  **★ 三种可能的误读，我犯了第一种**：
  | 误读 | 表现 |
  |---|---|
  | **① 把「谁引用谁」读成「谁被转录」** | **本轮** |
  | ② 把「Table 来源」读成「数据转录」 | 已在脚本中修正（排除 `Table` 关键词）|
  | ③ 把「同组」读成「同批」 | DEC-1397 已修正 |

  **★★⇒ 一条可操作规则**：**`provenance_note` 这类【人工写的短备注】，"
  "必须用【数值比对】交叉验证，不能单独作为判定依据。**
  **· 若数值相同 ⇒ 转录成立；**
  **· 若数值不同 ⇒ 至多是【引用关系】，不是转录。**

  **★ 而这条规则的依据就是本轮实测：0/14 相同 ⇒ 两组数据不是同一批。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'TRANSCRIPTION_DIRECTION_FIX.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U050：修正转录方向的误判\n\n")
        W("**生成**：`scripts/pe_g270_u050_transcription_direction.py`\n\n---\n\n")
        W("## 一、数值比对：两组是否同一批数据？\n\n")
        W("| 金属 | Liu2020 logD | Liu2022 logD | 差 |\n|---|---|---|---|\n")
        for a in l20:
            b = next((x for x in l22 if x['metal'] == a['metal']), None)
            if b:
                W("| %s | %s | %s | %+.4f |\n"
                  % (a['metal'], a['logD'], b['logD'],
                     float(b['logD']) - float(a['logD'])))
        W("\n**完全相同：%d / %d。差值范围 %+.4f ~ %+.4f。**\n\n"
          % (n_same, len(diffs), min(diffs), max(diffs)))
        W("**⇒ 两组数据完全不同 ⇒ 不是同一批数据。**\n\n")
        W("## 二、note 的真实含义\n\n")
        W("- `Liu2020`：「Liu2022 Table1 标注 \"Literature 16 Previous study\" ⇒ **实为 Liu2020 数据**」"
          " ⇒ **Liu2020 是数据【产地】**；\n")
        W("- `Liu2022`：「本文新测」⇒ **这 14 行是 Liu2022 自己的实验**。\n\n")
        W("**⇒ 正确的转录关系**：\n\n")
        W("| 实体 | 判定 |\n|---|---|\n")
        W("| Liu2020（原始论文）| **ORIGINAL（数据产地）** |\n")
        W("| Liu2022 中转录的那一列 | TRANSCRIBED（来自 Liu2020）|\n")
        W("| Liu2022 中本文新测的那一列 | **ORIGINAL** |\n\n")
        W("## 三、修正后的判定\n\n")
        W("| source | 维度⑤ | 作者重叠 | 综合判定 |\n|---|---|---|---|\n")
        for (src, d5, ov, verdict, why) in FIXED:
            W("| %s | %s | %d 人 | %s |\n" % (src, d5, ov, verdict))
        W("\n**⇒ 关键修正：Liu2020 与 Liu2022 的两组数据都是 ORIGINAL，是两个不同的实验"
          "（数值全部不同就是证据）。**\n\n")
        W("**★ 我上一轮的「Liu2020 = TRANSCRIBED」是【方向读反】；"
          "而「Liu2022 与 Liu2020 不是两个独立来源」这个结论也因此站不住。**\n\n")
        W("**★ 但它们同组 8 人，所以仍判 UNCERTAIN（缺批次证据），而非 PROBABLY_INDEPENDENT。**\n\n")
        W("## 四、方法论规则\n\n")
        W("**`provenance_note` 这类人工写的短备注，必须用【数值比对】交叉验证，不能单独作为判定依据。**\n\n")
        W("- 若数值相同 ⇒ 转录成立；\n")
        W("- **若数值不同 ⇒ 至多是【引用关系】，不是转录。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())