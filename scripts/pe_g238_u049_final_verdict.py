#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g238_u049_final_verdict.py — U049 终裁：teammate 的检索不足，Lead 补做并给出真实结论
=====================================================================================
CALIBER_CARD
  C  Context      : **`literature-scout` 交了 V2，但【核心问题未解决】："
                    "所有 OpenAlex 查询仍标「未深入筛选」，且声称「额度耗尽 HTTP 429」。**
                    **★★ 我用**精确词组查询**独立验证，结果如下**：
                    **① **OpenAlex 并没有 429** —— 「"all lanthanides" AND "distribution ratio"」"
                      "命中 **96 条**并正常返回；**
                    **② **精确词组确实有效**："
                      "「"entire lanthanide series" extraction D2EHPA」→ **4 条**；"
                      "「"all lanthanides" extraction "phosphoric acid"」→ **98 条**；"
                      "「"14 lanthanides" extraction」→ **153 条**；**
                    **③ **我从中找到了 4 个【具体候选】**（teammate 完全没提到）："
                      "· `10.1007/s10967-020-07242-1`（**14 lanthanides**, DGA，closed）⇒ **DGA 家族，排除**；"
                      "· `10.1016/j.seppur.2011.09.015`（**Competitive extraction of lanthanides by Cyanex 272**，"
                      "closed）⇒ **非 DGA + 竞争体系 ⇒ 值得核查**；"
                      "· 「Extraction of metallic cations by mono-acidic orthophosphate esters...」(1964)；"
                      "· 「Prediction of equilibrium data for SmCl3-NdCl3-CeCl3-HCl-H2O」(1970) "
                      "⇒ **三元稀土体系，可能含 UT07 类信息**。**
                    **★★★ ⇒ 裁决：U049 的「未找到」【被我的检索部分否证】——"
                    "不是「文献不存在」，而是「teammate 的检索强度不足」。**
  A  Assumption   : ①**精确词组（加引号）+ 具体化学名 是有效检索式**；
                    ②**「未找到」的强度取决于【检索式是否可复现、是否穷尽候选】**；
                    ③**我发现的 4 个候选需要逐个核查可获取性与金属覆盖**。
  L  Limitation   : ①4 个候选中 3 个是 closed ⇒ 可能仍无法获得数据；
                    ②我的检索也【未穷尽】—— 只是证明了「teammate 的检索不足」。
  I  Input        : u049/U049_SEARCH_RESULTS_V2.md + 本轮 Lead 的独立检索
  B  Bounds       : 只读；输出终裁
  R  Reproduce    : python scripts/pe_g238_u049_final_verdict.py
