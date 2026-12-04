import io

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

OLD = '"⑦ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**'
assert OLD in s, '⑦ 锚点未找到'

NEW = '''"⑦ **★★★ 逐元素的 n 改变（PE-G132，DEC-1147）**：d1ra07020g 明述"
     "「slopes of **La, Ce, and Pr are all around 2 ⇒ 1:2**；**other lanthanides around 3 ⇒ 1:3**」"
     "⇒ **同一配体（Lᴵᴵ）、同一介质、同一酸度、同一 [L]，仅因金属不同，化学计量从 1:2 变 1:3** "
     "（限定：只对 Lᴵᴵ 明说；Lᴵ 侧为引自 ref 16 的转引）"
     "⑧ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**'''

s = s.replace(OLD, NEW, 1)
s = s.replace('"⑧ **★ 最终立场（DEC-1117）**', '"⑨ **★ 最终立场（DEC-1117）**', 1)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('H08 已插入 ⑦（逐元素 n），原 ⑧ 顺延为 ⑨')