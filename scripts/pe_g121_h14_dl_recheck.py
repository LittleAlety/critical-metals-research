#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g121_h14_dl_recheck.py — H14 缺口彻查：本项目的实际检测限（DL）是否真的没有记录
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G49 曾判定「仓库内**未找到**任何检测限/定量限的记载」，"
                    "并据此把 H14 的 DL 子缺口判为「机制上方向相反 + 唯一敏感点已获佐证」。
                    **但 PE-G118/G120 的教训是：「以为缺、其实已有」已发生两次**
                    ⇒ **必须重新彻查，且扩大搜索范围**（上次只扫了常见目录与少数关键词）。
                    **★ 本轮搜索范围的扩展**：
                    **① 全部目录**（含 `outputs/c2xx/`、`datasets/`、`PLAN_*`、`reviews/`）；
                    **② 更多关键词**：检出限 / 定量限 / LOD / LOQ / DL / 最低检出 /
                    「低于检出」/ n.d. / bdl / censoring / 删失 / ICP 方法 / 标线 / 空白 /
                    加标回收 / 回收率 / 相对标准偏差 / RSD / 不确定度；
                    **③ 更广的扩展名**（.md/.csv/.txt/.json/.py/.log/.xlsx 名称）；
                    **④ 同时记录「有数字但未标 DL」的候选**（如「0.001 mM」这类量级）。
  A  Assumption   : ①**两级筛选**：一级 = DL 关键词；二级 = 与本项目体系相关
                    （配体/金属/介质/仪器）；
                    ②**输出全部命中，不预先判定**；
                    ③**若仍无真 DL，则明确记录「已彻查的范围」** ——
                    这样「不存在」才是可引用的结论（而不是「没查到」）。
  L  Limitation   : ①若原始测量记录从未进入仓库，则无论怎么查都查不到 ⇒
                    这本身是有效结论（须写明「仓库内不存在，需回溯仓库外的原始记录」）；
                    ②关键词仍可能漏（如用「sensitivity」而非「detection limit」）。
  I  Input        : 全仓库文本文件
  B  Bounds       : 只读；输出
  E  Expectation  : DL 的彻底检索结果 + 「已查范围」清单
  R  Reproduce    : python scripts/pe_g121_h14_dl_recheck.py
