import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1048/1049**：**生成「假设完全结论」的可交付形态** —— '
    '`outputs/HYPOTHESIS_TERMINAL_TABLE.md`（17 个假说终态总表，每行 6 项：'
    '终态/判定依据/证据出处/还缺什么/谁能补上/不可识别成因）；',
    '>     **终态分布**：SUPPORTED_WEAK **3**（H01、H08、H15）、PARTIAL_DESCRIPTIVE **1**（H05）、'
    'PENDING **8**（H03、H04、H06、H07、H10、H13、H14、H16）、NOT_IDENTIFIABLE **5**'
    '（H02、H09、H11、H12、H17，各注明成因）；',
    '>     **★ 生成时内置两项自动校验并实际触发修正**：'
    '**① 引用可追溯性**（每行引用的台账/DEC 编号必须真实存在）✓；'
    '**② 定义单一来源**（17 条原始定义须与冻结登记表完全一致）'
    '**✘ 本轮不通过 —— 硬编码的 6 条定义有漂移，其中 H07 被误贴成 H16 的定义** '
    '⇒ 已改为**以冻结登记表为唯一权威自动校正**，现通过；',
    '>     **★ 「假设完全结论」的正式定义**：17 个假说各自定位到可判定或结构性不可判定的终态 '
    '+ 隔离条件 + 缺口清单 + 可交付形态，**其中 4 个析出已成立的子命题**'
    '（H12 聚集与性能均非单调；H17 的 ①②；H15 三类改变是不同变量 + 非单调；'
    'H01 均衡 ⇒ 重端相对富集）；',
    '>     **★ 约束下可达边界**：文献可得 **9**、口径澄清 **1**、需新实验 **6**',
]

if 'DEC-1048' not in t:
    m = re.search(r'^.*DEC-1047.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1051**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1048 %d；DEC-1049 %d' % (chk.count('DEC-1048'), chk.count('DEC-1049')))
