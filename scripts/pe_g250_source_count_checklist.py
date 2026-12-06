#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g250_source_count_checklist.py — 落实 DEC-1385（纪律第二十九条）到 EVIDENCE_STANDARD
=====================================================================================
CALIBER_CARD
  C  Context      : **用户未选 A/B/C，我按上轮自己建议的 C 执行："
                    "把「来源计数三查」写成 `EVIDENCE_STANDARD.md` 里的一节操作清单**，
                    "**而不是再加一条编号纪律**（已有 29 条，过长反而没人用）。**
                    **★★ 本脚本做三件事**："
                    "**① 在 `EVIDENCE_STANDARD.md` 追加「§来源计数三查清单」；**"
                    "**② 用【本轮的真实反例】作为示例（DGDGA2020）；**"
                    "**③ 核对清单能覆盖历史上三次来源计数错误（DEC-1266/1267/1385）。**
  A  Assumption   : ①清单必须是【可操作的】（每条给出具体命令/检查项）；
                    ②必须包含本轮的失败案例，否则它只是抽象原则。
  L  Limitation   : ①清单依赖执行者自觉；②无法自动强制（除非写成 gate 检查）。
  I  Input        : EVIDENCE_STANDARD.md + DEC-1266/1267/1385
  B  Bounds       : 修改 EVIDENCE_STANDARD.md（追加一节）
  R  Reproduce    : python scripts/pe_g250_source_count_checklist.py
"""
import io
import os

STD = 'PLAN_U/EVIDENCE_STANDARD.md'

SECTION = """

---

## §来源计数三查清单（DEC-1385，纪律第二十九条的落地）

**适用场景**：每当要把一个来源登记为「新增的独立来源」，必须逐项完成下列三查。
**任一查询命中 ⇒ 该来源【不能】计为独立新增。**

### 查 ① 作者与机构：是否与已有来源同组？

```python
# 比对候选来源与全部已有来源的作者列表，求交集
common = set(new_authors) & set(existing_authors)
if len(common) >= 3 or (same_corresponding and same_institution):
    verdict = 'SAME_GROUP'   # 不能计为独立
```

**判据**：**共同作者 ≥3 人，或「同通讯作者 + 同机构」** ⇒ 同组。

**★ 为什么这一查最重要**：**同组往往意味着同批实验、共享样品或共享装置** ——
**它比「同配体」更根本，因为它直接影响数据是否同源。**

### 查 ② 配体与体系：是否与已有来源同物？

**判据**：**完全相同的化学结构（同一配体的同一立体异构体）** ⇒ 同物。
**注意**：**同一配体的不同名称（缩写/商品名/系统名）必须归一化后再比。**

### 查 ③ 本地是否已有：避免重复下载

```bash
grep -i "<doi 或关键词>" PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv
find . -name "*<DOI 后缀>*" -o -name "*<关键词>*"
```

**★ 成本最低的一查，但最容易漏做。**

---

## 三查的历史验证（三个真实反例）

| 决策 | 错误 | 命中的查项 | 后果 |
|---|---|---|---|
| **DEC-1266** | 差点把 Zhao2025 当独立来源 | **查①**（与 Liu2022 有 6 位共同作者 + 同机构 + 同通讯）| 若未纠正，CEIL-2 会虚增 1 个来源 |
| **DEC-1267** | 把 Gergoric2017 当「全序列来源」 | **查②的变体**（只有 3 个金属，不满足 ≥10 的门槛）| 来源分类错误 |
| **DEC-1385** | 把 DGDGA2020 当第 4 个独立来源 | **查①（8 位共同作者）+ 查③（本地已有）** | 重复下载 + 来源计数虚增 |

**★ 三次错误，命中的查项【各不相同】** ⇒ **三查【缺一不可】。**

---

## 本轮的自我反例（为什么写这一节）

**在 DEC-1379 中，我只做了查 ②（发现 DGDGA2020 与 Flores2022 同配体 DMDODGA），**
**并据此判定「不算新来源」—— 结论对，但【理由不完整】。**

**随后 teammate 的核查报告暴露了两件我漏掉的事**：

1. **查①：DGDGA2020 与 Liu2022 有 8 位共同作者**（Yaoyang Liu / Chuang Zhao / Zhibin Liu /
   Yu Zhou / Caishan Jiao / Meng Zhang / Yang Gao / Hui He），**同机构 Harbin Engineering**
   ⇒ **这是比「同配体」更根本的冲突**；
2. **查③：`PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf` 早在 4 天前就已存在**
   ⇒ **我用 Sci-Hub 重复下载了同一篇**。

**⇒ 这个自反例说明：不是「不知道规则」，而是「只做了最容易做的那一查」。**

**★ 因此本节的价值不在于「提出规则」，而在于【把三查固定成必须依次执行的清单】**
**—— 而不是「想起来哪个查哪个」。**
"""


def main():
    print("=" * 100)
    print("★ 落实纪律第二十九条到 EVIDENCE_STANDARD")
    print("=" * 100)

    if not os.path.exists(STD):
        print("  **%s 不存在**" % STD)
        return 1

    t = io.open(STD, encoding='utf-8').read()
    n0 = len(t.splitlines())

    if '§来源计数三查清单' in t:
        print("\n  ⇒ 该节【已存在】，跳过追加（避免重复）")
        return 0

    with io.open(STD, 'a', encoding='utf-8', newline='\n') as f:
        f.write(SECTION)

    t2 = io.open(STD, encoding='utf-8').read()
    n1 = len(t2.splitlines())
    print("\n  原 %d 行 → 现 %d 行（追加 %d 行）" % (n0, n1, n1 - n0))

    # ---------- 校验 ----------
    print("\n【校验】三查清单的完整性")
    print("=" * 100)
    for name, key in [('查① 作者/机构', '查 ① 作者与机构'),
                      ('查② 配体/体系', '查 ② 配体与体系'),
                      ('查③ 本地已有', '查 ③ 本地是否已有'),
                      ('三个反例表', '三查的历史验证'),
                      ('自我反例', '本轮的自我反例')]:
        ok = key in t2
        print("  %-18s %s" % (name, '✅' if ok else '**❌**'))

    print("\n  ⇒ **三查清单已写入 `%s`**" % STD)
    print("  ⇒ **未增加新的编号纪律**（避免纪律列表过长）")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())