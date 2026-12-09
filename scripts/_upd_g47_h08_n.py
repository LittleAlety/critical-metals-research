import io

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

anchor = '"★ 最终立场（DEC-1117）**：**n 既不是配位数（依赖不聚集前提），也不是结构常数"'
if anchor not in s:
    # 找 H08 里的关键锚点
    i = s.find('    ("H08",')
    j = s.find('    ("H09",', i)
    seg = s[i:j]
    print('H08 段落长度 %d；含 DEC-1117: %s' % (len(seg), 'DEC-1117' in seg))
    # 在 "不聚集" 前提那条之后插入
    key = '⑧'
    k = seg.find(key)
    print('⑧ 位置：', k)
    raise SystemExit(1)

# 在 ⑧ 之前插入 ⑨（保持编号连续：改为在 ⑦ 之后插 ⑧，原 ⑧ 变 ⑨）
OLD = '"⑦ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**'
NEW = '''"⑦ **★★★ 逐元素的 n 改变（PE-G132，DEC-1147）**：d1ra07020g 明述"
     "「slopes of **La, Ce, and Pr are all around 2 ⇒ 1:2**；**other lanthanides around 3 ⇒ 1:3**」"
     "⇒ **同一配体（Lᴵᴵ）、同一介质、同一酸度、同一 [L]，仅因金属不同，化学计量从 1:2 变 1:3** "
     "（限定：只对 Lᴵᴵ 明说；Lᴵ 侧为引自 ref 16 的转引）"
     "⑧ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**'''

if OLD in s:
    s = s.replace(OLD, NEW, 1)
    # 原来的 ⑧ 现在成为 ⑨
    s = s.replace('"⑧ **★ 最终立场（DEC-1117）**', '"⑨ **★ 最终立场（DEC-1117）**', 1)
    io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
    print('H08 已插入 ⑦（逐元素 n），原 ⑧ 顺延为 ⑨')
else:
    print('锚点未找到')
    raise SystemExit(1)