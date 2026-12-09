#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g127_h10_h13_audit.py — H10（有机相总水）与 H13（进料扫描）的彻查
=====================================================================================
CALIBER_CARD
  C  Context      : **H10 与 H13 是仅剩的两个「从未动过」的 PENDING**，均标「新实验」。
                    **但 PE-G118/G120 的教训是「以为缺、其实已有」已发生两次**
                    ⇒ **必须彻查**，确认它们是「确需新实验」还是「已有数据可部分闭合」。
                    **★ H10 的缺口**：**有机相总水含量**（Karl Fischer/TGA）——
                    PM24 已证「内球水 = 0」，但原命题要的是**总水**。
                    **★ H13 的缺口**：**改变进料组成的对照扫描** + 「结构效应分相解释」。
  A  Assumption   : ①**H10 的检索词**：Karl Fischer / KF / TGA / 水含量 / 总水 /
                    co-extracted water / water uptake / D(H2O) / [H2O]org / 含水量 /
                    水分 / 水饱和 / water saturation / hydration；
                    ②**H13 的检索词**：进料 / feed / 初始浓度 / loading / 负载 /
                    络合剂 / complexant / masking / 示踪 / trace / 变浓度 / 浓度扫描；
                    ③**判据**：若命中「本项目体系的实测总水」⇒ H10 可部分闭合；
                    若命中「受控的进料/负荷扫描」⇒ H13 可部分闭合。
  L  Limitation   : ①若只命中外部文献的总水（非本体系）⇒ 只能作**参照**，不能闭合；
                    ②H13 的「结构效应分相解释」可能本身就是不可操作的（需先界定「分相」）。
  I  Input        : 全仓库文本文件
  B  Bounds       : 只读；输出
  E  Expectation  : H10/H13 的可闭合性判定
  R  Reproduce    : python scripts/pe_g127_h10_h13_audit.py
"""
import os
import re

OUT_DIR = 'PLAN_E/g127_h10_h13'
SKIP = {'.git', 'node_modules', '__pycache__', 'g127_h10_h13'}
TEXT = {'.md', '.csv', '.txt', '.json', '.py'}

H10 = [
    ('KF', r'Karl\s*Fischer|\bKF\s*(?:titration|滴定)|卡氏'),
    ('TGA', r'\bTGA\b|thermogravimet|热重'),
    ('water_content', r'水含量|总水|含水量|水分含量|water\s+content|'
                      r'co[\s-]?extract\w*\s+water|water\s+uptake|water\s+co[\s-]?extraction'),
    ('D_water', r'D\s*\(\s*H2O\s*\)|D\s*\(\s*water|水的分配|water\s+distribution'),
    ('org_water', r'\[H2O\]\s*org|organic[\s-]phase\s+water|水饱和|water\s+saturat|hydration\s+number'),
    ('inner_water', r'内球水|inner[\s-]sphere\s+water|TRLIFS|荧光寿命|hydration\s+state'),
]

H13 = [
    ('feed', r'进料|feed\s+(?:composition|concentration|scan)|初始浓度|'
             r'变浓度|浓度扫描|concentration\s+scan|loading\s+(?:study|experiment|scan)|'
             r'负载|负荷'),
    ('complexant', r'络合剂|complexant|masking|掩蔽|DTPA|EDTA|citrate|草酸'),
    ('trace', r'示踪|trace\s+concentration|tracer|μM\s*级|micromolar'),
    ('phase_split', r'分相|phase\s+split|phase\s+separation|相分离|two[\s-]phase'),
]


def scan(patterns):
    hits = {}
    nfiles = 0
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
            nfiles += 1
            for name, pat in patterns:
                for m in re.finditer(pat, t, re.I):
                    s = max(0, m.start() - 170)
                    ctx = ' '.join(t[s:m.end() + 220].split())
                    hits.setdefault(name, []).append((fp.replace('\\', '/'), ctx))
    return hits, nfiles


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    for tag, pats, label in (('H10', H10, '有机相总水含量'), ('H13', H13, '进料组成扫描')):
        hits, nf = scan(pats)
        print("\n" + "=" * 100)
        print("★ %s（%s）—— 扫描 %d 个文件" % (tag, label, nf))
        print("=" * 100)
        for name, _ in pats:
            lst = hits.get(name, [])
            print("\n  【%s】%d 处" % (name, len(lst)))
            seen = set()
            shown = 0
            for fp, ctx in lst:
                if ctx[:55] in seen:
                    continue
                seen.add(ctx[:55])
                print("     ▸ %s" % fp)
                print("       …%s…" % ctx[:250])
                shown += 1
                if shown >= 4:
                    if len(lst) > shown:
                        print("       （其余 %d 处略）" % (len(lst) - shown))
                    break

        # 输出
        md = os.path.join(OUT_DIR, '%s_AUDIT.md' % tag)
        with open(md, 'w', encoding='utf-8', newline='\n') as f:
            f.write("# %s（%s）彻查\n\n" % (tag, label))
            f.write("**生成**：`scripts/pe_g127_h10_h13_audit.py`\n\n")
            f.write("**扫描**：%d 个文本文件\n\n" % nf)
            for name, _ in pats:
                lst = hits.get(name, [])
                f.write("## %s（%d 处）\n\n" % (name, len(lst)))
                seen = set()
                for fp, ctx in lst[:20]:
                    if ctx[:55] in seen:
                        continue
                    seen.add(ctx[:55])
                    f.write("- `%s`：…%s…\n" % (fp, ctx[:240]))
                f.write("\n")
        print("\n  -> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())