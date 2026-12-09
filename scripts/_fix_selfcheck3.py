import io

p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()

old = '''    raw_paths = set(re.findall(r"`(PLAN_[A-Z]/[^`]+|outputs/[^`]+|scripts/[^`]+)`", t_dec))'''
new = '''    # ★ 只取**带目录前缀**的引用（裸文件名如 `DOE_PROPOSAL.md` 是同目录引用，
    #   其位置取决于所在章节，不做机械判定 ⇒ 不计入 FAIL）
    raw_paths = set(re.findall(r"`((?:PLAN_[A-Z]|outputs|scripts)/[^`]+)`", t_dec))'''
assert old in t
t = t.replace(old, new)

# key() 再补一条：去掉尾部的中文说明括号
old2 = '''        s = s.split(" (")[0].strip()'''
new2 = '''        s = re.split(r"\\s*[（(]", s)[0].strip()'''
assert old2 in t
t = t.replace(old2, new2)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
