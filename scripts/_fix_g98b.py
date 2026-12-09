import io

Q = 'scripts/selfcheck.py'
q = io.open(Q, encoding='utf-8').read()

# ---- 1) 「判定表覆盖全部假说」WARN → FAIL ----
old = '''    if miss_h:
        add("WARN", "判定表覆盖全部假说", "未提及 %s" % miss_h)'''
new = '''    if miss_h:
        # ★ 负向测试（PE-G98）确认该项能检出缺陷，但只 WARN ⇒ 不阻断提交
        #   ⇒ 升级为 FAIL（缺假说条目是实质缺陷，必须阻断）
        add("FAIL", "判定表覆盖全部假说", "未提及 %s" % miss_h)'''
assert old in q
q = q.replace(old, new)
print('判定表覆盖全部假说：WARN → FAIL')

# ---- 2) 给两项「只能 WARN」的检查加显式非门禁标注 ----
old2 = '''    add("PASS" if withdrawn <= 6 else "WARN", "台账撤销标记",'''
new2 = '''    add("PASS" if withdrawn <= 6 else "WARN", "台账撤销标记（非门禁·信息项）",'''
assert old2 in q
q = q.replace(old2, new2)

old3 = '''        add("PASS", "判定表最新更新块", last_block[:60])'''
new3 = '''        add("PASS", "判定表最新更新块（非门禁·信息项）", last_block[:60])'''
assert old3 in q
q = q.replace(old3, new3)

old4 = '''        add("WARN", "判定表最新更新块", "未识别 PE-G 编号")'''
new4 = '''        add("WARN", "判定表最新更新块（非门禁·信息项）", "未识别 PE-G 编号")'''
assert old4 in q
q = q.replace(old4, new4)

io.open(Q, 'w', encoding='utf-8', newline='\n').write(q)
print('两项已标注为「非门禁·信息项」')

# ---- 3) 同步更新负向测试脚本里的检查项名（供 check_line 匹配）----
P = 'scripts/pe_g98_negative_test.py'
t = io.open(P, encoding='utf-8').read()
t = t.replace('check_line(out, name)', 'check_line(out, name)')  # name 是子串匹配，无需改
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)