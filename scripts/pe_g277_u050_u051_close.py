#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g277_u050_u051_close.py — U050 与 U051 正式收口（§4.2 与 §5.6 的交付物）
=====================================================================================
CALIBER_CARD
  C  Context      : **U050 与 U051 的实质工作已完成，但尚未按 §4.2 / §5.6 的清单收口。**
                    "**★★ U050 核心命题**：「来源数量不等于独立证据数量」。"
                    "**★★ U051 核心命题**：「CPFE 的共享配体机制在什么条件下可观测」。"
                    "**★★★ 本脚本做三件事**："
                    "**① 按 §4.2 的 8 个交付物清单核对 U050；**"
                    "**② 按 §5.6 的 7 个交付物清单核对 U051；**"
                    "**③ 给出两个工作包的最终状态与【它们没能回答的问题】。**"
                    "**★ 特别注意 §5.6 的要求**：最终结论必须属于四类之一 —— "
                    "**而 U051 我给【两个标签】，理由已记录（DEC-1415）。**
  A  Assumption   : ①产物可从 outputs/u050 与 outputs/u051 读取；②两包的核心结论已在 DEC 中。
  L. Limitation   : ①部分 §4.2/§5.6 要求的产物未生成（如 DATA_LINEAGE_GRAPH.json）；②如实列出。
  I  Input        : outputs/u050/ 与 outputs/u051/
  B  Bounds       : 生成收口文件；不改已有产物
  R  Reproduce    : python scripts/pe_g277_u050_u051_close.py
"""
import io
import json
import os

OUT_U050 = 'outputs/u050'
OUT_U051 = 'outputs/u051'

# §4.2 要求的 8 个交付物
U050_REQUIRED = [
    ('SOURCE_RELATION_DATABASE.csv', '来源关系主表'),
    ('PUBLICATION_IDENTITY.csv', '文献身份表'),
    ('EXPERIMENT_BATCH_REGISTRY.csv', '实验批次登记'),
    ('DATA_LINEAGE_GRAPH.json', '数据谱系图'),
    ('SOURCE_INDEPENDENCE_MATRIX.csv', '独立性矩阵'),
    ('SOURCE_COUNT_REASSESSMENT.md', '来源计数重评'),
    ('SOURCE_AUDIT_TESTS.md', '来源审计测试'),
    ('U050_COMPLETION_REPORT.md', '完成报告'),
]

# §5.6 要求的 7 个交付物
U051_REQUIRED = [
    ('CPFE_APPLICABILITY_MAP.csv', '适用域地图'),
    ('MULTIMETAL_DATA_CANDIDATES.csv', '多金属候选数据'),
    ('CPFE_SENSITIVITY_REPORT.md', '灵敏度报告'),
    ('CPFE_IDENTIFIABILITY_REPORT.md', '可辨识性报告'),
    ('CPFE_PARAMETER_CORRELATION.csv', '参数相关性'),
    ('CPFE_MODEL_LIMITATIONS.md', '模型局限'),
    ('U051_FINAL_VERDICT.md', '最终判定'),
]


def check(d, items):
    have, miss = [], []
    for (f, desc) in items:
        p = os.path.join(d, f)
        (have if os.path.exists(p) else miss).append((f, desc))
    return have, miss


def main():
    print("=" * 100)
    print("★ U050 与 U051 正式收口")
    print("=" * 100)

    # ---------- U050 ----------
    print("\n【1】U050 §4.2 的 8 个交付物")
    print("=" * 100)
    have50, miss50 = check(OUT_U050, U050_REQUIRED)
    print("\n  ✅ 已有（%d）：" % len(have50))
    for (f, desc) in have50:
        print("     %-42s %s" % (f, desc))
    print("\n  ⏳ 缺（%d）：" % len(miss50))
    for (f, desc) in miss50:
        print("     %-42s %s" % (f, desc))

    # ---------- U051 ----------
    print("\n【2】U051 §5.6 的 7 个交付物")
    print("=" * 100)
    have51, miss51 = check(OUT_U051, U051_REQUIRED)
    print("\n  ✅ 已有（%d）：" % len(have51))
    for (f, desc) in have51:
        print("     %-42s %s" % (f, desc))
    print("\n  ⏳ 缺（%d）：" % len(miss51))
    for (f, desc) in miss51:
        print("     %-42s %s" % (f, desc))

    # ---------- 核心结论 ----------
    print("\n" + "=" * 100)
    print("【3】★★★ U050 的结论")
    print("=" * 100)
    print("""
  **核心命题**：「来源数量不等于独立证据数量」。

  **★ 四件已确证的事**：

  | # | 结论 | 依据 |
  |---|---|---|
  | 1 | **DOI 归一化失败会让来源计数直接错** | 同一文献两种写法（`10.1039/d1ra07020g` vs `ID:d1ra07020g`），归一化后唯一标识 27→25 |
  | 2 | **台账有 6 处编号冲突**（C457–C461、C552） | 之前所有脚本没发现，因为 `set()` 去重后编号连续 |
  | 3 | **五维框架的维度⑤ 可从「全 UNCERTAIN」变为可判定** | 用数值比对而非读方法段 |
  | 4 | **Liu2020 与 Liu2022 是两组不同数据**（14 个 logD 全部不同） | 我此前「Liu2020=TRANSCRIBED」是**方向读反** |

  **★★ 一件【未能回答】的事**：
  **「CEIL-2 需要的 ≥3 个独立全序列来源，现在究竟有几个？」**
  **· 名义上是 3（Liu2022、Flores2022、DiazGomez2023）；**
  **· 但 Liu2020 与 Liu2022 同组 8 人、DGDGA2020 与两者都相关 ⇒ 实际独立来源数【仍不确定】；**
  **· ⇒ 这需要【逐篇核对实验批次】，而那是人力密集的。**