"""
import os
import re
from collections import defaultdict

OUT_DIR = 'PLAN_E/g121_h14_dl'

SKIP = {'.git', 'node_modules', '__pycache__', 'g121_h14_dl'}
TEXT = {'.md', '.csv', '.txt', '.json', '.py', '.log', '.yml', '.yaml'}

PATTERNS = [
    ('检出限_中文', r'检出限|定量限|检测限|最低检出|检出下限|低于检出|检出水平'),
    ('DL_英文', r'\bLOD\b|\bLOQ\b|[Dd]etection\s+[Ll]imit|limit\s+of\s+detection|'
                r'limit\s+of\s+quantif|[Dd]etection\s+limit'),
    ('censoring', r'\bcensor|删失|n\.d\.|bdl|below\s+(?:the\s+)?(?:detection|quantif)'),
    ('ICP_method', r'ICP[\s\-]?(MS|OES|AES)|电感耦合|ICP\b'),
    ('calibration', r'标线|标准曲线|calibration\s+curve|外标|内标|加标回收|回收率|recovery'),
    ('blank_rsd', r'\bblank\b|空白|RSD|相对标准偏差|不确定度|uncertainty|repeatab'),
    ('instrument', r'Agilent|Perkin|Thermo|iCAP|Optima|Varian|ELAN|NexION|'
                   r'型号|仪器型号|spectrometer'),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    hits = defaultdict(list)
    n_files = 0
    scanned = []
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in TEXT:
                continue
            fp = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(fp) > 20_000_000:
                    continue
                t = open(fp, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            n_files += 1
            scanned.append(fp)
            for name, pat in PATTERNS:
                for m in re.finditer(pat, t):
                    s = max(0, m.start() - 180)
                    ctx = ' '.join(t[s:m.end() + 220].split())
                    hits[name].append((fp.replace('\\', '/'), ctx))

    print("=" * 100)
    print("★ H14 的 DL 彻查：扫描 %d 个文本文件" % n_files)
    print("=" * 100)

    # ---------- 逐类输出（只输出「真 DL」类，其余计数） ----------
    KEY = ('检出限_中文', 'DL_英文', 'censoring')
    for name in KEY:
        lst = hits.get(name, [])
        print("\n" + "=" * 100)
        print("★ 【%s】命中 %d 处" % (name, len(lst)))
        print("=" * 100)
        seen = set()
        shown = 0
        for fp, ctx in lst:
            k = (fp, ctx[:60])
            if k in seen:
                continue
            seen.add(k)
            # 过滤掉「讨论 DL 概念但无本项目数值」的（保留，但标注）
            print("\n  ▸ %s" % fp)
            print("    …%s…" % ctx[:330])
            shown += 1
            if shown >= 12:
                print("\n  （仅显示前 12 处去重命中）")
                break

    # ---------- 其余类只报计数 ----------
    print("\n" + "=" * 100)
    print("★ 辅助类别（只报计数，用于判断「是否有仪器/方法记录」）")
    print("=" * 100)
    for name, _ in PATTERNS:
        if name in KEY:
            continue
        print("  %-14s %d 处" % (name, len(hits.get(name, []))))

    # ---------- 仪器/方法类的代表性命中 ----------
    print("\n★ 仪器与方法类的代表性命中（判断本项目是否有可回溯的方法记录）")
    for name in ('ICP_method', 'instrument', 'calibration', 'blank_rsd'):
        lst = hits.get(name, [])
        if not lst:
            print("\n  【%s】无命中" % name)
            continue
        print("\n  【%s】（示例 3 条）" % name)
        seen = set()
        c = 0
        for fp, ctx in lst:
            if ctx[:50] in seen:
                continue
            seen.add(ctx[:50])
            print("     %s" % fp)
            print("       …%s…" % ctx[:240])
            c += 1
            if c >= 3:
                break

    # ---------- 结论 ----------
    n_dl = len(hits.get('检出限_中文', [])) + len(hits.get('DL_英文', []))
    print("\n" + "=" * 100)
    print("★ 结论")
    print("=" * 100)
    print("""
  **★ 已查范围（可引用）**：
  · 目录：全仓库（跳过 .git / node_modules / __pycache__）
  · 扩展名：%s
  · 关键词：检出限/定量限/LOD/LOQ/detection limit/censoring/n.d./bdl/
    ICP 方法/标线/加标回收/空白/RSD/不确定度/仪器型号

  **★ DL 类命中总数：%d 处**
  ⇒ **若这些命中全部是「讨论 DL 概念」而非「本项目的 DL 数值」**，
    则本项目的 DL **在仓库内确定不存在** ⇒ 该结论现在**可引用**（附已查范围）。
  ⇒ **若其中有本项目的实际 DL 数值**，则须提取并重判 H14。
""" % (sorted(TEXT), n_dl))

    md = os.path.join(OUT_DIR, 'DL_RECHECK.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H14 的 DL 彻查（扩大范围后）\n\n")
        f.write("**生成**：`scripts/pe_g121_h14_dl_recheck.py`\n\n")
        f.write("**扫描**：%d 个文本文件；扩展名 %s\n\n" % (n_files, sorted(TEXT)))
        f.write("## 一、DL 类命中\n\n")
        for name in KEY:
            lst = hits.get(name, [])
            f.write("### %s（%d 处）\n\n" % (name, len(lst)))
            seen = set()
            for fp, ctx in lst:
                k = (fp, ctx[:60])
                if k in seen:
                    continue
                seen.add(k)
                f.write("- `%s`：…%s…\n" % (fp, ctx[:300]))
            f.write("\n")
        f.write("## 二、辅助类别计数\n\n| 类别 | 命中 |\n|---|---|\n")
        for name, _ in PATTERNS:
            f.write("| %s | %d |\n" % (name, len(hits.get(name, []))))
        f.write("\n## 三、结论\n\n")
        f.write("DL 类命中总数 **%d 处**。\n\n" % n_dl)
        f.write("**已查范围（可引用）**：全仓库（跳过 .git/node_modules/__pycache__），"
                "扩展名 %s，关键词见脚本。\n" % sorted(TEXT))
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())