# -*- coding: utf-8 -*-
"""U387-F C-06 扫描（第四轮）：结构化字段命名审计。

前三轮按文本记号扫描，未发现误标。本轮查**字段名**：
若某个 CSV/JSON 字段名含 delta_G / dG / DeltaG 而不含 cond / prime，
则其数值可能被下游当作标准态量使用 —— 这是最容易被忽略的违规通道。
"""
import csv
import json
import os

ROOTS = ['outputs/u387', 'outputs/u386']
SUSPECT = ('dG', 'delta_G', 'DeltaG', 'deltaG', 'delta_g', 'G_std', 'K_std', 'K_degree')
SAFE = ('cond', 'prime', 'kJ_cond', 'ddG')


def main():
    print('=' * 100)
    print('C-06 扫描第四轮：结构化字段命名（CSV 表头 / JSON 键）')
    print('=' * 100)

    print('\n【CSV 表头】')
    flagged = []
    for root in ROOTS:
        for dp, _dn, fn in os.walk(root):
            for f in sorted(fn):
                if not f.endswith('.csv'):
                    continue
                p = os.path.join(dp, f).replace('\\', '/')
                try:
                    hdr = open(p, encoding='utf-8', errors='replace').readline().strip()
                except OSError:
                    continue
                cols = [c for c in hdr.split(',')
                        if any(k in c for k in SUSPECT)]
                if not cols:
                    continue
                for c in cols:
                    safe = any(k in c for k in SAFE)
                    flagged.append((p, c, safe))
                    print('  %-56s %-20s %s'
                          % (p, c, 'OK(条件量命名)' if safe else '**需判读**'))

    print('\n【JSON 键】')
    for root in ROOTS:
        for dp, _dn, fn in os.walk(root):
            for f in sorted(fn):
                if not f.endswith('.json'):
                    continue
                p = os.path.join(dp, f).replace('\\', '/')
                try:
                    txt = open(p, encoding='utf-8', errors='replace').read()
                    obj = json.loads(txt)
                except (OSError, ValueError):
                    continue
                keys = set()

                def walk(o):
                    if isinstance(o, dict):
                        for k, v in o.items():
                            keys.add(k)
                            walk(v)
                    elif isinstance(o, list):
                        for v in o:
                            walk(v)
                walk(obj)
                hit = [k for k in keys if any(s in k for s in SUSPECT)]
                for k in sorted(hit):
                    safe = any(s in k for s in SAFE)
                    flagged.append((p, k, safe))
                    print('  %-56s %-24s %s'
                          % (p, k, 'OK(条件量命名)' if safe else '**需判读**'))

    n_bad = sum(1 for _p, _c, safe in flagged if not safe)
    print('\n  合计结构化字段 %d 个，其中命名未标注条件量的 %d 个'
          % (len(flagged), n_bad))
    print('\n  注：`ddG_cond_kJ`（U387_C_REAL_PAIR_FEASIBILITY.csv）显式带 cond，合规。')
    print('      `can_compute_standard_delta_G=False` 是布尔声明，不是数值，合规。')
    print('\n  ⇒ 第四轮结论：%s'
          % ('无结构化字段把条件量当标准态' if n_bad == 0
             else '**发现 %d 个需判读字段**' % n_bad))


if __name__ == '__main__':
    main()
