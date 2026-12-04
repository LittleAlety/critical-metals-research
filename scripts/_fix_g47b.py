import io

p = 'scripts/pe_g47_terminal_table.py'
t = io.open(p, encoding='utf-8').read()

# 在 main() 里，构造 ROWS 后用冻结登记表覆盖定义（单一权威来源）
old = """    # 校验：每行引用的台账/DEC 编号必须真实存在
    print("=== 引用可追溯性校验 ===")"""

new = """    # ★ 定义以冻结登记表为单一权威来源（避免硬编码漂移）
    print("=== 定义单一来源校正（以冻结登记表为准）===")
    fixed = 0
    for i, r in enumerate(ROWS):
        hid = r[0]
        if hid in reg:
            canon = reg[hid]['historical_definition'].strip()
            if r[1].strip() != canon:
                print("  修正 %s：%r -> %r" % (hid, r[1], canon))
                ROWS[i] = (hid, canon) + tuple(r[2:])
                fixed += 1
    print("  共修正 %d 条" % fixed)

    # 校验：每行引用的台账/DEC 编号必须真实存在
    print("=== 引用可追溯性校验 ===")"""

assert old in t
t = t.replace(old, new, 1)

# reg 必须在 ROWS 校正之前加载 —— 检查顺序
old2 = """    led = open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    dec = open('DECISIONS.md', encoding='utf-8').read()
    reg = {r['id']: r for r in csv.DictReader(open(
        'PLAN_E/H01_H17_PLAN_D_frozen.csv', encoding='utf-8-sig'))}
"""
new2 = """    led = open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    dec = open('DECISIONS.md', encoding='utf-8').read()
    reg = {r['id']: r for r in csv.DictReader(open(
        'PLAN_E/H01_H17_PLAN_D_frozen.csv', encoding='utf-8-sig'))}
"""
assert old2 in t

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('written')