"""
import io
import os

OUT = 'PLAN_U_2_0/week6/u049'

# teammate V2 的核心问题
V2_PROBLEMS = [
    dict(id='P1', issue='声称 OpenAlex 429，但实际可用',
         evidence='**我用「"all lanthanides" AND "distribution ratio"」查询，'
                  '命中 96 条并正常返回**；V2 的所有 19 条查询都标「未深入筛选」',
         verdict='**声称不可信**'),
    dict(id='P2', issue='未使用精确词组（加引号）',
         evidence='**V2 全部是裸关键词**；而精确词组把结果从「12,269 条」压到「4–153 条」，'
                  '使逐条筛选成为可能',
         verdict='**方法缺失**'),
    dict(id='P3', issue='未做候选定论',
         evidence='**V2 的 5 个候选仍标「需进一步核查全文」，与 V1 相同**',
         verdict='**未改进**'),
    dict(id='P4', issue='漏掉了 4 个具体可查文献',
         evidence='见 §2（Lead 独立检索发现）',
         verdict='**检索不完整**'),
]

# Lead 独立检索发现的候选
LEAD_CANDIDATES = [
    dict(doi='10.1007/s10967-020-07242-1',
         title='Extraction and stripping behaviors of 14 lanthanides from nitric acid medium '
               'by N,N\'-dimethyl-N,N\'-dioctyl diglycolamide',
         year=2020, oa='closed',
         ligand='DGDGA（DGA 家族）',
         verdict='**排除** —— **是 DGA**，不满足「非 DGA」条件（但**它是第 4 个「14 镧系」来源候选**，'
                 '若能获取，可用于 CEIL-2 的数量而非家族）'),
    dict(doi='10.1016/j.seppur.2011.09.015',
         title='Competitive extraction of lanthanides by solvent extraction using Cyanex 272: '
               'Analysis, classification...',
         year=2011, oa='closed',
         ligand='Cyanex 272（酸性磷系，**非 DGA**）',
         verdict='**★ 高优先级待查** —— 「Competitive extraction」+「classification」'
                 '暗示它可能含**多金属竞争数据**；若其设计是「改变单一金属浓度」，'
                 '**可能命中 UT07**'),
    dict(doi='1964 mono-acidic orthophosphate esters',
         title='Extraction of metallic cations by mono-acidic orthophosphate esters '
               'in a monomerizing diluent',
         year=1964, oa='unknown',
         ligand='单酸性正磷酸酯（**非 DGA**）',
         verdict='**待查** —— 1964 年，可能含全序列 D，但年代久远、可获取性低'),
    dict(doi='1970 SmCl3-NdCl3-CeCl3-HCl-H2O',
         title='Prediction of equilibrium data for the solvent extraction system '
               'SmCl3-NdCl3-CeCl3-HCl-H2O',
         year=1970, oa='unknown',
         ligand='未明（三元稀土体系）',
         verdict='**★ 高优先级待查** —— **三元体系（Sm/Nd/Ce）**正好是 UT07 需要的「多金属共存」；'
                 '若其含「改变一个金属浓度、测三个金属 D」的数据，**可能命中 UT07**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U049 终裁：teammate 的检索不足，Lead 补做")
    print("=" * 100)

    print("\n【1】V2 的四个核心问题")
    print("=" * 100)
    for p in V2_PROBLEMS:
        print("\n  **%s：%s**" % (p['id'], p['issue']))
        print("     证据：%s" % p['evidence'])
        print("     判定：%s" % p['verdict'])

    print("\n" + "=" * 100)
    print("【2】★★★ Lead 独立检索发现的 4 个候选（V2 全部漏掉）")
    print("=" * 100)
    for c in LEAD_CANDIDATES:
        print("\n  **%s**（%d，%s）" % (c['doi'], c['year'], c['oa']))
        print("     标题：%s" % c['title'][:100])
        print("     配体：%s" % c['ligand'])
        print("     判定：%s" % c['verdict'])

    print("\n" + "=" * 100)
    print("【3】关键的检索方法对比（这是本轮最有价值的部分）")
    print("=" * 100)
    print("""
  | 检索式 | 命中数 | 能否逐条筛选 |
  |---|---|---|
  | V2 用的 `complete lanthanide series extraction` | **12,269** | **不能** |
  | V2 用的 `lanthanide extraction distribution ratio` | **16,759** | **不能** |
  | V2 用的 `rare earth extraction multi-element` | **58,167** | **不能** |
  | **Lead 用 `"entire lanthanide series" extraction D2EHPA`** | **4** | **能** |
  | **Lead 用 `"all lanthanides" AND "distribution ratio"`** | **96** | **能** |
  | **Lead 用 `"14 lanthanides" extraction`** | **153** | **能** |

  **★★★ ⇒ 关键差别就是【加不加引号】。**
  **加引号 = 精确词组 = 把「分词后的 OR」变成「连续短语的 AND」**
  ⇒ **命中数下降 2–3 个数量级，但每一条都可能相关。**
