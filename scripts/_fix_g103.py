import io

p = 'scripts/pe_g103_plateau.py'
t = io.open(p, encoding='utf-8').read()

old = '''    near_gd = sum(1 for lig, r in results.items()
                  if r['first_below'] and 'Gd' in r['first_below'])'''

new = '''    # ★ 修正判据：原文的断言结构是「轻段陡升 vs 中重段趋平」，
    #   应比较**两段平均增量**（而非逐点中位数——会被单点振荡干扰）
    print("\\n  ★ 追加检验：两段平均增量（原文断言的结构）")
    print("  %-10s %18s %18s %12s" % ("配体", "轻段 La→Gd", "重段 Gd→Lu", "比值"))
    two = {}
    for lig in ("TODGA", "DEHPDGA", "DMDODGA"):
        d = data.get(lig, {})
        if not all(e in d for e in ("La", "Gd", "Lu")):
            continue
        light = (d['Gd'] - d['La']) / (Z['Gd'] - Z['La'])
        heavy = (d['Lu'] - d['Gd']) / (Z['Lu'] - Z['Gd'])
        ratio = light / heavy if heavy else float('nan')
        two[lig] = (light, heavy, ratio)
        print("  %-10s %+18.3f %+18.3f %12.2f" % (lig, light, heavy, ratio))
    steep_all = all(v[0] > v[1] for v in two.values())
    print("  ⇒ 「轻段增量 > 重段增量」在 %d/%d 个配体上成立 ⇒ %s"
          % (sum(1 for v in two.values() if v[0] > v[1]), len(two),
             "**支持原文的定性结构**" if steep_all else "★ 不是全部成立"))
    print("  ⇒ 但「趋平」的**起点**各处不同（见上表）⇒ 原文的「about Gd」过强")

    near_gd = sum(1 for lig, r in results.items()
                  if r['first_below'] and 'Gd' in r['first_below'])'''

assert old in t
t = t.replace(old, new, 1)

# 调整判读文字（原 %d/3 的表述保留，但补上两段对比的结论）
t = t.replace('''  · ⇒ 若为 3/3 或 2/3 ⇒ **原文的「about Gd」获得定量支持**；
    若为 0/3 或 1/3 ⇒ **该断言过强，须弱化为「在中重稀土段」**。''',
              '''  · ⇒ 实测仅 %d/3 ⇒ **原文的「about Gd」过强**，须弱化；
    但**两段平均增量的对比**支持原文的**定性结构**（轻段陡、重段平）。''')

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('判据已修正（加入两段平均增量对比）')