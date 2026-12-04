import io

p = 'scripts/pe_g35_final_curve.py'
t = io.open(p, encoding='utf-8').read()

old = '''    print("  ⇒ **★ 因此真正的规律不是「D 与 SF 方向相反」，而是：**
")
'''
new = '''    print("  ⇒ **★ 因此真正的规律不是「D 与 SF 方向相反」，而是：**")
'''
assert old in t
t = t.replace(old, new)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
