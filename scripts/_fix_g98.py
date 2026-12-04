import io

p = 'scripts/pe_g98_negative_test.py'
t = io.open(p, encoding='utf-8').read()

# ---- 1) DEC gap：DEC-500 无前导零 ----
old1 = """    for i, ln in enumerate(lines):
        if ln.startswith('| DEC-0500 |'):
            return DEC, t, '\\n'.join(lines[:i] + lines[i + 1:])
    return None"""
new1 = """    for i, ln in enumerate(lines):
        if ln.startswith('| DEC-500 |'):
            return DEC, t, '\\n'.join(lines[:i] + lines[i + 1:])
    return None"""
assert old1 in t
t = t.replace(old1, new1)

# ---- 2) 判定表覆盖全部假说：替换**全部** H13 ----
old2 = """def inj_pcr_hyp():
    t = read(PCR)
    m = re.search(r'\\bH13\\b', t)
    if not m:
        return None
    return PCR, t, t[:m.start()] + 'HXX' + t[m.end():]"""
new2 = """def inj_pcr_hyp():
    t = read(PCR)
    if not re.search(r'\\bH13\\b', t):
        return None
    # ★ 该检查看的是「H13 是否在 t_pcr 中出现过」⇒ 必须移除**全部**出现
    t2 = re.sub(r'\\bH13\\b', 'HXX', t)
    return PCR, t, t2"""
assert old2 in t
t = t.replace(old2, new2)

# ---- 3) 关键纪律：注入到 DECISIONS.md（检查的是 t_dec）----
old3 = """def inj_discipline():
    t = read(PCR)
    if 'DEC-1016' not in t and 'DEC-1029' not in t:
        return None
    t2 = t.replace('DEC-1016', 'DEC-XXXX').replace('DEC-1029', 'DEC-YYYY')
    return PCR, t, t2"""
new3 = """def inj_discipline():
    # ★ 该检查读的是 t_dec（DECISIONS.md），不是 PLAN_C ⇒ 注入目标必须是 DECISIONS.md
    t = read(DEC)
    if 'DEC-1016' not in t and 'DEC-1029' not in t:
        return None
    t2 = t.replace('DEC-1016', 'DEC-XXXX').replace('DEC-1029', 'DEC-YYYY')
    return DEC, t, t2"""
assert old3 in t
t = t.replace(old3, new3)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('三个注入器已修正')