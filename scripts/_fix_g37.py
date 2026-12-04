import io

p = 'scripts/pe_g37_ravi7.py'
t = io.open(p, encoding='utf-8').read()

old = '''    for ab, name, s1, s2, ms, c1, c2, tc, dd, gg, _ in rows:
        M1 = Counter()
        for part in s1.split("+"):
            M1[part] += 1
        for part in s2.split("+"):
            M1[part] += 1
        found = []
        for no, (M2, a1, a2, d2, g2, sf, abbrev) in sta.items():
            if M1 == M2:
                same_arms = (a1 == s1 and a2 == s2) or (a1 == s2 and a2 == s1)
                found.append((no, abbrev, a1, a2, d2, g2, sf, same_arms))'''

new = '''    def arm_canon(s):
        """把臂写法归一为「排序后的基团元组」，使 '+' 与 ',' 两种分隔等价"""
        parts = [x.strip() for x in s.replace(",", "+").split("+") if x.strip()]
        return tuple(sorted(parts))

    for ab, name, s1, s2, ms, c1, c2, tc, dd, gg, _ in rows:
        M1 = Counter()
        for part in arm_canon(s1 + "," + s2):
            M1[part] += 1
        found = []
        for no, (M2, a1, a2, d2, g2, sf, abbrev) in sta.items():
            if M1 == M2:
                ca = arm_canon(a1)
                cb = arm_canon(a2)
                same_arms = ({ca, cb} == {arm_canon(s1), arm_canon(s2)})
                found.append((no, abbrev, a1, a2, d2, g2, sf, same_arms))'''

assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
