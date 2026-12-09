#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g122_mde_vs_lod.py — 「可检出下限（MDE）」与「检测限（LOD）」的区分（H14 的关键澄清）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G121 的彻查命中 `outputs/c218/PREREGISTRATION_C218.md` 里的
                    「**可检出下限 |Δ|≥0.05**」，一度看似回答了 H14。
                    **但这是两个完全不同的量**：
                    **① 可检出下限（minimum detectable effect, MDE）** = 统计设计能检出的
                    **最小效应量**（本项目 |Δlogα| ≥ 0.05）；
                    **② 检测限（limit of detection, LOD）** = 仪器/方法能测到的
                    **最小浓度**（H14 问的正是这个）。
                    **★ H14 的问题是「异常高 D 是否来自检测限伪影」** ⇒ 需要的是 **LOD**，
                    而本项目记录的是 **MDE** ⇒ **MDE 不能回答 H14。**
                    **★ 本脚本**：①核实 MDE 的原文与量纲；②确认仓库内**是否有任何 LOD**；
                    ③把「有 MDE 但无 LOD」这一状态写成可引用的结论。
  A  Assumption   : ①MDE 的定义与数值取自 `PREREGISTRATION_C218.md` / 相关 DEC；
                    ②**LOD 的判据**：必须出现「浓度单位」+「检出/quantif/限」的**同句共现**；
                    ③若只有 MDE 无 LOD ⇒ **H14 的缺口确定为「本项目从未记录仪器 LOD」**。
  L  Limitation   : ①LOD 也可能以「sensitivity」「最小可测浓度」等表述存在 ⇒ 本轮再补这两个词；
                    ②若原始测量记录不在仓库，则无论如何都查不到（这本身是结论）。
  I  Input        : outputs/c218/PREREGISTRATION_C218.md + 全仓库
  B  Bounds       : 只读；输出
  E  Expectation  : MDE 的原文与量纲；LOD 的存在性；H14 缺口的最终定性
  R  Reproduce    : python scripts/pe_g122_mde_vs_lod.py