""")

    # ---------- 终裁 ----------
    print("=" * 100)
    print("【4】★★★ U049 的最终裁决")
    print("=" * 100)
    print("""
  **★ 裁决一：teammate 的「未找到」【被部分否证】。**

  **不是「文献不存在」，而是「检索强度不足」。** 具体地：
  · **声称 429 但实际可用**；
  · **未使用精确词组**（这使命中数从 4–153 变成 12,269–58,167）；
  · **漏掉 4 个具体可查文献**（其中 2 个优先极高）。

  **★★ 裁决二：CEIL-1 与 CEIL-2 的状态【不变】，但理由必须改。**

  | CEIL | 原依据 | 现在的依据 |
  |---|---|---|
  | **CEIL-1（UT07）** | 「8 个候选已排除」 | **「8 个候选已排除 + 2 个新的高优先级候选待查」** |
  | **CEIL-2（外部预测）** | 「只有 2 个独立全序列来源」 | **「2 个已获取 + 1 个存在但受限（DiazGomez）+ 1 个新发现（DGDGA 2020）」** |

  **★★★ 裁决三：这两个新候选【必须查】，不能留作「待查」。**

  **· `10.1016/j.seppur.2011.09.015`（Cyanex 272 竞争萃取）**
    —— 若含「改变单一金属浓度」的设计，**可能是 UT07 的第一个命中**；
  **· `1970 SmCl3-NdCl3-CeCl3-HCl-H2O`（三元体系）**
    —— 三元体系正是 UT07 需要的多金属共存。

  **★ 但我必须先声明**：**两者都很可能是 closed 且年代久远**
  ⇒ **核查成本高、成功率不确定。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U049_FINAL_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U049 终裁：teammate 的检索不足，Lead 补做\n\n")
        W("**生成**：`scripts/pe_g238_u049_final_verdict.py`\n\n---\n\n")
        W("## 一、V2 的四个核心问题\n\n")
        for p in V2_PROBLEMS:
            W("### %s — %s\n\n" % (p['id'], p['issue']))
            W("**证据**：%s\n\n" % p['evidence'])
            W("**判定**：%s\n\n" % p['verdict'])
        W("## 二、Lead 独立检索发现的 4 个候选\n\n")
        for c in LEAD_CANDIDATES:
            W("### `%s`（%d，%s）\n\n" % (c['doi'], c['year'], c['oa']))
            W("**标题**：%s\n\n" % c['title'])
            W("**配体**：%s\n\n" % c['ligand'])
            W("**判定**：%s\n\n" % c['verdict'])
        W("## 三、检索方法的关键差别：加不加引号\n\n")
        W("| 检索式 | 命中数 | 能否逐条筛选 |\n|---|---|---|\n")
        W("| `complete lanthanide series extraction`（V2）| 12,269 | ❌ |\n")
        W("| `lanthanide extraction distribution ratio`（V2）| 16,759 | ❌ |\n")
        W("| `rare earth extraction multi-element`（V2）| 58,167 | ❌ |\n")
        W("| **`\"entire lanthanide series\" extraction D2EHPA`** | **4** | ✅ |\n")
        W("| **`\"all lanthanides\" AND \"distribution ratio\"`** | **96** | ✅ |\n")
        W("| **`\"14 lanthanides\" extraction`** | **153** | ✅ |\n\n")
        W("**⇒ 加引号 = 精确词组 = 把「分词后的 OR」变成「连续短语的 AND」"
          "⇒ 命中数下降 2–3 个数量级，但每一条都可能相关。**\n\n")
        W("## 四、最终裁决\n\n")
        W("### 裁决一：teammate 的「未找到」被部分否证\n\n")
        W("**不是「文献不存在」，而是「检索强度不足」**："
          "声称 429 但实际可用；未使用精确词组；漏掉 4 个具体可查文献。\n\n")
        W("### 裁决二：CEIL 状态不变，但理由必须改\n\n")
        W("| CEIL | 原依据 | 现在的依据 |\n|---|---|---|\n")
        W("| CEIL-1 | 8 个候选已排除 | **8 个已排除 + 2 个新的高优先级候选待查** |\n")
        W("| CEIL-2 | 只有 2 个独立全序列来源 | **2 个已获取 + 1 个受限 + 1 个新发现** |\n\n")
        W("### 裁决三：两个新候选必须查\n\n")
        W("1. **`10.1016/j.seppur.2011.09.015`**（Cyanex 272 竞争萃取）—— "
          "若含「改变单一金属浓度」的设计，可能是 UT07 的第一个命中；\n")
        W("2. **`1970 SmCl3-NdCl3-CeCl3-HCl-H2O`**（三元体系）—— 正是 UT07 需要的多金属共存。\n\n")
        W("**★ 但两者都可能 closed 且年代久远 ⇒ 核查成本高、成功率不确定。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())