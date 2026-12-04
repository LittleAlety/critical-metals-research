import io

p = 'scripts/pe_g47_terminal_table.py'
t = io.open(p, encoding='utf-8').read()

old = """    by_verdict = defaultdict(list)
    for r in ROWS:
        by_verdict[r[2]].append(r[0])
    order = sorted(by_verdict.items(), key=lambda kv: -len(kv[1]))
    for v, hs in order:
        A("| **%s** | %d | %s |" % (v, len(hs), ", ".join(hs)))"""

new = """    # 按**大类**聚合（子类信息保留在逐条表里）
    BIG = [
        ("SUPPORTED", "命题方向获支持"),
        ("SUPPORTED_WEAK", "命题方向获支持，但仍有明确未满足条件"),
        ("PARTIAL_DESCRIPTIVE", "有部分描述性证据，关键量未测"),
        ("PENDING", "数据与命题均已就位，待判定（含「已得否定结果但样本量不足」者）"),
        ("NOT_IDENTIFIABLE", "判定为不可识别（并注明属于哪一种成因，见 §三）"),
    ]
    by_verdict = defaultdict(list)
    for r in ROWS:
        base = r[2].split('（')[0].split(' ')[0].strip()
        by_verdict[base].append((r[0], r[2]))
    for base, meaning in BIG:
        if base not in by_verdict:
            continue
        hs = by_verdict[base]
        detail = []
        for hid, full in hs:
            extra = ""
            if '（' in full:
                extra = "（%s）" % full.split('（', 1)[1].rstrip('）')
            detail.append("%s%s" % (hid, extra))
        A("| **%s** | %d | %s |" % (base, len(hs), ", ".join(detail)))
        A("| | | *%s* |" % meaning)"""

assert old in t
t = t.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('written')