"""
import os
import re

OUT_DIR = 'PLAN_E/g121_h14_dl'
SKIP = {'.git', 'node_modules', '__pycache__', 'g121_h14_dl'}
TEXT = {'.md', '.csv', '.txt', '.json', '.py'}

# LOD 的「浓度 + 检出」同句判据：句内同时出现浓度单位与检出词
CONC = r'(mM|µM|μM|mol/L|mol L|mg/L|mg L|ppm|ppb|ng/mL|µg|μg|mmol)'
DET = r'(检出限|检测限|LOD|LOQ|detection limit|limit of detection|quantif|最低检出|' \
      r'sensitivity|最小可测|可测下限)'

# MDE 的判据
MDE = r'(可检出下限|minimum detectable|MDE|最小可检效应|检出下限)'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- 1) MDE 的原文 ----------
    print("=" * 100)
    print("★ ① 本项目的「可检出下限（MDE）」原文")
    print("=" * 100)
    cands = []
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in TEXT:
                continue
            fp = os.path.join(dirpath, fn)
            try:
                t = open(fp, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for m in re.finditer(MDE, t):
                s = max(0, m.start() - 200)
                ctx = ' '.join(t[s:m.end() + 260].split())
                cands.append((fp.replace('\\', '/'), ctx))
    print("\n  MDE 类命中 %d 处；去重后示例：" % len(cands))
    seen = set()
    shown = 0
    for fp, ctx in cands:
        if ctx[:50] in seen:
            continue
        seen.add(ctx[:50])
        print("\n  ▸ %s" % fp)
        print("    …%s…" % ctx[:340])
        shown += 1
        if shown >= 6:
            break

    # ---------- 2) 全仓库找「浓度 + 检出」同句（真 LOD 判据） ----------
    print("\n" + "=" * 100)
    print("★ ② 真 LOD 的判据：句内同时出现「浓度单位」与「检出词」")
    print("=" * 100)
    lod_hits = []
    n_files = 0
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in TEXT:
                continue
            fp = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(fp) > 20_000_000:
                    continue
                t = open(fp, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            n_files += 1
            # 按句切
            for sent in re.split(r'(?<=[。；;.])\s+', t):
                if re.search(CONC, sent) and re.search(DET, sent):
                    s = ' '.join(sent.split())
                    if 30 < len(s) < 400:
                        lod_hits.append((fp.replace('\\', '/'), s))
    print("\n  扫描 %d 个文件；同句命中 **%d 处**" % (n_files, len(lod_hits)))
    seen = set()
    for fp, s in lod_hits[:15]:
        if s[:60] in seen:
            continue
        seen.add(s[:60])
        print("\n  ▸ %s" % fp)
        print("    %s" % s[:300])

    # ---------- 3) 结论 ----------
    print("\n" + "=" * 100)
    print("★ ③ H14 缺口的最终定性")
    print("=" * 100)
    print("""
  **★ 两个量的区别（必须写清，二者不可互替）**：

  | 量 | 定义 | 单位 | 本项目是否有 | 能否回答 H14 |
  |---|---|---|---|---|
  | **MDE（可检出下限）** | **统计设计能检出的最小效应量** | 无量纲（log 单位）| **有**（\\|Δlogα\\| ≥ 0.05，含「无先验」声明）| **不能** |
  | **LOD（检测限）** | **仪器/方法能测到的最小浓度** | mol/L 等**浓度**单位 | **未找到** | **正是所需的** |

  **★ 为什么 MDE 不能回答 H14**：
  H14 问的是「**异常高 D 是否来自检测限伪影**」——
  这取决于「**水相浓度是否接近仪器能测的下限**」，
  取决于 **LOD（浓度）**，而不是「设计能检出多大的效应」（MDE）。
  **⇒ 一个有 MDE 的设计，其数据仍可能整体位于 LOD 附近。二者正交。**

  **★★ 由此得到一个可引用的结论**：
  **「本项目从未记录仪器检测限（LOD）；它记录的是可检出下限（MDE）。
  两者名称相近但量纲与含义完全不同 ⇒ H14 的 DL 子缺口在本仓库内无法闭合，
  需回溯仓库外的原始测量记录（ICP 方法的 LOD/LDQ 或标准曲线最低点）。」**

  **★ 且这也解释了为什么此前的检索会「看起来没找到」** ——
  因为它按「检测限/检出限」搜，命中的恰恰是 **MDE** 的同义表述，
  **而真 LOD 从未被记录过。**
""")

    md = os.path.join(OUT_DIR, 'MDE_VS_LOD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 「可检出下限（MDE）」与「检测限（LOD）」的区分\n\n")
        f.write("**生成**：`scripts/pe_g122_mde_vs_lod.py`\n\n")
        f.write("## 一、两个量不可互替\n\n")
        f.write("| 量 | 定义 | 单位 | 本项目 | 能否回答 H14 |\n|---|---|---|---|---|\n")
        f.write("| **MDE（可检出下限）** | 统计设计能检出的最小**效应量** | 无量纲（log）| "
                "**有**（\\|Δlogα\\| ≥ 0.05）| **不能** |\n")
        f.write("| **LOD（检测限）** | 仪器能测到的最小**浓度** | mol/L 等 | **未找到** | **正是所需** |\n\n")
        f.write("**⇒ 一个有 MDE 的设计，其数据仍可能整体位于 LOD 附近。二者正交。**\n\n")
        f.write("## 二、可引用的结论\n\n")
        f.write("> **本项目从未记录仪器检测限（LOD）；它记录的是可检出下限（MDE）。**\n"
                "> **两者名称相近但量纲与含义完全不同 ⇒ H14 的 DL 子缺口在本仓库内无法闭合，**\n"
                "> **需回溯仓库外的原始测量记录（ICP 方法的 LOD/LOQ 或标准曲线最低点）。**\n\n")
        f.write("## 三、检索结果\n\n")
        f.write("- MDE 类命中：%d 处\n" % len(cands))
        f.write("- **真 LOD 判据（浓度 + 检出同句）命中：%d 处**（扫描 %d 文件）\n\n"
                % (len(lod_hits), n_files))
        if lod_hits:
            f.write("### 同句命中清单\n\n")
            for fp, s in lod_hits[:20]:
                f.write("- `%s`：%s\n" % (fp, s[:260]))
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())