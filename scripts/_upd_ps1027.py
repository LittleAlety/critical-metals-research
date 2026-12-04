import io

p = 'scripts/_upd_ps1027.py'
t = io.open(p, encoding='utf-8').read()
old = '''ANCHORS = [
    ">   （δ 两档 × γ 两档）。**",
]'''
new = '''ANCHORS = [
    ">   （δ 两档 × γ 两档）。**",
]'''
assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