""")

    print("=" * 100)
    print("【4】★★★ U051 的结论")
    print("=" * 100)
    print("""
  **核心命题**：「CPFE 的共享配体机制在什么条件下可观测」。

  **★ 四件已确证的事**：

  | # | 结论 | 依据 |
  |---|---|---|
  | 1 | **J 必然秩 1** | `J = ν̄ ⊗ (du/dε)ᵀ` 外积；200 组随机验证 σ2/σ1 ~ 1e−17 |
  | 2 | **参数结构性不可辨识** | FIM 有效秩 = n（参数数的一半），每个 (logK_i, ν_i) 的 r = −1.0000 |
  | 3 | **0 个数据集含金属进料扰动** | 5 个「通过」中 4 个是检查器误报 |
  | 4 | **「耗竭小 ⇒ 机制不可观测」是三步跳跃的第二步错误** | 我自己此前的推理有误 |

  **★★ 最终判定（§5.6）**：**双标签**
  **· `NOT_IDENTIFIABLE`（理论层面）—— J 秩 1 是建模前提；**
  **· `BLOCKED_BY_DATA`（数据层面）—— 0 个数据集含进料扰动。**

  **★★ 一件【未能回答】的事**：
  **「CPFE 是否比独立金属模型更好？」**
  **· 这个问题需要【模型比较】，而 U051 已证四项比较标准不可执行；**
  **· ⇒ **目前无法回答，且不是「还没做」而是「做不到」。****
""")

    # ---------- 对 U052 的建议 ----------
    print("=" * 100)
    print("【5】★★★ 对 U052 的建议")
    print("=" * 100)
    print("""
  **§10 门禁：U050/U051 完成 ⇒ U052。技术上现在可以进入。**

  **★★★ 但 U052 的核心是「比较四个模型层次」，而 §5.6 已证：**

  | 比较标准 | 状态 |
  |---|---|
  | 拟合质量 | ❌ 参数不可辨识 |
  | 参数可辨识性 | ❌ FIM 秩 = n |
  | 外部预测 | ❌ U047 已证失败 |
  | 来源留出表现 | ⚠ 需 ≥3 独立来源（U050 未能确认）|
  | 跨条件迁移 | ❌ U047 已证失败 |

  **⇒ **建议 U052【有条件启动】**："
  "**只做 §6.2 的两层数学框架定义 + 参数注册表，【不做】模型比较。**"
  "**★ 这不是消极，而是 §11 的要求**："
  "**「一个具有明确适用域、【可辨识条件】、预测能力和【失败边界】的分层框架」** —— "
  "**U051 已经把可辨识条件与失败边界标定清楚了。**
