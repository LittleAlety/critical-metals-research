import io
import re

# ---------- 1) selfcheck：含省略号的路径是占位引用 ⇒ 跳过 ----------
p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()
old = '''        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue'''
new = '''        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue
        # 含省略号 ⇒ 占位引用（如 `PLAN_C/...md`）⇒ 不可机械判定
        if "..." in p:
            skipped += 1
            continue'''
assert old in t
t = t.replace(old, new)

# 「覆盖最近 DEC」：允许区间表述（如 "DEC-1033~1035"）覆盖
old2 = '''    recent = dec_ids[-12:]
    miss = [d for d in recent if ("DEC-%d" % d) not in t_ps]'''
new2 = '''    recent = dec_ids[-12:]
    # 允许区间表述（如 "DEC-1033~1035"）与 "DEC-1033~1035" 形式覆盖
    ranges = re.findall(r"DEC-(\\d+)\\s*[~～-]\\s*(\\d+)", t_ps)
    covered = set()
    for a, b in ranges:
        for d in range(int(a), int(b) + 1):
            covered.add(d)
    miss = [d for d in recent
            if ("DEC-%d" % d) not in t_ps and d not in covered]'''
assert old2 in t
t = t.replace(old2, new2)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('selfcheck fixed')

# ---------- 2) PROJECT_STATE 显式提及 DEC-1035 ----------
P = 'PROJECT_STATE.md'
s = io.open(P, encoding='utf-8').read()
if 'DEC-1035' not in s:
    blk = [
        '>   - **DEC-1035**：H01 的最终证据矩阵（4 条）与剩余缺口清单',
    ]
    m = re.search(r'^.*DEC-1034.*$', s, re.M)
    if m:
        s = s[:m.end()] + "\n" + "\n".join(blk) + s[m.end():]
        print('DEC-1035 inserted')
    else:
        print('NO ANCHOR for 1035')
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1035 出现 %d 次' % chk.count('DEC-1035'))
