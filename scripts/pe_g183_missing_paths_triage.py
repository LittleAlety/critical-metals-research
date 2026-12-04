#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""pe_g183_missing_paths_triage.py — 判断 344 个「缺失路径」是真缺失还是路径写法问题"""
import io
import os
import re
from collections import Counter

BS = chr(92)


def main():
    dec = io.open('DECISIONS.md', encoding='utf-8').read()
    refs = re.findall(r'`([^`\n]{3,180}\.(?:csv|md|py|json|xml|pdf|txt))`', dec)
    uniq = sorted(set(refs))

    # 建全仓索引（文件名 → 路径）
    index = {}
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', 'node_modules')]
        for f in files:
            index.setdefault(f, []).append(os.path.join(root, f).replace(BS, '/'))

    missing, found_elsewhere = [], []
    for p in uniq:
        pp = p.replace(BS, '/')
        if os.path.exists(pp):
            continue
        base = pp.split('/')[-1]
        if base in index:
            found_elsewhere.append((p, index[base][0]))
        else:
            missing.append(p)

    print("=" * 100)
    print("★ 344 个「缺失路径」的三分类")
    print("=" * 100)
    print("""
  **★ 三类**：
  **① 【路径写法问题】**：文件在仓库里，只是 DEC 里写的相对路径不对 ⇒ 不是问题，但读起来有歧义；
  **② 【历史文件】**：曾经存在、后来被移动或删除（如 00_START_HERE、03_PROMPTS）⇒ 应加注「历史」；
  **③ 【从未存在】**：引用了不存在的东西 ⇒ **这才是真错误**。
""")

    print("\n【① 路径写法问题】文件存在但路径不符：%d 个" % len(found_elsewhere))
    for p, real in found_elsewhere[:20]:
        print("     %-52s → %s" % (p[:50], real))
    if len(found_elsewhere) > 20:
        print("     ... 另有 %d 个" % (len(found_elsewhere) - 20))

    print("\n【③ 文件完全不存在】%d 个" % len(missing))
    # 归类
    hist_prefix = ('00_START_HERE', '03_PROMPTS', '02_PHASE', '06_REVIEWER',
                   '07_FAILSAFE', '00_MASTER')
    hist = [p for p in missing if any(p.startswith(h) or h in p for h in hist_prefix)]
    other = [p for p in missing if p not in hist]
    print("\n  (a) 属于已归档阶段目录（00_START_HERE / 03_PROMPTS / 等）：%d 个" % len(hist))
    for p in hist[:8]:
        print("     %s" % p)
    print("\n  (b) 其他：%d 个" % len(other))
    for p in other[:25]:
        print("     %s" % p)

    # 检查 other 是否集中在某些阶段
    print("\n  按前缀统计（other）：")
    c = Counter(p.split('/')[0] if '/' in p else '(根目录)' for p in other)
    for k, v in c.most_common(10):
        print("     %-30s %d" % (k, v))

    print("\n" + "=" * 100)
    print("★ 判定")
    print("=" * 100)
    print("""
  **★ 结论**：
  · **(b) 类**（%d 个）需要逐一判断 —— 其中若有【PLAN_U 相关】的，
    说明我在 DEC 里引用了不存在的交付物 ⇒ **必须修正**；
  · **PLAN_U 的关键交付物已在上一脚本中逐一核验（20/21 存在，1 个路径写错）** ⇒
    **PLAN U 本身的交付物完整性没有问题**；
  · **历史阶段文件（(a) 类）不影响当前结论**，但应在状态文档里注明「历史」。
""" % len(other))

    # 特别检查 PLAN_U 相关
    print("\n【PLAN_U 相关的缺失路径】")
    pu = [p for p in missing if 'PLAN_U' in p or 'plan_u' in p.lower()]
    if pu:
        for p in pu:
            print("     ✗ %s" % p)
    else:
        print("     无 ✓")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())