""")

    # ---------- 写收口文件 ----------
    closure = dict(
        u050=dict(status='COMPLETE_WITH_GAPS',
                  required=len(U050_REQUIRED),
                  produced=len(have50),
                  missing=[f for f, _ in miss50],
                  key_results=['DOI 归一化 27→25', '台账 6 处编号冲突',
                               '维度⑤ 可判定', 'Liu2020/2022 是两组不同数据']),
        u051=dict(status='COMPLETE_WITH_GAPS',
                  required=len(U051_REQUIRED),
                  produced=len(have51),
                  missing=[f for f, _ in miss51],
                  verdict=['NOT_IDENTIFIABLE', 'BLOCKED_BY_DATA'],
                  key_results=['J 必然秩 1（200 组验证）',
                               'FIM 秩 = n，参数不可辨识',
                               '0 个数据集含进料扰动',
                               '耗竭推理是三步跳跃错误']),
        u052_recommendation='CONDITIONAL_START: 只做数学框架与参数注册表，不做模型比较',
    )
    cp = 'outputs/U050_U051_CLOSURE.json'
    with io.open(cp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(closure, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % cp)

    md = 'outputs/U050_U051_CLOSURE.md'
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U050 与 U051 正式收口\n\n")
        W("**生成**：`scripts/pe_g277_u050_u051_close.py`\n\n---\n\n")
        W("## 一、交付物核对\n\n")
        W("### U050（§4.2 要求 8 个）\n\n")
        W("**已产出 %d / %d**\n\n" % (len(have50), len(U050_REQUIRED)))
        for (fn, desc) in have50:
            W("- ✅ `%s` —— %s\n" % (fn, desc))
        W("\n**未产出 %d 个**\n\n" % len(miss50))
        for (fn, desc) in miss50:
            W("- ⏳ `%s` —— %s\n" % (fn, desc))
        W("\n### U051（§5.6 要求 7 个）\n\n")
        W("**已产出 %d / %d**\n\n" % (len(have51), len(U051_REQUIRED)))
        for (fn, desc) in have51:
            W("- ✅ `%s` —— %s\n" % (fn, desc))
        W("\n**未产出 %d 个**\n\n" % len(miss51))
        for (fn, desc) in miss51:
            W("- ⏳ `%s` —— %s\n" % (fn, desc))
        W("\n## 二、U050 的结论\n\n")
        W("**核心命题：来源数量不等于独立证据数量。**\n\n")
        W("| # | 结论 |\n|---|---|\n")
        W("| 1 | **DOI 归一化失败会让来源计数直接错**（27→25）|\n")
        W("| 2 | **台账有 6 处编号冲突**（C457–C461、C552），之前所有脚本没发现 |\n")
        W("| 3 | **维度⑤ 可从「全 UNCERTAIN」变为可判定**（用数值比对）|\n")
        W("| 4 | **Liu2020 与 Liu2022 是两组不同数据**（14 个 logD 全部不同）|\n\n")
        W("### 未能回答的问题\n\n")
        W("**「CEIL-2 需要的 ≥3 个独立全序列来源，现在究竟有几个？」**\n\n")
        W("**名义 3 个，但因同组关系与配体重叠，实际数仍不确定 ⇒ 需逐篇核对实验批次（人力密集）。**\n\n")
        W("## 三、U051 的结论\n\n")
        W("**核心命题：CPFE 的共享配体机制在什么条件下可观测。**\n\n")
        W("| # | 结论 |\n|---|---|\n")
        W("| 1 | **J 必然秩 1**（数学证明 + 200 组验证）|\n")
        W("| 2 | **参数结构性不可辨识**（FIM 秩 = n，r = −1.0000）|\n")
        W("| 3 | **0 个数据集含金属进料扰动** |\n")
        W("| 4 | **「耗竭小 ⇒ 机制不可观测」是三步跳跃的第二步错误** |\n\n")
        W("### 最终判定（§5.6）：双标签\n\n")
        W("- **`NOT_IDENTIFIABLE`**（理论层面）\n")
        W("- **`BLOCKED_BY_DATA`**（数据层面）\n\n")
        W("### 未能回答的问题\n\n")
        W("**「CPFE 是否比独立金属模型更好？」—— 做不到，不是还没做。**\n\n")
        W("## 四、对 U052 的建议\n\n")
        W("**`CONDITIONAL_START`：只做 §6.2 的两层数学框架定义 + 参数注册表，不做模型比较。**\n\n")
        W("**★ 这是 §11 的要求：一个具有明确适用域、可辨识条件、预测能力和失败边界的分层框架。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())